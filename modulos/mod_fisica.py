"""
Módulo de Física Helicoidal y Cuántica (v3.1).

Integra ondas, energía, mecánica y la Física Cuántica Helicoidal.
NOTA: La UI convierte Fraction → float SOLO para mostrar y graficar.
El canon sigue calculando en Fraction internamente.
"""
import streamlit as st
import numpy as np
import plotly.graph_objects as go

# Importaciones correctas del motor Base 9
from base9.fisica import (
    onda_helicoidal, energia_cinetica,
    F0, PHI9, H9, ALPHA9
)
from base9.cuantica import (
    funcion_onda, niveles_energia, incertidumbre, espin
)
from .utils import agregar_al_historial


def _a_float(x):
    """Convierte Fraction/float/int a float para mostrar/graficar."""
    try:
        return float(x)
    except (TypeError, ValueError):
        return x


def render(tema_actual):
    st.markdown("## 🌊 Física Helicoidal y Cuántica")
    st.markdown("Ondas, energía, mecánica y cuántica del canon Base 9.")
    st.caption("⚠️ Todos los cálculos se hacen en Fraction. La conversión a float es solo para el render.")

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    tipo = st.selectbox(
        "Selecciona una rama",
        [
            "🌊 Onda helicoidal",
            "⚡ Energía cinética",
            "⚛️ Física Cuántica: Función de onda",
            "⚛️ Física Cuántica: Niveles y espín"
        ],
        key="fis_tipo"
    )

    st.markdown("---")

    # --------------------------------------------------------
    # 1. ONDA HELICOIDAL
    # --------------------------------------------------------
    if tipo == "🌊 Onda helicoidal":
        st.markdown("### 🌊 Onda Helicoidal")
        st.markdown(r"**Fórmula:** $\psi(x, t) = A \cdot \sin_9(kx \ominus \omega t)$")

        col1, col2 = st.columns(2)
        with col1:
            A = st.slider("Amplitud (A)", 0.1, 5.0, 1.0, step=0.1, key="fis_A")
            k = st.slider("Número de onda (k)", 0.0, 5.0, 1.0, step=1.0, key="fis_k")
        with col2:
            omega = st.slider("Frecuencia angular (ω)", 0.0, 324.0, 36.0, step=36.0, key="fis_w")
            t = st.slider("Tiempo (t)", 0.0, 324.0, 0.0, step=36.0, key="fis_t")

        x_pos = st.slider("Posición (x)", 0.0, 324.0, 36.0, step=36.0, key="fis_x")

        try:
            psi = onda_helicoidal(A, k, omega, x_pos, t)
            st.metric("ψ(x, t)", f"{_a_float(psi):.6f}")

            # Gráfico
            x_vals = np.linspace(0, 324, 200)
            psi_vals = [_a_float(onda_helicoidal(A, k, omega, float(xi), t))
                        for xi in x_vals]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=x_vals, y=psi_vals,
                mode='lines',
                line=dict(color='#4ecdc4', width=3),
                name='ψ(x, t)'
            ))
            fig.add_trace(go.Scatter(
                x=[x_pos], y=[_a_float(psi)],
                mode='markers',
                marker=dict(size=15, color='#ffd700', symbol='circle'),
                name=f'x={x_pos:.1f}'
            ))
            fig.update_layout(
                title=f"Onda Helicoidal (t={t:.1f}°)",
                xaxis_title="x (°)",
                yaxis_title="ψ(x, t)",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Física", "Onda", f"ψ({x_pos:.1f},{t:.1f})={_a_float(psi):.4f}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 2. ENERGÍA CINÉTICA
    # --------------------------------------------------------
    elif tipo == "⚡ Energía cinética":
        st.markdown("### ⚡ Energía Cinética Helicoidal")
        st.markdown(r"**Fórmula:** $E_c = \frac{1}{2} \cdot m \cdot v^2 \cdot \phi_9^k$")
        st.markdown(r"*Con \(k = \theta / 36\) (entero).*")

        col1, col2, col3 = st.columns(3)
        with col1:
            masa = st.number_input("Masa (kg)", value=1.0, step=0.1, key="fis_masa")
        with col2:
            velocidad = st.number_input("Velocidad (m/s)", value=10.0, step=1.0, key="fis_vel")
        with col3:
            theta = st.slider("Ángulo θ (°)", 0, 324, 36, step=36, key="fis_theta")

        try:
            Ec = energia_cinetica(masa, velocidad, theta)
            st.metric("Energía cinética helicoidal", f"{_a_float(Ec):.6f} J")

            # Comparación con el caso base (theta = 0°)
            Ec_base = energia_cinetica(masa, velocidad, 0)
            st.metric("Energía base (θ = 0°)", f"{_a_float(Ec_base):.6f} J")

            factor = _a_float(Ec) / _a_float(Ec_base) if Ec_base != 0 else 1
            st.metric("Factor helicoidal (φ₉ᵏ)", f"×{factor:.6f}")

            agregar_al_historial("Física", "Energía", f"Ec={_a_float(Ec):.4f} J")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 3. CUÁNTICA: FUNCIÓN DE ONDA
    # --------------------------------------------------------
    elif tipo == "⚛️ Física Cuántica: Función de onda":
        st.markdown("### ⚛️ Función de Onda Cuántica Helicoidal")
        st.markdown(r"**Fórmula:** $\psi(x,t) = A \otimes e_9^{i_9(kx \ominus \omega t)}$")
        st.markdown(r"El resultado es un par \((Re, Im)\) de la fórmula de Euler canónica.")

        col1, col2 = st.columns(2)
        with col1:
            A = st.slider("Amplitud (A)", 0.1, 2.0, 1.0, step=0.1, key="cq_A")
            k = st.slider("Número de onda (k)", 0.0, 3.0, 1.0, step=1.0, key="cq_k")
        with col2:
            omega = st.slider("Frecuencia angular (ω)", 0.0, 324.0, 36.0, step=36.0, key="cq_w")
            t = st.slider("Tiempo (t)", 0.0, 324.0, 0.0, step=36.0, key="cq_t")

        x_pos = st.slider("Posición (x)", 0.0, 324.0, 36.0, step=36.0, key="cq_x")

        try:
            psi = funcion_onda(A, k, omega, x_pos, t)
            real, imag = psi
            st.metric("Parte Real (cos₉)", f"{_a_float(real):.6f}")
            st.metric("Parte Imaginaria (sin₉)", f"{_a_float(imag):.6f}")

            # Gráfico
            x_vals = np.linspace(0, 324, 200)
            real_vals = []
            imag_vals = []
            for xi in x_vals:
                r, i = funcion_onda(A, k, omega, float(xi), t)
                real_vals.append(_a_float(r))
                imag_vals.append(_a_float(i))

            fig = go.Figure()
            fig.add_trace(go.Scatter(x=x_vals, y=real_vals, mode='lines', name='Re (cos₉)', line=dict(color='#4ecdc4')))
            fig.add_trace(go.Scatter(x=x_vals, y=imag_vals, mode='lines', name='Im (sin₉)', line=dict(color='#ff6b6b')))
            fig.update_layout(
                title=f"Función de Onda Helicoidal (t={t:.1f}°)",
                xaxis_title="x (°)",
                yaxis_title="Amplitud",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 4. CUÁNTICA: NIVELES Y ESPÍN
    # --------------------------------------------------------
    elif tipo == "⚛️ Física Cuántica: Niveles y espín":
        st.markdown("### ⚛️ Niveles de Energía y Espín")

        subtipo = st.radio("Selecciona:", ["Niveles por resonancia", "Espín helicoidal", "Incertidumbre"])

        if subtipo == "Niveles por resonancia":
            st.markdown(r"**Fórmula:** $E_{n,9} = f_0 \cdot n \cdot \phi_9^k$")
            col1, col2 = st.columns(2)
            with col1:
                n = st.number_input("Nivel (n)", value=1, step=1, min_value=1, key="cq_n")
            with col2:
                k = st.number_input("Factor de resonancia (k)", value=0, step=1, key="cq_k_nivel")

            try:
                E = niveles_energia(n, k)
                st.metric("Energía", f"{_a_float(E):.6f} Hz")
                agregar_al_historial("Cuántica", "Nivel", f"E_{n}={_a_float(E):.4f}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        elif subtipo == "Espín helicoidal":
            st.markdown(r"**Fórmula:** $s_9 = \frac{1}{2} \cdot \alpha_9$")
            st.markdown(f"Con $\alpha_9 = 8/121$, el espín es **{_a_float(espin()):.6f}**.")

            # Visualización del espín
            st.metric("Espín del electrón (s₉)", f"{_a_float(espin()):.6f}")

        elif subtipo == "Incertidumbre":
            st.markdown(r"**Fórmula:** $\Delta f_9 \cdot \Delta t_9 \geq \frac{1}{324}$")
            df = st.number_input("Δf (Hz)", value=1.0, step=0.1, key="cq_df")
            dt = st.number_input("Δt (s)", value=1.0, step=0.1, key="cq_dt")

            try:
                prod = incertidumbre(df, dt)
                st.metric("Producto Δf · Δt", f"{_a_float(prod):.6f}")
                if prod >= 1/324:
                    st.success("✅ Cumple el principio de incertidumbre.")
                else:
                    st.error("❌ Viola el principio de incertidumbre.")
            except Exception as e:
                st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # CONSTANTES FÍSICAS DEL CANON
    # --------------------------------------------------------
    st.markdown("---")
    with st.expander("📚 Constantes físicas del canon"):
        st.markdown(f"""
        | Constante | Valor | Descripción |
        |-----------|-------|-------------|
        | f₀ | {_a_float(F0)} Hz | Frecuencia fundamental |
        | c_s,9 | 342 m/s₁₀ = 420₉ m/s₉ | Velocidad del sonido |
        | c₉ | 9 | Velocidad de la luz |
        | ℏ₉ | {H9} = 81/16 | Constante de Planck |
        | α₉ | {ALPHA9} = 8/121 | Estructura fina |
        | φ₉ | {PHI9} = 16/9 | Razón áurea |
        | Θ₉ | 324° | Círculo pleno |
        """)

    st.markdown("---")
    st.caption("🌊 Física y Cuántica — v3.1 — Canon NSils")