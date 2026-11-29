"""
UI Streamlit para Audio Binaural.
Portadora numérica libre + Ritmos Reales Base 10.
Versión final sin la pestaña de Visualización 3D.
"""

import streamlit as st
import numpy as np

from base9 import mod_audio as MA


# ============================================================
# RITMOS REALES BASE 10
# ============================================================
RITMOS_REALES = {
    "Delta (Sueño)": {"f_bin": 2.0, "rango": (0.5, 4.0), "efecto": "Sueño profundo", "icono": "😴"},
    "Theta (Meditación)": {"f_bin": 5.5, "rango": (4.0, 8.0), "efecto": "Meditación / Creatividad", "icono": "🧘"},
    "Alfa (Relajación)": {"f_bin": 10.0, "rango": (8.0, 13.0), "efecto": "Relajación", "icono": "🌊"},
    "Beta (Concentración)": {"f_bin": 21.5, "rango": (13.0, 30.0), "efecto": "Concentración", "icono": "🎯"},
    "Gamma (Cognición)": {"f_bin": 65.0, "rango": (30.0, 100.0), "efecto": "Cognición alta", "icono": "🧠"},
}


def _wav_bytes(muestras, sr=None):
    if sr is None:
        sr = MA.FS_HARDWARE
    return MA.muestras_a_wav_bytes(muestras, sr)


def _render_audio(muestras, key="audio"):
    wav = _wav_bytes(muestras)
    st.audio(wav, format="audio/wav")
    st.download_button(
        "📥 Descargar WAV", data=wav,
        file_name=f"binaural_{key}.wav",
        mime="audio/wav", key=f"dl_{key}",
    )


# ============================================================
# TAB 1: BINAURAL
# ============================================================

def _tab_binaural():
    st.markdown("### 🎧 Generador Binaural")
    st.caption("Frecuencias absolutas en Hz. Rango audible: 20 Hz – 20 kHz.")

    if "b_izq_val" not in st.session_state:
        st.session_state.b_izq_val = 200.0
    if "b_der_val" not in st.session_state:
        st.session_state.b_der_val = 210.0

    def _set_at(f_izq, f_der):
        st.session_state.b_izq_val = f_izq
        st.session_state.b_der_val = f_der

    st.markdown("**Atajos rápidos** (Portadora 200 Hz + Δ Real Base 10):")
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.button("😴 Delta (2 Hz)", use_container_width=True, on_click=_set_at, args=(200.0, 202.0))
    with col2:
        st.button("🧘 Theta (5.5 Hz)", use_container_width=True, on_click=_set_at, args=(200.0, 205.5))
    with col3:
        st.button("🌊 Alfa (10 Hz)", use_container_width=True, on_click=_set_at, args=(200.0, 210.0))
    with col4:
        st.button("🎯 Beta (21.5 Hz)", use_container_width=True, on_click=_set_at, args=(200.0, 221.5))
    with col5:
        st.button("🧠 Gamma (65 Hz)", use_container_width=True, on_click=_set_at, args=(200.0, 265.0))

    col1, col2 = st.columns(2)
    with col1:
        f_izq = st.number_input(
            "Frecuencia L (Hz)", value=st.session_state.b_izq_val,
            min_value=20.0, max_value=20000.0, step=0.1, format="%.2f"
        )
        st.session_state.b_izq_val = f_izq
    with col2:
        f_der = st.number_input(
            "Frecuencia R (Hz)", value=st.session_state.b_der_val,
            min_value=20.0, max_value=20000.0, step=0.1, format="%.2f"
        )
        st.session_state.b_der_val = f_der

    col1, col2 = st.columns(2)
    with col1:
        duracion = st.slider("Duración (s)", 1.0, 120.0, 15.0, step=1.0, key="b_dur")
    with col2:
        amplitud = st.slider("Amplitud", 0.1, 1.0, 0.5, step=0.05, key="b_amp")

    col1, col2 = st.columns(2)
    with col1:
        forma = st.selectbox("Forma de onda", list(MA.FORMAS.keys()), index=0, key="b_forma")
    with col2:
        usar_pi_real = st.checkbox("Usar π real (afinado)", value=True, key="b_pi")

    with st.expander("🎛 Efectos opcionales", expanded=False):
        col1, col2 = st.columns(2)
        with col1:
            usar_reverb = st.checkbox("Reverb", value=False, key="b_rev")
            rev_mezcla = st.slider("Reverb mezcla", 0.0, 0.5, 0.25, key="b_revm") if usar_reverb else 0.0
            usar_chorus = st.checkbox("Chorus", value=False, key="b_cho")
        with col2:
            usar_delay = st.checkbox("Delay binaural (L/R)", value=False, key="b_del")
            usar_lfo_pan = st.checkbox("Auto-pan", value=False, key="b_pan")

    try:
        validacion = MA.validar_rango_binaural(f_izq, f_der)
        for adv in validacion["advertencias"]:
            st.warning(adv)

        audio = MA.generar_binaural(
            f_izq, f_der, duracion, MA.FS_HARDWARE, amplitud,
            forma=forma, usar_pi_real=usar_pi_real,
            usar_reverb=usar_reverb, reverb_mezcla=rev_mezcla,
            usar_delay=usar_delay, delay_l_ms=90.0, delay_r_ms=99.0,
            usar_chorus=usar_chorus, usar_lfo_pan=usar_lfo_pan,
        )
        _render_audio(audio, key="binaural")

        delta = abs(f_der - f_izq)
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Frec L", f"{f_izq:.2f} Hz")
        with col2:
            st.metric("Frec R", f"{f_der:.2f} Hz")
        with col3:
            st.metric("Δ binaural", f"{delta:.2f} Hz")

        ritmo_detectado = None
        for nombre, info in RITMOS_REALES.items():
            if info["rango"][0] <= delta <= info["rango"][1]:
                ritmo_detectado = (nombre, info)
                break
        
        if ritmo_detectado:
            st.success(f"🎯 Δ = {delta:.2f} Hz coincide con **{ritmo_detectado[0]}** — {ritmo_detectado[1]['efecto']}")
        else:
            st.info(f"Δ = {delta:.2f} Hz — fuera de los rangos de ritmos cerebrales estándar")
    except Exception as e:
        st.error(f"❌ {e}")


