"""
Módulo de interfaz para el Tratado de Tiempo Helicoidal Base 9.

Este módulo es INTERFAZ (render), por lo que puede usar
matplotlib, numpy y constantes euclidianas para visualización.

El cálculo interno es 100% canónico (Fraction).
"""

import streamlit as st
from fractions import Fraction

# Importar el módulo canónico (con ALIAS para evitar colisiones)
from base9.tiempo_helicoidal import (
    PHI9 as PHI9_C, PI9 as PI9_C, THETA9 as THETA9_C,
    U9 as U9_C, E9 as E9_C, C9 as C9_C, CS9 as CS9_C,
    T9 as T9_C, N09 as N09_C, F0 as F0_C, T_UC as T_UC_C,
    tiempo_base9, tiempo_base10,
    frecuencia_base9, frecuencia_base10,
    periodo_desde_frecuencia, frecuencia_desde_periodo,
    tiempo_canonico, tiempo_desde_canonico,
    tiempo_viaje, tiempo_viaje_base9,
    velocidad_desde_tiempo,
    periodo_mas, frecuencia_mas, periodo_pendulo,
    vida_media, numero_vidas_medias,
    protocolo_tiempo,
    tabla_frecuencias_canonicas, tabla_tiempos_navegacion,
)


# ============================================================
# RENDER PRINCIPAL
# ============================================================

