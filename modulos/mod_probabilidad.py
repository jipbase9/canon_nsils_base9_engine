"""Módulo Probabilidad Helicoidal (v2.4 - Canónico).
Distribuciones y simulaciones del canon Base 9.
"""
import streamlit as st
import pandas as pd
from fractions import Fraction

from base9 import (
    binomial_helicoidal, poisson_helicoidal,
    simulacion_monte_carlo_helicoidal,
    PI9,
)
from .utils import agregar_al_historial


# ============================================================
# HELPERS LOCALES
# ============================================================

def grafico_barras(datos_x, datos_y, titulo='Gráfico'):
    """Dibuja un gráfico de barras en Streamlit."""
    df = pd.DataFrame({
        "x": [str(x) for x in datos_x],
        "y": datos_y,
    }).set_index("x")

    st.markdown(f"**{titulo}**")
    st.bar_chart(df, use_container_width=True)


def metricas(valores, probs):
    """Calcula esperanza E y varianza V de una distribución discreta."""
    E = sum(v * p for v, p in zip(valores, probs))
    V = sum((v - E) ** 2 * p for v, p in zip(valores, probs))
    return E, V


# ============================================================
# RENDER
# ============================================================

def render(tema_actual):
    st.markdown("## 🎲 Probabilidad Helicoidal")
    st.markdown("Distribuciones y simulaciones del canon Base 9.")
    st.caption("⚠️ **Excepción canónica:** la probabilidad numérica usa floats por la naturaleza de las simulaciones. Las constantes (μ₉, σ₉, e₉, π₉) son del canon.")

    tipo = st.selectbox(
        "Selecciona una distribución",
        ["📊 Binomial", "📈 Poisson", "🎯 Monte Carlo"],
        key="prob_tipo"
    )
    st.markdown("---")

    # ---------- Binomial ----------
    if tipo == "📊 Binomial":
        st.markdown("### 📊 Distribución Binomial")

        col1, col2 = st.columns(2)
        with col1:
            n = st.slider("n (ensayos)", 1, 50, 10, key="prob_n")
        with col2:
            p = st.slider("p", 0.0, 1.0, 0.5, key="prob_p")

        try:
            pmf = binomial_helicoidal(n, p)
            valores = list(range(n + 1))
            probs = [pmf(k) for k in valores]

            grafico_barras(valores, probs, f"Binomial B({n}, {p})")

            E, V = metricas(valores, probs)
            col1, col2 = st.columns(2)
            with col1:
                st.metric("E[X]", f"{E:.4f}")
            with col2:
                st.metric("V[X]", f"{V:.4f}")

            agregar_al_historial(
                "Probabilidad", f"B({n},{p})", f"E={E:.4f}"
            )
        except Exception as e:
            st.error(f"❌ Error en Binomial: {e}")

    # ---------- Poisson ----------
    elif tipo == "📈 Poisson":
        st.markdown("### 📈 Distribución de Poisson")
        st.caption("Usa e₉ = 9 en lugar de e ≈ 2.718")

        lam = st.slider(
            "λ", 0.1, 20.0, 3.0, step=0.1, key="prob_lam"
        )

        try:
            pmf = poisson_helicoidal(lam)
            k_max = min(int(lam * 3) + 5, 40)
            valores = list(range(k_max + 1))
            probs = [pmf(k) for k in valores]

            grafico_barras(valores, probs, f"Poisson(λ={lam})")

            E, V = metricas(valores, probs)
            col1, col2 = st.columns(2)
            with col1:
                st.metric("E[X]", f"{E:.4f}")
            with col2:
                st.metric("V[X]", f"{V:.4f}")

            agregar_al_historial(
                "Probabilidad", f"Poisson({lam})", f"E={E:.4f}"
            )
        except Exception as e:
            st.error(f"❌ Error en Poisson: {e}")

    # ---------- Monte Carlo ----------
    else:
        st.markdown("### 🎯 Monte Carlo")
        st.caption("Simulación de E[f(X)] con X uniforme en [0,1].")

        col1, col2 = st.columns(2)
        with col1:
            n_muestras = st.slider(
                "Muestras", 100, 10000, 1000, step=100, key="mc_n"
            )
        with col2:
            semilla = st.number_input(
                "Semilla", value=42, step=1, key="mc_seed"
            )

        funcion_str = st.selectbox(
            "Función",
            ["x²", "x"],
            key="mc_func"
        )

        funciones = {
            "x²": lambda x: x ** 2,
            "x":  lambda x: x,
        }

        # Valores teóricos en Fraction
        teoricos = {
            "x²": float(Fraction(1, 3)),
            "x":  float(Fraction(1, 2)),
        }

        try:
            r = simulacion_monte_carlo_helicoidal(
                funciones[funcion_str],
                n=n_muestras,
                dominio=(0, 1),
                semilla=semilla,
            )

            teorico = teoricos[funcion_str]

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Resultado MC", f"{r:.6f}")
            with col2:
                st.metric("Teórico (canon)", f"{teorico:.6f}")
            with col3:
                st.metric("Error", f"{abs(r - teorico):.6f}")

            agregar_al_historial(
                "Probabilidad", f"MC {funcion_str}", f"{r:.4f}"
            )
        except Exception as e:
            st.error(f"❌ Error en Monte Carlo: {e}")

    st.markdown("---")
    st.caption("🎲 Probabilidad — v2.4.0 (Canónico) — Canon NSils")