# ============================================================
# TAB 2: RITMOS (LIBRE)
# ============================================================

def _tab_ritmos():
    st.markdown("### 🧠 Ritmos cerebrales (Base 10)")
    st.caption("Selecciona un ritmo real o escribe tu propia portadora en Hz.")

    if "r_port_val" not in st.session_state:
        st.session_state.r_port_val = 200.0

    def _set_ritmo_port(f_port):
        st.session_state.r_port_val = f_port

    st.markdown("**Portadoras de referencia (Base 10):**")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.button("Portadora 100 Hz", use_container_width=True, on_click=_set_ritmo_port, args=(100.0,))
    with c2:
        st.button("Portadora 200 Hz", use_container_width=True, on_click=_set_ritmo_port, args=(200.0,))
    with c3:
        st.button("Portadora 400 Hz", use_container_width=True, on_click=_set_ritmo_port, args=(400.0,))

    col1, col2 = st.columns(2)
    with col1:
        ritmo_nombre = st.selectbox("Ritmo Real", list(RITMOS_REALES.keys()), key="r_sel")
    with col2:
        f_portadora = st.number_input("Portadora (Hz)", value=st.session_state.r_port_val, min_value=20.0, max_value=20000.0, step=0.1, format="%.2f")
        st.session_state.r_port_val = f_portadora

    info = RITMOS_REALES[ritmo_nombre]
    delta = info["f_bin"]

    col1, col2, col3 = st.columns(3)
    with col1:
        dur = st.slider("Duración (s)", 5, 120, 20, step=5, key="r_dur")
    with col2:
        amp = st.slider("Amplitud", 0.1, 1.0, 0.5, key="r_amp")
    with col3:
        forma = st.selectbox("Forma", list(MA.FORMAS.keys()), key="r_forma")

    try:
        f_izq, f_der = f_portadora, f_portadora + delta
        audio = MA.binaural_por_portadora_delta(f_portadora, delta, dur, MA.FS_HARDWARE, amp, forma=forma)
        _render_audio(audio, key=f"ritmo_{ritmo_nombre}_{int(f_portadora)}")

        c1, c2, c3, c4 = st.columns(4)
        with c1: st.metric("Ritmo", ritmo_nombre)
        with c2: st.metric("L", f"{f_izq:.2f} Hz")
        with c3: st.metric("R", f"{f_der:.2f} Hz")
        with c4: st.metric("Δ Real", f"{delta:.2f} Hz")
        st.info(f"**{info['efecto']}** (Rango: {info['rango'][0]} – {info['rango'][1]} Hz)")
    except Exception as e:
        st.error(f"❌ {e}")


