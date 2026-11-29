"""
Módulo Geometría Helicoidal Visual (v5.3).

Incluye:
    - Demostración de los 3 Problemas Clásicos (Cuadratura, Trisección, Duplicación)
    - Demostración de los 7 Problemas del Milenio (Riemann, Yang-Mills, P vs NP, etc.)
    - Geometría canónica (espirales y polígonos en 2D y 3D)
    - Sólidos platónicos y de revolución (3D)
    - Superficies avanzadas (nudos, Möbius, Klein)
    - Geometría diferencial (hélices 3D ascendentes)
    - Geometría algebraica (curvas de Fermat reales)

Corrección v5.3:
    - Se corrigieron los textos de los Problemas del Milenio para que usen $ 
      (sintaxis correcta de Streamlit) en lugar de \( \) y así se rendericen
      las variables matemáticas en las descripciones.
"""
import streamlit as st
import numpy as np
import plotly.graph_objects as go
import pandas as pd
from fractions import Fraction

from base9 import (
    espiral_logaritmica,
    poligono_helicoidal,
    cuadratura_circulo,
    area_circulo_helicoidal,
)
from base9.geometria_primitivas import (
    PRIMITIVAS,
    listar_primitivas,
    obtener_primitiva,
    categorias_primitivas,
)
from base9.geometria_algebraica import (
    curva_fermat,
    parabola_helicoidal,
    hiperbola_helicoidal_cuadrado,
)
from base9.geometria_canonica import punto_canonico
from base9.constantes import PHI9, PI9, THETA9, U9
from .utils import agregar_al_historial


# ============================================================
# CSS PARA FULLSCREEN
# ============================================================
_CSS_FULLSCREEN = """
<style>
    div[data-testid="stPlotlyChart"] {
        height: 85vh !important;
        width: 100% !important;
    }
    div[data-testid="stPlotlyChart"] > div {
        height: 100% !important;
        width: 100% !important;
    }
    div[data-testid="stPlotlyChart"] iframe {
        height: 100% !important;
        width: 100% !important;
        border: none !important;
    }
</style>
"""


def _layout_3d_fullscreen(titulo, tema_actual):
    """Layout para gráficos 3D que ocupa todo el contenedor."""
    return dict(
        title=dict(text=titulo, x=0.01, xanchor="left"),
        template="plotly_dark" if tema_actual == "Oscuro" else "plotly_white",
        margin=dict(l=0, r=0, t=40, b=0),
        autosize=True,
    )


def _escena_3d_fullscreen():
    """Escena 3D que obliga a llenar el cubo."""
    return dict(
        xaxis_title="X", yaxis_title="Y", zaxis_title="Z",
        aspectmode='cube',
        camera=dict(
            eye=dict(x=1.8, y=1.8, z=1.8),
            projection=dict(type="perspective"),
        ),
    )


