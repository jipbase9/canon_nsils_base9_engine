"""
Módulo Audio Helicoidal Base 9 (v5.0).

Tonos, notas, octavas, binaural y ritmos cerebrales.

JERARQUÍA DE TASAS:
    - F_REFRESH_9 = 54 Hz (reloj de refresco)
    - BUFFER_9 = 486 Hz (buffer de generación)
    - FS_CANON_9 = 46656 Hz (Sample Rate canónico de audio)

RANGO COMPLETO DE LA ESPIRAL:
    - F_MIN_9 = 20.25 Hz
    - F_MAX_9 = 20736 Hz

NO se aplica k=+3 por defecto.
"""
import streamlit as st
import numpy as np
import io
from fractions import Fraction

from base9.constantes import F0
from base9.frecuencia import NOTAS, frecuencia_desde_nota
from base9.audio import (
    generar_tono,
    generar_nota,
    generar_binaural,
    ritmo_cerebral,
    itd_helicoidal,
    muestras_a_wav_bytes,
    F_REFRESH_9,
    BUFFER_9,
    FS_CANON_9,
    F_MIN_9,
    F_MAX_9,
    BITS_9,
    CANALES_9,
    FS_HARDWARE,
    BITS_HARDWARE,
    CANALES_HARDWARE,
    matriz_canonica,
    binaural_por_portadora_delta,
    validar_rango_binaural,
    FORMAS,
    RITMOS_CEREBRALES,
    ORGANOS_BINAURAL,
    ADN_BINAURAL,
    VITRUVIO_METATRON,
    VITRUVIO_FLOR,
    remuestrear_a_hardware,
    # Importaciones de las funciones exactas (AHORA GLOBALES)
    _frecuencia_exacta_str,
    _frecuencia_exacta_float,
    _frecuencia_exacta_fraction,
)
from .utils import agregar_al_historial, exportar_audio_wav


# ============================================================
# PARÁMETROS DE SALIDA
# ============================================================

SR_SALIDA = FS_HARDWARE      # 44100 Hz (para reproducción)
SR_CANON = FS_CANON_9        # 46656 Hz (canónico)
K_SALIDA = 0                 # Sin desplazamiento por defecto


