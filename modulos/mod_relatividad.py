"""
Módulo Relatividad Helicoidal (v2.5).
Lorentz, contracción, dilatación, energía y espacio-tiempo curvo en Base 9.

NOTA CANÓNICA:
    El canon reformula las raíces como CUADRADOS exactos.
    NO se calcula γ, L, ni t, solo sus CUADRADOS (γ², L², t²).
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from fractions import Fraction

from base9.relatividad import (
    C_9, G_9, HBAR_9, ALPHA_9,
    gamma_cuadrado, gamma_lorentz_helicoidal_cuadrado,
    contraccion_longitud_cuadrado, contraccion_volumen_cuadrado,
    dilatacion_tiempo_cuadrado,
    transformacion_lorentz,
    composicion_velocidades, intervalo_espaciotiempo_cuadrado,
    masa_relativista_cuadrado, momento_relativista_cuadrado,
    energia_total_cuadrado, energia_reposo, energia_reposo_cuadrado,
    energia_momento_cuadrado, energia_umbral,
    tiempo_propio_cuadrado, paradoja_gemelos_cuadrado,
    doppler_relativista_cuadrado,
    radio_schwarzschild, tiempo_gravitacional_cuadrado,
    curvatura_escalar_traza, velocidad_limite,
    constantes_relatividad,
)
from .utils import agregar_al_historial


def _a_float(x):
    """Convierte Fraction a float SOLO para graficar."""
    try:
        return float(x)
    except (TypeError, ValueError):
        return x


def _parse_fraction(texto):
    """Convierte '3/4', '2' en Fraction. Limpia espacios."""
    texto = texto.strip()
    if "/" in texto:
        num, den = texto.split("/")
        return Fraction(int(num.strip()), int(den.strip()))
    return Fraction(int(texto))


def render(tema_actual):
    st.markdown("## 🌍 Relatividad Helicoidal")
    st.markdown("Lorentz, contracción, dilatación y energía en Base 9.")
    st.caption("**Nota canónica:** el canon usa **cuadrados exactos** en lugar de raíces (γ², no γ).")

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    tipo = st.selectbox(
        "Selecciona una operación",
        [
            "⚡ Factor de Lorentz γ²",
            "📏 Contracción de longitud²",
            "📦 Contracción de volumen²",
            "⏱️ Dilatación del tiempo²",
            "🔄 Transformación de Lorentz",
            "➕ Composición de velocidades",
            "📐 Intervalo espacio-tiempo²",
            "💥 Energía total²",
            "⚖️ Energía en reposo",
            "🌈 Doppler relativista²",
            "🕳️ Radio de Schwarzschild",
            "⏳ Tiempo gravitacional²",
        ],
        key="rel_tipo"
    )

    st.markdown("---")

    # --------------------------------------------------------
    # 1. FACTOR DE LORENTZ γ²
    # --------------------------------------------------------
    if tipo == "⚡ Factor de Lorentz γ²":
        st.markdown("### ⚡ Factor de Lorentz γ²")
        st.markdown(r"**Fórmula canónica:** $\gamma^2 = \frac{1}{1 - v^2/c_9^2}$")
        st.caption("El canon **no usa la raíz cuadrada**: devuelve γ² exacto como Fraction.")

        col1, col2 = st.columns(2)
        with col1:
            v = st.text_input("Velocidad v", "5", help="Entero o fracción (ej. 5 o 9/2)", key="rel_g_v")
        with col2:
            c = st.text_input("c₉", "9", help="Entero o fracción", key="rel_g_c")

        try:
            v_f = _parse_fraction(v)
            c_f = _parse_fraction(c)
            g2 = gamma_cuadrado(v_f, c_f)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("v/c₉", str(v_f / c_f))
            with col2:
                st.metric("γ² (exacto)", str(g2))

            # Curva γ² vs v/c (generada con floats solo para visualización)
            betas = np.linspace(0, 0.99, 200)
            gammas2 = [1.0 / (1.0 - b ** 2) for b in betas]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=betas, y=gammas2, mode='lines',
                line=dict(color='#ffd700', width=3),
                name='γ²(v/c)'
            ))
            fig.update_layout(
                title="Factor de Lorentz γ²",
                xaxis_title="β = v/c", yaxis_title="γ²",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Relatividad", "γ²", f"v={v_f}, γ²={g2}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 2. CONTRACCIÓN DE LONGITUD²
    # --------------------------------------------------------
    elif tipo == "📏 Contracción de longitud²":
        st.markdown("### 📏 Contracción de Longitud²")
        st.markdown(r"**Fórmula:** $L^2 = L_0^2 / \gamma^2$")

        col1, col2, col3 = st.columns(3)
        with col1:
            L0 = st.text_input("L₀", "9", key="rel_cl_L0")
        with col2:
            v = st.text_input("v", "5", key="rel_cl_v")
        with col3:
            c = st.text_input("c₉", "9", key="rel_cl_c")

        try:
            L0_f = _parse_fraction(L0)
            v_f = _parse_fraction(v)
            c_f = _parse_fraction(c)
            L2 = contraccion_longitud_cuadrado(L0_f, v_f, c_f)
            g2 = gamma_cuadrado(v_f, c_f)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("L₀²", str(L0_f ** 2))
            with col2:
                st.metric("γ²", str(g2))
            with col3:
                st.metric("L²", str(L2))

            agregar_al_historial("Relatividad", "Contracción L²", f"L²={L2}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 3. CONTRACCIÓN DE VOLUMEN²
    # --------------------------------------------------------
    elif tipo == "📦 Contracción de volumen²":
        st.markdown("### 📦 Contracción de Volumen²")
        st.markdown(r"**Fórmula:** $V^2 = V_0^2 / \gamma^2$")

        col1, col2, col3 = st.columns(3)
        with col1:
            V0 = st.text_input("V₀", "27", key="rel_cv_V0")
        with col2:
            v = st.text_input("v", "5", key="rel_cv_v")
        with col3:
            c = st.text_input("c₉", "9", key="rel_cv_c")

        try:
            V0_f = _parse_fraction(V0)
            v_f = _parse_fraction(v)
            c_f = _parse_fraction(c)
            V2 = contraccion_volumen_cuadrado(V0_f, v_f, c_f)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("V₀²", str(V0_f ** 2))
            with col2:
                st.metric("V²", str(V2))

            agregar_al_historial("Relatividad", "Contracción V²", f"V²={V2}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 4. DILATACIÓN DEL TIEMPO²
    # --------------------------------------------------------
    elif tipo == "⏱️ Dilatación del tiempo²":
        st.markdown("### ⏱️ Dilatación del Tiempo²")
        st.markdown(r"**Fórmula:** $t^2 = \gamma^2 \cdot t_0^2$")

        col1, col2, col3 = st.columns(3)
        with col1:
            t0 = st.text_input("t₀", "1", key="rel_dt_t0")
        with col2:
            v = st.text_input("v", "5", key="rel_dt_v")
        with col3:
            c = st.text_input("c₉", "9", key="rel_dt_c")

        try:
            t0_f = _parse_fraction(t0)
            v_f = _parse_fraction(v)
            c_f = _parse_fraction(c)
            t2 = dilatacion_tiempo_cuadrado(t0_f, v_f, c_f)
            g2 = gamma_cuadrado(v_f, c_f)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("t₀²", str(t0_f ** 2))
            with col2:
                st.metric("γ²", str(g2))
            with col3:
                st.metric("t²", str(t2))

            agregar_al_historial("Relatividad", "Dilatación t²", f"t²={t2}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 5. TRANSFORMACIÓN DE LORENTZ
    # --------------------------------------------------------
    elif tipo == "🔄 Transformación de Lorentz":
        st.markdown("### 🔄 Transformación de Lorentz (con γ²)")
        st.markdown(r"**Fórmulas:** $x'^2 = \gamma^2 (x - vt)^2$, $t'^2 = \gamma^2 (t - vx/c^2)^2$")

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            x = st.text_input("x", "1", key="rel_tl_x")
        with col2:
            t = st.text_input("t", "1", key="rel_tl_t")
        with col3:
            v = st.text_input("v", "5", key="rel_tl_v")
        with col4:
            c = st.text_input("c₉", "9", key="rel_tl_c")

        try:
            x_f = _parse_fraction(x)
            t_f = _parse_fraction(t)
            v_f = _parse_fraction(v)
            c_f = _parse_fraction(c)

            x2_p, t2_p = transformacion_lorentz(x_f, t_f, v_f, c_f)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("(x², t²)", f"({x_f ** 2}, {t_f ** 2})")
            with col2:
                st.metric("(x'², t'²)", f"({x2_p}, {t2_p})")

            # Intervalo invariante
            s2 = intervalo_espaciotiempo_cuadrado(x_f, t_f, c_f)
            st.metric("Intervalo ds² (invariante)", str(s2))

            agregar_al_historial("Relatividad", "Lorentz", f"x'²={x2_p}, t'²={t2_p}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 6. COMPOSICIÓN DE VELOCIDADES
    # --------------------------------------------------------
    elif tipo == "➕ Composición de velocidades":
        st.markdown("### ➕ Composición de Velocidades")
        st.markdown(r"**Fórmula:** $u' = \frac{u - v}{1 - uv/c_9^2}$")

        col1, col2, col3 = st.columns(3)
        with col1:
            u = st.text_input("u", "3", key="rel_cv_u")
        with col2:
            v = st.text_input("v", "2", key="rel_cv_v")
        with col3:
            c = st.text_input("c₉", "9", key="rel_cv_c")

        try:
            u_f = _parse_fraction(u)
            v_f = _parse_fraction(v)
            c_f = _parse_fraction(c)
            u_p = composicion_velocidades(u_f, v_f, c_f)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("u", str(u_f))
            with col2:
                st.metric("v", str(v_f))
            with col3:
                st.metric("u'", str(u_p))

            if abs(_a_float(u_p)) < _a_float(c_f):
                st.success(f"✅ u' = {u_p} < c₉ = {c_f}")
            else:
                st.warning("⚠️ Resultado mayor o igual a c₉")

            agregar_al_historial("Relatividad", "Composición", f"u'={u_p}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 7. INTERVALO ESPACIO-TIEMPO²
    # --------------------------------------------------------
    elif tipo == "📐 Intervalo espacio-tiempo²":
        st.markdown("### 📐 Intervalo de Espacio-Tiempo²")
        st.markdown(r"**Fórmula:** $ds^2 = c_9^2 dt^2 - dx^2$")

        col1, col2, col3 = st.columns(3)
        with col1:
            dx = st.text_input("dx", "1", key="rel_int_dx")
        with col2:
            dt = st.text_input("dt", "1", key="rel_int_dt")
        with col3:
            c = st.text_input("c₉", "9", key="rel_int_c")

        try:
            dx_f = _parse_fraction(dx)
            dt_f = _parse_fraction(dt)
            c_f = _parse_fraction(c)
            s2 = intervalo_espaciotiempo_cuadrado(dx_f, dt_f, c_f)

            if s2 > 0:
                tipo_int = "temporal"
            elif s2 < 0:
                tipo_int = "espacial"
            else:
                tipo_int = "luz (nulo)"

            col1, col2 = st.columns(2)
            with col1:
                st.metric("ds²", str(s2))
            with col2:
                st.metric("Tipo", tipo_int)

            agregar_al_historial("Relatividad", "Intervalo", f"ds²={s2}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 8. ENERGÍA TOTAL²
    # --------------------------------------------------------
    elif tipo == "💥 Energía total²":
        st.markdown("### 💥 Energía Total²")
        st.markdown(r"**Fórmula:** $E^2 = \gamma^2 \cdot m_0^2 \cdot c_9^4$")

        col1, col2, col3 = st.columns(3)
        with col1:
            m0 = st.text_input("m₀", "1", key="rel_en_m0")
        with col2:
            v = st.text_input("v", "5", key="rel_en_v")
        with col3:
            c = st.text_input("c₉", "9", key="rel_en_c")

        try:
            m0_f = _parse_fraction(m0)
            v_f = _parse_fraction(v)
            c_f = _parse_fraction(c)

            E2 = energia_total_cuadrado(m0_f, v_f, c_f)
            E0 = energia_reposo(m0_f, c_f)
            E02 = energia_reposo_cuadrado(m0_f, c_f)
            p2 = momento_relativista_cuadrado(m0_f, v_f, c_f)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("E₀ (reposo)", str(E0))
            with col2:
                st.metric("E₀²", str(E02))
            with col3:
                st.metric("E²", str(E2))

            col1, col2 = st.columns(2)
            with col1:
                st.metric("p²", str(p2))
            with col2:
                st.metric("γ²", str(gamma_cuadrado(v_f, c_f)))

            agregar_al_historial("Relatividad", "Energía²", f"E²={E2}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 9. ENERGÍA EN REPOSO
    # --------------------------------------------------------
    elif tipo == "⚖️ Energía en reposo":
        st.markdown("### ⚖️ Energía en Reposo")
        st.markdown(r"**Fórmula:** $E_0 = m_0 \cdot c_9^2$")

        col1, col2 = st.columns(2)
        with col1:
            m0 = st.text_input("m₀", "1", key="rel_er_m0")
        with col2:
            c = st.text_input("c₉", "9", key="rel_er_c")

        try:
            m0_f = _parse_fraction(m0)
            c_f = _parse_fraction(c)

            E0 = energia_reposo(m0_f, c_f)
            E02 = energia_reposo_cuadrado(m0_f, c_f)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("E₀ (exacto)", str(E0))
            with col2:
                st.metric("E₀² (exacto)", str(E02))

            agregar_al_historial("Relatividad", "E₀", f"E₀={E0}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 10. DOPPLER RELATIVISTA²
    # --------------------------------------------------------
    elif tipo == "🌈 Doppler relativista²":
        st.markdown("### 🌈 Doppler Relativista²")
        st.markdown(r"**Fórmula:** $f^2 = f_0^2 \cdot \frac{1+\beta}{1-\beta} \cdot \phi_9^{2k}$")

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            f0 = st.text_input("f₀", "100", key="rel_dop_f0")
        with col2:
            v = st.text_input("v", "5", key="rel_dop_v")
        with col3:
            c = st.text_input("c₉", "9", key="rel_dop_c")
        with col4:
            dtheta = st.select_slider(
                "Δθ (°)",
                options=[0, 36, 72, 108, 144, 180, 216, 252, 288, 324],
                value=0,
                key="rel_dop_dt",
            )

        try:
            f0_f = _parse_fraction(f0)
            v_f = _parse_fraction(v)
            c_f = _parse_fraction(c)
            f2 = doppler_relativista_cuadrado(f0_f, v_f, c_f, dtheta)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("f₀²", str(f0_f ** 2))
            with col2:
                st.metric("f²", str(f2))

            tipo_dop = "Redshift (alejándose)" if _a_float(v_f) > 0 else "Blueshift (acercándose)"
            st.info(f"Tipo: **{tipo_dop}**")

            agregar_al_historial("Relatividad", "Doppler²", f"f²={f2}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 11. RADIO DE SCHWARZSCHILD
    # --------------------------------------------------------
    elif tipo == "🕳️ Radio de Schwarzschild":
        st.markdown("### 🕳️ Radio de Schwarzschild")
        st.markdown(r"**Fórmula:** $r_s = \frac{2 G_9 M}{c_9^2}$")

        col1, col2, col3 = st.columns(3)
        with col1:
            M = st.text_input("M", "1", key="rel_rs_M")
        with col2:
            G = st.text_input("G₉", "81/256", help="Fracción exacta (ej. 81/256)", key="rel_rs_G")
        with col3:
            c = st.text_input("c₉", "9", key="rel_rs_c")

        try:
            M_f = _parse_fraction(M)
            G_f = _parse_fraction(G)
            c_f = _parse_fraction(c)

            rs = radio_schwarzschild(M_f, G_f, c_f)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("M", str(M_f))
            with col2:
                st.metric("G₉", str(G_f))
            with col3:
                st.metric("r_s (exacto)", str(rs))

            agregar_al_historial("Relatividad", "Schwarzschild", f"r_s={rs}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 12. TIEMPO GRAVITACIONAL²
    # --------------------------------------------------------
    else:
        st.markdown("### ⏳ Tiempo Gravitacional²")
        st.markdown(r"**Fórmula:** $(dt')^2 = dt^2 \cdot (1 - r_s/r)$")

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            dt = st.text_input("dt", "1", key="rel_tg_dt")
        with col2:
            M = st.text_input("M", "1", key="rel_tg_M")
        with col3:
            r = st.text_input("r", "10", key="rel_tg_r")
        with col4:
            c = st.text_input("c₉", "9", key="rel_tg_c")

        try:
            dt_f = _parse_fraction(dt)
            M_f = _parse_fraction(M)
            r_f = _parse_fraction(r)
            c_f = _parse_fraction(c)

            dt2_p = tiempo_gravitacional_cuadrado(dt_f, M_f, r_f, None, c_f)
            rs = radio_schwarzschild(M_f, None, c_f)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("r_s", str(rs))
            with col2:
                st.metric("r_s / r", str(rs / r_f))
            with col3:
                st.metric("(dt')²", str(dt2_p))

            if r_f > rs:
                st.success(f"✅ Fuera del horizonte (r = {r_f} > r_s = {rs})")
            else:
                st.error(f"⚠️ Dentro del horizonte")

            agregar_al_historial("Relatividad", "Tiempo grav.²", f"dt'²={dt2_p}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # CONSTANTES
    # --------------------------------------------------------
    st.markdown("---")
    with st.expander("📚 Constantes relativistas del canon"):
        try:
            constantes = constantes_relatividad()
            data = [{"Constante": k, "Valor": v["valor"],
                     "Descripción": v["descripcion"]}
                    for k, v in constantes.items()]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
        except Exception:
            st.markdown(f"""
            | Constante | Valor | Descripción |
            |-----------|-------|-------------|
            | c₉ | {C_9} | Velocidad de la luz |
            | G₉ | {G_9} | Constante gravitacional |
            | ℏ₉ | {HBAR_9} | Planck reducida |
            | α₉ | {ALPHA_9} | Estructura fina |
            """)

    st.markdown("---")
    st.caption("🌍 Relatividad — v2.5.0 — Canon NSils")