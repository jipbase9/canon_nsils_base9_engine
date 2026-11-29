"""
Módulo Series y Sucesiones Helicoidales.
Fibonacci, sucesiones, sumas, Fourier y convergencia.

REGLA DE FRONTERA:
    - Todo el cálculo es Fraction puro.
    - La conversión a float se hace UNA SOLA VEZ en el render.
    - Las series trigonométricas SOLO se evalúan en la retícula de 36°.
"""
import streamlit as st
import numpy as np
import plotly.graph_objects as go
import pandas as pd
from fractions import Fraction

from base9.series import (
    # Fibonacci
    fibonacci_helicoidal,
    fibonacci_helicoidal_binet,
    fibonacci_helicoidal_inversa,
    # Sucesiones
    sucesion_geometrica_helicoidal,
    sucesion_aritmetica_helicoidal,
    # Sumas
    suma_geometrica_helicoidal,
    suma_armonica_helicoidal,
    # Series en la retícula
    serie_exponencial_helicoidal,
    serie_seno_helicoidal,
    serie_coseno_helicoidal,
    # Fourier
    coeficientes_fourier_helicoidales,
    reconstruir_fourier_helicoidal,
    # Convergencia
    serie_converge,
    razon_convergencia,
)
from base9.constantes import PHI9, PI9, THETA9, F0, U9
from .utils import agregar_al_historial


# ============================================================
# FRONTERA: Fraction -> float
# ============================================================

def _salida(x):
    """Convierte Fraction a float para Streamlit."""
    try:
        return float(x)
    except (TypeError, ValueError):
        return x


def _salida_lista(lista):
    """Convierte lista de Fraction a lista de float."""
    return [_salida(x) for x in lista]


# ============================================================
# RENDER
# ============================================================