def render(tema_actual):
    st.markdown("## 🎵 Audio Helicoidal Base 9")
    st.markdown("Genera y escucha los tonos del canon.")

    # Info del códex
    with st.expander("ℹ️ Parámetros del códex de audio", expanded=False):
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Reloj refresco", f"{int(F_REFRESH_9)} Hz")
        with col2:
            st.metric("Buffer", f"{int(BUFFER_9)} Hz")
        with col3:
            st.metric("Sample Rate canónico", f"{FS_CANON_9} Hz")
        with col4:
            st.metric("Bits canon", BITS_9)

        st.markdown("---")
        st.markdown("**Rango de la espiral:**")
        col1, col2 = st.columns(2)
        with col1:
            st.metric(
                "Punto de partida (k=-1)",
                f"{float(F_MIN_9):.2f} Hz"
            )
        with col2:
            st.metric(
                "Punto máximo (k=10)",
                f"{float(F_MAX_9):.0f} Hz"
            )

        st.info(
            f"💡 **Jerarquía de tasas:** El reloj de refresco es **{int(F_REFRESH_9)} Hz**. "
            f"El buffer de generación es **{int(BUFFER_9)} Hz** (54 × 9). "
            f"El Sample Rate canónico de audio es **{FS_CANON_9} Hz** (9³ × 2⁶), "
            f"que cumple Nyquist para toda la espiral "
            f"({float(F_MIN_9):.2f} – {float(F_MAX_9):.0f} Hz). "
            f"El hardware moderno ({SR_SALIDA} Hz) se usa solo para reproducción."
        )

    st.markdown("---")

    tipo_audio = st.selectbox("Selecciona una opción", [
        "🎼 Tono puro",
        "🎹 Nota cromática",
        "🎵 Octava completa",
        "🌊 Binaural",
        "🧠 Ritmos cerebrales",
    ])

    st.markdown("---")

    # --------------------------------------------------------
    # 1. TONO PURO
    # --------------------------------------------------------
    if tipo_audio == "🎼 Tono puro":
        st.markdown("### 🎼 Generar tono puro")

        col1, col2 = st.columns(2)
        with col1:
            frecuencia = st.number_input(
                "Frecuencia base (Hz)",
                value=float(F0),
                min_value=1.0,
                step=0.5,
                key="tono_freq"
            )
        with col2:
            duracion = st.slider(
                "Duración (s)", 0.1, 5.0, 1.0, step=0.1, key="tono_dur"
            )

        amplitud = st.slider(
            "Amplitud", 0.1, 1.0, 0.5, step=0.05, key="tono_amp"
        )

        col1, col2 = st.columns(2)
        with col1:
            k = st.slider(
                "k (octavas)", -1, 10, K_SALIDA, key="tono_k",
                help="k=0 usa la matriz en su rango original (20.25-2448 Hz). "
                     "k=+1 extiende a 40.5-4896 Hz, etc."
            )
        with col2:
            freq_real = frecuencia * (2 ** k)
            st.metric("Frecuencia real", f"{freq_real:.4f} Hz")

        col1, col2 = st.columns(2)
        with col1:
            aplicar_env = st.checkbox(
                "Envelope Hann (evita clicks)",
                value=True,
                key="tono_envelope",
            )
        with col2:
            preservar_fase = st.checkbox(
                "Fase inicial 0",
                value=True,
                key="tono_fase"
            )

        try:
            tono = generar_tono(
                frecuencia, duracion=duracion, k=k,
                sample_rate=SR_CANON, amplitud=amplitud,
                aplicar_envelope=aplicar_env,
                ventana="hann" if aplicar_env else None,
                fase_inicial=0.0,
            )

            # Remuestrear a hardware para reproducción
            tono_hw = remuestrear_a_hardware(tono, SR_CANON, SR_SALIDA)

            wav_bytes = muestras_a_wav_bytes(tono_hw, SR_SALIDA)
            st.audio(wav_bytes, format="audio/wav")

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Frecuencia base", f"{frecuencia:.4f} Hz")
            with col2:
                st.metric("Frecuencia real", f"{frecuencia * (2 ** k):.4f} Hz")
            with col3:
                st.metric("Muestras", len(tono_hw))

            import plotly.graph_objects as go
            t_plot = np.arange(min(len(tono_hw), 500)) / SR_SALIDA
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=t_plot, y=tono_hw[:500],
                mode='lines',
                line=dict(color='#4ecdc4', width=2),
                name='Tono'
            ))
            fig.update_layout(
                title=f"Forma de onda (primeros 500 samples, k={k:+d})",
                xaxis_title="Tiempo (s)",
                yaxis_title="Amplitud",
                height=300,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'),
            )
            st.plotly_chart(fig, use_container_width=True)

            buffer = io.BytesIO(wav_bytes)
            st.download_button(
                "📥 Descargar WAV",
                data=buffer,
                file_name=f"tono_{frecuencia:.1f}Hz_k{k}.wav",
                mime="audio/wav",
                key="tono_download"
            )

            agregar_al_historial(
                "Audio", "Tono puro",
                f"{frecuencia} Hz × 2^{k} = {frecuencia * (2**k):.4f} Hz"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 2. NOTA CROMÁTICA
    # --------------------------------------------------------
    elif tipo_audio == "🎹 Nota cromática":
        st.markdown("### 🎹 Generar nota cromática")

        col1, col2, col3 = st.columns(3)
        with col1:
            idx_nota = st.selectbox(
                "Nota",
                list(range(12)),
                format_func=lambda i: f"{NOTAS[i]} (n={i})",
                key="nota_nombre"
            )
        with col2:
            octava = st.selectbox(
                "Octava", list(range(6)),
                format_func=lambda x: f"Octava {x+1}",
                key="nota_octava"
            )
        with col3:
            duracion = st.slider(
                "Duración (s)", 0.1, 5.0, 1.0, step=0.1, key="nota_dur"
            )

        # Frecuencia EXACTA del canon (usando las funciones globales)
        freq_base_str = _frecuencia_exacta_str(idx_nota, octava)
        freq_base = _frecuencia_exacta_float(idx_nota, octava)
        nota = NOTAS[idx_nota]

        col1, col2, col3 = st.columns(3)
        with col1:
            k = st.slider(
                "k (octavas)", -1, 10, K_SALIDA, key="nota_k",
                help="k=0 usa la matriz en su rango original."
            )
        with col2:
            st.metric("Frecuencia base exacta", f"{freq_base_str} Hz")
        with col3:
            freq_real_str = _frecuencia_exacta_str(idx_nota, octava + k) \
                if 0 <= octava + k <= 5 else f"{freq_base * (2 ** k):.4f}"
            st.metric("Frecuencia real", f"{freq_real_str} Hz")

        try:
            tono = generar_nota(
                nota, octava, duracion=duracion, k=k,
                sample_rate=SR_CANON
            )
            tono_hw = remuestrear_a_hardware(tono, SR_CANON, SR_SALIDA)
            wav_bytes = muestras_a_wav_bytes(tono_hw, SR_SALIDA)
            st.audio(wav_bytes, format="audio/wav")

            col1, col2 = st.columns(2)
            with col1:
                st.metric(
                    f"Frecuencia de {nota} (octava {octava+1})",
                    f"{freq_base_str} Hz"
                )
            with col2:
                st.metric("Muestras", len(tono_hw))

            buffer = io.BytesIO(wav_bytes)
            st.download_button(
                "📥 Descargar WAV",
                data=buffer,
                file_name=f"nota_{nota}_oct{octava+1}_k{k}.wav",
                mime="audio/wav",
                key="nota_download"
            )

            agregar_al_historial(
                "Audio", "Nota", f"{nota} octava {octava+1}, k={k}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 3. OCTAVA COMPLETA
    # --------------------------------------------------------
    elif tipo_audio == "🎵 Octava completa":
        st.markdown("### 🎵 Reproducir octava completa")

        col1, col2 = st.columns(2)
        with col1:
            octava = st.selectbox(
                "Octava", list(range(6)),
                format_func=lambda x: f"Octava {x+1}",
                key="octava_sel"
            )
        with col2:
            duracion_nota = st.slider(
                "Duración por nota (s)", 0.1, 2.0, 0.3,
                step=0.1, key="octava_dur"
            )

        k_octava = st.slider(
            "k (octavas)", -1, 10, K_SALIDA, key="octava_k",
            help="k=0 usa la matriz en su rango original."
        )

        try:
            partes = []
            for nota in NOTAS:
                tono = generar_nota(
                    nota, octava, duracion=duracion_nota,
                    k=k_octava, sample_rate=SR_CANON
                )
                partes.append(tono)
            audio_completo = np.concatenate(partes)
            audio_hw = remuestrear_a_hardware(audio_completo, SR_CANON, SR_SALIDA)

            wav_bytes = muestras_a_wav_bytes(audio_hw, SR_SALIDA)
            st.audio(wav_bytes, format="audio/wav")

            # Tabla de frecuencias EXACTAS
            freqs_octava = []
            for n, nota in enumerate(NOTAS):
                f_base_str = _frecuencia_exacta_str(n, octava)
                f_real_str = _frecuencia_exacta_str(n, octava + k_octava) \
                    if 0 <= octava + k_octava <= 5 \
                    else f"{_frecuencia_exacta_float(n, octava) * (2 ** k_octava):.4f}"
                frac_base = _frecuencia_exacta_fraction(n, octava)
                frac_str = f"{frac_base.numerator}/{frac_base.denominator}"

                freqs_octava.append({
                    "n": n,
                    "Nota": nota,
                    "Fracción exacta": frac_str,
                    "Frecuencia base (Hz)": f_base_str,
                    "Frecuencia real (Hz)": f_real_str,
                })

            import pandas as pd
            df = pd.DataFrame(freqs_octava)
            st.dataframe(df, use_container_width=True, hide_index=True)

            st.caption(
                "🔬 **Valores exactos del Código Fuente.** "
                "La fracción corresponde a `9·(72+A(n))/16 · 2^m`. "
                "Ningún valor está redondeado."
            )

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Notas", len(NOTAS))
            with col2:
                st.metric("Muestras totales", len(audio_hw))

            buffer = io.BytesIO(wav_bytes)
            st.download_button(
                "📥 Descargar WAV",
                data=buffer,
                file_name=f"octava_{octava+1}_k{k_octava}.wav",
                mime="audio/wav",
                key="octava_download"
            )

            agregar_al_historial(
                "Audio", "Octava", f"Octava {octava+1}, k={k_octava}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 4. BINAURAL
    # --------------------------------------------------------
    elif tipo_audio == "🌊 Binaural":
        st.markdown("### 🌊 Sonido Binaural")
        st.markdown(
            "Reproduce dos frecuencias diferentes en cada oído. "
            "El cerebro percibe la **diferencia** entre ambas."
        )

        col1, col2 = st.columns(2)
        with col1:
            f_izq = st.number_input(
                "Frecuencia oído izquierdo (Hz)",
                value=40.5, step=0.5, key="bin_izq"
            )
        with col2:
            f_der = st.number_input(
                "Frecuencia oído derecho (Hz)",
                value=44.5, step=0.5, key="bin_der"
            )

        col1, col2 = st.columns(2)
        with col1:
            duracion = st.slider(
                "Duración (s)", 0.5, 10.0, 3.0, step=0.5, key="bin_dur"
            )
        with col2:
            k_bin = st.slider(
                "k (octavas)", -1, 10, K_SALIDA, key="bin_k",
                help="k=0 usa la matriz en su rango original."
            )

        try:
            binaural = generar_binaural(
                f_izq, f_der, duracion=duracion, k=k_bin,
                sample_rate=SR_CANON
            )
            binaural_hw = remuestrear_a_hardware(binaural, SR_CANON, SR_SALIDA)
            wav_bytes = muestras_a_wav_bytes(binaural_hw, SR_SALIDA)
            st.audio(wav_bytes, format="audio/wav")

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Frecuencia izq real", f"{f_izq * (2**k_bin):.4f} Hz")
            with col2:
                st.metric("Frecuencia der real", f"{f_der * (2**k_bin):.4f} Hz")
            with col3:
                st.metric("Diferencia", f"{abs(f_der - f_izq):.4f} Hz")

            itd = itd_helicoidal(90)
            st.metric(
                "ITD máximo (θ=90°)",
                f"{float(itd) * 1000:.4f} ms",
                help="Diferencia interaural de tiempo"
            )

            buffer = io.BytesIO(wav_bytes)
            st.download_button(
                "📥 Descargar WAV",
                data=buffer,
                file_name=f"binaural_{f_izq}_{f_der}_k{k_bin}.wav",
                mime="audio/wav",
                key="bin_download"
            )

            agregar_al_historial(
                "Audio", "Binaural", f"{f_izq} Hz / {f_der} Hz, k={k_bin}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 5. RITMOS CEREBRALES
    # --------------------------------------------------------
    elif tipo_audio == "🧠 Ritmos cerebrales":
        st.markdown("### 🧠 Ritmos Cerebrales Inducidos")
        st.markdown(
            "Frecuencias binaurales que inducen estados mentales específicos."
        )

        col1, col2 = st.columns(2)
        with col1:
            ritmo = st.selectbox(
                "Ritmo",
                ["delta", "theta", "alfa", "beta", "gamma"],
                key="ritmo_sel"
            )
        with col2:
            duracion = st.slider(
                "Duración (s)", 1.0, 30.0, 5.0, step=1.0, key="ritmo_dur"
            )

        k_ritmo = st.slider(
            "k (octavas)", -1, 10, K_SALIDA, key="ritmo_k",
            help="k=0 usa la matriz en su rango original."
        )

        try:
            audio_ritmo = ritmo_cerebral(
                ritmo, duracion=duracion, k=k_ritmo,
                sample_rate=SR_CANON
            )
            audio_hw = remuestrear_a_hardware(audio_ritmo, SR_CANON, SR_SALIDA)
            wav_bytes = muestras_a_wav_bytes(audio_hw, SR_SALIDA)
            st.audio(wav_bytes, format="audio/wav")

            freqs = {
                "delta": ("40.5", "Sueño profundo"),
                "theta": ("81", "Meditación"),
                "alfa": ("121.5", "Relajación"),
                "beta": ("162", "Concentración"),
                "gamma": ("243", "Cognición alta"),
            }
            f_bin_str, estado = freqs[ritmo]
            f_bin = float(f_bin_str)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Ritmo", ritmo.capitalize())
            with col2:
                st.metric("Frecuencia binaural", f"{f_bin_str} Hz")
            with col3:
                st.metric("Estado", estado)

            st.metric(
                "Frecuencia real (k aplicado)",
                f"{f_bin * (2 ** k_ritmo):.4f} Hz"
            )

            buffer = io.BytesIO(wav_bytes)
            st.download_button(
                "📥 Descargar WAV",
                data=buffer,
                file_name=f"ritmo_{ritmo}_k{k_ritmo}.wav",
                mime="audio/wav",
                key="ritmo_download"
            )

            agregar_al_historial(
                "Audio", f"Ritmo {ritmo}", f"{f_bin_str} Hz, k={k_ritmo}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # Tabla comparativa
    with st.expander("📊 Tabla de ritmos cerebrales"):
        st.markdown(f"""
        | Ritmo | Frecuencia (Hz) | Estado mental | k recomendado |
        |-------|-----------------|---------------|---------------|
        | **Delta** | 40.5 | Sueño profundo | {K_SALIDA} |
        | **Theta** | 81 | Meditación | {K_SALIDA} |
        | **Alfa** | 121.5 | Relajación | {K_SALIDA} |
        | **Beta** | 162 | Concentración | {K_SALIDA} |
        | **Gamma** | 243 | Cognición alta | {K_SALIDA} |

        **Con k = {K_SALIDA}**, las frecuencias se mantienen en su rango canónico.
        Todas caen dentro de la banda audible humana (20–20000 Hz)
        y cumplen Nyquist a {SR_CANON} Hz (límite = {SR_CANON//2} Hz).
        """)

    st.markdown("---")
    st.caption("🎵 Audio — v5.0.0 — Canon NSils")