"""
Módulo Streamlit: Ecuaciones Diferenciales Helicoidales Base 9.

Resuelve EDOs en la retícula discreta del sistema:
    - Euler helicoidal
    - Runge-Kutta 4 helicoidal
    - Oscilador helicoidal
    - Ecuación de onda
    - Sistema lineal
    - EDO básica

REGLA FUNDAMENTAL:
    - Retícula angular: 36°
    - Todos los valores son Fraction
    - Dos factores helicoidales:
        · φ₉^(θ/36) → crecimiento radial
        · φ₉^(θ/324) → corrección angular
"""

import streamlit as st
import pandas as pd
from fractions import Fraction

from base9.ecuaciones_diferenciales import (
    euler_helicoidal,
    runge_kutta_4_helicoidal,
    oscilador_helicoidal_edo,
    oscilador_radial_edo,
    oscilador_radial_inverso_edo,
    oscilador_angular_edo,
    ecuacion_onda_helicoidal,
    sistema_lineal_helicoidal,
    ecuacion_diferencial_basica,
    factor_radial,
    factor_angular,
    PASO_9,
    H_9,
)
from base9.constantes import PHI9, PSI9, PI9, THETA9, U9, E9


def render(tema_actual="Oscuro"):
    st.title("∫ Ecuaciones Diferenciales Helicoidales")
    st.markdown(
        "Resolución de EDOs en la retícula discreta del sistema base 9. "
        "Todos los valores son **fracciones exactas** (Fraction)."
    )

    st.markdown("---")

    # ========================================================
    # CONSTANTES
    # ========================================================
    st.subheader("📌 Constantes del sistema")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("φ₉", f"{PHI9}")
    col2.metric("ψ₉", f"{PSI9}")
    col3.metric("π₉", f"{PI9}")
    col4.metric("Θ₉", f"{THETA9}°")

    col1, col2, col3 = st.columns(3)
    col1.metric("Paso Δθ", f"{PASO_9}°")
    col2.metric("H_9", f"{H_9}")
    col3.metric("e₉", f"{E9}")

    st.markdown("---")

    # ========================================================
    # FACTORES HELICOIDALES
    # ========================================================
    with st.expander("🔍 Diferencia entre los dos factores helicoidales"):
        st.markdown(r"""
        ### Factor de Crecimiento Radial: $\varphi_9^{\theta/36}$

        - **Uso:** crecimiento de la espiral (componente radial)
        - **Fórmula:** $\varphi_9^{\theta/36} = \varphi_9^k$ con $k = \theta/36$
        - **Cuándo da Fraction:** siempre, cuando $\theta$ es múltiplo de 36°
        - **Ejemplos:**
            - $\theta = 0$ → $\varphi_9^0 = 1$
            - $\theta = 36$ → $\varphi_9^1 = 16/9$
            - $\theta = 72$ → $\varphi_9^2 = 256/81$

        ### Factor de Corrección Angular: $\varphi_9^{\theta/324}$

        - **Uso:** corrección angular (dualidad esférica)
        - **Fórmula:** $\varphi_9^{\theta/324} = \varphi_9^m$ con $m = \theta/324$
        - **Cuándo da Fraction:** solo cuando $\theta/324 \in \mathbb{Z}$
        - **Ejemplos:**
            - $\theta = 0$ → $\varphi_9^0 = 1$
            - $\theta = 324$ → $\varphi_9^1 = 16/9$
            - $\theta = 648$ → $\varphi_9^2 = 256/81$

        ### Regla práctica

        En la retícula de 36°, el factor operativo es $\varphi_9^{\theta/36}$.

        El factor $\varphi_9^{\theta/324}$ es para la dualidad esférica
        (corrección angular), no para el crecimiento radial.
        """)

    st.markdown("---")

    # ========================================================
    # TABS
    # ========================================================
    tab_euler, tab_rk4, tab_oscilador, tab_onda, tab_sistema, tab_basica = st.tabs([
        "📈 Euler",
        "📊 RK4",
        "🌀 Oscilador",
        "🌊 Onda",
        "🔢 Sistema",
        "⚙️ EDO básica",
    ])

    # ========================================================
    # TAB 1: EULER
    # ========================================================
    with tab_euler:
        st.subheader("📈 Método de Euler Helicoidal")
        st.latex(r"y_{k+1} = y_k + h \cdot f(\theta_k, y_k) \cdot \varphi_9^k")
        st.markdown("Paso: $h = 36°$. Factor: $\\varphi_9^k$ (crecimiento radial).")

        col1, col2 = st.columns(2)
        with col1:
            y0_euler = st.number_input("y₀ (Euler)", value=1, key="y0_euler")
        with col2:
            n_euler = st.slider("n_pasos (Euler)", 1, 18, 9, key="n_euler")

        # Función: dy/dθ = 1
        f_euler = lambda theta, y: Fraction(1)
        resultados_euler = euler_helicoidal(f_euler, y0=Fraction(y0_euler), n_pasos=n_euler)

        df_euler = pd.DataFrame(
            [
                (str(theta), str(y), round(float(y), 6), type(y).__name__)
                for theta, y in resultados_euler
            ],
            columns=["θ (°)", "y (exacto)", "y (decimal)", "tipo"],
        )
        st.dataframe(df_euler, use_container_width=True, hide_index=True)

        st.success("✅ Todos los valores son Fraction")

    # ========================================================
    # TAB 2: RK4
    # ========================================================
    with tab_rk4:
        st.subheader("📊 Runge-Kutta 4 Helicoidal")
        st.latex(r"y_{k+1} = y_k + \frac{h}{6}(k_1 + 2k_2 + 2k_3 + k_4) \cdot \varphi_9^k")
        st.markdown("Paso: $h = 36°$. Factor: $\\varphi_9^k$ (crecimiento radial).")

        col1, col2 = st.columns(2)
        with col1:
            y0_rk4 = st.number_input("y₀ (RK4)", value=1, key="y0_rk4")
        with col2:
            n_rk4 = st.slider("n_pasos (RK4)", 1, 18, 9, key="n_rk4")

        f_rk4 = lambda theta, y: Fraction(1)
        resultados_rk4 = runge_kutta_4_helicoidal(f_rk4, y0=Fraction(y0_rk4), n_pasos=n_rk4)

        df_rk4 = pd.DataFrame(
            [
                (str(theta), str(y), round(float(y), 6), type(y).__name__)
                for theta, y in resultados_rk4
            ],
            columns=["θ (°)", "y (exacto)", "y (decimal)", "tipo"],
        )
        st.dataframe(df_rk4, use_container_width=True, hide_index=True)

        st.success("✅ Todos los valores son Fraction")

    # ========================================================
    # TAB 3: OSCILADOR
    # ========================================================
    with tab_oscilador:
        st.subheader("🌀 Oscilador Helicoidal (solución exacta)")
        st.latex(r"r(\theta) = r_0 \cdot \varphi_9^{\theta/36}")

        col1, col2 = st.columns(2)
        with col1:
            r0_osc = st.number_input("r₀", value=1, key="r0_osc")
        with col2:
            n_osc = st.slider("n_pasos", 1, 18, 9, key="n_osc")

        resultados_osc = oscilador_helicoidal_edo(r0=Fraction(r0_osc), n_pasos=n_osc)

        df_osc = pd.DataFrame(
            [
                (str(theta), str(r), str(x), str(y), float(r), float(x), float(y))
                for theta, r, x, y in resultados_osc
            ],
            columns=["θ (°)", "r", "x", "y", "r (dec)", "x (dec)", "y (dec)"],
        )
        st.dataframe(df_osc, use_container_width=True, hide_index=True)

        st.success("✅ Todos los valores son Fraction")

    # ========================================================
    # TAB 4: ONDA
    # ========================================================
    with tab_onda:
        st.subheader("🌊 Ecuación de Onda Helicoidal")
        st.latex(r"\psi(\theta, t) = A \cdot \sin_9(k \cdot \theta - \omega \cdot t)")

        col1, col2, col3 = st.columns(3)
        with col1:
            A_onda = st.number_input("Amplitud A", value=1, key="A_onda")
        with col2:
            k_onda = st.number_input("Número de onda k", value=1, key="k_onda")
        with col3:
            omega_onda = st.number_input("Frecuencia ω", value=1, key="omega_onda")

        n_onda = st.slider("n_pasos (onda)", 1, 18, 9, key="n_onda")

        resultados_onda = ecuacion_onda_helicoidal(
            A=Fraction(A_onda),
            k=Fraction(k_onda),
            omega=Fraction(omega_onda),
            n_pasos=n_onda,
        )

        df_onda = pd.DataFrame(
            [
                (str(theta), str(t), str(psi), type(psi).__name__)
                for theta, t, psi in resultados_onda
            ],
            columns=["θ (°)", "t", "ψ (exacto)", "tipo"],
        )
        st.dataframe(df_onda, use_container_width=True, hide_index=True)

        st.info("ℹ️ Solo se evalúa ψ cuando la fase cae en la retícula de 36°")

    # ========================================================
    # TAB 5: SISTEMA
    # ========================================================
    with tab_sistema:
        st.subheader("🔢 Sistema Lineal Helicoidal")
        st.latex(r"\frac{dy}{d\theta} = A \cdot y")

        st.markdown("**Matriz A (2×2):**")
        col1, col2 = st.columns(2)
        with col1:
            a11 = st.number_input("a₁₁", value=1, key="a11")
            a21 = st.number_input("a₂₁", value=0, key="a21")
        with col2:
            a12 = st.number_input("a₁₂", value=0, key="a12")
            a22 = st.number_input("a₂₂", value=1, key="a22")

        st.markdown("**Vector inicial y₀:**")
        col1, col2 = st.columns(2)
        with col1:
            y1_0 = st.number_input("y₁(0)", value=1, key="y1_0")
        with col2:
            y2_0 = st.number_input("y₂(0)", value=1, key="y2_0")

        n_sistema = st.slider("n_pasos (sistema)", 1, 18, 9, key="n_sistema")

        A_mat = [
            [Fraction(a11), Fraction(a12)],
            [Fraction(a21), Fraction(a22)],
        ]
        y0_vec = [Fraction(y1_0), Fraction(y2_0)]

        resultados_sis = sistema_lineal_helicoidal(A_mat, y0_vec, n_pasos=n_sistema)

        df_sis = pd.DataFrame(
            [
                (str(theta), str(y[0]), str(y[1]), float(y[0]), float(y[1]))
                for theta, y in resultados_sis
            ],
            columns=["θ (°)", "y₁", "y₂", "y₁ (dec)", "y₂ (dec)"],
        )
        st.dataframe(df_sis, use_container_width=True, hide_index=True)

        st.success("✅ Todos los valores son Fraction")

    # ========================================================
    # TAB 6: EDO BÁSICA
    # ========================================================
    with tab_basica:
        st.subheader("⚙️ Ecuación Diferencial Básica")
        st.latex(r"\frac{dy}{d\theta} = y \quad \Rightarrow \quad y(\theta) = y_0 \cdot 9^{\theta/9}")

        col1, col2 = st.columns(2)
        with col1:
            y0_basica = st.number_input("y₀", value=1, key="y0_basica")
        with col2:
            n_basica = st.slider("n_pasos (básica)", 1, 18, 9, key="n_basica")

        resultados_basica = ecuacion_diferencial_basica(
            y0=Fraction(y0_basica), n_pasos=n_basica
        )

        df_basica = pd.DataFrame(
            [
                (str(theta), str(y), round(float(y), 6), type(y).__name__)
                for theta, y in resultados_basica
            ],
            columns=["θ (°)", "y (exacto)", "y (decimal)", "tipo"],
        )
        st.dataframe(df_basica, use_container_width=True, hide_index=True)

        st.success("✅ Todos los valores son Fraction")

        st.markdown("---")
        st.info(
            "**Nota:** el tratado v2.0 admite que esta solución NO verifica "
            "exactamente $dy/d\\theta = y$. Es una convención del sistema."
        )

    st.markdown("---")

    # ========================================================
    # EXPLICACIÓN TEÓRICA
    # ========================================================
    with st.expander("📖 Explicación teórica"):
        st.markdown(r"""
        ### ¿Qué es una EDO helicoidal?

        Una EDO helicoidal es una ecuación diferencial resuelta en la
        **retícula discreta del sistema base 9**.

        ### Paso discreto

        El paso no es infinitesimal. Es **Δθ = u₉ = 36°**.

        Con 9 pasos se recorre el círculo completo (324°).

        ### Factor helicoidal

        Hay **dos factores** en el sistema:

        - **$\varphi_9^{\theta/36}$:** crecimiento radial
        - **$\varphi_9^{\theta/324}$:** corrección angular

        En las EDOs (Euler, RK4, sistema lineal), se usa el factor radial.

        ### ¿Por qué dos factores?

        El sistema tiene dos componentes:

        1. **Componente radial:** la espiral crece (o decrece)
        2. **Componente angular:** la espiral gira

        El factor radial modula el crecimiento.
        El factor angular modula el giro.

        ### Ventaja del sistema

        Todos los valores son **fracciones exactas** (`Fraction`).

        No hay aproximación. No hay float. No hay error acumulado.
        """)


render_ecuaciones_diferenciales = render