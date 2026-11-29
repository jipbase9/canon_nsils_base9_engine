"""
Módulo Dualidad Geométrica Helicoidal.
Modelo plano y modelo esférico. Invariancia del cálculo.
"""
import streamlit as st
import numpy as np
import plotly.graph_objects as go
import pandas as pd
from fractions import Fraction

from base9.dualidad import (
    radio_plano,
    radio_esferico,
    generar_espiral_plana,
    generar_espiral_esferica,
    verificar_invariancia,
    distancia_helicoidal,
)
from base9.constantes import PHI9, THETA9
from .utils import agregar_al_historial


def _s(x):
    """Convierte Fraction a str para mostrar exactitud."""
    return str(x)


def _px(f, escala=1):
    """
    EXCEPCIÓN CANÓNICA DE RENDER GRÁFICO.
    Convierte Fraction a int (píxeles) para Plotly.
    No usa float.
    """
    if isinstance(f, Fraction):
        return (f.numerator * escala) // f.denominator
    return int(f)


def render(tema_actual):
    st.markdown("## 🌐 Dualidad Geométrica Helicoidal")
    st.markdown("Modelo plano y modelo esférico. Invariancia del cálculo.")
    st.caption("**Nota canónica:** el cálculo es invariante entre plano y esfera.")

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    tipo = st.selectbox(
        "Selecciona una operación",
        [
            "🌀 Espiral plana",
            "🌐 Espiral esférica 3D",
            "📐 Verificar invariancia",
            "📏 Distancia helicoidal",
        ],
        key="dual_tipo"
    )

    st.markdown("---")

    # --------------------------------------------------------
    # 1. ESPIRAL PLANA
    # --------------------------------------------------------
    if tipo == "🌀 Espiral plana":
        st.markdown("### 🌀 Espiral Plana")
        st.markdown(r"**Fórmula:** $r(\theta) = r_0 \cdot \varphi_9^{\theta/36}$")

        col1, col2 = st.columns(2)
        with col1:
            r0 = st.number_input("r₀", value=1, step=1, key="dual_r0")
        with col2:
            n_puntos = st.slider("Puntos", 50, 1000, 200, step=50, key="dual_n")

        try:
            xs, ys, thetas = generar_espiral_plana(r0, THETA9, n_puntos)

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=xs, y=ys, mode='lines',
                line=dict(color='#ffd700', width=3),
                name='Espiral plana',
            ))
            fig.add_trace(go.Scatter(
                x=[0], y=[0], mode='markers',
                marker=dict(size=15, color='#ff6b6b'),
                name='Centro',
            ))
            fig.update_layout(
                title=f"Espiral plana (r₀={r0})",
                xaxis_title="x", yaxis_title="y",
                height=600,
                yaxis=dict(scaleanchor="x", scaleratio=1),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            # Tabla de valores exactos
            st.markdown("**Valores exactos en la retícula:**")
            data = []
            for k in range(10):
                theta = k * 36
                r = radio_plano(r0, theta)
                data.append({"θ (°)": theta, "r (exacto)": f"{r:.6f}"})
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            agregar_al_historial("Dualidad", "Espiral plana", f"r0={r0}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 2. ESPIRAL ESFÉRICA 3D
    # --------------------------------------------------------
    elif tipo == "🌐 Espiral esférica 3D":
        st.markdown("### 🌐 Espiral Esférica 3D")
        st.markdown(r"**Fórmula:** $r(\theta, \phi) = r_0 \cdot \varphi_9^{\theta/36} \cdot \varphi_9^{\phi/324}$")

        col1, col2 = st.columns(2)
        with col1:
            r0 = st.number_input("r₀", value=1, step=1, key="dual_3d_r0")
        with col2:
            n_puntos = st.slider("Puntos", 10, 100, 50, step=10, key="dual_3d_n")

        try:
            X, Y, Z = generar_espiral_esferica(r0, THETA9, THETA9, n_puntos)

            fig = go.Figure(data=[go.Surface(
                x=X, y=Y, z=Z,
                colorscale='Viridis',
                opacity=0.9,
            )])
            fig.update_layout(
                title=f"Espiral esférica (r₀={r0})",
                scene=dict(
                    xaxis_title='X', yaxis_title='Y', zaxis_title='Z',
                    aspectmode='cube',
                    bgcolor='rgba(0,0,0,0)',
                ),
                height=600,
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Dualidad", "Espiral 3D", f"r0={r0}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 3. VERIFICAR INVARIANCIA
    # --------------------------------------------------------
    elif tipo == "📐 Verificar invariancia":
        st.markdown("### 📐 Invariancia Plano/Esfera")
        st.markdown("**Teorema:** El cálculo es invariante entre plano y esfera en $\phi=0$.")

        col1, col2 = st.columns(2)
        with col1:
            theta = st.slider("θ (°)", 0, 324, 36, step=36, key="dual_inv_theta")
        with col2:
            r0 = st.number_input("r₀", value=1, step=1, key="dual_inv_r0")

        try:
            plano, esferico, son_iguales = verificar_invariancia(theta, 0, r0)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("r plano (exacto)", f"{plano:.6f}")
            with col2:
                st.metric("r esférico (φ=0)", f"{esferico:.6f}")
            with col3:
                st.metric("¿Iguales?", "✅ Sí" if son_iguales else "❌ No")

            # Tabla de valores exactos
            st.markdown("**Valores exactos en la retícula:**")
            data = []
            for k in range(10):
                th = k * 36
                p, e, eq = verificar_invariancia(th, 0, r0)
                data.append({
                    "θ (°)": th,
                    "r plano": f"{p:.6f}",
                    "r esférico": f"{e:.6f}",
                    "Iguales": "✅" if eq else "❌",
                })
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            agregar_al_historial("Dualidad", "Invariancia", f"θ={theta}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 4. DISTANCIA HELICOIDAL
    # --------------------------------------------------------
    else:
        st.markdown("### 📏 Distancia Helicoidal")
        st.markdown(r"**Fórmula:** $d_9 = \sqrt{(r_2 - r_1)^2 + (r_2\theta_2 - r_1\theta_1)^2}$")

        col1, col2 = st.columns(2)
        with col1:
            r1 = st.number_input("r₁", value=1, step=1, key="dual_dist_r1")
            theta1 = st.slider("θ₁ (°)", 0, 324, 0, step=36, key="dual_dist_t1")
        with col2:
            r2 = st.number_input("r₂", value=2, step=1, key="dual_dist_r2")
            theta2 = st.slider("θ₂ (°)", 0, 324, 36, step=36, key="dual_dist_t2")

        try:
            d = distancia_helicoidal((r1, theta1), (r2, theta2))

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Punto 1", f"({r1}, {theta1}°)")
            with col2:
                st.metric("Punto 2", f"({r2}, {theta2}°)")

            st.metric("Distancia helicoidal", f"{d:.6f}")

            agregar_al_historial("Dualidad", "Distancia", f"d={d:.4f}")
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
        | Θ₉ | {THETA9}° |
        """)

    st.markdown("---")
    st.caption("🌐 Dualidad Geométrica — v2.4.0 — Canon NSils")