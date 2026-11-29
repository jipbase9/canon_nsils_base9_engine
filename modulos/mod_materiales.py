"""
Módulo Resistencia de Materiales Helicoidal (v2.4 - Canónico).
Esfuerzo, deformación, vigas, torsión, pandeo y fatiga.
"""
import streamlit as st
import numpy as np
import plotly.graph_objects as go
import pandas as pd
from fractions import Fraction

from base9 import (
    esfuerzo,
    deformacion,
    ley_hooke,
    modulo_young,
    deflexion_max_carga_puntual,
    deflexion_max_carga_distribuida,
    esfuerzo_flexion,
    esfuerzo_torsion,
    angulo_torsion,
    momento_inercia_rectangulo,
    PHI9, PI9,
)
from base9.resistencia_materiales import (
    modulo_poisson,
    modulo_corte,
    momento_flector_carga_puntual,
    momento_polar_inercia_circulo,
    carga_critica_euler,
    esbeltez,
    ley_basquin,
    ley_coffin_manson,
    vida_fatiga,
    factor_intensidad_esfuerzo,
    tenacidad_fractura,
)
from .utils import agregar_al_historial


def _s(x):
    """Convierte Fraction a str para mostrar exactitud."""
    return str(x)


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


def render(tema_actual):
    st.markdown("## 🏗️ Resistencia de Materiales Helicoidal")
    st.markdown("Esfuerzos, vigas, torsión, pandeo y fatiga en el canon Base 9.")
    st.caption("⚠️ Los resultados se muestran como fracciones exactas. Las gráficas son visualizaciones.")

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    tipo = st.selectbox(
        "Selecciona una operación",
        [
            "🔧 Esfuerzo y deformación",
            "📐 Ley de Hooke y módulos",
            "📏 Momento de inercia",
            "🏗️ Viga: carga puntual",
            "🌊 Viga: carga distribuida",
            "🔄 Flexión y torsión",
            "🏛️ Pandeo de Euler",
            "⏳ Fatiga (Basquin, Coffin-Manson)",
            "💥 Mecánica de fractura",
        ],
        key="mat_tipo"
    )

    st.markdown("---")

    # --------------------------------------------------------
    # 1. ESFUERZO Y DEFORMACIÓN
    # --------------------------------------------------------
    if tipo == "🔧 Esfuerzo y deformación":
        st.markdown("### 🔧 Esfuerzo y Deformación")
        st.markdown("**Fórmulas:** $\\sigma = F/A$ | $\\epsilon = \\Delta L / L_0$")

        col1, col2 = st.columns(2)
        with col1:
            F = st.text_input("Fuerza F", "1000", key="mat_es_F")
            A = st.text_input("Área A", "100", key="mat_es_A")
        with col2:
            dL = st.text_input("ΔL", "1/2", key="mat_es_dL")
            L0 = st.text_input("L₀", "100", key="mat_es_L0")

        try:
            F_f = _parse_fraction(F)
            A_f = _parse_fraction(A)
            dL_f = _parse_fraction(dL)
            L0_f = _parse_fraction(L0)

            sigma = esfuerzo(F_f, A_f)
            epsilon = deformacion(dL_f, L0_f)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("σ (esfuerzo, exacto)", _s(sigma))
            with col2:
                st.metric("ε (deformación, exacto)", _s(epsilon))

            agregar_al_historial(
                "Materiales", "Esfuerzo",
                f"σ={sigma}, ε={epsilon}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 2. LEY DE HOOKE
    # --------------------------------------------------------
    elif tipo == "📐 Ley de Hooke y módulos":
        st.markdown("### 📐 Ley de Hooke y Módulos Elásticos")

        modo = st.selectbox("Cálculo", ["Ley de Hooke", "Módulo de Young",
                                          "Módulo de Poisson", "Módulo de corte"],
                             key="mat_hk_modo")

        if modo == "Ley de Hooke":
            col1, col2 = st.columns(2)
            with col1:
                sigma = st.text_input("σ", "100", key="mat_hk_s")
            with col2:
                E = st.text_input("E (módulo Young)", "200000", key="mat_hk_E")
            try:
                eps = ley_hooke(_parse_fraction(sigma), _parse_fraction(E))
                st.metric("ε (exacto)", _s(eps))
                agregar_al_historial("Materiales", "Hooke", f"ε={eps}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        elif modo == "Módulo de Young":
            col1, col2 = st.columns(2)
            with col1:
                sigma = st.text_input("σ", "100", key="mat_hk_s2")
            with col2:
                eps = st.text_input("ε", "1/2000", key="mat_hk_e2")
            try:
                E = modulo_young(_parse_fraction(sigma), _parse_fraction(eps))
                st.metric("E (exacto)", _s(E))
                agregar_al_historial("Materiales", "Young", f"E={E}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        elif modo == "Módulo de Poisson":
            col1, col2 = st.columns(2)
            with col1:
                eps_t = st.text_input("ε_trans", "-3/10000", key="mat_hk_et")
            with col2:
                eps_l = st.text_input("ε_long", "1/1000", key="mat_hk_el")
            try:
                nu = modulo_poisson(_parse_fraction(eps_t), _parse_fraction(eps_l))
                st.metric("ν (Poisson, exacto)", _s(nu))
                agregar_al_historial("Materiales", "Poisson", f"ν={nu}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        else:
            col1, col2 = st.columns(2)
            with col1:
                E = st.text_input("E", "200000", key="mat_hk_E3")
            with col2:
                nu = st.text_input("ν", "3/10", key="mat_hk_nu")
            try:
                G = modulo_corte(_parse_fraction(E), _parse_fraction(nu))
                st.metric("G (corte, exacto)", _s(G))
                agregar_al_historial("Materiales", "Corte", f"G={G}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 3. MOMENTO DE INERCIA
    # --------------------------------------------------------
    elif tipo == "📏 Momento de inercia":
        st.markdown("### 📏 Momento de Inercia")

        modo = st.selectbox("Sección", ["Rectángulo", "Círculo (polar)"], key="mat_in_modo")

        if modo == "Rectángulo":
            st.markdown("**Fórmula:** $I = \\frac{b h^3}{12}$")
            col1, col2 = st.columns(2)
            with col1:
                b = st.text_input("Base b", "1/10", key="mat_in_b")
            with col2:
                h = st.text_input("Altura h", "2/10", key="mat_in_h")
            try:
                I = momento_inercia_rectangulo(_parse_fraction(b), _parse_fraction(h))
                st.metric("I (exacto)", _s(I))
                agregar_al_historial("Materiales", "Inercia rect", f"I={I}")
            except Exception as e:
                st.error(f"❌ Error: {e}")
        else:
            st.markdown("**Fórmula:** $J = \\frac{\\pi_9 r^4}{2}$")
            r = st.text_input("Radio r", "1/20", key="mat_in_r")
            try:
                J = momento_polar_inercia_circulo(_parse_fraction(r))
                st.metric("J (polar, exacto)", _s(J))
                agregar_al_historial("Materiales", "Inercia polar", f"J={J}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 4. VIGA CON CARGA PUNTUAL (CORREGIDO: sin floats en cálculos)
    # --------------------------------------------------------
    elif tipo == "🏗️ Viga: carga puntual":
        st.markdown("### 🏗️ Viga con Carga Puntual")
        st.markdown("**Deflexión máx:** $\\delta = \\frac{F L^3}{48 E I}$")
        st.caption("⚠️ La gráfica es una visualización. El cálculo exacto se muestra en la métrica.")

        col1, col2, col3 = st.columns(3)
        with col1:
            F = st.text_input("Fuerza F", "1000", key="mat_vp_F")
            L = st.text_input("Longitud L", "1000", key="mat_vp_L")
        with col2:
            E = st.text_input("E", "200000", key="mat_vp_E")
            I = st.text_input("I", "1000000", key="mat_vp_I")
        with col3:
            a = st.text_input("Posición a", "500", key="mat_vp_a")

        try:
            F_f = _parse_fraction(F)
            L_f = _parse_fraction(L)
            E_f = _parse_fraction(E)
            I_f = _parse_fraction(I)
            a_f = _parse_fraction(a)

            delta_max = deflexion_max_carga_puntual(F_f, L_f, E_f, I_f)
            M = momento_flector_carga_puntual(F_f, a_f, L_f)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("δ_max (exacto)", _s(delta_max))
            with col2:
                st.metric("M flector (exacto)", _s(M))

            # Tabla de valores exactos en la retícula
            st.markdown("**Valores exactos en la retícula (cada 36°):**")
            data = []
            for k in range(10):
                # Aproximación: usar fracciones en lugar de floats
                x_frac = L_f * Fraction(k, 9)
                if x_frac <= a_f:
                    b_len = L_f - a_f
                    y_frac = -F_f * b_len * x_frac * (L_f**2 - b_len**2 - x_frac**2) / (6 * E_f * I_f * L_f)
                else:
                    y_frac = -F_f * a_f * (L_f - x_frac) * (L_f**2 - a_f**2 - (L_f - x_frac)**2) / (6 * E_f * I_f * L_f)
                data.append({"k": k, "x": _s(x_frac), "y(x)": _s(y_frac)})
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            agregar_al_historial(
                "Materiales", "Viga puntual",
                f"δ={delta_max}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 5. VIGA CON CARGA DISTRIBUIDA (CORREGIDO)
    # --------------------------------------------------------
    elif tipo == "🌊 Viga: carga distribuida":
        st.markdown("### 🌊 Viga con Carga Distribuida")
        st.markdown("**Deflexión máx:** $\\delta = \\frac{5 q L^4}{384 E I}$")

        col1, col2, col3 = st.columns(3)
        with col1:
            q = st.text_input("Carga q (N/m)", "10", key="mat_vd_q")
            L = st.text_input("L", "1000", key="mat_vd_L")
        with col2:
            E = st.text_input("E", "200000", key="mat_vd_E")
        with col3:
            I = st.text_input("I", "1000000", key="mat_vd_I")

        try:
            q_f = _parse_fraction(q)
            L_f = _parse_fraction(L)
            E_f = _parse_fraction(E)
            I_f = _parse_fraction(I)

            delta = deflexion_max_carga_distribuida(q_f, L_f, E_f, I_f)

            st.metric("δ_max (exacto)", _s(delta))

            # Tabla de valores exactos
            st.markdown("**Valores exactos en la retícula (cada 36°):**")
            data = []
            for k in range(10):
                x_frac = L_f * Fraction(k, 9)
                y_frac = -q_f * x_frac * (L_f**3 - 2*L_f*x_frac**2 + x_frac**3) / (24 * E_f * I_f)
                data.append({"k": k, "x": _s(x_frac), "y(x)": _s(y_frac)})
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            agregar_al_historial(
                "Materiales", "Viga distribuida", f"δ={delta}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 6. FLEXIÓN Y TORSIÓN (CORREGIDO)
    # --------------------------------------------------------
    elif tipo == "🔄 Flexión y torsión":
        st.markdown("### 🔄 Flexión y Torsión")

        modo = st.selectbox("Tipo", ["Flexión", "Torsión", "Ángulo de torsión"],
                             key="mat_ft_modo")

        if modo == "Flexión":
            st.markdown("**Fórmula:** $\\sigma = \\frac{M c}{I}$")
            col1, col2, col3 = st.columns(3)
            with col1:
                M = st.text_input("Momento M", "1000", key="mat_ft_M")
            with col2:
                c = st.text_input("Distancia c", "50", key="mat_ft_c")
            with col3:
                I = st.text_input("I", "1000000", key="mat_ft_I")
            try:
                s = esfuerzo_flexion(_parse_fraction(M), _parse_fraction(c), _parse_fraction(I))
                st.metric("σ flexión (exacto)", _s(s))
                agregar_al_historial("Materiales", "Flexión", f"σ={s}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        elif modo == "Torsión":
            st.markdown("**Fórmula:** $\\tau = \\frac{T r}{J}$")
            col1, col2, col3 = st.columns(3)
            with col1:
                T = st.text_input("Torque T", "1000", key="mat_ft_T")
            with col2:
                r = st.text_input("Radio r", "50", key="mat_ft_r")
            with col3:
                J = st.text_input("J (polar)", "1000000", key="mat_ft_J")
            try:
                tau = esfuerzo_torsion(_parse_fraction(T), _parse_fraction(r), _parse_fraction(J))
                st.metric("τ torsión (exacto)", _s(tau))
                agregar_al_historial("Materiales", "Torsión", f"τ={tau}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        else:
            st.markdown("**Fórmula:** $\\theta = \\frac{T L}{G J}$")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                T = st.text_input("T", "1000", key="mat_ft_T2")
            with col2:
                L = st.text_input("L", "1000", key="mat_ft_L2")
            with col3:
                G = st.text_input("G", "80000", key="mat_ft_G")
            with col4:
                J = st.text_input("J", "1000000", key="mat_ft_J2")
            try:
                theta = angulo_torsion(_parse_fraction(T), _parse_fraction(L),
                                        _parse_fraction(G), _parse_fraction(J))
                st.metric("θ (rad, exacto)", _s(theta))
                # Conversión canónica: θ(°) = θ * 324 / (2*π₉)
                theta_deg = theta * Fraction(324, 1) / (2 * PI9)
                st.metric("θ (°, exacto)", _s(theta_deg))
                agregar_al_historial("Materiales", "Ángulo torsión", f"θ={theta}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 7. PANDEO DE EULER
    # --------------------------------------------------------
    elif tipo == "🏛️ Pandeo de Euler":
        st.markdown("### 🏛️ Pandeo de Euler")
        st.markdown("**Fórmula:** $P_{cr} = \\frac{\\pi_9^2 E I}{(K L)^2}$")

        col1, col2, col3 = st.columns(3)
        with col1:
            E = st.text_input("E", "200000", key="mat_pa_E")
            I = st.text_input("I", "1000000", key="mat_pa_I")
        with col2:
            L = st.text_input("L", "1000", key="mat_pa_L")
            K = st.text_input("K (factor longitud)", "1", key="mat_pa_K")
        with col3:
            r = st.text_input("Radio giro r", "20", key="mat_pa_r")

        try:
            E_f = _parse_fraction(E)
            I_f = _parse_fraction(I)
            L_f = _parse_fraction(L)
            K_f = _parse_fraction(K)
            r_f = _parse_fraction(r)

            Pcr = carga_critica_euler(E_f, I_f, L_f, K_f)
            esb = esbeltez(L_f, r_f)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("P_cr (exacto)", _s(Pcr))
            with col2:
                st.metric("Esbeltez λ (exacto)", _s(esb))

            agregar_al_historial("Materiales", "Pandeo", f"P_cr={Pcr}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 8. FATIGA
    # --------------------------------------------------------
    elif tipo == "⏳ Fatiga (Basquin, Coffin-Manson)":
        st.markdown("### ⏳ Fatiga de Materiales")

        modo = st.selectbox("Modelo", ["Basquin", "Coffin-Manson", "Vida a fatiga"],
                             key="mat_fa_modo")

        if modo == "Basquin":
            col1, col2 = st.columns(2)
            with col1:
                sigma_f = st.text_input("σ_f", "1000", key="mat_fa_sf")
            with col2:
                N = st.text_input("N (ciclos)", "1000000", key="mat_fa_N")
            try:
                sigma_a = ley_basquin(Fraction(0), _parse_fraction(sigma_f), _parse_fraction(N))
                st.metric("σ_a (exacto)", _s(sigma_a))
                agregar_al_historial("Materiales", "Basquin", f"σ_a={sigma_a}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        elif modo == "Coffin-Manson":
            col1, col2 = st.columns(2)
            with col1:
                eps_f = st.text_input("ε_f", "1/2", key="mat_fa_ef")
            with col2:
                N = st.text_input("N", "10000", key="mat_fa_N2")
            try:
                eps_a = ley_coffin_manson(Fraction(0), _parse_fraction(eps_f), _parse_fraction(N))
                st.metric("ε_a (exacto)", _s(eps_a))
                agregar_al_historial("Materiales", "Coffin-Manson", f"ε_a={eps_a}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        else:
            col1, col2 = st.columns(2)
            with col1:
                sigma_a = st.text_input("σ_a", "200", key="mat_fa_sa")
            with col2:
                sigma_f = st.text_input("σ_f", "1000", key="mat_fa_sf2")
            try:
                N = vida_fatiga(_parse_fraction(sigma_a), _parse_fraction(sigma_f))
                st.metric("N (ciclos, exacto)", _s(N))
                agregar_al_historial("Materiales", "Vida fatiga", f"N={N}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 9. MECÁNICA DE FRACTURA
    # --------------------------------------------------------
    else:
        st.markdown("### 💥 Mecánica de Fractura")
        st.markdown("**Fórmula:** $K^2 = Y^2 \\sigma^2 \\pi_9 a$")

        col1, col2 = st.columns(2)
        with col1:
            sigma = st.text_input("σ (esfuerzo)", "200", key="mat_fr_s")
            a = st.text_input("a (grieta)", "1/100", key="mat_fr_a")
        with col2:
            Y = st.text_input("Y (factor geometría)", "1", key="mat_fr_Y")
            K_IC = st.text_input("K_IC (tenacidad)", "50", key="mat_fr_KIC")

        try:
            sigma_f = _parse_fraction(sigma)
            a_f = _parse_fraction(a)
            Y_f = _parse_fraction(Y)
            K_IC_f = _parse_fraction(K_IC)

            K2 = factor_intensidad_esfuerzo(sigma_f, a_f, Y_f)
            a_c = tenacidad_fractura(K_IC_f, sigma_f)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("K² (exacto)", _s(K2))
            with col2:
                st.metric("a_c (crítico, exacto)", _s(a_c))

            agregar_al_historial(
                "Materiales", "Fractura",
                f"K²={K2}, a_c={a_c}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # CONSTANTES
    # --------------------------------------------------------
    st.markdown("---")
    with st.expander("📚 Constantes del canon"):
        st.markdown(f"""
        | Constante | Valor |
        |-----------|-------|
        | φ₉ | {PHI9} |
        | π₉ | {PI9} |
        """)

    st.markdown("---")
    st.caption("🏗️ Resistencia de Materiales — v2.4.0 (Canónico) — Canon NSils")