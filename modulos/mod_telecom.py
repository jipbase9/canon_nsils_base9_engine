"""
Módulo Telecomunicaciones Helicoidal (v2.6 - Canónico).
Modulación, canales, antenas, propagación y sistemas.
"""
import streamlit as st
import numpy as np
import plotly.graph_objects as go
import pandas as pd
from fractions import Fraction

from base9.telecomunicaciones import (
    SEMILLA_9_TELECOM, F_REF_9,
    modulacion_am, modulacion_fm, modulacion_pm,
    modulacion_ask, modulacion_fsk, modulacion_psk, modulacion_qam,
    ancho_banda_am, ancho_banda_fm,
    capacidad_shannon_helicoidal,
    relacion_snr, snr_db_helicoidal, figura_ruido_db,
    ganancia_antena, ganancia_db_telecom_helicoidal,
    potencia_recibida, apertura_antena, dipolo_longitud,
    perdida_espacio_libre_cuadrado,
    modelo_hata_simplificado,
    eficiencia_espectral, throughput,
    constantes_telecom,
)
from .utils import agregar_al_historial


# ============================================================
# FRONTERA: Fraction -> float
# ============================================================

def _salida(x):
    """Convierte Fraction a float para Streamlit."""
    try:
        return float(x)
    except (TypeError, ValueError):
        return x


def _parse_fraction(texto):
    """Convierte '3/4' o '2' en Fraction. Rechaza decimales."""
    texto = texto.strip()
    if not texto:
        return Fraction(0)
    if "." in texto:
        raise ValueError(
            f"❌ El canon NO acepta decimales: '{texto}'."
        )
    if "/" in texto:
        num, den = texto.split("/", 1)
        return Fraction(int(num.strip()), int(den.strip()))
    return Fraction(int(texto))


# ============================================================
# RENDER
# ============================================================

