"""
Módulo Trigonometría Helicoidal (v2.0).
Funciones sin₉, cos₉, tan₉ con gráficos interactivos y análisis profundo.
"""
import streamlit as st
import numpy as np
import plotly.graph_objects as go
import pandas as pd
import math
from fractions import Fraction

from base9 import sin9, cos9, tan9, THETA9, U9, PI9, PHI9
from .utils import agregar_al_historial


def render(tema_actual):
    st.markdown("## 📐 Trigonometría Helicoidal")
    st.markdown("Explora las funciones trigonométricas del canon Base 9 y su dualidad geométrica.")

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    # ============================================================
    # 1. SELECTOR DE ÁNGULO Y VALORES PRINCIPALES
    # ============================================================
    st.markdown("---")
    st.markdown("### 🎯 Explorador de Ángulo")

    col1, col2 = st.columns([2, 1])
    with col1:
        # Slider continuo (1 en 1) para explorar la interpolación
        theta = st.slider(
            "Ángulo θ (grados)", 0, int(THETA9), 36, step=1,
            key="trig_theta",
            help="Desliza para explorar la retícula de 36° y la interpolación lineal."
        )
    with col2:
        # Indicador de cuadrante/sector
        sector = theta // 36 + 1
        st.metric("Sector Helicoidal", f"{sector} de 9", help="Cada sector abarca 36°")

    # Calcular valores actuales
    s_val = sin9(theta)
    c_val = cos9(theta)
    try:
        t_val = tan9(theta)
        t_str = str(t_val)
    except Exception:
        t_str = "∞"

    # Mostrar métricas con colores dinámicos
    col1, col2, col3 = st.columns(3)
    with col1:
        color_s = "#4ecdc4" if s_val >= 0 else "#ff6b6b"
        st.markdown(f"<h3 style='color: {color_s}; margin-bottom: 0;'>sin₉(θ)</h3>", unsafe_allow_html=True)
        st.markdown(f"<h2 style='color: {color_s}; margin-top: 0;'>{s_val}</h2>", unsafe_allow_html=True)
    with col2:
        color_c = "#ffd700" if c_val >= 0 else "#ff6b6b"
        st.markdown(f"<h3 style='color: {color_c}; margin-bottom: 0;'>cos₉(θ)</h3>", unsafe_allow_html=True)
        st.markdown(f"<h2 style='color: {color_c}; margin-top: 0;'>{c_val}</h2>", unsafe_allow_html=True)
    with col3:
        st.markdown(f"<h3 style='color: #a29bfe; margin-bottom: 0;'>tan₉(θ)</h3>", unsafe_allow_html=True)
        st.markdown(f"<h2 style='color: #a29bfe; margin-top: 0;'>{t_str}</h2>", unsafe_allow_html=True)

    # ============================================================
    # 2. GRÁFICOS: CÍRCULO Y ONDAS
    # ============================================================
    st.markdown("---")
    col_graf1, col_graf2 = st.columns(2)

    with col_graf1:
        st.markdown("#### 🌐 Círculo Helicoidal (324°)")
        # Gráfico Polar (Radar) para mostrar el círculo de 324°
        # Convertimos el ángulo de 324 a 360 para que el gráfico se vea bien
        angulo_polar = (theta / 324) * 360
        fig_polar = go.Figure()
        
        # Eje del vector
        fig_polar.add_trace(go.Scatterpolar(
            r=[0, float(abs(s_val))],
            theta=[0, angulo_polar],
            mode='lines+markers',
            line=dict(color='#4ecdc4', width=3),
            marker=dict(size=10, color='#ffd700')
        ))
        
        fig_polar.update_layout(
            polar=dict(
                radialaxis=dict(visible=True, range=[0, 1], tickvals=[0, 0.5, 0.888, 1], gridcolor="#333"),
                angularaxis=dict(tickvals=[0, 72, 144, 216, 288, 360], gridcolor="#333")
            ),
            showlegend=False,
            height=350,
            margin=dict(l=20, r=20, t=20, b=20),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color=color_texto)
        )
        st.plotly_chart(fig_polar, use_container_width=True)

    with col_graf2:
        st.markdown("#### 📊 Funciones (0° a 324°)")
        thetas = list(range(0, 325, 4))
        sins = [float(sin9(t)) for t in thetas]
        coss = [float(cos9(t)) for t in thetas]
        tans = []
        for t in thetas:
            try:
                tans.append(float(tan9(t)))
            except Exception:
                tans.append(None) # Asíntotas

        fig_wave = go.Figure()
        fig_wave.add_trace(go.Scatter(x=thetas, y=sins, name='sin₉', line=dict(color='#4ecdc4', width=2)))
        fig_wave.add_trace(go.Scatter(x=thetas, y=coss, name='cos₉', line=dict(color='#ffd700', width=2)))
        fig_wave.add_trace(go.Scatter(x=thetas, y=tans, name='tan₉', line=dict(color='#a29bfe', width=2, dash='dot')))
        
        # Marcar ángulo actual
        fig_wave.add_vline(x=theta, line_dash="dash", line_color="#ff6b6b")
        
        fig_wave.update_layout(
            height=350,
            margin=dict(l=0, r=0, t=30, b=0),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color=color_texto),
            legend=dict(orientation="h", y=1.1)
        )
        st.plotly_chart(fig_wave, use_container_width=True)

    # ============================================================
    # 3. IDENTIDAD PITAGÓRICA EN VIVO
    # ============================================================
    st.markdown("---")
    st.markdown("### 🎯 Identidad Pitagórica Helicoidal")
    
    s_sq = s_val ** 2
    c_sq = c_val ** 2
    suma = s_sq + c_sq

    st.latex(rf"\sin_9^2({theta}°) + \cos_9^2({theta}°) = \left({s_val}\right)^2 + \left({c_val}\right)^2 = {s_sq} + {c_sq} = \mathbf{{{suma}}}")
    
    if suma == Fraction(80, 81):
        st.success("✅ Coincide con la identidad canónica: 80/81 (no es 1 como en Base 10).")
    elif suma == Fraction(64, 81):
        st.info("ℹ️ El ángulo es múltiplo de 36° y cae en un eje. La suma es 64/81.")
    else:
        st.warning("⚠️ Valor interpolado (el canon puro solo evalúa en la retícula de 36°).")

    # ============================================================
    # 4. COMPARACIÓN Y TABLA DE VALORES
    # ============================================================
    st.markdown("---")
    
    tab1, tab2, tab3 = st.tabs(["📊 Valores Notables", "⚖️ vs Base 10", "📜 Fórmulas del Tratado"])

    with tab1:
        notables = [0, 36, 72, 108, 144, 180, 216, 252, 288, 324]
        data = []
        for t in notables:
            try:
                tan_val = str(tan9(t))
            except Exception:
                tan_val = "∞"
            data.append({
                "θ (°)": t,
                "sin₉(θ)": str(sin9(t)),
                "cos₉(θ)": str(cos9(t)),
                "tan₉(θ)": tan_val,
                "Sector": t // 36 + 1
            })
        st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

    with tab2:
        comparaciones = [
            (0, sin9(0), math.sin(math.radians(0)), cos9(0), math.cos(math.radians(0))),
            (36, sin9(36), math.sin(math.radians(36)), cos9(36), math.cos(math.radians(36))),
            (72, sin9(72), math.sin(math.radians(72)), cos9(72), math.cos(math.radians(72))),
            (108, sin9(108), math.sin(math.radians(108)), cos9(108), math.cos(math.radians(108))),
        ]
        data_comp = []
        for t, s9, s10, c9, c10 in comparaciones:
            data_comp.append({
                "θ": f"{t}°",
                "sin₉ (Base 9)": str(s9),
                "sin (Base 10)": f"{s10:.6f}",
                "cos₉ (Base 9)": str(c9),
                "cos (Base 10)": f"{c10:.6f}",
            })
        st.dataframe(pd.DataFrame(data_comp), use_container_width=True, hide_index=True)
        st.caption("Observa cómo el canon Base 9 usa fracciones exactas, mientras que Base 10 usa irracionales.")

    with tab3:
        st.markdown("#### Fórmulas Fundamentales del Tratado")
        st.latex(r"\text{Ángulo pleno: } \Theta_9 = 324°")
        st.latex(r"\text{Unidad angular: } u_9 = 36°")
        st.latex(r"\text{Identidad Pitagórica: } \sin_9^2(\theta) + \cos_9^2(\theta) = \frac{80}{81}")
        st.latex(r"\text{Radián Helicoidal: } 1 \text{ rad}_9 = \frac{6561}{64}")
        
        st.markdown("#### Suma de Ángulos (Postulado 4)")
        st.latex(r"\sin_9(\alpha + \beta) = \frac{\sin_9(\alpha)\cos_9(\beta) + \cos_9(\alpha)\sin_9(\beta)}{\phi_9^{\beta/324}}")
        st.latex(r"\cos_9(\alpha + \beta) = \frac{\cos_9(\alpha)\cos_9(\beta) - \sin_9(\alpha)\sin_9(\beta)}{\phi_9^{\beta/324}}")

    # Historial
    agregar_al_historial(
        "Trigonometría",
        f"θ={theta}°",
        f"sin={s_val}, cos={c_val}"
    )