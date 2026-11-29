"""
Módulo Visualizaciones 3D interactivas.

10 sub-módulos:
    1. Espiral Logarítmica 3D
    2. Doble Hélice del ADN
    3. Onda Helicoidal 3D
    4. Matriz Frecuencial 3D
    5. Campo Eléctrico 3D
    6. Sólidos NSils
    7. Nudo Trébol
    8. Atractor de Lorenz
    9. Botella de Klein
    10. Galaxia N-Cuerpos
"""
import math
import streamlit as st
import numpy as np
import plotly.graph_objects as go

from base9.constantes import PHI9, PI9, THETA9
from base9.frecuencia import matriz_completa, NOTAS
from base9.fisica import onda_helicoidal
from base9.biologia import estructura_adn
from base9.electromagnetismo import campo_electrico
from base9.solidos_nsils import (
    SOLIDOS_NSILS,
    listar_solidos,
    obtener_solido,
    generar_vertices_nsils,
    generar_aristas_nsils,
)
from base9.colores import rgb9_a_hex

from .utils import agregar_al_historial


# ============================================================
# LISTA DE VISUALIZACIONES
# ============================================================
VISUALIZACIONES = [
    "🌀 Espiral Logarítmica 3D",
    "🧬 Doble Hélice del ADN",
    "🌊 Onda Helicoidal 3D",
    "📊 Matriz Frecuencial 3D",
    "⚡ Campo Eléctrico 3D",
    "🔺 Sólidos NSils (108 vértices)",
    "🔗 Nudo Trébol",
    "🦋 Atractor de Lorenz",
    "🍶 Botella de Klein",
    "🌌 Galaxia N-Cuerpos",
]


