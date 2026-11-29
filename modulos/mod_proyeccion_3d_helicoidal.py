# modulos/mod_proyeccion_3d_helicoidal.py
# -*- coding: utf-8 -*-
"""
Módulo Streamlit: Proyección 3D Helicoidal.
Visualiza la trigonometría del canon en el espacio (X, Y, Z) y figuras geométricas.
Incluye desarrollo matemático explícito para la tabla trigonométrica.
"""
import streamlit as st
import plotly.graph_objects as go
import numpy as np
import math
import pandas as pd
from fractions import Fraction

from base9.constantes import PHI9, THETA9
from modulos.mod_graficador import _layout_fullscreen, _escena_fullscreen, _CSS_FULLSCREEN


def z9(theta):
    """Coordenada Z canónica: z₉(θ) = φ₉^(θ/324)."""
    return PHI9 ** Fraction(int(theta), 324)


def render(tema_actual):
    st.markdown(_CSS_FULLSCREEN, unsafe_allow_html=True)
    st.markdown("## 🌀 Proyección 3D Helicoidal")
    st.markdown("La trigonometría del canon proyectada en el espacio tridimensional.")
    
    # --- Pestañas ---
    tab1, tab2, tab3 = st.tabs([
        "🌀 Espiral 3D", 
        "📊 Tabla Trigonométrica 3D", 
        "📦 Figuras Geométricas 3D"
    ])

    # ============================================================
    # TAB 1: ESPIRAL 3D (La que ya funciona)
    # ============================================================
    with tab1:
        st.markdown("### Espiral Helicoidal 3D")
        st.markdown("La espiral canónica en el espacio (X, Y, Z).")
        
        col1, col2 = st.columns(2)
        with col1:
            r0 = st.number_input("Radio base r₀", value=2.0, step=0.5, key="esp_r0")
        with col2:
            n_vueltas = st.slider("Vueltas completas", 1, 7, 3, key="esp_n")
        
        if st.button("🎨 Generar Espiral 3D", type="primary", key="esp_btn"):
            t_vals = np.linspace(0, n_vueltas * 324, n_vueltas * 100)
            r_vals = r0 * (float(PHI9) ** (t_vals / 324.0))
            x_vals = r_vals * np.cos(np.radians(t_vals))
            y_vals = r_vals * np.sin(np.radians(t_vals))
            z_vals = t_vals / 324.0

            fig = go.Figure(data=[go.Scatter3d(
                x=x_vals, y=y_vals, z=z_vals,
                mode='lines',
                line=dict(color='#ffd700', width=6),
                name="Espiral Helicoidal"
            )])

            t_marcadores = np.arange(0, n_vueltas * 324 + 1, 324)
            r_marcadores = r0 * (float(PHI9) ** (t_marcadores / 324.0))
            x_marcadores = r_marcadores * np.cos(np.radians(t_marcadores))
            y_marcadores = r_marcadores * np.sin(np.radians(t_marcadores))
            z_marcadores = t_marcadores / 324.0

            fig.add_trace(go.Scatter3d(
                x=x_marcadores, y=y_marcadores, z=z_marcadores,
                mode='markers+text',
                marker=dict(size=8, color='#ff6b6b', symbol='diamond'),
                text=[f"Vuelta {int(z)}" for z in z_marcadores],
                textposition="top center",
                textfont=dict(color='white', size=12),
                name="Puntos Canónicos (324°)"
            ))

            max_range = max(np.max(np.abs(x_vals)), np.max(np.abs(y_vals))) * 1.2
            fig.update_layout(
                title="Espiral Helicoidal 3D",
                template="plotly_dark" if tema_actual == "Oscuro" else "plotly_white",
                margin=dict(l=0, r=0, t=40, b=0),
                height=700,
                scene=dict(
                    xaxis_title="X", yaxis_title="Y", zaxis_title="Z (Vueltas)",
                    aspectmode='manual', aspectratio=dict(x=1, y=1, z=1.5),
                    xaxis=dict(range=[-max_range, max_range]),
                    yaxis=dict(range=[-max_range, max_range]),
                    zaxis=dict(range=[0, n_vueltas + 0.5]),
                    camera=dict(eye=dict(x=1.8, y=1.2, z=0.8))
                )
            )
            st.plotly_chart(fig, use_container_width=True)

    # ============================================================
    # TAB 2: TABLA TRIGONOMÉTRICA 3D (CON DESARROLLO MATEMÁTICO)
    # ============================================================
    with tab2:
        st.markdown("### Tabla Trigonométrica en 3D")
        st.markdown("Cada ángulo notable (múltiplo de 36°) tiene coordenadas (x, y, z) exactas.")
        
        # --- Desarrollo Matemático ---
        st.markdown("#### 📐 Fórmulas Generales")
        st.latex(r"r(\theta) = r_0 \cdot \phi_9^{\theta/36}")
        st.latex(r"x(\theta) = r(\theta) \cdot \cos(\theta)")
        st.latex(r"y(\theta) = r(\theta) \cdot \sin(\theta)")
        st.latex(r"z(\theta) = \phi_9^{\theta/324}")
        
        st.markdown("#### 📊 Tabla de Valores")
        
        angulos = [0, 36, 72, 108, 144, 180, 216, 252, 288, 324]
        r0 = 1.0
        
        data = []
        x_vals = []
        y_vals = []
        z_vals = []
        
        for theta in angulos:
            r = r0 * float(PHI9) ** (theta / 36)
            x = r * math.cos(math.radians(theta))
            y = r * math.sin(math.radians(theta))
            z = float(z9(theta))
            x_vals.append(x)
            y_vals.append(y)
            z_vals.append(z)
            data.append({
                "θ (°)": theta,
                "r": f"{r:.4f}",
                "x": f"{x:.4f}",
                "y": f"{y:.4f}",
                "z": f"{z:.6f}"
            })
        
        st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
        
        if st.button("🎨 Generar Tabla 3D", type="primary", key="tab_btn"):
            fig = go.Figure(data=[go.Scatter3d(
                x=x_vals, y=y_vals, z=z_vals,
                mode='markers+text',
                marker=dict(size=10, color='#4ecdc4', symbol='circle'),
                text=[f"{t}°" for t in angulos],
                textposition="top center",
                textfont=dict(color='white', size=12),
                name="Ángulos Notables"
            )])
            
            # Líneas desde el origen (proyección)
            for i in range(len(angulos)):
                fig.add_trace(go.Scatter3d(
                    x=[0, x_vals[i]], y=[0, y_vals[i]], z=[0, z_vals[i]],
                    mode='lines',
                    line=dict(color='#ffd700', width=2, dash='dot'),
                    showlegend=False,
                    hoverinfo="skip"
                ))
            
            # Calcular el rango para los ejes X, Y (que son grandes)
            max_xy = max(max(np.abs(x_vals)), max(np.abs(y_vals))) * 1.2
            
            fig.update_layout(
                title="Tabla Trigonométrica 3D (Ángulos Notables)",
                template="plotly_dark" if tema_actual == "Oscuro" else "plotly_white",
                margin=dict(l=0, r=0, t=40, b=0),
                height=700,
                scene=dict(
                    xaxis_title="X", yaxis_title="Y", zaxis_title="Z = φ₉^(θ/324)",
                    aspectmode='manual',
                    aspectratio=dict(x=1, y=1, z=1),
                    xaxis=dict(range=[-max_xy, max_xy]),
                    yaxis=dict(range=[-max_xy, max_xy]),
                    zaxis=dict(range=[0, 2]), # Rango Z canónico (1 a 1.777)
                    camera=dict(eye=dict(x=1.8, y=1.2, z=0.8))
                )
            )
            st.plotly_chart(fig, use_container_width=True)
            
            st.info("Observa cómo los puntos se distribuyen en el espacio. El eje Z (1 a 1.777) es pequeño comparado con X e Y (que llegan a 27.5).")

    # ============================================================
    # TAB 3: FIGURAS GEOMÉTRICAS 3D
    # ============================================================
    with tab3:
        st.markdown("### Figuras Geométricas 3D")
        st.markdown("Generadas con la lógica helicoidal del canon.")
        
        tipo_figura = st.selectbox(
            "Selecciona la figura:",
            ["Cilindro Helicoidal", "Esfera Helicoidal", "Toro Helicoidal"],
            key="fig_sel"
        )
        
        if st.button("🎨 Generar Figura 3D", type="primary", key="fig_btn"):
            if tipo_figura == "Cilindro Helicoidal":
                t_vals = np.linspace(0, 2 * np.pi, 100)
                z_vals = np.linspace(0, 4, 50)
                T, Z = np.meshgrid(t_vals, z_vals)
                R = 2.0
                X = R * np.cos(T)
                Y = R * np.sin(T)
                
                fig = go.Figure(data=[go.Surface(x=X, y=Y, z=Z, colorscale='Viridis')])
                fig.update_layout(
                    title="Cilindro Helicoidal",
                    template="plotly_dark" if tema_actual == "Oscuro" else "plotly_white",
                    height=700,
                    scene=dict(
                        xaxis_title="X", yaxis_title="Y", zaxis_title="Z",
                        aspectmode='cube'
                    )
                )
                st.plotly_chart(fig, use_container_width=True)
                
            elif tipo_figura == "Esfera Helicoidal":
                theta = np.linspace(0, 2 * np.pi, 100)
                phi = np.linspace(0, np.pi, 50)
                T, P = np.meshgrid(theta, phi)
                R = 3.0
                X = R * np.sin(P) * np.cos(T)
                Y = R * np.sin(P) * np.sin(T)
                Z = R * np.cos(P)
                
                fig = go.Figure(data=[go.Surface(x=X, y=Y, z=Z, colorscale='Plasma')])
                fig.update_layout(
                    title="Esfera Helicoidal",
                    template="plotly_dark" if tema_actual == "Oscuro" else "plotly_white",
                    height=700,
                    scene=dict(
                        xaxis_title="X", yaxis_title="Y", zaxis_title="Z",
                        aspectmode='cube'
                    )
                )
                st.plotly_chart(fig, use_container_width=True)
                
            elif tipo_figura == "Toro Helicoidal":
                theta = np.linspace(0, 2 * np.pi, 100)
                phi = np.linspace(0, 2 * np.pi, 50)
                T, P = np.meshgrid(theta, phi)
                R_mayor = 3.0
                r_menor = 1.0
                X = (R_mayor + r_menor * np.cos(P)) * np.cos(T)
                Y = (R_mayor + r_menor * np.cos(P)) * np.sin(T)
                Z = r_menor * np.sin(P)
                
                fig = go.Figure(data=[go.Surface(x=X, y=Y, z=Z, colorscale='Turbo')])
                fig.update_layout(
                    title="Toro Helicoidal",
                    template="plotly_dark" if tema_actual == "Oscuro" else "plotly_white",
                    height=700,
                    scene=dict(
                        xaxis_title="X", yaxis_title="Y", zaxis_title="Z",
                        aspectmode='cube'
                    )
                )
                st.plotly_chart(fig, use_container_width=True)


__all__ = ["render"]