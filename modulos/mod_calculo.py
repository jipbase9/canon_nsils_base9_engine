# -*- coding: utf-8 -*-
"""
Modulo Calculo Helicoidal.

Derivadas e integrales en la retícula angular del canon Base 9.

REGLA FUNDAMENTAL:
    - Los ángulos son múltiplos de u₉ = 36°.
    - Los valores son Fraction puro.
    - NO se usa numpy, ni float, ni math.

Los ángulos canónicos son:
    0, 36, 72, 108, 144, 180, 216, 252, 288, 324
"""

import streamlit as st
import plotly.graph_objects as go
from fractions import Fraction

from base9.calculo import (
    derivada_helicoidal,
    integral_helicoidal,
    derivada_xn,
    derivada_sin9,
    derivada_cos9,
    integral_xn,
    integral_sin9,
    integral_cos9,
    factor_radial,
    PASO_9,
)
from base9.trigonometria import sin9, cos9
from .utils import agregar_al_historial


# ============================================================
# ANGULOS CANONICOS (multiplos de 36)
# ============================================================

# Angulos canonicos completos (para integrales)
ANGULOS_CANONICOS = [0, 36, 72, 108, 144, 180, 216, 252, 288, 324]

# Angulos para derivadas (excluye 0 porque necesita theta+36)
ANGULOS_CANONICOS_DERIVADA = [36, 72, 108, 144, 180, 216, 252, 288, 324]


# ============================================================
# FUNCIONES CANONICAS
# ============================================================
# Cada funcion recibe theta (int, multiplo de 36) y devuelve Fraction.

def _f_cuadrado(theta):
    """f(theta) = theta^2."""
    return Fraction(theta) ** 2


def _f_cubo(theta):
    """f(theta) = theta^3."""
    return Fraction(theta) ** 3


def _f_sin9(theta):
    """f(theta) = sin9(theta)."""
    return sin9(int(theta))


def _f_cos9(theta):
    """f(theta) = cos9(theta)."""
    return cos9(int(theta))


def _f_phi9(theta):
    """f(theta) = phi9^(theta/36)."""
    return factor_radial(theta)


def _derivada_phi9(theta):
    """Derivada discreta de phi9^(theta/36)."""
    theta_int = int(theta)
    phi_k = factor_radial(theta_int)
    phi_k_mas = factor_radial(theta_int + PASO_9)
    return (phi_k_mas - phi_k) / PASO_9


FUNCIONES_CANONICAS = {
    "theta^2": {
        "f": _f_cuadrado,
        "derivada": lambda theta: derivada_xn(2, theta),
        "latex": r"\theta^2",
    },
    "theta^3": {
        "f": _f_cubo,
        "derivada": lambda theta: derivada_xn(3, theta),
        "latex": r"\theta^3",
    },
    "sin9(theta)": {
        "f": _f_sin9,
        "derivada": derivada_sin9,
        "latex": r"\sin_9(\theta)",
    },
    "cos9(theta)": {
        "f": _f_cos9,
        "derivada": derivada_cos9,
        "latex": r"\cos_9(\theta)",
    },
    "phi9^(theta/36)": {
        "f": _f_phi9,
        "derivada": _derivada_phi9,
        "latex": r"\varphi_9^{\theta/36}",
    },
}


# ============================================================
# RENDER
# ============================================================

