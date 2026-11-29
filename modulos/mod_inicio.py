"""Módulo Inicio."""
import streamlit as st
from .utils import contar_modulos, contar_funciones


def render(tema_actual):
    # Encabezado con gradiente
    st.markdown("""
    <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                padding: 30px; border-radius: 15px; margin-bottom: 20px;'>
        <h2 style='color: white; margin: 0;'>Sistema Matemático Helicoidal Base 9</h2>
        <p style='color: #e0e0e0; font-size: 1.1em;'>
        El canon matemático alternativo basado en el Papiro Rhind (1650 a.C.)
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Métricas actualizadas
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("📦 Módulos", str(contar_modulos()))
    with col2:
        st.metric("⚙️ Funciones", f"{contar_funciones()}+")
    with col3:
        # 🔥 ACTUALIZADO: 2547 tests
        st.metric("✅ Tests", "2551")
    with col4:
        st.metric("📄 Tratados", "50+")

    st.markdown("---")

    # Contenido a todo el ancho (sin gráfico)
    st.markdown("### 🌟 ¿Qué es el Sistema Base 9?")
    
    st.markdown("""
    El Sistema Base 9 es un **canon matemático alternativo** que se funda en:

    1. **El Papiro Rhind** (1650 a.C.) — definición exacta de π₉ = 256/81
    2. **La matriz frecuencial** — 6 octavas cromáticas, 72 valores
    3. **La espiral logarítmica** — r(θ) = r₀ · φ₉^(θ/36)

    - **Frecuencia fundamental:** 40.5 Hz (nota MI)
    - **Círculo pleno:** 324° (9 × 36°)
    
    ---

    ### 🆕 Novedades v2.7.0 (Actualización Física)

    - ⚛️ **Física Cuántica Helicoidal:** Integración del nuevo módulo `cuantica.py` con la fórmula de Euler canónica e **i₉ = (0,1)**.
    - 🌍 **Relatividad Helicoidal:** Reformulación completa con **cuadrados exactos** (γ², L², t²) eliminando las raíces euclidianas.
    - 🌊 **Física de Ondas y Mecánica:** Eliminación del factor **2π** euclidiano (usando Θ₉ = 324°) y armonización de la retícula de 36°.
    - 🛡️ **Auditoría Canónica:** **2547 tests pasados** en toda la suite, garantizando cero contaminación euclidiana en el motor.
    - 🎨 **Interfaz Streamlit:** Sliders de física ajustados para respetar la retícula exacta del canon.
    """)

    st.markdown("---")
    st.caption("Motor Base 9 — Sistema Helicoidal — v2.7.0 · Canon NSils · J. Inostroza P.")