"""
Módulo Constantes del Canon Base 9.
"""
import streamlit as st
import pandas as pd

from base9.constantes import (
    PHI9, PI9, T9, E9, N09,
    F0, CS9, C9, U9, THETA9,
)
# Actualizado a la nueva jerarquía de tasas (v5.0)
from base9.audio import (
    F_REFRESH_9,
    BUFFER_9,
    FS_CANON_9,
    BITS_9,
)
from .utils import agregar_al_historial, exportar_resultado


def render(tema_actual):
    st.markdown("## 📚 Constantes del Canon Base 9")
    st.markdown("Todas las constantes fundamentales del sistema helicoidal.")

    # --------------------------------------------------------
    # CONSTANTES ALGEBRAICAS
    # --------------------------------------------------------
    st.markdown("### 🔢 Constantes algebraicas (exactas)")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("φ₉", str(PHI9), delta=f"{float(PHI9):.6f}")
    with col2:
        st.metric("π₉", str(PI9), delta=f"{float(PI9):.6f}")
    with col3:
        st.metric("e₉", str(E9), delta=f"{float(E9):.6f}")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("T₉", str(T9), delta=f"{float(T9):.6f}")
    with col2:
        st.metric("N₀₉", str(N09), delta=f"{float(N09):.6f}")
    with col3:
        st.metric("φ₉²", str(PHI9 ** 2), delta=f"{float(PHI9**2):.6f}")

    # --------------------------------------------------------
    # CONSTANTES FÍSICAS
    # --------------------------------------------------------
    st.markdown("---")
    st.markdown("### 🌍 Constantes físicas")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("f₀", f"{float(F0)} Hz", help="Frecuencia fundamental (MI)")
    with col2:
        st.metric("c_s,9", f"{CS9}₉ m/s", help="Velocidad del sonido")
    with col3:
        st.metric("c₉", str(C9), help="Velocidad de la luz helicoidal")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("u₉", f"{U9}°", help="Unidad angular")
    with col2:
        st.metric("Θ₉", f"{THETA9}°", help="Círculo pleno")
    with col3:
        st.metric("F0 (frac)", "81/2", help="f₀ como fracción exacta")

    # --------------------------------------------------------
    # CONSTANTES DE AUDIO (v5.0)
    # --------------------------------------------------------
    st.markdown("---")
    st.markdown("### 🎵 Constantes de audio (v5.0)")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Reloj Refresco", f"{int(F_REFRESH_9)} Hz", help="F_REFRESH_9: Paso de la espiral")
    with col2:
        st.metric("Buffer Generación", f"{int(BUFFER_9)} Hz", help="BUFFER_9: 54 × 9, rejilla de 9")
    with col3:
        st.metric("Sample Rate", f"{FS_CANON_9} Hz", help="FS_CANON_9: 9³ × 2⁶, tasa de audio real")
    with col4:
        st.metric("Bits Canon", str(BITS_9), help="BITS_9: 2 × 9")

    # --------------------------------------------------------
    # TABLA COMPLETA
    # --------------------------------------------------------
    st.markdown("---")
    st.markdown("### 📋 Tabla completa de constantes")

    tabla = pd.DataFrame([
        {"Constante": "φ₉", "Valor": str(PHI9), "Decimal": float(PHI9), "Descripción": "Razón áurea helicoidal"},
        {"Constante": "π₉", "Valor": str(PI9), "Decimal": float(PI9), "Descripción": "π helicoidal = φ₉²"},
        {"Constante": "e₉", "Valor": str(E9), "Decimal": float(E9), "Descripción": "Constante exponencial"},
        {"Constante": "T₉", "Valor": str(T9), "Decimal": float(T9), "Descripción": "Constante temporal"},
        {"Constante": "N₀₉", "Valor": str(N09), "Decimal": float(N09), "Descripción": "Factor de normalización"},
        {"Constante": "f₀", "Valor": "81/2 Hz", "Decimal": float(F0), "Descripción": "Frecuencia fundamental (MI)"},
        {"Constante": "c_s,9", "Valor": "420₉ m/s", "Decimal": float(CS9), "Descripción": "Velocidad del sonido"},
        {"Constante": "c₉", "Valor": "9", "Decimal": float(C9), "Descripción": "Velocidad de la luz"},
        {"Constante": "u₉", "Valor": "36°", "Decimal": float(U9), "Descripción": "Unidad angular"},
        {"Constante": "Θ₉", "Valor": "324°", "Decimal": float(THETA9), "Descripción": "Círculo pleno"},
        {"Constante": "F_REFRESH_9", "Valor": "54 Hz", "Decimal": float(F_REFRESH_9), "Descripción": "Reloj de refresco"},
        {"Constante": "BUFFER_9", "Valor": "486 Hz", "Decimal": float(BUFFER_9), "Descripción": "Buffer de generación (54 × 9)"},
        {"Constante": "FS_CANON_9", "Valor": "46656 Hz", "Decimal": float(FS_CANON_9), "Descripción": "Sample Rate canónico (9³ × 2⁶)"},
    ])

    st.dataframe(
        tabla.style.format({"Decimal": "{:.6f}"}),
        use_container_width=True,
        hide_index=True
    )

    # --------------------------------------------------------
    # RELACIONES FUNDAMENTALES
    # --------------------------------------------------------
    st.markdown("---")
    st.markdown("### 🎯 Relaciones fundamentales")

    st.markdown(f"""
    | Relación | Verificación |
    |----------|--------------|
    | π₉ = φ₉² | {PI9} = {PHI9}² = {PHI9**2} ✅ |
    | Θ₉ = 360° × 0.9 | {THETA9}° = 360° × 0.9 ✅ |
    | u₉ = Θ₉ / 9 | {U9}° = {THETA9}° / 9 ✅ |
    | f₀ = 81/2 | {float(F0)} = 81/2 ✅ |
    | c_s,9 = 420₉ | {CS9}₉ = 342₁₀ ✅ |
    | **BUFFER_9 = F_REFRESH_9 × 9** | **{int(BUFFER_9)} = {int(F_REFRESH_9)} × 9 ✅** |
    | **FS_CANON_9 = 9³ × 2⁶** | **{FS_CANON_9} = 729 × 64 ✅** |
    """)

    # --------------------------------------------------------
    # EXPORTAR
    # --------------------------------------------------------
    st.markdown("---")

    constantes_dict = {
        "PHI9": str(PHI9), "PI9": str(PI9), "E9": str(E9),
        "T9": str(T9), "N09": str(N09),
        "F0": str(F0), "CS9": str(CS9), "C9": str(C9),
        "U9": str(U9), "THETA9": str(THETA9),
        "F_REFRESH_9": int(F_REFRESH_9),
        "BUFFER_9": int(BUFFER_9),
        "FS_CANON_9": FS_CANON_9,
        "BITS_9": BITS_9,
    }

    exportar_resultado(constantes_dict, "constantes")

    agregar_al_historial("Constantes", "Consulta", "14 constantes")

    # --------------------------------------------------------
    # COMPARACIÓN CON BASE 10
    # --------------------------------------------------------
    with st.expander("⚖️ Comparación con Base 10"):
        comparacion = pd.DataFrame([
            {"Constante": "φ", "Base 10": "1.618033988...", "Base 9": "16/9 = 1.777778"},
            {"Constante": "π", "Base 10": "3.141592653...", "Base 9": "256/81 = 3.160494"},
            {"Constante": "e", "Base 10": "2.718281828...", "Base 9": "9 (entero)"},
            {"Constante": "Ángulo pleno", "Base 10": "360°", "Base 9": "324°"},
            {"Constante": "Velocidad luz", "Base 10": "299792458 m/s", "Base 9": "9"},
            {"Constante": "Velocidad sonido", "Base 10": "343 m/s", "Base 9": "420₉ m/s"},
            {"Constante": "Sample Rate", "Base 10": "44100 Hz", "Base 9": "46656 Hz (9³ × 2⁶)"},
        ])

        st.dataframe(comparacion, use_container_width=True, hide_index=True)

        st.warning(
            "⚠️ **Los sistemas NO se mezclan.** "
            "Cada uno tiene sus propias constantes."
        )