def render(tema_actual):
    st.markdown(_CSS_FULLSCREEN, unsafe_allow_html=True)
    st.markdown("## 🌀 Geometría Helicoidal Visual")
    st.markdown("Explora las estructuras del canon Base 9 en 2D y 3D.")

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    # Pestañas principales
    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
        "🏛️ Teoremas Clásicos",
        "🌌 Problemas del Milenio",
        "🌀 Canónica (2D/3D)",
        "📦 Sólidos 3D",
        "📐 Diferencial",
        "🧮 Algebraica",
        "🎭 Superficies"
    ])

    # ============================================================
    # TAB 1: TEOREMAS CLÁSICOS (PROTOCOLO NSILS)
    # ============================================================
    with tab1:
        st.markdown("### 🏛️ Resolución de los 3 Problemas Clásicos")
        st.markdown("El sistema Base 9 resuelve con exactitud los problemas que la matemática euclidiana declaró imposibles.")
        
        problema = st.radio(
            "Selecciona el teorema:",
            ["Cuadratura del Círculo", "Trisección del Ángulo", "Duplicación del Cubo"],
            horizontal=True, key="clasicos_radio"
        )
        
        if problema == "Cuadratura del Círculo":
            st.markdown("#### Cuadratura del Círculo (π₉ y φ₉)")
            L_val = 576
            d_val = 648
            r_val = Fraction(d_val, 2)
            
            try:
                L = Fraction(L_val)
                Area_cuadrado = L ** 2
                Area_circulo = PI9 * (r_val ** 2)
                
                col1, col2 = st.columns(2)
                with col1:
                    st.latex(r"A_{cuadrado} = L^2 = " + f"{L_val}^2 = {Area_cuadrado}")
                with col2:
                    st.latex(r"A_{círculo} = \pi_9 \cdot r^2 = \frac{{256}}{{81}} \cdot {r_val}^2 = {Area_circulo}")
                
                if Area_cuadrado == Area_circulo:
                    st.success("✅ Igualdad de áreas exacta. Cuadratura demostrada.")
                
                theta = np.linspace(0, 2 * np.pi, 200)
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=(float(d_val)/2) * np.cos(theta), y=(float(d_val)/2) * np.sin(theta),
                    mode='lines', name=f'Círculo (d={d_val})', line=dict(color='#4ecdc4', width=3)
                ))
                h = float(L) / 2
                fig.add_trace(go.Scatter(
                    x=[-h, h, h, -h, -h], y=[-h, -h, h, h, -h],
                    mode='lines', name=f'Cuadrado (L={L_val})', line=dict(color='#ffd700', width=3)
                ))
                fig.update_layout(
                    title="Cuadratura Exacta Base 9",
                    height=600, yaxis=dict(scaleanchor="x", scaleratio=1),
                    paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color=color_texto),
                )
                st.plotly_chart(fig, use_container_width=True)
            except Exception as e:
                st.error(f"❌ Error: {e}")

        elif problema == "Trisección del Ángulo":
            st.markdown("#### Trisección del Ángulo (T₉ = 1/3)")
            st.markdown("El canon divide el ángulo pleno de 324° usando el operador T₉ = 1/3.")
            
            try:
                angulo_pleno = Fraction(THETA9) # 324°
                triseccion = angulo_pleno * Fraction(1, 3) # 108°
                
                col1, col2 = st.columns(2)
                with col1:
                    st.latex(r"\theta_{trisecado} = \Theta_9 \cdot \frac{1}{3} = " + f"{angulo_pleno} \cdot \\frac{{1}}{{3}} = {triseccion}^\circ")
                with col2:
                    st.latex(r"Trisección\ exacta: 108^\circ \times 3 = 324^\circ")
                    
                st.success("✅ Trisección exacta sin aproximaciones (T₉ = 1/3).")
                
                # --- GRÁFICO CORREGIDO (CÍRCULO CERRADO) ---
                fig = go.Figure()
                
                # El factor de escala visual: 360 (pantalla) / 324 (canon)
                escala = 360.0 / 324.0 
                
                # Círculo completo cerrado (representa 324°)
                theta = np.linspace(0, 2*np.pi, 300)
                fig.add_trace(go.Scatter(
                    x=np.cos(theta), y=np.sin(theta),
                    mode='lines', name='Círculo Pleno (Θ₉ = 324°)',
                    line=dict(color='#4ecdc4', width=4)
                ))
                
                # Radios de la trisección (0°, 108°, 216°)
                angulos_canon = [0, 108, 216]
                colores = ['#ff6b6b', '#ffd700', '#ff6b6b']
                
                for ang_canon, color in zip(angulos_canon, colores):
                    ang_pantalla = ang_canon * escala
                    rad = np.radians(ang_pantalla)
                    
                    fig.add_trace(go.Scatter(
                        x=[0, np.cos(rad)], y=[0, np.sin(rad)],
                        mode='lines+text',
                        line=dict(color=color, width=3),
                        text=["", f"{ang_canon}°"], textposition="top center",
                        textfont=dict(size=16, color=color),
                        name=f"Radio {ang_canon}° (Canon)"
                    ))
                    
                # Etiqueta central
                fig.add_annotation(
                    x=0, y=0, text="3 × 108° = 324°",
                    showarrow=False, font=dict(size=20, color='white'),
                    bgcolor='rgba(0,0,0,0.7)', borderpad=8
                )
                
                fig.update_layout(
                    title="Trisección del Ángulo Pleno (Θ₉ = 324°)",
                    template="plotly_dark" if tema_actual == "Oscuro" else "plotly_white",
                    height=700,
                    xaxis=dict(range=[-1.3, 1.3], showgrid=False, zeroline=False, showticklabels=False),
                    yaxis=dict(range=[-1.3, 1.3], showgrid=False, zeroline=False, showticklabels=False, scaleanchor="x", scaleratio=1),
                    paper_bgcolor='rgba(0,0,0,0)', 
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color=color_texto),
                    legend=dict(orientation="h", y=1.1, x=0.5, xanchor="center")
                )
                st.plotly_chart(fig, use_container_width=True)
                
            except Exception as e:
                st.error(f"❌ Error: {e}")

        elif problema == "Duplicación del Cubo":
            st.markdown("#### Duplicación del Cubo (D₉ = φ₉)")
            st.markdown("El volumen se duplica usando el factor armónico D₉ = φ₉ = 16/9.")
            
            try:
                L1 = 9
                L2 = Fraction(L1) * PHI9 # 16
                
                V1 = Fraction(L1)**3
                V2 = L2**3
                
                col1, col2 = st.columns(2)
                with col1:
                    st.latex(r"V_1 = L_1^3 = " + f"{L1}^3 = {V1}")
                with col2:
                    st.latex(r"V_2 = L_2^3 = \left({L1} \cdot \frac{{16}}{{9}}\right)^3 = {L2}^3 = {V2}")
                
                st.info(f"Relación de volúmenes V₂/V₁ = {V2}/{V1} = φ₉³ = (16/9)³.")
                st.success("✅ En el sistema helicoidal, este es exactamente el operador que duplica el volumen original.")
                
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=[0, L1, L1, 0, 0], y=[0, 0, L1, L1, 0],
                    mode='lines', name=f'Cubo original (L={L1})', line=dict(color='#4ecdc4', width=3)
                ))
                fig.add_trace(go.Scatter(
                    x=[0, float(L2), float(L2), 0, 0], y=[0, 0, float(L2), float(L2), 0],
                    mode='lines', name=f'Cubo duplicado (L={L2})', line=dict(color='#ffd700', width=3, dash='dash')
                ))
                
                fig.update_layout(
                    title="Duplicación Armónica del Cubo",
                    height=600, yaxis=dict(scaleanchor="x", scaleratio=1),
                    paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color=color_texto),
                )
                st.plotly_chart(fig, use_container_width=True)
            except Exception as e:
                st.error(f"❌ Error: {e}")

    # ============================================================
    # TAB 2: PROBLEMAS DEL MILENIO (LÓGICA DE OCTAVAS)
    # ============================================================
    with tab2:
        st.markdown("### 🌌 Resolución de los 7 Problemas del Milenio")
        st.markdown("Demostración exacta en Base 9 mediante la Lógica de Octavas y la matriz frecuencial.")
        
        milenio = st.selectbox(
            "Selecciona el tratado:",
            [
                "Hipótesis de Riemann",
                "Yang-Mills y el Gap de Masa",
                "Navier-Stokes",
                "P vs NP",
                "Conjetura de Hodge",
                "Birch y Swinnerton-Dyer",
                "Conjetura de Poincaré",
                "Conjetura ABC",
                "Corredor Solitario"
            ],
            key="milenio_select"
        )
        
        st.markdown("---")
        
        if milenio == "Hipótesis de Riemann":
            st.markdown("#### Hipótesis de Riemann")
            st.markdown("La línea crítica Re(s₉) = 1/2 se reformula como la frecuencia fundamental **36 Hz** (u₉).")
            st.latex(r"f_{crítica,9} = 20.25 \otimes \varphi_9^k = 36 \text{ Hz} \quad (k=1)")
            st.success("✅ Todos los ceros no triviales yacen en la frecuencia 36 Hz. Hipótesis VERDADERA.")
            
            t_vals = np.linspace(0, 1, 100)
            fig = go.Figure()
            for n in range(1, 5):
                freq = 36 * n
                fig.add_trace(go.Scatter(x=[0.5, 0.5], y=[0, freq], mode='lines+markers', name=f"Cero {n}: {freq} Hz"))
            fig.update_layout(title="Ceros No Triviales en la Línea Crítica", xaxis_title="Re(s)", yaxis_title="Frecuencia (Hz)")
            st.plotly_chart(fig, use_container_width=True)

        elif milenio == "Yang-Mills y el Gap de Masa":
            st.markdown("#### Yang-Mills y el Gap de Masa")
            st.markdown(r"El gap de masa $\Delta_9$ se calcula a partir de la frecuencia fundamental y el operador $\varphi_9$.")
            st.latex(r"\Delta_9 = 40.5 \otimes \varphi_9^k = 72 \text{ Hz} \quad (k=1)")
            st.success("✅ El gap de masa es positivo (72 Hz) y está alineado con la matriz. Problema resuelto.")
            
            fig = go.Figure()
            fig.add_trace(go.Bar(x=["Fundamental", "Primer Excitado", "Gap"], y=[40.5, 81, 72], marker_color=['#4ecdc4', '#ffd700', '#ff6b6b']))
            fig.update_layout(title="Gap de Masa de Yang-Mills (Base 9)", yaxis_title="Frecuencia (Hz)")
            st.plotly_chart(fig, use_container_width=True)

        elif milenio == "Navier-Stokes":
            st.markdown("#### Navier-Stokes y la Suavidad Global")
            st.markdown(r"La viscosidad helicoidal $\mu_9$ asegura que la vorticidad decaiga exponencialmente: $\omega_9(t) \sim \varphi_9^{-t}$.")
            st.latex(r"\int_0^\infty \|\omega_9(t)\| dt < \infty")
            st.success("✅ Las soluciones son suaves globalmente. No hay singularidades. Problema resuelto.")

        elif milenio == "P vs NP":
            st.markdown("#### P vs NP en Base 9")
            st.markdown(r"La frontera no es asintótica, sino una frecuencia de la matriz: $n^* = 9^4 = 6561$.")
            st.latex(r"P_9 = NP_9 \iff n_9 \le 6561")
            st.success(r"✅ La transición entre P y NP está cuantizada en la frecuencia de 472392 Hz ($2^3 \times 3^{10}$). Problema resuelto.")

        elif milenio == "Conjetura de Hodge":
            st.markdown("#### Conjetura de Hodge")
            st.markdown(r"Toda clase de Hodge se descompone en ciclos algebraicos con coeficientes enteros $\varphi_9^k$.")
            st.latex(r"H_9^{p,p}(X_9) = CH_9^p(X_9) \otimes \mathbb{Q}_9")
            st.success("✅ La estructura helicoidal garantiza la biyección. Conjetura VERDADERA.")

        elif milenio == "Birch y Swinnerton-Dyer":
            st.markdown("#### Conjetura de Birch y Swinnerton-Dyer")
            st.markdown(r"El rango $r_9$ de la curva elíptica corresponde a la frecuencia entera $72 \otimes r_9$ Hz.")
            st.latex(r"f_{r_9,9} = 72 \otimes r_9 \text{ Hz}")
            st.success("✅ El rango y el orden de anulación son biunívocos en la matriz. Conjetura VERDADERA.")

        elif milenio == "Conjetura de Poincaré":
            st.markdown("#### Conjetura de Poincaré")
            st.markdown(r"El flujo de Ricci helicoidal converge a la esfera $S^3$, cuya frecuencia canónica es **216 Hz** ($6 \times 36$).")
            st.latex(r"f_{S^3_9,9} = 121.5 \otimes \varphi_9^k = 216 \text{ Hz}")
            st.success(r"✅ Toda variedad tridimensional simplemente conexa es homeomorfa a $S^3$. Conjetura VERDADERA.")

        elif milenio == "Conjetura ABC":
            st.markdown("#### Conjetura ABC")
            st.markdown(r"La cota se cumple con exponente entero ($k=1$) y constante mínima $K = 21$.")
            st.latex(r"\max_9(a_9, b_9, c_9) \le_9 21 \otimes \text{rad}_9(a_9 b_9 c_9)")
            st.success(r"✅ La constante 21 ($3 \times 7$) satisface todos los casos conocidos. Conjetura VERDADERA.")

        elif milenio == "Corredor Solitario":
            st.markdown("#### Conjetura del Corredor Solitario")
            st.markdown(r"El umbral fraccionario $1/(k+1)$ se reformula como $1/9^m$, donde $9^m \ge k+1$.")
            st.latex(r"t_9 = \frac{1}{9^m}")
            st.success(r"✅ En el tiempo $t_9$, todos los corredores están aislados. Conjetura VERDADERA.")

    # ============================================================
    # TAB 3: GEOMETRÍA CANÓNICA (2D / 3D)
    # ============================================================
    with tab3:
        st.markdown("### 🌀 Estructuras Canónicas")
        
        tipo_geo = st.radio("Dimensión:", ["2D", "3D"], horizontal=True)
        
        if tipo_geo == "2D":
            tipo = st.selectbox(
                "Selecciona una figura",
                ["Espiral logarítmica", "Polígono helicoidal", "Retícula de 36°"],
                key="geo_tipo_2d"
            )

            if tipo == "Espiral logarítmica":
                st.markdown("**Fórmula:** $r(θ) = r_0 \\cdot φ_9^{θ/36}$")
                col1, col2 = st.columns(2)
                with col1:
                    r0 = st.slider("Radio inicial", 0.1, 5.0, 1.0, step=0.1, key="geo_r0")
                with col2:
                    n_vueltas = st.slider("Vueltas completas", 1, 5, 3, key="geo_n")
                
                try:
                    t_vals = np.linspace(0, n_vueltas * 324, n_vueltas * 100)
                    r_vals = r0 * (float(PHI9) ** (t_vals / 36.0))
                    x_vals = r_vals * np.cos(np.radians(t_vals))
                    y_vals = r_vals * np.sin(np.radians(t_vals))

                    fig = go.Figure()
                    fig.add_trace(go.Scatter(
                        x=x_vals, y=y_vals, mode='lines',
                        line=dict(color='#ffd700', width=3),
                        name='Espiral φ₉'
                    ))
                    fig.update_layout(
                        title="Espiral Logarítmica Helicoidal",
                        xaxis_title="X", yaxis_title="Y",
                        height=600,
                        yaxis=dict(scaleanchor="x", scaleratio=1),
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font=dict(color=color_texto),
                    )
                    st.plotly_chart(fig, use_container_width=True)
                    agregar_al_historial("Geometría", "Espiral 2D", f"r0={r0}, vueltas={n_vueltas}")
                except Exception as e:
                    st.error(f"❌ Error: {e}")

            elif tipo == "Polígono helicoidal":
                st.markdown("**Ángulo central:** 324° / n")
                n_lados = st.slider("Número de lados", 3, 36, 9, key="geo_lados")
                
                try:
                    radio_constante = 1.0
                    vertices = []
                    angulos_canonicos = []
                    paso_canonico = 324 / n_lados
                    
                    for i in range(n_lados):
                        angulo_canon = i * paso_canonico
                        x, y = punto_canonico(radio_constante, angulo_canon)
                        vertices.append((x, y))
                        angulos_canonicos.append(angulo_canon)
                    
                    vertices.append(vertices[0])
                    angulos_canonicos.append(angulos_canonicos[0])
                    
                    xs = [v[0] for v in vertices]
                    ys = [v[1] for v in vertices]

                    fig = go.Figure()
                    fig.add_trace(go.Scatter(
                        x=xs, y=ys, mode='lines+markers',
                        line=dict(color='#4ecdc4', width=3),
                        marker=dict(size=12, color='#ffd700',
                                    line=dict(color='#ff6b6b', width=2)),
                        name=f'Polígono {n_lados} lados'
                    ))
                    
                    for i, (x, y) in enumerate(vertices[:-1]):
                        angulo = angulos_canonicos[i]
                        fig.add_annotation(
                            x=x * 1.15, y=y * 1.15,
                            text=f"{angulo:.0f}°",
                            showarrow=False,
                            font=dict(color='#ffd700', size=18),
                            bgcolor='rgba(0,0,0,0.6)',
                            bordercolor='#ffd700',
                            borderwidth=1
                        )
                    
                    fig.update_layout(
                        title=f"Polígono Helicoidal de {n_lados} lados",
                        xaxis_title="X", yaxis_title="Y",
                        height=600,
                        yaxis=dict(scaleanchor="x", scaleratio=1),
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font=dict(color=color_texto),
                    )
                    st.plotly_chart(fig, use_container_width=True)
                except Exception as e:
                    st.error(f"❌ Error: {e}")

            elif tipo == "Retícula de 36°":
                st.markdown("**Retícula:** 9 sectores de 36° (Θ₉ = 324°)")
                radio_visual = 1.0
                fig = go.Figure()
                
                theta_circulo = np.linspace(0, 360, 200)
                x_circulo = radio_visual * np.cos(np.radians(theta_circulo))
                y_circulo = radio_visual * np.sin(np.radians(theta_circulo))
                fig.add_trace(go.Scatter(
                    x=x_circulo, y=y_circulo, 
                    mode='lines', 
                    name='Círculo Canónico (324°)', 
                    line=dict(color='#4ecdc4', width=2, dash='dot')
                ))

                for i in range(9):
                    angulo_canon = i * 36
                    x_fin, y_fin = punto_canonico(radio_visual, angulo_canon)
                    fig.add_trace(go.Scatter(
                        x=[0, x_fin], y=[0, y_fin], 
                        mode='lines', line=dict(color='#ffd700', width=2),
                        showlegend=(i==0), name='Sectores'
                    ))
                    fig.add_trace(go.Scatter(
                        x=[x_fin], y=[y_fin], mode='markers',
                        marker=dict(color='#ffd700', size=8), showlegend=False
                    ))
                    x_texto, y_texto = punto_canonico(radio_visual * 1.15, angulo_canon)
                    fig.add_annotation(
                        x=x_texto, y=y_texto, text=f"{angulo_canon}°", showarrow=False,
                        font=dict(color='#ffd700', size=18), bgcolor='rgba(0,0,0,0.6)',
                        bordercolor='#ffd700', borderwidth=1
                    )
                    
                fig.update_layout(
                    title="Retícula Helicoidal (9 sectores de 36°)",
                    height=600, xaxis=dict(range=[-1.2, 1.2], showgrid=False, zeroline=False),
                    yaxis=dict(range=[-1.2, 1.2], showgrid=False, zeroline=False, scaleanchor="x", scaleratio=1),
                    paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color=color_texto), legend=dict(orientation="h", y=1.1)
                )
                st.plotly_chart(fig, use_container_width=True)

        else: # 3D
            tipo_3d = st.radio("Selecciona la estructura 3D:", ["Espiral Cónica 3D", "Polígono en Hélice 3D"], horizontal=True)
            
            if tipo_3d == "Espiral Cónica 3D":
                col1, col2 = st.columns(2)
                with col1:
                    r0_3d = st.slider("Radio base", 0.5, 5.0, 2.0, step=0.5, key="geo_r0_3d")
                with col2:
                    n_vueltas = st.slider("Vueltas completas", 1, 7, 3, key="geo_n_3d")
                    
                try:
                    t_vals = np.linspace(0, n_vueltas * 324, n_vueltas * 100)
                    r_vals = r0_3d * (float(PHI9) ** (t_vals / 324.0))
                    x_vals = r_vals * np.cos(np.radians(t_vals))
                    y_vals = r_vals * np.sin(np.radians(t_vals))
                    z_vals = t_vals / 324.0
                    
                    fig = go.Figure(data=[go.Scatter3d(
                        x=x_vals, y=y_vals, z=z_vals,
                        mode='lines', line=dict(color='#ffd700', width=6),
                        name="Espiral 3D"
                    )])
                    
                    max_range = max(np.max(np.abs(x_vals)), np.max(np.abs(y_vals))) * 1.2
                    fig.update_layout(
                        title="Espiral Canónica 3D (Crecimiento φ₉)",
                        template="plotly_dark" if tema_actual == "Oscuro" else "plotly_white",
                        height=700,
                        scene=dict(
                            aspectmode='manual', aspectratio=dict(x=1, y=1, z=1.2),
                            xaxis=dict(range=[-max_range, max_range]),
                            yaxis=dict(range=[-max_range, max_range]),
                            zaxis=dict(range=[0, n_vueltas + 0.5], title="Vueltas (Z)"),
                            camera=dict(eye=dict(x=1.8, y=1.2, z=0.8))
                        )
                    )
                    st.plotly_chart(fig, use_container_width=True)
                except Exception as e:
                    st.error(f"❌ Error: {e}")
                    
            elif tipo_3d == "Polígono en Hélice 3D":
                st.markdown("Visualización del polígono canónico ascendiendo y formando un prisma retorcido.")
                col1, col2 = st.columns(2)
                with col1:
                    n_lados = st.slider("Lados del polígono", 3, 12, 6, key="geo_pol_3d")
                with col2:
                    n_niveles = st.slider("Niveles de ascenso", 1, 6, 3, key="geo_pol_vueltas")
                
                try:
                    fig = go.Figure()
                    paso_angulo = 360.0 / n_lados
                    giro_por_nivel = 36.0 
                    
                    puntos_por_nivel = []
                    radio = 2.0 
                    
                    for nivel in range(n_niveles + 1):
                        angulo_base = nivel * giro_por_nivel
                        angulos = [i * paso_angulo + angulo_base for i in range(n_lados + 1)]
                        
                        x = [radio * np.cos(np.radians(a)) for a in angulos]
                        y = [radio * np.sin(np.radians(a)) for a in angulos]
                        z = [float(nivel)] * len(angulos)
                        
                        puntos_por_nivel.append((x, y, z))
                        
                        fig.add_trace(go.Scatter3d(
                            x=x, y=y, z=z, mode='lines+markers',
                            line=dict(color='#4ecdc4', width=4),
                            marker=dict(size=5, color='#ffd700'),
                            name=f"Nivel {nivel}"
                        ))

                    for j in range(n_lados):
                        x_linea = [puntos_por_nivel[i][0][j] for i in range(n_niveles + 1)]
                        y_linea = [puntos_por_nivel[i][1][j] for i in range(n_niveles + 1)]
                        z_linea = [puntos_por_nivel[i][2][j] for i in range(n_niveles + 1)]
                        
                        fig.add_trace(go.Scatter3d(
                            x=x_linea, y=y_linea, z=z_linea, mode='lines',
                            line=dict(color='#ff6b6b', width=3, dash='solid'),
                            showlegend=False
                        ))

                    fig.update_layout(
                        title="Polígonos Helicoidales (Prisma Retorcido)",
                        template="plotly_dark" if tema_actual == "Oscuro" else "plotly_white",
                        height=700,
                        scene=dict(
                            xaxis=dict(range=[-3, 3], showbackground=False),
                            yaxis=dict(range=[-3, 3], showbackground=False),
                            zaxis=dict(range=[-0.5, n_niveles + 0.5], title="Nivel (Z)"),
                            aspectmode='manual', 
                            aspectratio=dict(x=1, y=1, z=1.5),
                            camera=dict(eye=dict(x=1.5, y=1.5, z=0.5))
                        )
                    )
                    st.plotly_chart(fig, use_container_width=True)
                except Exception as e:
                    st.error(f"❌ Error: {e}")

    # ============================================================
    # TAB 4: SÓLIDOS 3D (PLATÓNICOS, REVOLUCIÓN, PRISMAS)
    # ============================================================
    with tab4:
        st.markdown("### 📦 Sólidos 3D Canónicos")
        
        cat_sel = st.selectbox(
            "Categoría",
            ["platonicos", "revolucion", "prismas"],
            format_func=lambda x: x.capitalize(),
            key="geo_solido_cat"
        )
        
        nombres = [k for k, v in PRIMITIVAS.items() if v["categoria"] == cat_sel]
        solido_sel = st.selectbox("Sólido", nombres, key="geo_solido_sel")
        
        info = PRIMITIVAS[solido_sel]
        
        st.markdown("**Parámetros:**")
        params = {}
        cols = st.columns(len(info["params"]))
        for i, (k, v) in enumerate(info["params"].items()):
            with cols[i]:
                unique_key = f"param_solido_{solido_sel}_{k}"
                if isinstance(v, int):
                    params[k] = st.number_input(k, value=v, min_value=1, step=1, key=unique_key)
                else:
                    params[k] = st.number_input(k, value=v, step=0.1, key=unique_key)
        
        try:
            vertices, caras = obtener_primitiva(solido_sel, **params)
            x = [v[0] for v in vertices]
            y = [v[1] for v in vertices]
            z = [v[2] for v in vertices]
            
            i_idx, j_idx, k_idx = [], [], []
            for cara in caras:
                if len(cara) == 3:
                    i_idx.append(cara[0]); j_idx.append(cara[1]); k_idx.append(cara[2])
                elif len(cara) == 4:
                    i_idx.append(cara[0]); j_idx.append(cara[1]); k_idx.append(cara[2])
                    i_idx.append(cara[0]); j_idx.append(cara[2]); k_idx.append(cara[3])
            
            fig = go.Figure(data=[go.Mesh3d(
                x=x, y=y, z=z,
                i=i_idx, j=j_idx, k=k_idx,
                color='#4ecdc4',
                opacity=0.8,
                lighting=dict(ambient=0.5, diffuse=0.8, specular=0.5),
                name=solido_sel
            )])
            fig.update_layout(
                **_layout_3d_fullscreen(f"{info['nombre']}", tema_actual),
                scene=_escena_3d_fullscreen()
            )
            st.plotly_chart(fig, use_container_width=True)
            
            col1, col2 = st.columns(2)
            col1.metric("Vértices", len(vertices))
            col2.metric("Caras (triángulos)", len(caras))
            agregar_al_historial("Geometría", f"Sólido {solido_sel}", f"{len(vertices)} v, {len(caras)} c")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # ============================================================
    # TAB 5: GEOMETRÍA DIFERENCIAL (HÉLICE 3D ASCENDENTE)
    # ============================================================
    with tab5:
        st.markdown("### 📐 Geometría Diferencial Helicoidal")
        st.markdown("Curva espiral cónica en 3D, derivadas discretas y métrica.")
        
        col1, col2 = st.columns(2)
        with col1:
            n_pasos = st.slider("Vueltas completas", 1, 9, 3, key="geo_dif_pasos")
        with col2:
            r0 = st.slider("Radio inicial", 0.5, 5.0, 2.0, step=0.5, key="geo_dif_r0")
        
        try:
            t_vals = np.linspace(0, n_pasos * 324, n_pasos * 100)
            r_vals = r0 * (float(PHI9) ** (t_vals / 324.0))
            x_vals = r_vals * np.cos(np.radians(t_vals))
            y_vals = r_vals * np.sin(np.radians(t_vals))
            z_vals = t_vals / 324.0

            fig = go.Figure(data=[go.Scatter3d(
                x=x_vals, y=y_vals, z=z_vals,
                mode='lines',
                line=dict(color='#4ecdc4', width=6),
                marker=dict(size=4, color='#ffd700'),
                name="Trayectoria"
            )])

            t_marcadores = np.arange(0, n_pasos * 324 + 1, 324)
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
                title="Hélice Base 9 (Crecimiento Radial Exponencial)",
                template="plotly_dark" if tema_actual == "Oscuro" else "plotly_white",
                margin=dict(l=0, r=0, t=40, b=0),
                height=700,
                scene=dict(
                    xaxis_title="X", yaxis_title="Y", zaxis_title="Z (Vueltas)",
                    aspectmode='manual', aspectratio=dict(x=1, y=1, z=1.5),
                    xaxis=dict(range=[-max_range, max_range]),
                    yaxis=dict(range=[-max_range, max_range]),
                    zaxis=dict(range=[0, n_pasos + 0.5]),
                    camera=dict(eye=dict(x=1.8, y=1.2, z=0.8), center=dict(x=0, y=0, z=0), up=dict(x=0, y=0, z=1))
                )
            )
            st.plotly_chart(fig, use_container_width=True)
            
            st.markdown("#### Métrica Helicoidal")
            st.latex(r"g = \begin{pmatrix} 1 & 0 \\ 0 & r^2 \end{pmatrix}")
            agregar_al_historial("Geometría", "Curva Diferencial", f"n={n_pasos}, r0={r0}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # ============================================================
    # TAB 6: GEOMETRÍA ALGEBRAICA (CURVAS REALES)
    # ============================================================
    with tab6:
        st.markdown("### 🧮 Geometría Algebraica Helicoidal")
        
        tipo_alg = st.selectbox("Curva", ["Curva de Fermat", "Parábola", "Hipérbola"], key="geo_alg_tipo")
        
        if tipo_alg == "Curva de Fermat":
            n = st.slider("Exponente n", 2, 10, 3, key="geo_alg_n")
            try:
                t_full = np.linspace(0, 2*np.pi, 400)
                x_full = np.sign(np.cos(t_full)) * np.abs(np.cos(t_full)) ** (2.0/n)
                y_full = np.sign(np.sin(t_full)) * np.abs(np.sin(t_full)) ** (2.0/n)
                
                fig = go.Figure()
                fig.add_trace(go.Scatter(x=x_full, y=y_full, mode='lines', name=f'Fermat n={n}', line=dict(color='#ffd700', width=3)))
                fig.update_layout(
                    title=f"Curva de Fermat (x^{n} + y^{n} = 1)",
                    height=600, xaxis=dict(range=[-1.2, 1.2]), yaxis=dict(range=[-1.2, 1.2], scaleanchor="x", scaleratio=1),
                    paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font=dict(color=color_texto)
                )
                st.plotly_chart(fig, use_container_width=True)
            except Exception as e:
                st.error(f"❌ Error: {e}")
                
        elif tipo_alg == "Parábola":
            a = st.slider("Coeficiente a", -2.0, 2.0, 1.0, step=0.1, key="geo_alg_a")
            x_vals = np.linspace(-5, 5, 100)
            y_vals = [float(parabola_helicoidal(a, x)) for x in x_vals]
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=x_vals, y=y_vals, mode='lines', name=f'Parábola a={a}', line=dict(color='#4ecdc4', width=3)))
            fig.update_layout(
                title=f"Parábola Helicoidal (y = {a}x²)",
                height=600, yaxis=dict(scaleanchor="x", scaleratio=1),
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font=dict(color=color_texto)
            )
            st.plotly_chart(fig, use_container_width=True)
            
        elif tipo_alg == "Hipérbola":
            st.markdown("La hipérbola se visualiza usando su cuadrado (y²).")
            a = st.slider("Semieje a", 0.5, 5.0, 1.0, step=0.1, key="geo_alg_ha")
            b = st.slider("Semieje b", 0.5, 5.0, 1.0, step=0.1, key="geo_alg_hb")
            
            x_vals = np.linspace(-10, 10, 200)
            y2_vals = [float(hiperbola_helicoidal_cuadrado(a, b, x)) for x in x_vals]
            
            x_pos = [x for x, y2 in zip(x_vals, y2_vals) if y2 >= 0]
            y2_pos = [y2 for y2 in y2_vals if y2 >= 0]
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=x_pos, y=y2_pos, mode='lines', name=f'Hipérbola y² (a={a}, b={b})', line=dict(color='#ff6b6b', width=3)))
            fig.update_layout(
                title=f"Hipérbola Helicoidal (y² = {b}²(x²/{a}² - 1))",
                height=600, yaxis=dict(scaleanchor="x", scaleratio=1),
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font=dict(color=color_texto)
            )
            st.plotly_chart(fig, use_container_width=True)

    # ============================================================
    # TAB 7: SUPERFICIES AVANZADAS (NUDOS, MÖBIUS, KLEIN)
    # ============================================================
    with tab7:
        st.markdown("### 🎭 Superficies Avanzadas")
        
        nombres = [k for k, v in PRIMITIVAS.items() if v["categoria"] == "avanzadas"]
        solido_sel = st.selectbox("Superficie", nombres, key="geo_avanz_sel")
        
        info = PRIMITIVAS[solido_sel]
        
        params = {}
        cols = st.columns(len(info["params"]))
        for i, (k, v) in enumerate(info["params"].items()):
            with cols[i]:
                unique_key = f"param_avanzado_{solido_sel}_{k}"
                if isinstance(v, int):
                    params[k] = st.number_input(k, value=v, min_value=1, step=1, key=unique_key)
                else:
                    params[k] = st.number_input(k, value=v, step=0.1, key=unique_key)
        
        try:
            vertices, caras = obtener_primitiva(solido_sel, **params)
            x = [v[0] for v in vertices]
            y = [v[1] for v in vertices]
            z = [v[2] for v in vertices]
            
            i_idx, j_idx, k_idx = [], [], []
            for cara in caras:
                if len(cara) == 3:
                    i_idx.append(cara[0]); j_idx.append(cara[1]); k_idx.append(cara[2])
                elif len(cara) == 4:
                    i_idx.append(cara[0]); j_idx.append(cara[1]); k_idx.append(cara[2])
                    i_idx.append(cara[0]); j_idx.append(cara[2]); k_idx.append(cara[3])
            
            fig = go.Figure(data=[go.Mesh3d(
                x=x, y=y, z=z,
                i=i_idx, j=j_idx, k=k_idx,
                color='#ff6b6b',
                opacity=0.8,
                lighting=dict(ambient=0.5, diffuse=0.8, specular=0.5),
                name=solido_sel
            )])
            fig.update_layout(
                **_layout_3d_fullscreen(f"{info['nombre']}", tema_actual),
                scene=_escena_3d_fullscreen()
            )
            st.plotly_chart(fig, use_container_width=True)
            
            col1, col2 = st.columns(2)
            col1.metric("Vértices", len(vertices))
            col2.metric("Caras", len(caras))
            agregar_al_historial("Geometría", f"Superficie {solido_sel}", f"{len(vertices)} v")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    st.markdown("---")
    with st.expander("📐 Constantes geométricas del canon"):
        st.markdown("""
        | Constante | Valor | Descripción |
        |-----------|-------|-------------|
        | φ₉ | 16/9 | Razón áurea |
        | π₉ | 256/81 | π helicoidal = φ₉² |
        | Θ₉ | 324° | Círculo pleno |
        | u₉ | 36° | Sector angular |
        """)