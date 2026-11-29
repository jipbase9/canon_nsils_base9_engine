"""
Módulo Geofísica Helicoidal Base 9.
Estructura terrestre, sismología, geomagnetismo, geotermia,
geodesia, mareas y tectónica en el canon Base 9.

NOTA: la UI convierte Fraction → float SOLO para mostrar y graficar.
El canon sigue calculando internamente en Fraction.
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from fractions import Fraction

from base9.geofisica import (
    R_T_9, M_T_9, G_9, G_T_9, RHO_T_9, OMEGA_T_9, C_S9_GEO,
    CAPAS_TIERRA,
    densidad_media, gravedad_superficial,
    radio_terrestre, masa_terrestre, capa_a_profundidad,
    velocidad_onda_P, velocidad_onda_S_cuadrado,
    relacion_vP_vS_cuadrado,
    magnitud_sismo, energia_sismo_cuadrado, frecuencia_sismo_k,
    tiempo_viaje, ley_snell_sin_theta2,
    campo_geomagnetico, momento_dipolar,
    tiempo_inversion_geomagnetica, declinacion_magnetica_cuadrado,
    gradiente_geotermico, flujo_geotermico, numero_rayleigh,
    distancia_geodesica_cuadrado, geoide_constante,
    marea_helicoidal, periodo_marea,
    rotacion_terrestre, periodo_rotacion, tiempo_precesion,
    velocidad_placa, velocidad_subduccion, velocidad_dorsal,
    deriva_continental, ciclo_wilson,
    radio_plano_9, radio_esferico_9,
    constantes_geofisicas,
)
from base9.constantes import PHI9, PI9, THETA9, U9
from .utils import agregar_al_historial


def _a_float(x):
    """Convierte Fraction a float para mostrar/graficar."""
    try:
        return float(x)
    except (TypeError, ValueError):
        return x


def _parse_fraction(texto):
    texto = texto.strip()
    if "/" in texto:
        num, den = texto.split("/")
        return Fraction(int(num.strip()), int(den.strip()))
    return Fraction(int(texto))


def render(tema_actual):
    st.markdown("## 🌍 Geofísica Helicoidal")
    st.markdown("Estructura terrestre, sismología y geomagnetismo en Base 9.")
    st.caption("**Nota canónica:** los cálculos usan Fraction. La UI convierte a float solo para graficar.")

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    tipo = st.selectbox(
        "Selecciona una operación",
        [
            "🏔️ Estructura interna",
            "🌊 Ondas sísmicas",
            "💥 Magnitud de sismo",
            "🧭 Campo geomagnético",
            "🔥 Geotermia",
            "🌐 Geodesia",
            "🌙 Mareas y rotación",
            "🌍 Tectónica de placas",
            "📐 Dualidad geométrica",
        ],
        key="geo_tipo"
    )

    st.markdown("---")

    # --------------------------------------------------------
    # 1. ESTRUCTURA INTERNA
    # --------------------------------------------------------
    if tipo == "🏔️ Estructura interna":
        st.markdown("### 🏔️ Estructura Interna de la Tierra")

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Radio R_T,9", f"{_a_float(radio_terrestre()):.0f} km₉")
        with col2:
            st.metric("Masa M_T,9", str(masa_terrestre()))
        with col3:
            st.metric("Densidad ρ_T,9", f"{_a_float(densidad_media())} g/cm₉³")
        with col4:
            st.metric("Gravedad g_T,9", f"{_a_float(gravedad_superficial())} m/s₉²")

        st.markdown("#### Capas de la Tierra")
        data = []
        for capa in CAPAS_TIERRA:
            data.append({
                "Capa": capa["nombre"],
                "Profundidad (km₉)": f"{capa['z_min']}–{capa['z_max']}",
                "Densidad (g/cm₉³)": str(capa["densidad"]),
                "Estado": capa["estado"],
            })
        st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

        # Gráfico de densidades
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=[c["nombre"] for c in CAPAS_TIERRA],
            y=[c["densidad"] for c in CAPAS_TIERRA],
            marker_color='#4ecdc4',
            text=[str(c["densidad"]) for c in CAPAS_TIERRA],
            textposition='outside',
        ))
        fig.update_layout(
            title="Densidad por capa",
            xaxis_title="Capa",
            yaxis_title="Densidad (g/cm₉³)",
            height=400,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color=color_texto),
        )
        st.plotly_chart(fig, use_container_width=True)

        agregar_al_historial("Geofísica", "Estructura", "5 capas")

        with st.expander("ℹ️ Sobre la estructura"):
            st.markdown(rf"""
            ### Radio y masa
            $$R_{{T,9}} = 9^3 = {R_T_9} \text{{ km}}_9$$
            $$M_{{T,9}} = 9^6 = {M_T_9}$$

            ### Gravedad superficial
            $$g_{{T,9}} = 9 \text{{ m/s}}_9^2$$

            ### Densidad media
            $$\rho_{{T,9}} = 9 \text{{ g/cm}}_9^3$$
            """)

    # --------------------------------------------------------
    # 2. ONDAS SÍSMICAS
    # --------------------------------------------------------
    elif tipo == "🌊 Ondas sísmicas":
        st.markdown("### 🌊 Ondas Sísmicas Helicoidales")

        st.markdown(r"**Ondas P:** $v_P = 420_9$ m/s₉")
        st.markdown(r"**Ondas S:** $v_S^2 = v_P^2 / 3$")
        st.markdown(r"**Relación:** $(v_P / v_S)^2 = 3$")

        try:
            vP = velocidad_onda_P()
            vS2 = velocidad_onda_S_cuadrado()

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("v_P (exacto)", str(vP))
            with col2:
                st.metric("v_S² (exacto)", str(vS2))
            with col3:
                st.metric("v_P/v_S al cuadrado", "3")

            st.markdown("#### Velocidades por medio")
            medios = [
                {"Medio": "Corteza", "ρ₉": 3, "vP,9": 420},
                {"Medio": "Manto superior", "ρ₉": 4, "vP,9": 560},
                {"Medio": "Manto inferior", "ρ₉": 5, "vP,9": 700},
                {"Medio": "Núcleo externo", "ρ₉": 9, "vP,9": 1260},
                {"Medio": "Núcleo interno", "ρ₉": 9, "vP,9": 1260},
            ]
            st.dataframe(pd.DataFrame(medios), use_container_width=True, hide_index=True)

            agregar_al_historial("Geofísica", "Ondas", f"vP={vP}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre las ondas sísmicas"):
            st.markdown(r"""
            ### Ondas P (primarias)
            $$v_{P,9} = \sqrt{\frac{K_9 + 4\mu_9/3}{\rho_9}} = 420_9 \text{ m/s}_9$$

            ### Ondas S (secundarias)
            $$v_{S,9}^2 = \frac{\mu_9}{\rho_9} = \frac{v_{P,9}^2}{3}$$

            ### Relación entre velocidades
            $$\frac{v_{P,9}^2}{v_{S,9}^2} = 3$$

            En el canon **no se calcula la raíz**: se usa el cuadrado.
            """)

    # --------------------------------------------------------
    # 3. MAGNITUD DE SISMO
    # --------------------------------------------------------
    elif tipo == "💥 Magnitud de sismo":
        st.markdown("### 💥 Magnitud de Sismo")
        st.markdown(r"**Fórmula:** $M_9 = \log_9(A_9) + 9$")

        amplitud_str = st.text_input("Amplitud A₉", "9", key="geo_mag_A")

        try:
            amplitud = _parse_fraction(amplitud_str)
            M = magnitud_sismo(amplitud)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Amplitud", str(amplitud))
            with col2:
                st.metric("Magnitud M₉", str(M))
            with col3:
                st.metric("M₉ (decimal)", f"{_a_float(M):.4f}")

            M_f = _a_float(M)
            if M_f < 4:
                efecto = "Microsismo"
            elif M_f < 7:
                efecto = "Sismo moderado"
            elif M_f < 9:
                efecto = "Sismo fuerte"
            else:
                efecto = "Sismo catastrófico"
            st.info(f"**Efecto:** {efecto}")

            agregar_al_historial("Geofísica", "Magnitud", f"M={M}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

        st.markdown("#### Tabla de magnitudes")
        data = [
            {"Magnitud": "1–3", "Efecto": "Microsismo"},
            {"Magnitud": "4–6", "Efecto": "Sismo moderado"},
            {"Magnitud": "7–8", "Efecto": "Sismo fuerte"},
            {"Magnitud": "9", "Efecto": "Sismo catastrófico"},
        ]
        st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

    # --------------------------------------------------------
    # 4. CAMPO GEOMAGNÉTICO
    # --------------------------------------------------------
    elif tipo == "🧭 Campo geomagnético":
        st.markdown("### 🧭 Campo Geomagnético Helicoidal")

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("B_T,9", f"{_a_float(campo_geomagnetico())} μT₉")
        with col2:
            st.metric("m_T,9 (dipolar)", str(momento_dipolar()))
        with col3:
            st.metric("T inversión", f"{_a_float(tiempo_inversion_geomagnetica()):.0f} años")

        st.markdown("#### Declinación magnética")
        st.caption("Usa tan²(δ) = (B_y / B_x)² para evitar arctan")

        col1, col2 = st.columns(2)
        with col1:
            Bx = st.text_input("B_x", "1", key="geo_mag_Bx")
        with col2:
            By = st.text_input("B_y", "1", key="geo_mag_By")

        try:
            Bx_f = _parse_fraction(Bx)
            By_f = _parse_fraction(By)
            d2 = declinacion_magnetica_cuadrado(Bx_f, By_f)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("tan²(δ) exacto", str(d2))
            with col2:
                st.metric("tan²(δ) decimal", f"{_a_float(d2):.4f}")

            agregar_al_historial("Geofísica", "Geomagnetismo", f"B={Bx},{By}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 5. GEOTERMIA
    # --------------------------------------------------------
    elif tipo == "🔥 Geotermia":
        st.markdown("### 🔥 Geotermia Helicoidal")
        st.markdown(r"**Gradiente:** $dT/dz = 1/9$ K/km₉")

        col1, col2 = st.columns(2)
        with col1:
            st.metric("Gradiente", str(gradiente_geotermico()))
        with col2:
            K = st.text_input("Conductividad K", "9", key="geo_geo_K")

        try:
            K_f = _parse_fraction(K)
            q = flujo_geotermico(K_f)
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Flujo q", str(q))
            with col2:
                st.metric("q decimal", f"{_a_float(q):.4f}")

            agregar_al_historial("Geofísica", "Geotermia", f"q={q}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 6. GEODESIA
    # --------------------------------------------------------
    elif tipo == "🌐 Geodesia":
        st.markdown("### 🌐 Geodesia Helicoidal")
        st.markdown(r"**Fórmula:** $ds^2 = dr^2 + r^2 \cdot d\theta^2$")

        col1, col2, col3 = st.columns(3)
        with col1:
            dr = st.text_input("dr", "1", key="geo_geo_dr")
        with col2:
            r = st.text_input("r", "1", key="geo_geo_r")
        with col3:
            dtheta = st.text_input("dθ", "1", key="geo_geo_dt")

        try:
            dr_f = _parse_fraction(dr)
            r_f = _parse_fraction(r)
            dt_f = _parse_fraction(dtheta)
            ds2 = distancia_geodesica_cuadrado(dr_f, r_f, dt_f)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("ds² exacto", str(ds2))
            with col2:
                st.metric("ds² decimal", f"{_a_float(ds2):.4f}")

            agregar_al_historial("Geofísica", "Geodesia", f"ds²={ds2}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 7. MAREAS
    # --------------------------------------------------------
    elif tipo == "🌙 Mareas y rotación":
        st.markdown("### 🌙 Mareas y Rotación Terrestre")

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Ω_T,9", str(rotacion_terrestre()))
        with col2:
            T = periodo_rotacion()
            st.metric("T_día exacto", str(T))
        with col3:
            st.metric("T_precesión", f"{_a_float(tiempo_precesion()):.0f} años")

        st.markdown("#### Marea helicoidal")
        st.markdown(r"$h = (3/2) \cdot (M_L/M_T) \cdot (R_T^4/d^3) \cdot (3\cos^2\theta - 1)$")

        col1, col2, col3 = st.columns(3)
        with col1:
            ML = st.text_input("M_L (Luna)", "1", key="geo_marea_ML")
        with col2:
            d_TL = st.text_input("d_TL", "81", key="geo_marea_d")
        with col3:
            theta = st.select_slider(
                "θ (°)", options=[0, 36, 72, 108, 144, 180, 216, 252, 288, 324],
                value=0, key="geo_marea_theta"
            )

        try:
            ML_f = _parse_fraction(ML)
            d_f = _parse_fraction(d_TL)
            h = marea_helicoidal(ML_f, d_f, theta)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("h exacto", str(h))
            with col2:
                st.metric("h decimal", f"{_a_float(h):.6f}")

            agregar_al_historial("Geofísica", "Marea", f"h={h}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 8. TECTÓNICA
    # --------------------------------------------------------
    elif tipo == "🌍 Tectónica de placas":
        st.markdown("### 🌍 Tectónica de Placas")

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("v_placa", f"{_a_float(velocidad_placa())} cm/año₉")
        with col2:
            st.metric("Ciclo Wilson", f"{_a_float(ciclo_wilson()):.0f} años")
        with col3:
            k = st.number_input("k (entero)", value=0, step=1, key="geo_tect_k")

        try:
            v = deriva_continental(k)
            col1, col2 = st.columns(2)
            with col1:
                st.metric("v derivada (exacto)", str(v))
            with col2:
                st.metric("v derivada (decimal)", f"{_a_float(v):.6f}")

            agregar_al_historial("Geofísica", "Tectónica", f"v={v}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 9. DUALIDAD GEOMÉTRICA
    # --------------------------------------------------------
    else:
        st.markdown("### 📐 Dualidad Geométrica")
        st.markdown("La Tierra puede modelarse como **plano** o **esfera**.")

        theta = st.select_slider(
            "θ (°)", options=[0, 36, 72, 108, 144, 180, 216, 252, 288, 324],
            value=36, key="geo_dual_theta"
        )
        phi = st.select_slider(
            "φ (°)", options=[0, 36, 72, 108, 144, 180, 216, 252, 288, 324],
            value=0, key="geo_dual_phi"
        )

        try:
            r_plano = radio_plano_9(theta)
            # Solo calcular esférico si φ es múltiplo de 324
            if phi % 324 == 0:
                r_esf = radio_esferico_9(theta, phi)
            else:
                r_esf = None

            col1, col2 = st.columns(2)
            with col1:
                st.metric("r_plano (exacto)", str(r_plano))
                st.metric("r_plano (decimal)", f"{_a_float(r_plano):.4f}")
            with col2:
                if r_esf is not None:
                    st.metric("r_esférico (exacto)", str(r_esf))
                    st.metric("r_esférico (decimal)", f"{_a_float(r_esf):.4f}")
                else:
                    st.warning("φ debe ser múltiplo de 324° para el modelo esférico")

            if theta == 0 and phi == 0:
                st.success("✅ Ambos modelos coinciden en θ=0, φ=0")

            agregar_al_historial("Geofísica", "Dualidad", f"θ={theta}, φ={phi}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # CONSTANTES
    # --------------------------------------------------------
    st.markdown("---")
    with st.expander("📚 Constantes geofísicas del canon"):
        try:
            constantes = constantes_geofisicas()
            data = [{"Constante": k, "Valor": v["valor"],
                     "Descripción": v["descripcion"]}
                    for k, v in constantes.items()]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
        except Exception:
            st.markdown(f"""
            | Constante | Valor | Descripción |
            |-----------|-------|-------------|
            | R_T,9 | {R_T_9} | Radio terrestre |
            | M_T,9 | {M_T_9} | Masa terrestre |
            | G_9 | {G_9} | Gravitacional |
            | g_T,9 | {G_T_9} | Gravedad superficial |
            | ρ_T,9 | {RHO_T_9} | Densidad media |
            | Ω_T,9 | {OMEGA_T_9} | Rotación |
            | c_s,9 | {C_S9_GEO} | Velocidad del sonido |
            """)

    st.markdown("---")
    st.caption("🌍 Geofísica — v1.0.0 — Canon NSils")