def render(tema_actual):
    st.markdown("## ➗ Series y Sucesiones Helicoidales")
    st.markdown("Fibonacci, sucesiones, sumas y Fourier en el canon Base 9.")

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    tipo = st.selectbox(
        "Selecciona una operación",
        [
            "🌀 Fibonacci helicoidal",
            "↩️ Fibonacci inversa",
            "📐 Sucesión geométrica",
            "➕ Sucesión aritmética",
            "∑ Suma geométrica",
            "🎵 Suma armónica",
            "📈 Serie exponencial (retícula)",
            "🌊 Serie de seno (retícula)",
            "🌊 Serie de coseno (retícula)",
            "🎼 Fourier helicoidal",
            "✅ Convergencia",
        ],
        key="ser_tipo"
    )

    st.markdown("---")

    # --------------------------------------------------------
    # 1. FIBONACCI HELICOIDAL
    # --------------------------------------------------------
    if tipo == "🌀 Fibonacci helicoidal":
        st.markdown("### 🌀 Fibonacci Helicoidal")
        st.markdown("**Fórmula:** $F_9(n) = \\phi_9^n = (16/9)^n$")
        st.markdown("**Nota:** es una sucesión **geométrica pura**, NO aditiva.")

        col1, col2 = st.columns(2)
        with col1:
            n = st.slider("Número de términos", 1, 30, 10, key="ser_fib_n")
        with col2:
            usar_binet = st.checkbox(
                "Usar fórmula de Binet", value=False, key="ser_fib_binet"
            )

        try:
            if usar_binet:
                terminos = fibonacci_helicoidal_binet(n)
            else:
                terminos = fibonacci_helicoidal(n)

            data = []
            for i, t in enumerate(terminos):
                data.append({
                    "n": i,
                    "F₉(n)": str(t),
                    "Decimal": f"{_salida(t):.6f}",
                })
            df = pd.DataFrame(data)
            st.dataframe(df, use_container_width=True, hide_index=True)

            # Gráfico logarítmico
            valores_float = _salida_lista(terminos)
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=list(range(n)), y=valores_float,
                mode='lines+markers',
                line=dict(color='#ffd700', width=3),
                marker=dict(size=10),
                name='F₉(n)'
            ))
            fig.update_layout(
                title="Fibonacci Helicoidal (escala logarítmica)",
                xaxis_title="n", yaxis_title="F₉(n)",
                yaxis_type="log",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("F₉(0)", str(terminos[0]))
            with col2:
                st.metric(f"F₉({n-1})", str(terminos[-1]))
            with col3:
                razon = _salida(terminos[-1]) / _salida(terminos[-2]) if len(terminos) > 1 else 0
                st.metric("Razón", f"{razon:.6f}")

            agregar_al_historial(
                "Series", "Fibonacci",
                f"n={n}, F₉({n-1})={terminos[-1]}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la sucesión de Fibonacci Helicoidal"):
            st.markdown(f"""
            En el canon Base 9, la sucesión de Fibonacci es **geométrica pura**:

            $$F_9(n) = \\phi_9^n = \\left(\\frac{{16}}{{9}}\\right)^n$$

            **NO** se cumple la relación aditiva $F(n) = F(n-1) + F(n-2)$.

            ### Primeros términos
            | n | F₉(n) |
            |---|-------|
            | 0 | 1 |
            | 1 | 16/9 |
            | 2 | 256/81 |
            | 3 | 4096/729 |

            ### Razón
            $$\\frac{{F_9(n+1)}}{{F_9(n)}} = \\phi_9 = \\frac{{16}}{{9}}$$

            **Diferencia con Base 10:** Fibonacci euclidiano es aditivo, con
            razón que tiende a φ = 1.618... (irracional). En Base 9 es exacto.
            """)

    # --------------------------------------------------------
    # 2. FIBONACCI INVERSA
    # --------------------------------------------------------
    elif tipo == "↩️ Fibonacci inversa":
        st.markdown("### ↩️ Fibonacci Helicoidal Inversa")
        st.markdown("**Fórmula:** $F_9(-n) = f_0 \\cdot \\phi_9^{{-n}}$ con $f_0 = 40.5$ Hz")

        n = st.slider("Número de términos", 1, 20, 10, key="ser_fibi_n")

        try:
            terminos = fibonacci_helicoidal_inversa(n)

            data = []
            for i, t in enumerate(terminos):
                data.append({
                    "-n": -i,
                    "F₉(-n)": str(t),
                    "Decimal (Hz)": f"{_salida(t):.6f}",
                })
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            valores_float = _salida_lista(terminos)
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=[-i for i in range(n)], y=valores_float,
                mode='lines+markers',
                line=dict(color='#4ecdc4', width=3),
                marker=dict(size=10),
                name='F₉(-n)'
            ))
            fig.update_layout(
                title="Fibonacci Helicoidal Inversa (Hz)",
                xaxis_title="-n", yaxis_title="F₉(-n) [Hz]",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("f₀", f"{_salida(F0)} Hz")
            with col2:
                st.metric("F₉(0)", f"{_salida(terminos[0]):.4f} Hz")
            with col3:
                st.metric(f"F₉(-{n-1})", f"{_salida(terminos[-1]):.6f} Hz")

            agregar_al_historial(
                "Series", "Fibonacci inversa",
                f"n={n}, F₉(-{n-1})={_salida(terminos[-1]):.4f} Hz"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la Fibonacci inversa"):
            st.markdown(f"""
            La **Fibonacci Helicoidal Inversa** aplica el factor $\\phi_9^{{-n}}$
            sobre la frecuencia fundamental:

            $$F_9(-n) = f_0 \\cdot \\phi_9^{{-n}} = 40.5 \\cdot \\left(\\frac{{9}}{{16}}\\right)^n$$

            Esto genera la **serie de suboctavas** del canon:
            - n = 0 → 40.5 Hz
            - n = 1 → 22.78 Hz
            - n = 2 → 12.81 Hz
            - n = 3 → 7.21 Hz
            """)

    # --------------------------------------------------------
    # 3. SUCESIÓN GEOMÉTRICA
    # --------------------------------------------------------
    elif tipo == "📐 Sucesión geométrica":
        st.markdown("### 📐 Sucesión Geométrica Helicoidal")
        st.markdown("**Fórmula:** $a_n = a \\cdot r^n$ (con fracciones exactas)")

        col1, col2, col3 = st.columns(3)
        with col1:
            a_num = st.number_input("a (numerador)", value=1, step=1, key="ser_geo_a_n")
            a_den = st.number_input("a (denominador)", value=1, step=1, key="ser_geo_a_d")
        with col2:
            r_num = st.number_input("r (numerador)", value=16, step=1, key="ser_geo_r_n")
            r_den = st.number_input("r (denominador)", value=9, step=1, key="ser_geo_r_d")
        with col3:
            n = st.slider("Términos", 1, 20, 8, key="ser_geo_n")

        try:
            a = Fraction(int(a_num), int(a_den))
            r = Fraction(int(r_num), int(r_den))
            terminos = sucesion_geometrica_helicoidal(a, r, n)

            data = [{"n": i, "aₙ": str(t), "Decimal": f"{_salida(t):.6f}"}
                    for i, t in enumerate(terminos)]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            valores_float = _salida_lista(terminos)
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=list(range(n)), y=valores_float,
                mode='lines+markers',
                line=dict(color='#4ecdc4', width=3),
                marker=dict(size=10),
                name='aₙ'
            ))
            fig.update_layout(
                title=f"Sucesión geométrica aₙ = {a} · ({r})ⁿ",
                xaxis_title="n", yaxis_title="aₙ",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("a", str(a))
            with col2:
                st.metric("r", str(r))
            with col3:
                st.metric(f"a_{n-1}", str(terminos[-1]))

            agregar_al_historial(
                "Series", "Geométrica",
                f"a={a}, r={r}, n={n}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la sucesión geométrica"):
            st.markdown("""
            Todos los valores son **fracciones exactas** (`Fraction`), sin
            pérdida de precisión:

            $$a_n = a \\cdot r^n$$

            **Diferencia con Base 10:** en Base 10, las potencias de números
            como 16/9 se redondean; aquí se mantiene la fracción exacta.
            """)

    # --------------------------------------------------------
    # 4. SUCESIÓN ARITMÉTICA
    # --------------------------------------------------------
    elif tipo == "➕ Sucesión aritmética":
        st.markdown("### ➕ Sucesión Aritmética Helicoidal")
        st.markdown("**Fórmula:** $a_n = a + n \\cdot d$ (con fracciones exactas)")

        col1, col2, col3 = st.columns(3)
        with col1:
            a_num = st.number_input("a (num)", value=0, step=1, key="ser_ari_a_n")
            a_den = st.number_input("a (den)", value=1, step=1, key="ser_ari_a_d")
        with col2:
            d_num = st.number_input("d (num)", value=36, step=1, key="ser_ari_d_n")
            d_den = st.number_input("d (den)", value=1, step=1, key="ser_ari_d_d")
        with col3:
            n = st.slider("Términos", 1, 20, 10, key="ser_ari_n")

        try:
            a = Fraction(int(a_num), int(a_den))
            d = Fraction(int(d_num), int(d_den))
            terminos = sucesion_aritmetica_helicoidal(a, d, n)

            data = [{"n": i, "aₙ": str(t), "Decimal": f"{_salida(t):.4f}"}
                    for i, t in enumerate(terminos)]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=list(range(n)), y=_salida_lista(terminos),
                mode='lines+markers',
                line=dict(color='#ff6b6b', width=3),
                marker=dict(size=10),
                name='aₙ'
            ))
            fig.update_layout(
                title=f"Sucesión aritmética aₙ = {a} + n·{d}",
                xaxis_title="n", yaxis_title="aₙ",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("a", str(a))
            with col2:
                st.metric("d", str(d))
            with col3:
                st.metric(f"a_{n-1}", str(terminos[-1]))

            agregar_al_historial(
                "Series", "Aritmética",
                f"a={a}, d={d}, n={n}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la sucesión aritmética"):
            st.markdown("""
            Sucesión con **diferencia constante** entre términos consecutivos:

            $$a_n = a + n \\cdot d$$

            En el canon, los valores suelen ser múltiplos de **u₉ = 36°**,
            la unidad angular helicoidal.
            """)

    # --------------------------------------------------------
    # 5. SUMA GEOMÉTRICA
    # --------------------------------------------------------
    elif tipo == "∑ Suma geométrica":
        st.markdown("### ∑ Suma Geométrica Helicoidal")
        st.markdown("**Fórmula:** $S_n = a \\cdot \\frac{1 - r^n}{1 - r}$")

        col1, col2, col3 = st.columns(3)
        with col1:
            a_num = st.number_input("a (num)", value=1, step=1, key="ser_sg_a_n")
            a_den = st.number_input("a (den)", value=1, step=1, key="ser_sg_a_d")
        with col2:
            r_num = st.number_input("r (num)", value=1, step=1, key="ser_sg_r_n")
            r_den = st.number_input("r (den)", value=2, step=1, key="ser_sg_r_d")
        with col3:
            n = st.slider("Términos", 1, 30, 10, key="ser_sg_n")

        try:
            a = Fraction(int(a_num), int(a_den))
            r = Fraction(int(r_num), int(r_den))
            suma = suma_geometrica_helicoidal(a, r, n)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("a", str(a))
            with col2:
                st.metric("r", str(r))
            with col3:
                st.metric(f"S_{n}", str(suma))

            st.metric("Sₙ (decimal)", f"{_salida(suma):.8f}")

            # Convergencia si |r| < 1
            if abs(r) < 1:
                S_inf = a / (1 - r)
                st.metric("S_∞ (límite)", str(S_inf))
                st.success(f"✅ Serie convergente: S_∞ = {S_inf} = {_salida(S_inf):.6f}")

            agregar_al_historial(
                "Series", "Suma geométrica",
                f"a={a}, r={r}, n={n}, S={suma}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la suma geométrica"):
            st.markdown("""
            La suma de los primeros $n$ términos de una serie geométrica es:

            $$S_n = a \\cdot \\frac{1 - r^n}{1 - r}$$

            Si $|r| < 1$, converge a:

            $$S_\\infty = \\frac{a}{1 - r}$$
            """)

    # --------------------------------------------------------
    # 6. SUMA ARMÓNICA
    # --------------------------------------------------------
    elif tipo == "🎵 Suma armónica":
        st.markdown("### 🎵 Suma Armónica Helicoidal")
        st.markdown("**Fórmula:** $H_n = \\sum_{{k=1}}^{{n}} \\frac{{1}}{{k}}$")

        n = st.slider("Número de términos", 1, 100, 20, key="ser_arm_n")

        try:
            suma = suma_armonica_helicoidal(n)
            parciales = [suma_armonica_helicoidal(k) for k in range(1, n + 1)]

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("n", n)
            with col2:
                st.metric("Hₙ", str(suma))
            with col3:
                st.metric("Hₙ (decimal)", f"{_salida(suma):.6f}")

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=list(range(1, n + 1)),
                y=_salida_lista(parciales),
                mode='lines+markers',
                line=dict(color='#4ecdc4', width=3),
                marker=dict(size=6),
                name='Hₖ'
            ))
            fig.update_layout(
                title="Convergencia de la serie armónica",
                xaxis_title="k", yaxis_title="Hₖ",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            data = [{"k": k, "Hₖ": str(p), "Decimal": f"{_salida(p):.6f}"}
                    for k, p in enumerate(parciales, 1)]
            with st.expander("📋 Sumas parciales"):
                st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            agregar_al_historial(
                "Series", "Armónica",
                f"n={n}, Hₙ={_salida(suma):.6f}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la serie armónica"):
            st.markdown("""
            La **serie armónica** es divergente (crece como $\\ln(n)$), pero
            sus sumas parciales se calculan exactamente como fracciones.

            $$H_n = \\sum_{k=1}^{n} \\frac{1}{k}$$

            **Nota:** Todos los valores son fracciones exactas. No hay
            redondeo hasta la conversión final a decimal.
            """)

    # --------------------------------------------------------
    # 7. SERIE EXPONENCIAL (RETÍCULA)
    # --------------------------------------------------------
    elif tipo == "📈 Serie exponencial (retícula)":
        st.markdown("### 📈 Serie Exponencial Helicoidal")
        st.markdown("**Fórmula:** $e_9^x = \\sum_{k=0}^{\\infty} \\frac{x^k}{k!}$")
        st.caption(f"⚠️ x debe ser múltiplo de u₉ = {U9}° (retícula canónica)")

        col1, col2 = st.columns(2)
        with col1:
            k_ret = st.slider("k (múltiplos de 36°)", 0, 9, 1, key="ser_exp_k")
            x = int(k_ret) * int(U9)
        with col2:
            n_terminos = st.slider("Términos", 5, 100, 50, key="ser_exp_n")

        try:
            suma = serie_exponencial_helicoidal(x, n_terminos)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("x (°)", x)
            with col2:
                st.metric("e₉^x", f"{_salida(suma):.8f}")
            with col3:
                st.metric("Términos", n_terminos)

            # Convergencia
            valores = [
                _salida(serie_exponencial_helicoidal(x, k))
                for k in range(1, n_terminos + 1)
            ]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                y=valores, mode='lines+markers',
                line=dict(color='#ffd700', width=3),
                marker=dict(size=5),
                name='Sₖ'
            ))
            fig.update_layout(
                title=f"Convergencia de la serie exponencial (x={x}°)",
                xaxis_title="k (términos)",
                yaxis_title="Sₖ",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Series", "Exponencial",
                f"x={x}°, e₉^x≈{_salida(suma):.6f}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la serie exponencial"):
            st.markdown(f"""
            La serie exponencial helicoidal aproxima numéricamente:

            $$e_9^x = \\sum_{{k=0}}^{{\\infty}} \\frac{{x^k}}{{k!}}$$

            **Restricción canónica:** $x$ debe ser múltiplo de $u_9 = {U9}°$.

            Valores válidos: 0°, 36°, 72°, 108°, ...
            """)

    # --------------------------------------------------------
    # 8. SERIE DE SENO (RETÍCULA)
    # --------------------------------------------------------
    elif tipo == "🌊 Serie de seno (retícula)":
        st.markdown("### 🌊 Serie de Seno Helicoidal")
        st.markdown("**Fórmula:** $\\sin_9(x) = \\sum_{k=0}^{\\infty} (-1)^k \\frac{x^{{2k+1}}}{{(2k+1)!}}$")
        st.caption(f"⚠️ x debe ser múltiplo de u₉ = {U9}° (retícula canónica)")

        col1, col2 = st.columns(2)
        with col1:
            k_ret = st.slider("k (múltiplos de 36°)", 0, 9, 1, key="ser_sin_k")
            x = int(k_ret) * int(U9)
        with col2:
            n_terminos = st.slider("Términos", 5, 100, 30, key="ser_sin_n")

        try:
            suma = serie_seno_helicoidal(x, n_terminos)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("sin₉(x) serie", f"{_salida(suma):.8f}")
            with col2:
                st.metric("x (°)", x)

            ns = list(range(1, n_terminos + 1))
            valores = [_salida(serie_seno_helicoidal(x, k)) for k in ns]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=ns, y=valores, mode='lines+markers',
                line=dict(color='#4ecdc4', width=3),
                marker=dict(size=5),
                name='Sₖ'
            ))
            fig.add_hline(
                y=_salida(suma), line_dash="dash",
                line_color="#ffd700",
                annotation_text=f"convergencia ≈ {_salida(suma):.6f}"
            )
            fig.update_layout(
                title=f"Convergencia serie de seno (x={x}°)",
                xaxis_title="términos k", yaxis_title="Sₖ",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Series", "Seno",
                f"x={x}°, sin₉≈{_salida(suma):.6f}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la serie de seno"):
            st.markdown(f"""
            Aproximación numérica de la función seno:

            $$\\sin_9(x) = \\sum_{{k=0}}^{{\\infty}} (-1)^k \\frac{{x^{{2k+1}}}}{{(2k+1)!}}$$

            **Restricción canónica:** $x$ debe ser múltiplo de $u_9 = {U9}°$.

            **Nota:** Esta serie de Taylor euclidiana NO es igual al $\\sin_9$ del canon,
            que se define por tabla discreta en el Tratado de Trigonometría.
            """)

    # --------------------------------------------------------
    # 9. SERIE DE COSENO (RETÍCULA)
    # --------------------------------------------------------
    elif tipo == "🌊 Serie de coseno (retícula)":
        st.markdown("### 🌊 Serie de Coseno Helicoidal")
        st.markdown("**Fórmula:** $\\cos_9(x) = \\sum_{k=0}^{\\infty} (-1)^k \\frac{x^{{2k}}}{{(2k)!}}$")
        st.caption(f"⚠️ x debe ser múltiplo de u₉ = {U9}° (retícula canónica)")

        col1, col2 = st.columns(2)
        with col1:
            k_ret = st.slider("k (múltiplos de 36°)", 0, 9, 1, key="ser_cos_k")
            x = int(k_ret) * int(U9)
        with col2:
            n_terminos = st.slider("Términos", 5, 100, 30, key="ser_cos_n")

        try:
            suma = serie_coseno_helicoidal(x, n_terminos)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("cos₉(x) serie", f"{_salida(suma):.8f}")
            with col2:
                st.metric("x (°)", x)

            ns = list(range(1, n_terminos + 1))
            valores = [_salida(serie_coseno_helicoidal(x, k)) for k in ns]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=ns, y=valores, mode='lines+markers',
                line=dict(color='#ff6b6b', width=3),
                marker=dict(size=5),
                name='Sₖ'
            ))
            fig.add_hline(
                y=_salida(suma), line_dash="dash",
                line_color="#ffd700",
                annotation_text=f"convergencia ≈ {_salida(suma):.6f}"
            )
            fig.update_layout(
                title=f"Convergencia serie de coseno (x={x}°)",
                xaxis_title="términos k", yaxis_title="Sₖ",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Series", "Coseno",
                f"x={x}°, cos₉≈{_salida(suma):.6f}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la serie de coseno"):
            st.markdown(f"""
            Aproximación numérica de la función coseno:

            $$\\cos_9(x) = \\sum_{{k=0}}^{{\\infty}} (-1)^k \\frac{{x^{{2k}}}}{{(2k)!}}$$

            **Restricción canónica:** $x$ debe ser múltiplo de $u_9 = {U9}°$.

            **Nota:** Esta serie de Taylor euclidiana NO es igual al $\\cos_9$ del canon,
            que se define por tabla discreta. En x=0: serie → 1, cos₉ canon → 8/9.
            """)

    # --------------------------------------------------------
    # 10. FOURIER HELICOIDAL
    # --------------------------------------------------------
    elif tipo == "🎼 Fourier helicoidal":
        st.markdown("### 🎼 Serie de Fourier Helicoidal")
        st.markdown(f"**Período:** $\\Theta_9 = {THETA9}°$ (NO $2\\pi$ euclidiano)")
        st.markdown(f"**π₉:** $256/81 \\approx {_salida(PI9):.6f}$")

        st.markdown("#### Función a analizar")
        func_tipo = st.selectbox(
            "Función",
            ["Cuadrada", "Diente de sierra", "Triangular"],
            key="ser_fourier_func"
        )

        n_coef = st.slider("Coeficientes", 1, 20, 5, key="ser_fourier_ncoef")

        try:
            if func_tipo == "Cuadrada":
                f = lambda x: Fraction(1) if x < THETA9 / 2 else Fraction(-1)
            elif func_tipo == "Diente de sierra":
                f = lambda x: Fraction(int(x), int(THETA9)) * 2 - 1
            else:  # Triangular
                f = lambda x: 2 * abs(2 * Fraction(int(x), int(THETA9)) - 1) - 1

            # FIRMA CORRECTA: solo n_coef
            a, b = coeficientes_fourier_helicoidales(f, n_coef=n_coef)

            # Coeficientes
            data = [{"n": i, "aₙ": str(a[i]), "bₙ": str(b[i]),
                     "aₙ (dec)": f"{_salida(a[i]):.6f}",
                     "bₙ (dec)": f"{_salida(b[i]):.6f}"}
                    for i in range(len(a))]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            # Reconstrucción en la retícula
            puntos = list(range(0, int(THETA9) + 1, int(U9)))
            y_orig = [_salida(f(x)) for x in puntos]
            y_recon = [_salida(reconstruir_fourier_helicoidal(a, b, x))
                       for x in puntos]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=puntos, y=y_orig, mode='lines+markers',
                line=dict(color='#4ecdc4', width=2),
                marker=dict(size=8),
                name='f original'
            ))
            fig.add_trace(go.Scatter(
                x=puntos, y=y_recon, mode='lines+markers',
                line=dict(color='#ffd700', width=2, dash='dash'),
                marker=dict(size=8),
                name=f'Reconstrucción ({n_coef} coef)'
            ))
            fig.update_layout(
                title=f"Fourier Helicoidal — {func_tipo}",
                xaxis_title="x (°)", yaxis_title="f(x)",
                height=500,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            # Error RMS
            error = sum((o - r) ** 2 for o, r in zip(y_orig, y_recon)) / len(y_orig)
            st.metric("Error RMS²", f"{error:.6f}")

            agregar_al_historial(
                "Series", "Fourier",
                f"{func_tipo}, {n_coef} coef"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la serie de Fourier Helicoidal"):
            st.markdown(f"""
            La **serie de Fourier helicoidal** usa el período **Θ₉ = {THETA9}°**
            (NO $2\\pi$ euclidiano):

            $$f(x) = a_0 + \\sum_{{n=1}}^{{\\infty}} \\left[a_n \\cos\\left(\\frac{{2\\pi_9 n x}}{{\\Theta_9}}\\right) + b_n \\sin\\left(\\frac{{2\\pi_9 n x}}{{\\Theta_9}}\\right)\\right]$$

            Donde $\\pi_9 = \\frac{{256}}{{81}}$ y $\\Theta_9 = 324°$.

            ### Evaluación
            La reconstrucción se evalúa SOLO en los **9 puntos de la retícula**:
            0°, 36°, 72°, 108°, 144°, 180°, 216°, 252°, 288°, 324°.
            """)

    # --------------------------------------------------------
    # 11. CONVERGENCIA
    # --------------------------------------------------------
    else:
        st.markdown("### ✅ Análisis de Convergencia")
        st.markdown("**Criterios:** diferencia entre términos y razón $|a_{{n+1}}/a_n|$")

        tipo_serie = st.selectbox(
            "Tipo de serie",
            ["Geométrica con r = 1/2", "Geométrica con r = 16/9",
             "Armónica", "Fibonacci"],
            key="ser_conv_tipo"
        )

        n = st.slider("Términos", 5, 50, 20, key="ser_conv_n")

        try:
            if tipo_serie == "Geométrica con r = 1/2":
                terminos = [Fraction(1, 2) ** i for i in range(n)]
            elif tipo_serie == "Geométrica con r = 16/9":
                terminos = [PHI9 ** i for i in range(n)]
            elif tipo_serie == "Armónica":
                terminos = [Fraction(1, k) for k in range(1, n + 1)]
            else:
                terminos = fibonacci_helicoidal(n)

            converge = serie_converge(terminos, tol=Fraction(1, 1000000))
            razones = razon_convergencia(terminos)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("¿Converge?", "✅ Sí" if converge else "❌ No")
            with col2:
                st.metric("Último término", str(terminos[-1]))
            with col3:
                st.metric("Razón final",
                          str(razones[-1]) if razones else "N/A")

            # Gráfico de términos
            valores_float = _salida_lista(terminos)
            fig1 = go.Figure()
            fig1.add_trace(go.Scatter(
                x=list(range(n)), y=valores_float,
                mode='lines+markers',
                line=dict(color='#4ecdc4', width=3),
                marker=dict(size=6),
                name='aₙ'
            ))
            fig1.update_layout(
                title="Términos de la serie",
                xaxis_title="n", yaxis_title="aₙ",
                height=350,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig1, use_container_width=True)

            # Gráfico de razones
            if razones:
                razones_float = _salida_lista(razones)
                fig2 = go.Figure()
                fig2.add_trace(go.Scatter(
                    x=list(range(1, len(razones) + 1)), y=razones_float,
                    mode='lines+markers',
                    line=dict(color='#ffd700', width=3),
                    marker=dict(size=6),
                    name='|aₙ₊₁/aₙ|'
                ))
                fig2.add_hline(
                    y=1, line_dash="dash", line_color="#ff6b6b",
                    annotation_text="|r|=1 (frontera)"
                )
                fig2.update_layout(
                    title="Razón de convergencia",
                    xaxis_title="n", yaxis_title="|aₙ₊₁/aₙ|",
                    height=350,
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color=color_texto),
                )
                st.plotly_chart(fig2, use_container_width=True)

            agregar_al_historial(
                "Series", "Convergencia",
                f"{tipo_serie}: {'converge' if converge else 'diverge'}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre los criterios de convergencia"):
            st.markdown("""
            ### Diferencia entre términos
            $$|a_n - a_{n-1}| < \\epsilon \\Rightarrow \\text{converge}$$

            ### Razón
            $$\\left|\\frac{a_{n+1}}{a_n}\\right| < 1 \\Rightarrow \\text{converge}$$

            - Geométrica con $|r| < 1$ → converge
            - Geométrica con $|r| \\geq 1$ → diverge
            - Armónica → diverge (pero lentamente)
            """)

    # --------------------------------------------------------
    # CONSTANTES DEL CANON
    # --------------------------------------------------------
    st.markdown("---")
    with st.expander("📚 Constantes de series del canon"):
        st.markdown(f"""
        | Constante | Valor | Descripción |
        |-----------|-------|-------------|
        | φ₉ | 16/9 | Razón áurea helicoidal |
        | π₉ | 256/81 | π helicoidal |
        | Θ₉ | {THETA9}° | Período base |
        | f₀ | {_salida(F0)} Hz | Frecuencia fundamental |
        | u₉ | {U9}° | Unidad angular |

        ### Fórmulas clave
        $$F_9(n) = \\phi_9^n = \\left(\\frac{{16}}{{9}}\\right)^n$$

        $$S_n = a \\cdot \\frac{{1 - r^n}}{{1 - r}}$$

        $$f(x) = a_0 + \\sum_{{n=1}}^{{\\infty}} \\left[a_n \\cos\\left(\\frac{{2\\pi_9 nx}}{{\\Theta_9}}\\right) + b_n \\sin\\left(\\frac{{2\\pi_9 nx}}{{\\Theta_9}}\\right)\\right]$$
        """)

    st.markdown("---")
    st.caption("➗ Series y Sucesiones — v2.4.0 — Canon NSils")