# ============================================================
# TAB 3: ÓRGANOS
# ============================================================

def _tab_organos():
    st.markdown("### ❤️ Órganos binaurales")
    organo = st.selectbox("Órgano", list(MA.ORGANOS_BINAURAL.keys()), key="o_sel")
    info = MA.ORGANOS_BINAURAL[organo]

    col1, col2, col3 = st.columns(3)
    with col1: dur = st.slider("Duración (s)", 5, 120, 20, step=5, key="o_dur")
    with col2: amp = st.slider("Amplitud", 0.1, 1.0, 0.5, key="o_amp")
    with col3: forma = st.selectbox("Forma", list(MA.FORMAS.keys()), key="o_forma")

    try:
        audio = MA.generar_binaural(info["f_izq"], info["f_der"], dur, MA.FS_HARDWARE, amp, forma=forma)
        _render_audio(audio, key=f"org_{organo}")

        c1, c2, c3 = st.columns(3)
        with c1: st.metric("L", f"{info['f_izq']} Hz")
        with c2: st.metric("R", f"{info['f_der']} Hz")
        with c3: st.metric("Δ", f"{info['f_der'] - info['f_izq']:.1f} Hz")
        st.info(f"Nota canónica: **{info['nota']}**")
    except Exception as e:
        st.error(f"❌ {e}")


# ============================================================
# TAB 4: ADN
# ============================================================

def _tab_adn():
    st.markdown("### 🧬 ADN binaural")
    codon = st.selectbox("Codón", list(MA.ADN_BINAURAL.keys()), key="a_cod")
    info = MA.ADN_BINAURAL[codon]

    col1, col2 = st.columns(2)
    with col1: dur = st.slider("Duración (s)", 5, 120, 20, key="a_dur")
    with col2: amp = st.slider("Amplitud", 0.1, 1.0, 0.5, key="a_amp")

    try:
        audio = MA.generar_binaural(40.5, info["f_der"], dur, MA.FS_HARDWARE, amp)
        _render_audio(audio, key=f"adn_{codon}")

        c1, c2 = st.columns(2)
        with c1: st.metric("Aminoácido", info["aa"])
        with c2: st.metric("Frecuencia R", f"{info['f_der']} Hz")
    except Exception as e:
        st.error(f"❌ {e}")


# ============================================================
# TAB 5: VITRUVIO
# ============================================================

def _tab_vitruvio():
    st.markdown("### 🔯 Vitruvio")
    sub = st.radio("", ["Metatrón (13)", "Flor (12)"], horizontal=True, key="v_sub")
    cat = MA.VITRUVIO_METATRON if "Metatrón" in sub else MA.VITRUVIO_FLOR
    sel = st.selectbox("Punto/Canal", list(cat.keys()), key="v_sel")
    info = cat[sel]

    col1, col2 = st.columns(2)
    with col1: dur = st.slider("Duración (s)", 5, 120, 20, key="v_dur")
    with col2: amp = st.slider("Amplitud", 0.1, 1.0, 0.5, key="v_amp")

    try:
        audio = MA.generar_binaural(40.5, info["f"], dur, MA.FS_HARDWARE, amp)
        _render_audio(audio, key=f"vit_{sel}")
        st.metric("Frecuencia", f"{info['f']} Hz")
    except Exception as e:
        st.error(f"❌ {e}")


# ============================================================
# RENDER PRINCIPAL (SIN LA PESTAÑA 3D)
# ============================================================

def render(tema_actual="Oscuro"):
    """Entry point para app.py."""
    st.markdown("## 🎧 Audio Binaural Helicoidal Base 9")
    st.caption("Canon NSils · síntesis binaural")

    # Pestañas SIN la visualización 3D
    tabs = st.tabs([
        "🎧 Binaural",
        "🧠 Ritmos",
        "❤️ Órganos",
        "🧬 ADN",
        "🔯 Vitruvio",
    ])

    with tabs[0]: _tab_binaural()
    with tabs[1]: _tab_ritmos()
    with tabs[2]: _tab_organos()
    with tabs[3]: _tab_adn()
    with tabs[4]: _tab_vitruvio()