def render(tema_actual="Oscuro"):
    """
    Renderiza el módulo de tiempo helicoidal en Streamlit.

    Args:
        tema_actual: "Oscuro" o "Claro"
    """
    st.title("⏳ Tratado de Tiempo Helicoidal Base 9")
    st.markdown("---")

    # ---------------- Tabs ----------------
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📐 Constantes",
        "🔄 Conversión",
        "🚀 Navegación",
        "🌊 Ondas",
        "☢️ Decaimiento",
    ])

    # ============================================================
    # TAB 1: CONSTANTES
    # ============================================================
    with tab1:
        st.header("📐 Constantes del Tiempo Helicoidal")

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Constantes fundamentales")
            st.markdown(f"""
            | Símbolo | Valor | Descripción |
            |---|---|---|
            | N₀₉ | {N09_C} = {float(N09_C)} | Factor de reducción |
            | T₉ | {T9_C} = {float(T9_C):.4f} | Operador de trisección |
            | t_uc | {T_UC_C} s | Unidad de tiempo canónica |
            | u₉ | {U9_C}° | Unidad angular |
            | Θ₉ | {THETA9_C}° | Círculo pleno |
            """)

        with col2:
            st.subheader("Constantes derivadas")
            st.markdown(f"""
            | Símbolo | Valor | Descripción |
            |---|---|---|
            | φ₉ | {PHI9_C} = {float(PHI9_C):.4f} | Razón áurea |
            | π₉ | {PI9_C} = {float(PI9_C):.4f} | π helicoidal |
            | f₀ | {F0_C} Hz = {float(F0_C)} Hz | Frecuencia fundamental |
            | c_{{s,9}} | {CS9_C} m/s | Velocidad del sonido |
            | c₉ | {C9_C} m/s | Velocidad de la luz |
            """)

        st.markdown("---")
        st.subheader("Regla fundamental")
        st.latex(r"t_9 = t_{10} \times 0.9")
        st.markdown(f"**Verificación:** {T_UC_C} s = 60 s × 0.9")

    # ============================================================
    # TAB 2: CONVERSIÓN
    # ============================================================
    with tab2:
        st.header("🔄 Conversión de Tiempo")

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Base 10 → Base 9")
            t10_input = st.number_input(
                "Tiempo en Base 10 (s)",
                min_value=0.0,
                value=100.0,
                step=1.0,
                key="t10_input",
            )
            if t10_input > 0:
                t10_frac = Fraction(t10_input).limit_denominator(10000)
                t9_calc = tiempo_base9(t10_frac)
                st.success(f"**t₉ = {t9_calc} s = {float(t9_calc):.4f} s**")
                st.caption(f"t₉ = {t10_frac} × 0.9")

        with col2:
            st.subheader("Base 9 → Base 10")
            t9_input = st.number_input(
                "Tiempo en Base 9 (s)",
                min_value=0.0,
                value=90.0,
                step=1.0,
                key="t9_input",
            )
            if t9_input > 0:
                t9_frac = Fraction(t9_input).limit_denominator(10000)
                t10_calc = tiempo_base10(t9_frac)
                st.success(f"**t₁₀ = {t10_calc} s = {float(t10_calc):.4f} s**")
                st.caption(f"t₁₀ = {t9_frac} / 0.9")

        st.markdown("---")
        st.subheader("Tiempo canónico")
        t_uc_input = st.number_input(
            "Tiempo en Base 9 (s)",
            min_value=0.0,
            value=54.0,
            step=1.0,
            key="t_uc_input",
        )
        if t_uc_input > 0:
            t9_frac = Fraction(t_uc_input).limit_denominator(10000)
            t_canonico_calc = tiempo_canonico(t9_frac)
            st.info(
                f"**t_canónico = {t_canonico_calc} uc = "
                f"{float(t_canonico_calc):.4f} uc**"
            )

    # ============================================================
    # TAB 3: NAVEGACIÓN
    # ============================================================
    with tab3:
        st.header("🚀 Navegación Espacial")

        st.subheader("Tabla de tiempos de viaje")
        tabla_nav = tabla_tiempos_navegacion()

        datos_nav = []
        for nombre, t10_val, t9_val in tabla_nav:
            datos_nav.append({
                "Viaje": nombre,
                "t₁₀ (s)": f"{float(t10_val):.4f}",
                "t₉ (s)": f"{float(t9_val):.4f}",
                "Ratio": "0.9",
            })

        st.table(datos_nav)

        st.markdown("---")
        st.subheader("Calculadora de viaje")

        col1, col2 = st.columns(2)

        with col1:
            d10_input = st.number_input(
                "Distancia (m)",
                min_value=0.0,
                value=2.25e11,
                format="%.2e",
                key="d10_viaje",
            )
            v10_input = st.number_input(
                "Velocidad (m/s)",
                min_value=0.0,
                value=0.6 * 299792458,
                format="%.2e",
                key="v10_viaje",
            )

        with col2:
            if d10_input > 0 and v10_input > 0:
                d10_frac = Fraction(d10_input).limit_denominator(10**15)
                v10_frac = Fraction(v10_input).limit_denominator(10**15)
                t10_calc, t9_calc = tiempo_viaje(d10_frac, v10_frac)
                st.success(f"**t₁₀ = {float(t10_calc):.4f} s**")
                st.success(f"**t₉ = {float(t9_calc):.4f} s**")
                st.caption(f"Ratio: {float(t9_calc / t10_calc):.4f}")

    # ============================================================
    # TAB 4: ONDAS (CORREGIDO: sin colisión de nombres)
    # ============================================================
    with tab4:
        st.header("🌊 Ondas y Períodos")

        st.subheader("Tabla de frecuencias canónicas")
        tabla_freq = tabla_frecuencias_canonicas()

        datos_freq = []
        for f10_val, f9_val, T9_val in tabla_freq:
            datos_freq.append({
                "f₁₀ (Hz)": f"{float(f10_val):.4f}",
                "f₉ (Hz)": f"{float(f9_val):.4f}",
                "T₉ (s)": f"{float(T9_val):.6f}",
            })

        st.table(datos_freq)

        st.markdown("---")
        st.subheader("Calculadora de período")

        col1, col2 = st.columns(2)

        with col1:
            f9_input = st.number_input(
                "Frecuencia en Base 9 (Hz)",
                min_value=0.0,
                value=81.0,
                step=1.0,
                key="f9_input",
            )
            if f9_input > 0:
                f9_frac = Fraction(f9_input).limit_denominator(10000)
                T9_calc = periodo_desde_frecuencia(f9_frac)
                st.success(f"**T₉ = {T9_calc} s = {float(T9_calc):.6f} s**")

        with col2:
            T9_input = st.number_input(
                "Período en Base 9 (s)",
                min_value=0.0,
                value=0.012345679,
                step=0.001,
                format="%.9f",
                key="T9_input",
            )
            if T9_input > 0:
                T9_frac = Fraction(T9_input).limit_denominator(1000000)
                f9_calc = frecuencia_desde_periodo(T9_frac)
                st.success(f"**f₉ = {f9_calc} Hz = {float(f9_calc):.4f} Hz**")

    # ============================================================
    # TAB 5: DECAIMIENTO (CORREGIDO: sin colisión de nombres)
    # ============================================================
    with tab5:
        st.header("☢️ Decaimiento Radiactivo")

        st.subheader("Calculadora de vida media")

        col1, col2 = st.columns(2)

        with col1:
            lambda9_input = st.number_input(
                "Constante de decaimiento λ₉ (s⁻¹)",
                min_value=0.0,
                value=1 / 81,
                format="%.6f",
                key="lambda9_input",
            )
            if lambda9_input > 0:
                lambda9_frac = Fraction(lambda9_input).limit_denominator(1000000)
                tau9_calc = vida_media(lambda9_frac)
                st.success(f"**τ₉ = {tau9_calc} s = {float(tau9_calc):.4f} s**")

        with col2:
            t9_decaimiento = st.number_input(
                "Tiempo transcurrido t₉ (s)",
                min_value=0.0,
                value=27.0,
                step=1.0,
                key="t9_decaimiento",
            )
            if lambda9_input > 0 and t9_decaimiento > 0:
                lambda9_frac = Fraction(lambda9_input).limit_denominator(1000000)
                t9_frac = Fraction(t9_decaimiento).limit_denominator(10000)
                n_vidas = numero_vidas_medias(t9_frac, lambda9_frac)
                st.info(f"**Número de vidas medias: {n_vidas}**")

    # ============================================================
    # PIE
    # ============================================================
    st.markdown("---")
    st.caption("Tratado de Tiempo Helicoidal Base 9 · Canon NSils · J. Inostroza P.")


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    render()