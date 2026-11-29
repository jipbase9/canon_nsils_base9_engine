"""
Módulo de interfaz para el Tratado de Velocidad de la Luz Base 9.
"""

import streamlit as st
from fractions import Fraction

from base9.velocidad_luz import (
    PHI9 as PHI9_C, PI9 as PI9_C, THETA9 as THETA9_C,
    U9 as U9_C, E9 as E9_C, C9 as C9_C, CS9 as CS9_C,
    T9 as T9_C, N09 as N09_C, F0 as F0_C, T_UC as T_UC_C,
    velocidad_luz,
    velocidad_luz_desde_theta,
    velocidad_luz_desde_n09,
    velocidad_luz_desde_u9,
    velocidad_luz_cuadrado,
    tiempo_viaje_luz,
    distancia_viaje_luz,
    longitud_onda_luz,
    frecuencia_luz,
    factor_lorentz_cuadrado,
    energia_reposo,
    energia_total_cuadrado,
    momento_cuadrado,
    energia_foton,
    momento_foton,
    metros_a_canonicos,
    segundos_a_canonicos,
    protocolo_luz,
)


def render(tema_actual="Oscuro"):
    """Renderiza el módulo de velocidad de la luz."""

    st.title("💡 Tratado de Velocidad de la Luz Base 9")
    st.markdown("---")

    tab1, tab2, tab3, tab4 = st.tabs([
        "📐 Constantes",
        "🔄 Conversión",
        "🌊 Ondas",
        "⚛️ Relatividad",
    ])

    # ============================================================
    # TAB 1: CONSTANTES
    # ============================================================
    with tab1:
        st.header("📐 Constantes de la Velocidad de la Luz")

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Constantes fundamentales")
            st.markdown(f"""
            | Símbolo | Valor | Descripción |
            |---|---|---|
            | c₉ | {C9_C} m/s₉ | Velocidad de la luz |
            | c₉² | {velocidad_luz_cuadrado()} | Cuadrado |
            | Θ₉ | {THETA9_C}° | Círculo pleno |
            | u₉ | {U9_C}° | Unidad angular |
            | N₀₉ | {N09_C} | Factor de reducción |
            """)

        with col2:
            st.subheader("Derivaciones")
            st.markdown(f"""
            | Fórmula | Valor |
            |---|---|
            | c₉ = Θ₉/36 | {velocidad_luz_desde_theta()} |
            | c₉ = 10 × N₀₉ | {velocidad_luz_desde_n09()} |
            | c₉ = u₉/4 | {velocidad_luz_desde_u9()} |
            | c₉² = 81 | {velocidad_luz_cuadrado()} |
            """)

        st.markdown("---")
        st.subheader("Regla fundamental")
        st.latex(r"c_9 = 9 \text{ m/s}_9")
        st.markdown("**La velocidad de la luz es exacta en Base 9.**")

    # ============================================================
    # TAB 2: CONVERSIÓN
    # ============================================================
    with tab2:
        st.header("🔄 Conversión de Unidades")

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Metros Base 10 → Base 9")
            m10_input = st.number_input(
                "Distancia (m)",
                min_value=0.0,
                value=100.0,
                step=1.0,
                key="m10_luz",
            )
            if m10_input > 0:
                m10_frac = Fraction(m10_input).limit_denominator(10000)
                m9 = metros_a_canonicos(m10_frac)
                st.success(f"**d₉ = {m9} m₉ = {float(m9):.4f} m₉**")

        with col2:
            st.subheader("Segundos Base 10 → Base 9")
            t10_input = st.number_input(
                "Tiempo (s)",
                min_value=0.0,
                value=100.0,
                step=1.0,
                key="t10_luz",
            )
            if t10_input > 0:
                t10_frac = Fraction(t10_input).limit_denominator(10000)
                t9 = segundos_a_canonicos(t10_frac)
                st.success(f"**t₉ = {t9} s₉ = {float(t9):.4f} s₉**")

        st.markdown("---")
        st.subheader("Tiempo de viaje de la luz")

        d9_input = st.number_input(
            "Distancia (m₉)",
            min_value=0.0,
            value=81.0,
            step=1.0,
            key="d9_luz",
        )
        if d9_input > 0:
            d9_frac = Fraction(d9_input).limit_denominator(10000)
            t9 = tiempo_viaje_luz(d9_frac)
            st.info(f"**t₉ = {t9} s₉ = {float(t9):.4f} s₉**")

    # ============================================================
    # TAB 3: ONDAS
    # ============================================================
    with tab3:
        st.header("🌊 Ondas de Luz")

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Frecuencia → Longitud de onda")
            f9_input = st.number_input(
                "Frecuencia (Hz)",
                min_value=0.0,
                value=81.0,
                step=1.0,
                key="f9_luz",
            )
            if f9_input > 0:
                f9_frac = Fraction(f9_input).limit_denominator(10000)
                lambda9 = longitud_onda_luz(f9_frac)
                E9 = energia_foton(f9_frac)
                st.success(f"**λ₉ = {lambda9} m₉**")
                st.success(f"**E₉ = {E9} J**")

        with col2:
            st.subheader("Longitud de onda → Frecuencia")
            lambda9_input = st.number_input(
                "Longitud de onda (m₉)",
                min_value=0.0,
                value=1/9,
                format="%.6f",
                key="lambda9_luz",
            )
            if lambda9_input > 0:
                lambda9_frac = Fraction(lambda9_input).limit_denominator(1000000)
                f9 = frecuencia_luz(lambda9_frac)
                p9 = momento_foton(lambda9_frac)
                st.success(f"**f₉ = {f9} Hz**")
                st.success(f"**p₉ = {p9} kg·m/s**")

    # ============================================================
    # TAB 4: RELATIVIDAD
    # ============================================================
    with tab4:
        st.header("⚛️ Relatividad Especial")

        st.subheader("Factor de Lorentz")
        v9_input = st.number_input(
            "Velocidad (m/s₉)",
            min_value=0.0,
            max_value=8.99,
            value=8.1,
            step=0.1,
            key="v9_luz",
        )
        if 0 < v9_input < 9:
            v9_frac = Fraction(v9_input).limit_denominator(10000)
            gamma2 = factor_lorentz_cuadrado(v9_frac)
            st.success(f"**γ₉² = {gamma2} = {float(gamma2):.4f}**")

        st.markdown("---")
        st.subheader("Energía relativista")

        col1, col2 = st.columns(2)

        with col1:
            m9_input = st.number_input(
                "Masa en reposo (kg)",
                min_value=0.0,
                value=91.0,
                step=1.0,
                key="m9_luz",
            )

        with col2:
            if m9_input > 0 and 0 < v9_input < 9:
                m9_frac = Fraction(m9_input).limit_denominator(10000)
                E0 = energia_reposo(m9_frac)
                st.success(f"**E₀ = {E0} J**")

                if v9_input > 0:
                    v9_frac = Fraction(v9_input).limit_denominator(10000)
                    E2 = energia_total_cuadrado(m9_frac, v9_frac)
                    st.success(f"**E₉² = {E2}**")

    # ============================================================
    # PIE
    # ============================================================
    st.markdown("---")
    st.caption("Tratado de Velocidad de la Luz Base 9 · Canon NSils · J. Inostroza P.")


if __name__ == "__main__":
    render()