# ============================================================
# RENDER PRINCIPAL
# ============================================================
def render(tema_actual):
    st.markdown("## 🌐 Visualizaciones 3D Interactivas")
    st.markdown(f"**{len(VISUALIZACIONES)} visualizaciones disponibles**")

    tipo_viz = st.selectbox("Selecciona una visualización", VISUALIZACIONES)

    st.markdown("---")

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'
    bg_color = '#0e1117' if tema_actual == "Oscuro" else '#ffffff'

    # ============================================================
    # 1. ESPIRAL LOGARÍTMICA 3D
    # ============================================================
    if tipo_viz == "🌀 Espiral Logarítmica 3D":
        st.markdown("### 🌀 Espiral Logarítmica Helicoidal 3D")
        st.markdown("**Fórmula:** $r(θ) = r_0 \\cdot φ_9^{θ/36}$ con $φ_9 = 16/9$")

        col1, col2 = st.columns(2)
        with col1:
            n_puntos = st.slider("Número de puntos", 100, 2000, 500, key="esp_n")
        with col2:
            vueltas = st.slider("Vueltas", 1, 5, 3, key="esp_v")

        theta = np.linspace(0, THETA9 * vueltas, n_puntos)
        r = 1.0 * (float(PHI9) ** (theta / 36))
        theta_rad = np.radians(theta)
        x = r * np.cos(theta_rad)
        y = r * np.sin(theta_rad)
        z = theta / 36

        fig = go.Figure()
        fig.add_trace(go.Scatter3d(
            x=x, y=y, z=z,
            mode='lines',
            line=dict(color=z, colorscale='Viridis', width=6),
            name='Espiral',
            hovertemplate='x: %{x:.2f}<br>y: %{y:.2f}<br>z: %{z:.2f}<extra></extra>'
        ))
        fig.update_layout(
            title="Espiral Logarítmica Helicoidal 3D",
            scene=dict(
                xaxis_title='X', yaxis_title='Y', zaxis_title='Z (θ/36)',
                aspectmode='cube', bgcolor=bg_color,
                xaxis=dict(backgroundcolor=bg_color, color=color_texto),
                yaxis=dict(backgroundcolor=bg_color, color=color_texto),
                zaxis=dict(backgroundcolor=bg_color, color=color_texto),
            ),
            height=700,
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color=color_texto),
        )
        st.plotly_chart(fig, use_container_width=True)

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Puntos", n_puntos)
        with col2:
            st.metric("Vueltas", vueltas)
        with col3:
            st.metric("Radio final", f"{r[-1]:.2f}")

        agregar_al_historial("Visualizaciones 3D", "Espiral 3D", f"{n_puntos} puntos, {vueltas} vueltas")

    # ============================================================
    # 2. DOBLE HÉLICE DEL ADN
    # ============================================================
    elif tipo_viz == "🧬 Doble Hélice del ADN":
        st.markdown("### 🧬 Doble Hélice del ADN Helicoidal")
        st.markdown("**Fórmula:** $r(θ) = r_0 \\cdot φ_9^{θ/36}$")

        col1, col2 = st.columns(2)
        with col1:
            n = st.slider("Puntos", 50, 500, 200, key="adn_n")
        with col2:
            r0 = st.slider("Radio base", 1, 20, 9, key="adn_r0")

        # ✅ PARCHE: firma real -> estructura_adn(r0=9, n_pasos=None)
        (x1, y1, z1), (x2, y2, z2) = estructura_adn(r0=r0, n_pasos=n)

        fig = go.Figure()
        fig.add_trace(go.Scatter3d(
            x=x1, y=y1, z=z1, mode='lines',
            line=dict(color='#4ecdc4', width=5), name='Hélice 1'
        ))
        fig.add_trace(go.Scatter3d(
            x=x2, y=y2, z=z2, mode='lines',
            line=dict(color='#ff6b6b', width=5), name='Hélice 2'
        ))

        paso = max(1, n // 20)
        for i in range(0, n, paso):
            fig.add_trace(go.Scatter3d(
                x=[x1[i], x2[i]], y=[y1[i], y2[i]], z=[z1[i], z2[i]],
                mode='lines',
                line=dict(color='#ffd700', width=2, dash='dot'),
                showlegend=False, hoverinfo='skip'
            ))

        fig.update_layout(
            title="Doble Hélice del ADN Helicoidal",
            scene=dict(
                xaxis_title='X', yaxis_title='Y', zaxis_title='Z',
                aspectmode='cube', bgcolor=bg_color,
                xaxis=dict(backgroundcolor=bg_color, color=color_texto),
                yaxis=dict(backgroundcolor=bg_color, color=color_texto),
                zaxis=dict(backgroundcolor=bg_color, color=color_texto),
            ),
            height=700,
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color=color_texto),
        )
        st.plotly_chart(fig, use_container_width=True)

        col1, col2 = st.columns(2)
        with col1:
            st.metric("Puntos", n)
        with col2:
            st.metric("Radio base", r0)

        agregar_al_historial("Visualizaciones 3D", "ADN 3D", f"{n} puntos, r0={r0}")

    # ============================================================
    # 3. ONDA HELICOIDAL 3D
    # ============================================================
    elif tipo_viz == "🌊 Onda Helicoidal 3D":
        st.markdown("### 🌊 Onda Helicoidal 3D")
        st.markdown("**Fórmula:** $ψ(x, t) = A \\cdot sin_9(kx ⊖ ωt)$")

        col1, col2, col3 = st.columns(3)
        with col1:
            A = st.slider("Amplitud", 0.1, 2.0, 1.0, key="onda_A")
            k = st.slider("k", 0.1, 2.0, 0.5, key="onda_k")
        with col2:
            omega = st.slider("ω", 0.1, 2.0, 1.0, key="onda_w")
            t = st.slider("t", 0.0, 5.0, 0.0, key="onda_t")
        with col3:
            n_x = st.slider("Resolución X", 20, 80, 40, key="onda_nx")
            n_y = st.slider("Resolución Y", 20, 80, 40, key="onda_ny")

        x = np.linspace(0, 10, n_x)
        y = np.linspace(0, 10, n_y)
        X, Y = np.meshgrid(x, y)
        Z = np.zeros_like(X)

        for i in range(n_x):
            for j in range(n_y):
                Z[i, j] = onda_helicoidal(A, k, omega, X[i, j] + Y[i, j] * 0.5, t)

        fig = go.Figure(data=[
            go.Surface(x=X, y=Y, z=Z, colorscale='Viridis', showscale=False)
        ])
        fig.update_layout(
            title=f"Onda Helicoidal 3D (t = {t:.2f})",
            scene=dict(
                xaxis_title='X', yaxis_title='Y', zaxis_title='ψ',
                aspectmode='cube', bgcolor=bg_color,
                xaxis=dict(backgroundcolor=bg_color, color=color_texto),
                yaxis=dict(backgroundcolor=bg_color, color=color_texto),
                zaxis=dict(backgroundcolor=bg_color, color=color_texto),
            ),
            height=700,
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color=color_texto),
        )
        st.plotly_chart(fig, use_container_width=True)

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("A", A)
        with col2:
            st.metric("k", k)
        with col3:
            st.metric("ω", omega)
        with col4:
            st.metric("t", t)

        agregar_al_historial("Visualizaciones 3D", "Onda 3D", f"A={A}, k={k}, ω={omega}")

    # ============================================================
    # 4. MATRIZ FRECUENCIAL 3D
    # ============================================================
    elif tipo_viz == "📊 Matriz Frecuencial 3D":
        st.markdown("### 📊 Matriz Frecuencial 3D")
        st.markdown("**72 valores (6 octavas × 12 notas)**")

        matriz = matriz_completa()
        x_vals, y_vals, z_vals, textos, colores = [], [], [], [], []

        for m in range(6):
            for n in range(12):
                x_vals.append(n)
                y_vals.append(m)
                z_vals.append(float(matriz[m][n]))
                textos.append(
                    f"<b>{NOTAS[n]}</b><br>Octava {m+1}<br>{float(matriz[m][n]):.2f} Hz"
                )
                colores.append(m)

        fig = go.Figure()
        fig.add_trace(go.Scatter3d(
            x=x_vals, y=y_vals, z=z_vals,
            mode='markers',
            marker=dict(
                size=10, color=colores, colorscale='Viridis',
                colorbar=dict(title='Octava'),
                line=dict(color='black', width=1)
            ),
            text=textos,
            hovertemplate='%{text}<extra></extra>',
            name='Frecuencias'
        ))
        fig.update_layout(
            title="Matriz Frecuencial Base 9 (72 valores)",
            scene=dict(
                xaxis=dict(title='Nota', tickmode='array',
                            tickvals=list(range(12)), ticktext=NOTAS,
                            backgroundcolor=bg_color, color=color_texto),
                yaxis=dict(title='Octava', tickmode='array',
                            tickvals=list(range(6)),
                            ticktext=[f'Oct {i+1}' for i in range(6)],
                            backgroundcolor=bg_color, color=color_texto),
                zaxis=dict(title='Frecuencia (Hz)',
                            backgroundcolor=bg_color, color=color_texto),
                aspectmode='cube', bgcolor=bg_color,
            ),
            height=700,
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color=color_texto),
        )
        st.plotly_chart(fig, use_container_width=True)

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Valores", len(x_vals))
        with col2:
            st.metric("Octavas", 6)
        with col3:
            st.metric("Notas", 12)

        agregar_al_historial("Visualizaciones 3D", "Matriz 3D", "72 valores")

    # ============================================================
    # 5. CAMPO ELÉCTRICO 3D
    # ============================================================
    elif tipo_viz == "⚡ Campo Eléctrico 3D":
        st.markdown("### ⚡ Campo Eléctrico Helicoidal 3D")
        st.markdown("**Fórmula:** $E = q/(4π_9ε_0r²) \\cdot φ_9^{r/324}$")

        col1, col2 = st.columns(2)
        with col1:
            q = st.slider("Carga q", 0.1, 5.0, 1.0, key="campo_q")
            n = st.slider("Resolución", 5, 12, 7, key="campo_n")
        with col2:
            r_max = st.slider("Radio máximo", 2.0, 10.0, 5.0, key="campo_rmax")

        x = np.linspace(-r_max, r_max, n)
        y = np.linspace(-r_max, r_max, n)
        z = np.linspace(-r_max, r_max, n)
        X, Y, Z = np.meshgrid(x, y, z, indexing='ij')

        R = np.sqrt(X**2 + Y**2 + Z**2)
        R = np.where(R < 0.1, 0.1, R)

        E_mag = np.zeros_like(R)
        for i in range(n):
            for j in range(n):
                for k in range(n):
                    E_mag[i, j, k] = campo_electrico(q, R[i, j, k])

        x_flat = X.flatten()[::3]
        y_flat = Y.flatten()[::3]
        z_flat = Z.flatten()[::3]
        u_flat = (E_mag * X / R).flatten()[::3]
        v_flat = (E_mag * Y / R).flatten()[::3]
        w_flat = (E_mag * Z / R).flatten()[::3]

        fig = go.Figure()
        fig.add_trace(go.Cone(
            x=x_flat, y=y_flat, z=z_flat,
            u=u_flat, v=v_flat, w=w_flat,
            colorscale='Plasma',
            sizemode='absolute',
            sizeref=2.0,
            showscale=False,
            name='Campo E'
        ))
        fig.add_trace(go.Scatter3d(
            x=[0], y=[0], z=[0],
            mode='markers',
            marker=dict(size=15, color='red', symbol='diamond'),
            name=f'Carga q={q}'
        ))
        fig.update_layout(
            title=f"Campo Eléctrico Helicoidal 3D (q = {q})",
            scene=dict(
                xaxis_title='X', yaxis_title='Y', zaxis_title='Z',
                aspectmode='cube', bgcolor=bg_color,
                xaxis=dict(backgroundcolor=bg_color, color=color_texto),
                yaxis=dict(backgroundcolor=bg_color, color=color_texto),
                zaxis=dict(backgroundcolor=bg_color, color=color_texto),
            ),
            height=700,
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color=color_texto),
        )
        st.plotly_chart(fig, use_container_width=True)

        col1, col2 = st.columns(2)
        with col1:
            st.metric("Carga q", q)
        with col2:
            st.metric("Vectores", len(x_flat))

        agregar_al_historial("Visualizaciones 3D", "Campo E 3D", f"q={q}, n={n}")

    # ============================================================
    # 6. SÓLIDOS NSILS
    # ============================================================
    elif tipo_viz == "🔺 Sólidos NSils (108 vértices)":
        st.markdown("### 🔺 Sólidos NSils — Estructura Trinitaria")
        st.markdown("""
        - **12 vértices por capa** (retícula cromática 27°)
        - **9 capas trinitarias**
        - **108 vértices totales**
        - **Frecuencia MI**: 40.5 · 2^m Hz
        - **Aspect ratio**: 16:9 = φ₉
        """)

        solidos_disponibles = listar_solidos()

        col1, col2 = st.columns([2, 1])
        with col1:
            solido_nombre = st.selectbox(
                "Selecciona un sólido NSils",
                solidos_disponibles,
                format_func=lambda x: SOLIDOS_NSILS[x]["nombre"],
                key="sb_solido_3d",
            )
        with col2:
            mostrar_vertices = st.checkbox("Vértices", value=True, key="nsils_v")
            mostrar_aristas = st.checkbox("Aristas", value=True, key="nsils_a")

        solido = obtener_solido(solido_nombre)

        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.metric("Vértices", solido["vertices"])
        with m2:
            st.metric("Aristas", solido["aristas"])
        with m3:
            st.metric("Caras", solido["caras"])
        with m4:
            st.metric("Frecuencia", f"{float(solido['frecuencia_base']):.2f} Hz")

        with st.spinner("Generando geometría en Fraction puro..."):
            vertices = generar_vertices_nsils(solido_nombre)
            aristas = generar_aristas_nsils(solido_nombre)

        xs = [float(v.x) for v in vertices]
        ys = [float(v.y) for v in vertices]
        zs = [float(v.z) for v in vertices]

        edge_x, edge_y, edge_z = [], [], []
        for i1, i2 in aristas:
            edge_x.extend([xs[i1], xs[i2], None])
            edge_y.extend([ys[i1], ys[i2], None])
            edge_z.extend([zs[i1], zs[i2], None])

        color_hex = rgb9_a_hex(*solido["color"])

        fig = go.Figure()
        if mostrar_aristas:
            fig.add_trace(go.Scatter3d(
                x=edge_x, y=edge_y, z=edge_z,
                mode='lines',
                line=dict(color=color_hex, width=2),
                name='Aristas', hoverinfo='skip',
            ))
        if mostrar_vertices:
            fig.add_trace(go.Scatter3d(
                x=xs, y=ys, z=zs,
                mode='markers',
                marker=dict(size=3, color=color_hex, opacity=0.8),
                name='Vértices',
                text=[f"V{i}<br>x={v.x}<br>y={v.y}<br>z={v.z}"
                      for i, v in enumerate(vertices)],
                hoverinfo='text',
            ))

        fig.update_layout(
            title=f"Sólido NSils: {solido['nombre']}",
            scene=dict(
                xaxis=dict(title='X', backgroundcolor=bg_color, color=color_texto),
                yaxis=dict(title='Y', backgroundcolor=bg_color, color=color_texto),
                zaxis=dict(title='Z (capas)', backgroundcolor=bg_color, color=color_texto),
                bgcolor=bg_color, aspectmode='data',
            ),
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color=color_texto),
            height=700, margin=dict(l=0, r=0, b=0, t=30),
            showlegend=True,
        )
        st.plotly_chart(fig, use_container_width=True)
        agregar_al_historial("Visualizaciones 3D", "Sólidos NSils", solido["nombre"])

    # ============================================================
    # 7. NUDO TRÉBOL
    # ============================================================
    elif tipo_viz == "🔗 Nudo Trébol":
        st.markdown("### 🔗 Nudo Trébol (Trefoil Knot)")
        st.markdown("**El nudo no trivial más simple** — Curva paramétrica en 3D.")

        col1, col2 = st.columns(2)
        with col1:
            n_curva = st.slider("Puntos curva", 100, 800, 400, key="tref_nc")
        with col2:
            radio_tubo = st.slider("Radio tubo", 0.1, 0.6, 0.35, key="tref_r")

        n_tubo = 20
        t = np.linspace(0, 2 * np.pi, n_curva)
        x_c = np.sin(t) + 2 * np.sin(2 * t)
        y_c = np.cos(t) - 2 * np.cos(2 * t)
        z_c = -np.sin(3 * t)

        dt = t[1] - t[0]
        dx = np.gradient(x_c, dt)
        dy = np.gradient(y_c, dt)
        dz = np.gradient(z_c, dt)
        norma = np.sqrt(dx**2 + dy**2 + dz**2)
        norma[norma == 0] = 1
        tx, ty, tz = dx / norma, dy / norma, dz / norma

        nx, ny, nz = -ty, tx, np.zeros_like(tz)
        bx = ty * nz - tz * ny
        by = tz * nx - tx * nz
        bz = tx * ny - ty * nx
        norma_b = np.sqrt(bx**2 + by**2 + bz**2)
        norma_b[norma_b == 0] = 1
        bx /= norma_b
        by /= norma_b
        bz /= norma_b

        theta_tubo = np.linspace(0, 2 * np.pi, n_tubo)
        X, Y, Z = [], [], []
        for i in range(n_curva):
            cx, cy, cz = [], [], []
            for theta in theta_tubo:
                cos_t, sin_t = math.cos(theta), math.sin(theta)
                cx.append(x_c[i] + radio_tubo * (nx[i] * cos_t + bx[i] * sin_t))
                cy.append(y_c[i] + radio_tubo * (ny[i] * cos_t + by[i] * sin_t))
                cz.append(z_c[i] + radio_tubo * (nz[i] * cos_t + bz[i] * sin_t))
            X.append(cx); Y.append(cy); Z.append(cz)

        X = np.array(X); Y = np.array(Y); Z = np.array(Z)
        colores_t = np.tile(t, (n_tubo, 1)).T

        fig = go.Figure()
        fig.add_trace(go.Surface(
            x=X, y=Y, z=Z,
            surfacecolor=colores_t,
            colorscale='Twilight',
            showscale=True,
            colorbar=dict(title='t'),
            opacity=1.0,
            lighting=dict(ambient=0.5, diffuse=0.9, specular=1.0, roughness=0.2),
        ))
        fig.update_layout(
            title="Nudo Trébol 3D",
            scene=dict(
                xaxis_title='X', yaxis_title='Y', zaxis_title='Z',
                aspectmode='cube', bgcolor=bg_color,
                xaxis=dict(backgroundcolor=bg_color, color=color_texto),
                yaxis=dict(backgroundcolor=bg_color, color=color_texto),
                zaxis=dict(backgroundcolor=bg_color, color=color_texto),
            ),
            height=700, paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color=color_texto),
        )
        st.plotly_chart(fig, use_container_width=True)
        agregar_al_historial("Visualizaciones 3D", "Nudo Trébol", f"{n_curva} puntos")

    # ============================================================
    # 8. ATRACTOR DE LORENZ
    # ============================================================
    elif tipo_viz == "🦋 Atractor de Lorenz":
        st.markdown("### 🦋 Atractor de Lorenz")
        st.markdown("**Sistema caótico determinista** — La famosa 'mariposa'.")

        col1, col2, col3 = st.columns(3)
        with col1:
            n_pasos = st.slider("Pasos", 2000, 20000, 10000, key="lor_n")
        with col2:
            sigma = st.slider("σ (sigma)", 5.0, 20.0, 10.0, key="lor_s")
        with col3:
            rho = st.slider("ρ (rho)", 10.0, 40.0, 28.0, key="lor_r")

        beta = 8.0 / 3.0
        dt = 0.005

        def lorenz(state):
            x, y, z = state
            return np.array([
                sigma * (y - x),
                x * (rho - z) - y,
                x * y - beta * z,
            ])

        state = np.array([1.0, 1.0, 1.0])
        tray = np.zeros((n_pasos, 3))
        tray[0] = state
        for i in range(1, n_pasos):
            k1 = lorenz(state)
            k2 = lorenz(state + dt / 2 * k1)
            k3 = lorenz(state + dt / 2 * k2)
            k4 = lorenz(state + dt * k3)
            state = state + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
            tray[i] = state

        fig = go.Figure()
        fig.add_trace(go.Scatter3d(
            x=tray[:, 0], y=tray[:, 1], z=tray[:, 2],
            mode='lines',
            line=dict(color=np.arange(n_pasos), colorscale='Plasma', width=2),
            name='Trayectoria',
        ))
        fig.add_trace(go.Scatter3d(
            x=[1.0], y=[1.0], z=[1.0],
            mode='markers',
            marker=dict(size=10, color='white', symbol='diamond'),
            name='Inicio',
        ))
        fig.update_layout(
            title=f"Atractor de Lorenz (σ={sigma}, ρ={rho})",
            scene=dict(
                xaxis_title='X', yaxis_title='Y', zaxis_title='Z',
                aspectmode='cube', bgcolor='#0a0a15',
                xaxis=dict(backgroundcolor='#0a0a15', color='white'),
                yaxis=dict(backgroundcolor='#0a0a15', color='white'),
                zaxis=dict(backgroundcolor='#0a0a15', color='white'),
            ),
            height=700, paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='white'),
        )
        st.plotly_chart(fig, use_container_width=True)

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Pasos", n_pasos)
        with col2:
            st.metric("σ", sigma)
        with col3:
            st.metric("ρ", rho)

        agregar_al_historial("Visualizaciones 3D", "Lorenz", f"σ={sigma}, ρ={rho}")

    # ============================================================
    # 9. BOTELLA DE KLEIN
    # ============================================================
    elif tipo_viz == "🍶 Botella de Klein":
        st.markdown("### 🍶 Botella de Klein")
        st.markdown("**Superficie no orientable** — No tiene interior ni exterior.")

        col1, col2 = st.columns(2)
        with col1:
            res_u = st.slider("Resolución U", 50, 200, 100, key="kl_u")
        with col2:
            res_v = st.slider("Resolución V", 20, 100, 50, key="kl_v")

        u = np.linspace(0, 2 * np.pi, res_u)
        v = np.linspace(0, 2 * np.pi, res_v)
        U, V = np.meshgrid(u, v)

        a = 2.0
        X = np.where(
            U < np.pi,
            a * (1 + np.cos(V)) * np.cos(U) + 3 * np.cos(U) * (1 + np.sin(V)),
            a * (1 + np.cos(V)) * np.cos(U) - 3 * np.cos(U) * (1 + np.sin(V))
        )
        Y = a * (1 + np.cos(V)) * np.sin(U)
        Z = np.where(
            U < np.pi,
            -2 * a * np.sin(V),
            -2 * a * np.sin(V) + 6 * np.sin(U)
        )

        fig = go.Figure()
        fig.add_trace(go.Surface(
            x=X, y=Y, z=Z,
            surfacecolor=Z,
            colorscale='Viridis',
            showscale=True,
            opacity=1.0,
            lighting=dict(ambient=0.5, diffuse=0.9, specular=0.8, roughness=0.3),
        ))
        fig.update_layout(
            title="Botella de Klein 3D",
            scene=dict(
                xaxis_title='X', yaxis_title='Y', zaxis_title='Z',
                aspectmode='cube', bgcolor=bg_color,
                xaxis=dict(backgroundcolor=bg_color, color=color_texto),
                yaxis=dict(backgroundcolor=bg_color, color=color_texto),
                zaxis=dict(backgroundcolor=bg_color, color=color_texto),
            ),
            height=700, paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color=color_texto),
        )
        st.plotly_chart(fig, use_container_width=True)
        agregar_al_historial("Visualizaciones 3D", "Klein", f"{res_u}x{res_v}")

    # ============================================================
    # 10. GALAXIA N-CUERPOS
    # ============================================================
    elif tipo_viz == "🌌 Galaxia N-Cuerpos":
        st.markdown("### 🌌 Galaxia N-Cuerpos")
        st.markdown("**Simulación gravitacional** — Partículas en espiral φ₉.")

        col1, col2, col3 = st.columns(3)
        with col1:
            n_cuerpos = st.slider("Partículas", 100, 1000, 500, key="gal_n")
        with col2:
            n_pasos = st.slider("Pasos", 20, 100, 50, key="gal_p")
        with col3:
            masa_central = st.slider("Masa central", 100.0, 1000.0, 500.0, key="gal_m")

        G = 0.5
        dt = 0.05

        posiciones, velocidades = [], []
        for i in range(n_cuerpos):
            t = i / n_cuerpos
            theta = t * THETA9 * 2
            r = float(PHI9) ** (theta / 324) * 3.0
            x = r * math.cos(math.radians(theta))
            y = r * math.sin(math.radians(theta))
            z = (np.random.rand() - 0.5) * 1.0
            posiciones.append([x, y, z])

            v_mag = math.sqrt(G * masa_central / max(r, 0.5))
            vx = -math.sin(math.radians(theta)) * v_mag
            vy = math.cos(math.radians(theta)) * v_mag
            velocidades.append([vx, vy, 0])

        pos = np.array(posiciones)
        vel = np.array(velocidades)
        tray = [pos.copy()]

        for _ in range(n_pasos):
            r = np.linalg.norm(pos, axis=1, keepdims=True)
            r = np.where(r < 0.1, 0.1, r)
            a = -G * masa_central * pos / (r ** 3)
            vel = vel + a * dt
            pos = pos + vel * dt
            tray.append(pos.copy())

        tray = np.array(tray)

        fig = go.Figure()
        fig.add_trace(go.Scatter3d(
            x=[0], y=[0], z=[0], mode='markers',
            marker=dict(size=20, color='gold', symbol='diamond'),
            name='Núcleo',
        ))
        fig.add_trace(go.Scatter3d(
            x=tray[-1][:, 0], y=tray[-1][:, 1], z=tray[-1][:, 2],
            mode='markers',
            marker=dict(
                size=3,
                color=np.linalg.norm(tray[-1], axis=1),
                colorscale='Plasma',
                opacity=0.8,
            ),
            name='Partículas',
        ))

        fig.update_layout(
            title=f"Galaxia N-Cuerpos ({n_cuerpos} partículas)",
            scene=dict(
                xaxis_title='X', yaxis_title='Y', zaxis_title='Z',
                aspectmode='cube', bgcolor='#000010',
                xaxis=dict(backgroundcolor='#000010', color='white'),
                yaxis=dict(backgroundcolor='#000010', color='white'),
                zaxis=dict(backgroundcolor='#000010', color='white'),
            ),
            height=700, paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='white'),
        )
        st.plotly_chart(fig, use_container_width=True)

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Partículas", n_cuerpos)
        with col2:
            st.metric("Pasos", n_pasos)
        with col3:
            st.metric("Masa central", masa_central)

        agregar_al_historial("Visualizaciones 3D", "Galaxia", f"{n_cuerpos} partículas")