def render(tema_actual):
    st.markdown("## Calculo Helicoidal")
    st.markdown("Derivadas e integrales en la reticula angular del canon Base 9.")

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    # --------------------------------------------------------
    # SELECTOR DE OPERACION
    # --------------------------------------------------------
    tipo = st.selectbox(
        "Operacion",
        ["Derivada", "Integral"],
        key="calc_tipo",
    )

    funcion_str = st.selectbox(
        "Funcion",
        list(FUNCIONES_CANONICAS.keys()),
        key="calc_func",
    )
    info_func = FUNCIONES_CANONICAS[funcion_str]
    f = info_func["f"]

    st.markdown("---")

    # --------------------------------------------------------
    # DERIVADA
    # --------------------------------------------------------
    if tipo == "Derivada":
        st.markdown("### Derivada Helicoidal")
        st.latex(
            r"f'(\theta) \approx \frac{f(\theta + 36) - f(\theta)}{36} \cdot \varphi_9^{k}"
        )

        theta = st.selectbox(
            "Punto theta (multiplo de 36)",
            ANGULOS_CANONICOS_DERIVADA,
            index=0,
            key="calc_theta_deriv",
        )

        try:
            d = info_func["derivada"](theta)
            st.metric(f"f'({theta}°)", f"{d}")

            # Grafico de la funcion
            thetas = ANGULOS_CANONICOS_DERIVADA
            ys = [f(t) for t in thetas]
            dys = [info_func["derivada"](t) for t in thetas]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=thetas, y=[float(y) for y in ys],
                mode='lines+markers',
                line=dict(color='#4ecdc4', width=3),
                marker=dict(size=8),
                name=f'f(theta) = {funcion_str}',
            ))
            fig.add_trace(go.Scatter(
                x=thetas, y=[float(dy) for dy in dys],
                mode='lines+markers',
                line=dict(color='#ffd700', width=3),
                marker=dict(size=8),
                name="f'(theta) helicoidal",
            ))
            fig.add_trace(go.Scatter(
                x=[theta], y=[float(f(theta))],
                mode='markers',
                marker=dict(size=15, color='#ff6b6b'),
                name=f'theta={theta}',
            ))
            fig.update_layout(
                title=f"f(theta) = {funcion_str} y su derivada",
                xaxis_title="theta (grados)",
                yaxis_title="y",
                height=500,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            st.caption(
                f"**Valor exacto (Fraction):** f'({theta}) = {d}"
            )

            agregar_al_historial(
                "Calculo", f"f'({theta}) de {funcion_str}",
                f"{d}",
            )
        except Exception as e:
            st.error(f"Error: {e}")

    # --------------------------------------------------------
    # INTEGRAL
    # --------------------------------------------------------
    else:
        st.markdown("### Integral Helicoidal")
        st.latex(
            r"\int_a^b f(\theta) \cdot \varphi_9^{-k} \, d\theta"
        )

        col1, col2 = st.columns(2)
        with col1:
            a = st.selectbox(
                "Limite inferior (a)",
                ANGULOS_CANONICOS,
                index=0,
                key="calc_a",
            )
        with col2:
            b = st.selectbox(
                "Limite superior (b)",
                ANGULOS_CANONICOS,
                index=3,
                key="calc_b",
            )

        if a >= b:
            st.warning("El limite inferior debe ser menor que el superior")
        else:
            try:
                I = integral_helicoidal(f, a, b)
                st.metric(f"Integral de {a} a {b}", f"{I}")

                # Grafico
                thetas_grafico = [t for t in ANGULOS_CANONICOS if a <= t <= b]
                ys = [f(t) for t in thetas_grafico]

                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=thetas_grafico,
                    y=[float(y) for y in ys],
                    mode='lines+markers',
                    line=dict(color='#4ecdc4', width=3),
                    marker=dict(size=10),
                    fill='tozeroy',
                    fillcolor='rgba(78, 205, 196, 0.3)',
                    name=f'f(theta) = {funcion_str}',
                ))
                fig.update_layout(
                    title=f"Area bajo f(theta) = {funcion_str} en [{a}, {b}]",
                    xaxis_title="theta (grados)",
                    yaxis_title="f(theta)",
                    height=500,
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color=color_texto),
                )
                st.plotly_chart(fig, use_container_width=True)

                st.caption(
                    f"**Valor exacto (Fraction):** Integral = {I}"
                )

                agregar_al_historial(
                    "Calculo", f"Integral [{a},{b}] de {funcion_str}",
                    f"{I}",
                )
            except Exception as e:
                st.error(f"Error: {e}")

    # --------------------------------------------------------
    # INFORMACION EXTRA
    # --------------------------------------------------------
    st.markdown("---")
    with st.expander("Sobre el calculo helicoidal"):
        st.markdown(r"""
        ### Reticula angular

        El calculo helicoidal opera en la reticula angular del canon:

        $$\theta \in \{0°, 36°, 72°, 108°, 144°, 180°, 216°, 252°, 288°, 324°\}$$

        Todos los angulos son **multiplos de $u_9 = 36°$**.

        ### Derivada discreta

        $$f'(\theta) \approx \frac{f(\theta + 36°) - f(\theta)}{36°} \cdot \varphi_9^{k}$$

        con $k = \theta / 36$.

        ### Integral discreta

        $$\int_a^b f(\theta) \, d\theta \approx \sum_{k} f(\theta_k) \cdot \varphi_9^{-k} \cdot 36$$

        ### Factor radial

        $$\varphi_9^{k} = \left(\frac{16}{9}\right)^k$$

        ### Factor angular

        $$\varphi_9^{m} = \left(\frac{16}{9}\right)^m \quad \text{con } m = \theta / 324$$
        """)

    with st.expander("Funciones disponibles"):
        st.markdown(r"""
        | Funcion | Formula | Derivada |
        |---------|---------|----------|
        | **theta^2** | $\theta^2$ | $2\theta$ |
        | **theta^3** | $\theta^3$ | $3\theta^2$ |
        | **sin9** | $\sin_9(\theta)$ | $\cos_9(\theta)$ |
        | **cos9** | $\cos_9(\theta)$ | $-\sin_9(\theta)$ |
        | **phi9** | $\varphi_9^{\theta/36}$ | $\varphi_9^{(\theta+36)/36} - \varphi_9^{\theta/36}$ |
        """)

    st.markdown("---")
    st.caption("Calculo Helicoidal - v2.4.0 - Canon NSils")


__all__ = ["render"]