def render(tema_actual):
    st.markdown("## 📶 Telecomunicaciones Helicoidal")
    st.markdown("Modulación, canales, antenas y propagación en Base 9.")
    st.caption("⚠️ Los resultados se muestran como fracciones exactas. Las gráficas son visualizaciones.")

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    tipo = st.selectbox(
        "Selecciona una operación",
        [
            "📡 Modulación analógica",
            "🔢 Modulación digital",
            "📻 Ancho de banda",
            "📊 Capacidad de canal (Shannon)",
            "📶 SNR y figura de ruido",
            "🎯 Antenas (ganancia, apertura)",
            "📡 Potencia recibida (Friis)",
            "🗼 Propagación (FSPL, Hata)",
            "📉 Eficiencia espectral y throughput",
        ],
        key="tel_tipo"
    )

    st.markdown("---")

    # --------------------------------------------------------
    # 1. MODULACIÓN ANALÓGICA
    # --------------------------------------------------------
    if tipo == "📡 Modulación analógica":
        st.markdown("### 📡 Modulación Analógica")

        modo = st.selectbox("Tipo", ["AM", "FM", "PM"], key="tel_ma_modo")

        col1, col2 = st.columns(2)
        with col1:
            fc = st.text_input("f_c (Hz)", "100", key="tel_ma_fc")
        with col2:
            fm = st.text_input("f_m (Hz)", "10", key="tel_ma_fm")

        n_pasos = st.slider("Puntos", 9, 90, 36, key="tel_ma_n")

        try:
            fc_frac = _parse_fraction(fc)
            fm_frac = _parse_fraction(fm)

            if modo == "AM":
                # Generar portadora y mensaje con sin9/cos9 en la retícula
                portadora = [Fraction(1)] * n_pasos  # simplificación
                mensaje = [Fraction(1, 2)] * n_pasos
                s = modulacion_am(portadora, mensaje)
            elif modo == "FM":
                s = modulacion_fm(fc_frac, fm_frac, Fraction(5, 1), n_pasos)
            else:
                m = [Fraction(1, 2)] * n_pasos
                s = modulacion_pm(fc_frac, Fraction(1, 1), m, n_pasos)

            st.metric("Puntos generados", len(s))

            # Tabla de valores exactos
            data = [{"k": i, "s(k)": str(s[i])} for i in range(len(s))]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            # Gráfica (visualización con floats)
            t = np.linspace(0, n_pasos, len(s))
            s_float = [_salida(v) for v in s]

            fig = go.Figure()
            fig.add_trace(go.Scatter(x=t, y=s_float, mode='lines+markers',
                                      line=dict(color='#ffd700', width=2),
                                      marker=dict(size=6),
                                      name=f'{modo}'))
            fig.update_layout(
                title=f"Modulación {modo}",
                xaxis_title="t (puntos)", yaxis_title="Amplitud",
                height=450,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Telecom", f"Modulación {modo}",
                                  f"fc={fc_frac}, fm={fm_frac}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 2. MODULACIÓN DIGITAL
    # --------------------------------------------------------
    elif tipo == "🔢 Modulación digital":
        st.markdown("### 🔢 Modulación Digital")

        modo = st.selectbox("Tipo", ["ASK", "FSK", "PSK", "QAM"],
                             key="tel_md_modo")

        bits_str = st.text_input("Bits (separados por coma)",
                                  "1, 0, 1, 1, 0, 1", key="tel_md_bits")
        n_pasos = st.slider("Puntos", 9, 90, 36, key="tel_md_n")

        try:
            bits = [int(x.strip()) for x in bits_str.split(",") if x.strip()]

            if modo == "ASK":
                s = modulacion_ask(bits, Fraction(1, 1), n_pasos)
            elif modo == "FSK":
                s = modulacion_fsk(bits, Fraction(1, 1), Fraction(2, 1), n_pasos)
            elif modo == "PSK":
                s = modulacion_psk(bits, Fraction(1, 1), n_pasos)
            else:
                bits_i = bits[::2] if len(bits) > 1 else bits
                bits_q = bits[1::2] if len(bits) > 1 else bits
                s = modulacion_qam(bits_i, bits_q, Fraction(1, 1), n_pasos)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Bits", len(bits))
            with col2:
                st.metric("Tipo", modo)

            # Tabla de valores exactos
            data = [{"k": i, "s(k)": str(s[i])} for i in range(len(s))]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            # Gráfica (visualización con floats)
            t = np.linspace(0, n_pasos, len(s))
            s_float = [_salida(v) for v in s]

            fig = go.Figure()
            fig.add_trace(go.Scatter(x=t, y=s_float, mode='lines+markers',
                                      line=dict(color='#ffd700', width=2),
                                      marker=dict(size=6),
                                      name=f'{modo}'))
            fig.update_layout(
                title=f"Señal {modo}",
                xaxis_title="t (puntos)", yaxis_title="Amplitud",
                height=450,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Telecom", f"Modulación {modo}",
                                  f"{len(bits)} bits")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 3. ANCHO DE BANDA
    # --------------------------------------------------------
    elif tipo == "📻 Ancho de banda":
        st.markdown("### 📻 Ancho de Banda")

        modo = st.selectbox("Tipo", ["AM", "FM (Carson)"], key="tel_bw_modo")

        try:
            if modo == "AM":
                fm = st.text_input("f_m (Hz)", "5", key="tel_bw_am")
                BW = ancho_banda_am(_parse_fraction(fm))
                st.metric("BW (exacto)", str(BW))
            else:
                col1, col2 = st.columns(2)
                with col1:
                    beta = st.text_input("β", "2", key="tel_bw_beta")
                with col2:
                    fm = st.text_input("f_m (Hz)", "5", key="tel_bw_fm")
                BW = ancho_banda_fm(_parse_fraction(beta), _parse_fraction(fm))
                st.metric("BW (Carson, exacto)", str(BW))

            agregar_al_historial("Telecom", "BW", f"BW={BW}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 4. CAPACIDAD DE CANAL
    # --------------------------------------------------------
    elif tipo == "📊 Capacidad de canal (Shannon)":
        st.markdown("### 📊 Capacidad de Canal")
        st.markdown("**Shannon:** $C = B\\log_2(1+SNR)$ | **Helicoidal:** $C_9 = B\\log_9(1+SNR)$")
        st.caption("⚠️ Para C₉, (1+SNR) debe ser potencia de 9: 9, 81, 729, 6561...")

        col1, col2 = st.columns(2)
        with col1:
            B = st.text_input("B (Hz)", "1", key="tel_cap_B")
        with col2:
            SNR = st.text_input("SNR (lineal)", "8", key="tel_cap_SNR")

        try:
            B_frac = _parse_fraction(B)
            SNR_frac = _parse_fraction(SNR)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("SNR", str(SNR_frac))
            with col2:
                st.metric("1+SNR", str(Fraction(1) + SNR_frac))

            try:
                C9 = capacidad_shannon_helicoidal(B_frac, SNR_frac)
                st.metric("C₉ helicoidal", str(C9))
                st.success(f"✅ (1+SNR) = {Fraction(1) + SNR_frac} es potencia de 9")
            except ValueError:
                st.warning(f"⚠️ (1+SNR) = {Fraction(1) + SNR_frac} no es potencia de 9")
                st.info("Prueba con SNR = 8, 80, 728, 6560...")

            # Gráfico de puntos canónicos
            snrs_canonicos = [9**k - 1 for k in range(1, 5)]
            Cs_canonicos = []
            for snr_k in snrs_canonicos:
                try:
                    C = capacidad_shannon_helicoidal(B_frac, Fraction(snr_k, 1))
                    Cs_canonicos.append(_salida(C))
                except Exception:
                    Cs_canonicos.append(0)

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=snrs_canonicos, y=Cs_canonicos,
                mode='lines+markers',
                line=dict(color='#ffd700', width=3),
                marker=dict(size=12),
                name='C₉ canónico'
            ))
            fig.update_layout(
                title=f"Capacidad helicoidal (B={B_frac} Hz)",
                xaxis_title="SNR", yaxis_title="C₉",
                height=450,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Telecom", "Capacidad", f"C₉={C9}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 5. SNR Y FIGURA DE RUIDO
    # --------------------------------------------------------
    elif tipo == "📶 SNR y figura de ruido":
        st.markdown("### 📶 SNR y Figura de Ruido")

        modo = st.selectbox("Cálculo", ["SNR", "SNR en dB", "Figura de ruido"],
                             key="tel_snr_modo")

        try:
            if modo == "SNR":
                col1, col2 = st.columns(2)
                with col1:
                    Ps = st.text_input("P_señal", "10", key="tel_snr_Ps")
                with col2:
                    Pn = st.text_input("P_ruido", "2", key="tel_snr_Pn")
                snr = relacion_snr(_parse_fraction(Ps), _parse_fraction(Pn))
                st.metric("SNR (exacto)", str(snr))

            elif modo == "SNR en dB":
                SNR = st.text_input("SNR (potencia de 9)", "9", key="tel_snr_SNR")
                db = snr_db_helicoidal(_parse_fraction(SNR))
                st.metric("SNR (dB, exacto)", str(db))

            else:
                F = st.text_input("F (potencia de 9)", "9", key="tel_snr_F")
                NF = figura_ruido_db(_parse_fraction(F))
                st.metric("NF (dB, exacto)", str(NF))

            agregar_al_historial("Telecom", modo, "OK")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 6. ANTENAS
    # --------------------------------------------------------
    elif tipo == "🎯 Antenas (ganancia, apertura)":
        st.markdown("### 🎯 Antenas")

        modo = st.selectbox("Cálculo",
                             ["Ganancia G", "Ganancia en dB",
                              "Apertura efectiva", "Dipolo λ/2"],
                             key="tel_ant_modo")

        try:
            if modo == "Ganancia G":
                col1, col2 = st.columns(2)
                with col1:
                    Aef = st.text_input("A_ef (m²)", "1", key="tel_ant_A")
                with col2:
                    lam = st.text_input("λ (m)", "1", key="tel_ant_lam")
                G = ganancia_antena(_parse_fraction(Aef), _parse_fraction(lam))
                st.metric("G (exacto)", str(G))

            elif modo == "Ganancia en dB":
                G = st.text_input("G (potencia de 9)", "9", key="tel_ant_G")
                G_db = ganancia_db_telecom_helicoidal(_parse_fraction(G))
                st.metric("G (dB, exacto)", str(G_db))

            elif modo == "Apertura efectiva":
                col1, col2 = st.columns(2)
                with col1:
                    G = st.text_input("G", "1", key="tel_ant_G2")
                with col2:
                    lam = st.text_input("λ (m)", "1", key="tel_ant_lam2")
                Aef = apertura_antena(_parse_fraction(G), _parse_fraction(lam))
                st.metric("A_ef (exacto)", str(Aef))

            else:
                lam = st.text_input("λ (m)", "10", key="tel_ant_lam3")
                L = dipolo_longitud(_parse_fraction(lam))
                st.metric("L (dipolo λ/2, exacto)", str(L))

            agregar_al_historial("Telecom", modo, "OK")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 7. POTENCIA RECIBIDA (FRIIS)
    # --------------------------------------------------------
    elif tipo == "📡 Potencia recibida (Friis)":
        st.markdown("### 📡 Ecuación de Friis")

        col1, col2, col3 = st.columns(3)
        with col1:
            Pt = st.text_input("P_t", "1", key="tel_friis_Pt")
            Gt = st.text_input("G_t", "1", key="tel_friis_Gt")
        with col2:
            Gr = st.text_input("G_r", "1", key="tel_friis_Gr")
            lam = st.text_input("λ (m)", "1", key="tel_friis_lam")
        with col3:
            d = st.text_input("d (m)", "1", key="tel_friis_d")

        try:
            Pr = potencia_recibida(
                _parse_fraction(Pt), _parse_fraction(Gt),
                _parse_fraction(Gr), _parse_fraction(lam),
                _parse_fraction(d)
            )
            st.metric("P_r (exacto)", str(Pr))
            agregar_al_historial("Telecom", "Friis", f"P_r={Pr}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 8. PROPAGACIÓN
    # --------------------------------------------------------
    elif tipo == "🗼 Propagación (FSPL, Hata)":
        st.markdown("### 🗼 Propagación")

        modo = st.selectbox("Modelo", ["FSPL", "Hata"],
                             key="tel_prop_modo")

        try:
            if modo == "FSPL":
                col1, col2 = st.columns(2)
                with col1:
                    d = st.text_input("d (km)", "2", key="tel_prop_d")
                with col2:
                    f = st.text_input("f (MHz)", "3", key="tel_prop_f")
                f2 = perdida_espacio_libre_cuadrado(
                    _parse_fraction(d), _parse_fraction(f)
                )
                st.metric("FSPL² (exacto)", str(f2))

            else:
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    f = st.text_input("f (MHz)", "2", key="tel_hata_f")
                with col2:
                    hb = st.text_input("h_b (m)", "3", key="tel_hata_hb")
                with col3:
                    hm = st.text_input("h_m (m)", "4", key="tel_hata_hm")
                with col4:
                    d = st.text_input("d (km)", "5", key="tel_hata_d")
                L = modelo_hata_simplificado(
                    _parse_fraction(f), _parse_fraction(hb),
                    _parse_fraction(hm), _parse_fraction(d)
                )
                st.metric("Pérdida (Hata, exacta)", str(L))

            agregar_al_historial("Telecom", modo, "OK")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 9. EFICIENCIA Y THROUGHPUT
    # --------------------------------------------------------
    else:
        st.markdown("### 📉 Eficiencia Espectral y Throughput")

        modo = st.selectbox("Cálculo",
                             ["Eficiencia espectral", "Throughput"],
                             key="tel_ber_modo")

        try:
            if modo == "Eficiencia espectral":
                col1, col2 = st.columns(2)
                with col1:
                    Rb = st.text_input("R_b (bps)", "10", key="tel_ber_Rb")
                with col2:
                    B = st.text_input("B (Hz)", "2", key="tel_ber_B")
                eta = eficiencia_espectral(_parse_fraction(Rb), _parse_fraction(B))
                st.metric("η (bits/s/Hz, exacto)", str(eta))

            else:
                col1, col2 = st.columns(2)
                with col1:
                    Rb = st.text_input("R_b (bps)", "10", key="tel_ber_Rb2")
                with col2:
                    PER_pct = st.text_input("PER (%)", "10", key="tel_ber_PER")
                PER = _parse_fraction(PER_pct) / 100
                th = throughput(_parse_fraction(Rb), PER)
                st.metric("Throughput (exacto)", str(th))

            agregar_al_historial("Telecom", modo, "OK")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # CONSTANTES
    # --------------------------------------------------------
    st.markdown("---")
    with st.expander("📚 Constantes de telecomunicaciones del canon"):
        try:
            constantes = constantes_telecom()
            data = [{"Constante": k, "Valor": v["valor"],
                     "Descripción": v["descripcion"]}
                    for k, v in constantes.items()]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
        except Exception:
            st.markdown(f"""
            | Constante | Valor |
            |-----------|-------|
            | Semilla | {SEMILLA_9_TELECOM} |
            | f_ref | {F_REF_9} |
            | φ₉ | 16/9 |
            | π₉ | 256/81 |
            """)

    st.markdown("---")
    st.caption("📶 Telecomunicaciones — v2.6.0 (Canónico) — Canon NSils")