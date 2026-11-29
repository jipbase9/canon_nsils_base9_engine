"""
Módulo Análisis Complejo Helicoidal.

Interfaz UI para el canon Base 9. Respeta estrictamente:
- Todos los cálculos usan Fraction.
- Los ángulos están en la retícula de 36°.
- Los módulos son cuadrados (no raíces).
- NO se usa math, numpy.linalg ni floats en cálculos.

La UI solo presenta; el canon calcula.
"""
import streamlit as st
import numpy as np
import plotly.graph_objects as go
import pandas as pd
from fractions import Fraction

from base9.analisis_complejo import (
    # Aritmética
    suma_compleja,
    resta_compleja,
    producto_complejo,
    division_compleja,
    # Módulo / argumento
    modulo_complejo_cuadrado,
    conjugado_complejo,
    argumento_reticula,
    forma_polar_cuadrado,
    # Holomorfas
    derivada_compleja,
    es_holomorfa,
    # Integrales
    integral_contorno_circulo,
    # Funciones
    exp_complejo,
    log_complejo,
    # Euler
    euler_formula,
    # Residuos
    residuo,
    teorema_residuos,
    # Constantes
    constantes_analisis_complejo,
    E9_AC,
)
from base9.constantes import PHI9, PI9, THETA9, U9
from .utils import agregar_al_historial


# ============================================================
# HELPERS DE UI (solo parseo y formato, NO cálculo)
# ============================================================

def _fmt_complejo(z):
    """Formatea una tupla (Fraction, Fraction) como 'a + bi'."""
    a, b = Fraction(z[0]), Fraction(z[1])
    signo = "+" if b >= 0 else "-"
    return f"{a} {signo} {abs(b)}i"


def _parse_fraction(texto):
    """Convierte '3/4' o '1.5' o '2' en Fraction."""
    texto = texto.strip()
    if "/" in texto:
        num, den = texto.split("/")
        return Fraction(int(num.strip()), int(den.strip()))
    if "." in texto:
        # Convertir decimal a Fraction exacta
        return Fraction(texto)
    return Fraction(int(texto))


def _parse_complejo(texto_re, texto_im):
    """Convierte dos strings en tupla (Fraction, Fraction)."""
    return (_parse_fraction(texto_re), _parse_fraction(texto_im))


def _retícula_36():
    """Lista de ángulos en la retícula: 0, 36, 72, ..., 324."""
    return list(range(0, int(THETA9) + 1, int(U9)))


def _valores_retícula():
    """Valores típicos en la retícula: cos₉(θ) y sin₉(θ) para θ en retícula."""
    return [
        ("36°", (Fraction(8, 9), Fraction(4, 9))),
        ("72°", (Fraction(5, 9), Fraction(7, 9))),
        ("108°", (Fraction(1, 9), Fraction(8, 9))),
    ]


def _plot_complejo(puntos, color_texto, titulo="Plano complejo",
                    circulo=None, vectores=None):
    """
    Dibuja puntos en el plano complejo.
    Los valores Fraction se convierten a float SOLO para plotly.
    """
    fig = go.Figure()

    fig.add_hline(y=0, line_dash="dash", line_color="#666")
    fig.add_vline(x=0, line_dash="dash", line_color="#666")

    if circulo:
        centro, radio = circulo
        thetas = np.linspace(0, 2 * np.pi, 200)
        cx = float(Fraction(centro[0]))
        cy = float(Fraction(centro[1]))
        r = float(Fraction(radio))
        xs = cx + r * np.cos(thetas)
        ys = cy + r * np.sin(thetas)
        fig.add_trace(go.Scatter(
            x=xs, y=ys, mode='lines',
            line=dict(color='#ff6b6b', width=2, dash='dot'),
            name='Contorno'
        ))
        fig.add_trace(go.Scatter(
            x=[cx], y=[cy],
            mode='markers',
            marker=dict(size=12, color='#ff6b6b', symbol='x'),
            name='Centro'
        ))

    if vectores:
        for (z0, z1), color in vectores:
            fig.add_trace(go.Scatter(
                x=[float(Fraction(z0[0])), float(Fraction(z1[0]))],
                y=[float(Fraction(z0[1])), float(Fraction(z1[1]))],
                mode='lines+markers',
                line=dict(color=color, width=3),
                marker=dict(size=8, color=color),
                showlegend=False,
            ))

    palette = ['#ffd700', '#4ecdc4', '#a29bfe', '#fd79a8', '#55efc4']
    for i, (z, label) in enumerate(puntos):
        color = palette[i % len(palette)]
        fig.add_trace(go.Scatter(
            x=[float(Fraction(z[0]))], y=[float(Fraction(z[1]))],
            mode='markers+text',
            marker=dict(size=18, color=color, line=dict(color='#fff', width=2)),
            text=[label],
            textposition='top center',
            textfont=dict(color=color, size=12),
            name=label,
        ))

    fig.update_layout(
        title=titulo,
        xaxis_title="Re(z)", yaxis_title="Im(z)",
        height=550,
        yaxis=dict(scaleanchor="x", scaleratio=1),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color=color_texto),
    )
    return fig


# ============================================================
# RENDER
# ============================================================

def render(tema_actual):
    st.markdown("## 🌌 Análisis Complejo Helicoidal")
    st.markdown("Números complejos, holomorfía, contornos y residuos en Base 9.")
    st.caption("**Nota del canon:** los ángulos están en la retícula de 36° y los módulos son cuadrados exactos.")

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    tipo = st.selectbox(
        "Selecciona una operación",
        [
            "➕ Suma",
            "➖ Resta",
            "✖️ Producto",
            "➗ División",
            "📏 Módulo² y argumento",
            "🪞 Conjugado",
            "📐 Forma polar²",
            "🌀 Fórmula de Euler",
            "📈 Derivada discreta",
            "🔍 ¿Es holomorfa?",
            "⭕ Integral de contorno",
            "✨ Residuo",
            "📚 Teorema de residuos",
            "🔢 exp₉ y log₉",
        ],
        key="com_tipo"
    )

    st.markdown("---")

    # --------------------------------------------------------
    # 1-4. OPERACIONES BÁSICAS
    # --------------------------------------------------------
    if tipo in ("➕ Suma", "➖ Resta", "✖️ Producto", "➗ División"):
        st.markdown(f"### {tipo} de Números Complejos")
        st.caption("Ingresa las partes como fracciones exactas: `3`, `-1/2`, `4/9`")

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**z₁ = a₁ + b₁i**")
            a1 = st.text_input("a₁", "1", key="com_a1")
            b1 = st.text_input("b₁", "2", key="com_b1")
        with col2:
            st.markdown("**z₂ = a₂ + b₂i**")
            a2 = st.text_input("a₂", "3", key="com_a2")
            b2 = st.text_input("b₂", "-1", key="com_b2")

        try:
            z1 = _parse_complejo(a1, b1)
            z2 = _parse_complejo(a2, b2)

            if tipo == "➕ Suma":
                res = suma_compleja(z1, z2)
            elif tipo == "➖ Resta":
                res = resta_compleja(z1, z2)
            elif tipo == "✖️ Producto":
                res = producto_complejo(z1, z2)
            else:
                res = division_compleja(z1, z2)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("z₁", _fmt_complejo(z1))
            with col2:
                st.metric("z₂", _fmt_complejo(z2))
            with col3:
                st.metric("Resultado (exacto)", _fmt_complejo(res))

            fig = _plot_complejo(
                [(z1, "z₁"), (z2, "z₂"), (res, "resultado")],
                color_texto,
                titulo=f"{tipo} en el plano complejo",
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Complejo", tipo,
                f"{_fmt_complejo(z1)} → {_fmt_complejo(res)}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre las operaciones complejas"):
            st.markdown(r"""
            ### Suma / Resta
            $$(a_1 + b_1 i) \pm (a_2 + b_2 i) = (a_1 \pm a_2) + (b_1 \pm b_2)i$$

            ### Producto
            $$(a_1 + b_1 i)(a_2 + b_2 i) = (a_1 a_2 - b_1 b_2) + (a_1 b_2 + a_2 b_1)i$$

            ### División
            $$\frac{z_1}{z_2} = \frac{z_1 \bar{z_2}}{|z_2|^2}$$

            **Nota:** todos los resultados son `Fraction` exactos.
            """)

    # --------------------------------------------------------
    # 5. MÓDULO² Y ARGUMENTO
    # --------------------------------------------------------
    elif tipo == "📏 Módulo² y argumento":
        st.markdown("### 📏 Módulo² y Argumento")
        st.markdown(r"**Módulo²:** $|z|_9^2 = a^2 + b^2$ | **Argumento:** $\arg_9(z) \in [0°, 324°)$")
        st.warning("⚠️ El canon **NO calcula la raíz**: se queda en el cuadrado exacto. El argumento debe estar en la retícula de 36°.")

        col1, col2 = st.columns(2)
        with col1:
            a = st.text_input("Parte real a", "3", key="com_mod_a")
        with col2:
            b = st.text_input("Parte imaginaria b", "4", key="com_mod_b")

        try:
            z = _parse_complejo(a, b)
            r2 = modulo_complejo_cuadrado(z)

            st.markdown("**Argumento (solo si está en la retícula):**")
            try:
                theta = argumento_reticula(z)
                theta_str = f"{theta}°"
                theta_ok = True
            except ValueError:
                theta_str = "❌ Fuera de la retícula"
                theta_ok = False

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("z", _fmt_complejo(z))
            with col2:
                st.metric("|z|₉²", str(r2))
            with col3:
                st.metric("arg₉(z)", theta_str)

            if theta_ok:
                fig = _plot_complejo([(z, "z")], color_texto,
                                      titulo=f"z = {_fmt_complejo(z)}")
                fig.add_trace(go.Scatter(
                    x=[0, float(Fraction(z[0]))], y=[0, float(Fraction(z[1]))],
                    mode='lines',
                    line=dict(color='#ffd700', width=3),
                    showlegend=False,
                ))
                st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Complejo", "Módulo²/arg",
                f"|z|²={r2}, arg={theta_str}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre módulo y argumento"):
            st.markdown(f"""
            ### Módulo²
            $$|z|_9^2 = a^2 + b^2$$

            El canon **no usa** $\\sqrt{{}}$: se queda en el cuadrado exacto.

            ### Argumento
            $$\\arg_9(z) \\text{{ solo si }} \\arg \\in \\{{0°, 36°, 72°, ..., 324°\\}}$$

            Si el argumento no está en la retícula, no se puede calcular
            (el canon es discreto, no continuo).
            """)

    # --------------------------------------------------------
    # 6. CONJUGADO
    # --------------------------------------------------------
    elif tipo == "🪞 Conjugado":
        st.markdown("### 🪞 Conjugado Complejo")
        st.markdown(r"**Fórmula:** $\overline{a + bi} = a - bi$")

        col1, col2 = st.columns(2)
        with col1:
            a = st.text_input("a", "3", key="com_conj_a")
        with col2:
            b = st.text_input("b", "4", key="com_conj_b")

        try:
            z = _parse_complejo(a, b)
            zc = conjugado_complejo(z)
            prod = producto_complejo(z, zc)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("z", _fmt_complejo(z))
            with col2:
                st.metric("z̄", _fmt_complejo(zc))
            with col3:
                st.metric("z · z̄", _fmt_complejo(prod))

            fig = _plot_complejo(
                [(z, "z"), (zc, "z̄")], color_texto,
                titulo="Conjugado (reflexión sobre eje real)"
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Complejo", "Conjugado",
                f"z̄={_fmt_complejo(zc)}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre el conjugado"):
            st.markdown(r"""
            El **conjugado** de $z = a + bi$ es $\bar{z} = a - bi$.

            ### Propiedades
            - $z \cdot \bar{z} = |z|^2$ (siempre real)
            - $\overline{z_1 + z_2} = \bar{z_1} + \bar{z_2}$
            - $\overline{z_1 \cdot z_2} = \bar{z_1} \cdot \bar{z_2}$
            """)

    # --------------------------------------------------------
    # 7. FORMA POLAR²
    # --------------------------------------------------------
    elif tipo == "📐 Forma polar²":
        st.markdown("### 📐 Forma Polar² (|z|², θ)")
        st.warning("⚠️ El argumento debe estar en la retícula de 36°.")

        col1, col2 = st.columns(2)
        with col1:
            a = st.text_input("a", "8", key="com_pol_a")
        with col2:
            b = st.text_input("b", "4", key="com_pol_b")

        try:
            z = _parse_complejo(a, b)
            r2, theta = forma_polar_cuadrado(z)

            data = [
                {"Forma": "Binómica", "Valor": _fmt_complejo(z)},
                {"Forma": "Polar²", "Valor": f"(|z|²={r2}, θ={theta}°)"},
            ]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("|z|₉²", str(r2))
            with col2:
                st.metric("θ", f"{theta}°")
            with col3:
                st.metric("θ / u₉", str(theta / U9))

            fig = _plot_complejo([(z, "z")], color_texto,
                                  titulo=f"z = {_fmt_complejo(z)}")
            fig.add_trace(go.Scatter(
                x=[0, float(Fraction(z[0]))], y=[0, float(Fraction(z[1]))],
                mode='lines',
                line=dict(color='#ffd700', width=3),
                showlegend=False,
            ))
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Complejo", "Polar²", f"|z|²={r2}, θ={theta}°")
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la forma polar²"):
            st.markdown(r"""
            ### Forma binómica
            $$z = a + bi$$

            ### Forma polar²
            $$z \equiv (|z|_9^2, \arg_9(z))$$

            El canon evita la raíz cuadrada: usa $|z|^2$ directamente.
            """)

    # --------------------------------------------------------
    # 8. FÓRMULA DE EULER
    # --------------------------------------------------------
    elif tipo == "🌀 Fórmula de Euler":
        st.markdown("### 🌀 Fórmula de Euler Helicoidal")
        st.markdown(r"**Fórmula:** $e_9^{i\theta} = \cos_9(\theta) + i \sin_9(\theta)$")

        theta = st.select_slider(
            "θ (°) — retícula de 36°",
            options=_retícula_36(),
            value=36,
            key="com_euler_t",
        )

        try:
            cos_t, sin_t = euler_formula(theta)
            suma_cuadrados = cos_t ** 2 + sin_t ** 2

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("cos₉(θ)", str(cos_t))
            with col2:
                st.metric("sin₉(θ)", str(sin_t))
            with col3:
                st.metric("cos² + sin²", str(suma_cuadrados))

            st.caption(
                "**Canon:** cos₉² + sin₉² = 80/81 (NO 1, como en Base 10)."
            )

            z = (cos_t, sin_t)
            fig = _plot_complejo([(z, f"e₉^(i·{theta}°)")], color_texto,
                                  titulo="Fórmula de Euler")
            thetas = np.linspace(0, 2 * np.pi, 200)
            fig.add_trace(go.Scatter(
                x=np.cos(thetas), y=np.sin(thetas),
                mode='lines',
                line=dict(color='#4ecdc4', width=2, dash='dot'),
                name='|z|=1',
                showlegend=False,
            ))
            fig.add_trace(go.Scatter(
                x=[0, float(cos_t)], y=[0, float(sin_t)],
                mode='lines',
                line=dict(color='#ffd700', width=3),
                showlegend=False,
            ))
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Complejo", "Euler",
                f"e₉^(i·{theta}°) = {cos_t} + {sin_t}i"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la fórmula de Euler"):
            st.markdown(r"""
            La **fórmula de Euler helicoidal** conecta la exponencial con
            la trigonometría:

            $$e_9^{i\theta} = \cos_9(\theta) + i \sin_9(\theta)$$

            ### Identidad pitagórica
            $$\cos_9^2(\theta) + \sin_9^2(\theta) = \frac{80}{81}$$

            **NO es 1** como en Base 10. La identidad del canon tiene un
            residuo exacto de $\frac{1}{81}$.
            """)

    # --------------------------------------------------------
    # 9. DERIVADA DISCRETA
    # --------------------------------------------------------
    elif tipo == "📈 Derivada discreta":
        st.markdown("### 📈 Derivada Compleja Discreta")
        st.markdown(r"**Fórmula:** $f'(z) \approx \frac{f(z+h) - f(z)}{h}$ con $h = n \cdot 36$")

        func_tipo = st.selectbox(
            "Función f(z)",
            ["z²", "z³"],
            key="com_der_func"
        )

        col1, col2, col3 = st.columns(3)
        with col1:
            a = st.text_input("Re(z)", "1", key="com_der_a")
        with col2:
            b = st.text_input("Im(z)", "0", key="com_der_b")
        with col3:
            n_pasos = st.number_input("n_pasos (h = n·36)", value=1, min_value=1, step=1, key="com_der_n")

        try:
            if func_tipo == "z²":
                f = lambda z: producto_complejo(z, z)
            else:
                f = lambda z: producto_complejo(producto_complejo(z, z), z)

            z = _parse_complejo(a, b)
            fz = f(z)
            dfz = derivada_compleja(f, z, n_pasos=n_pasos)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("z", _fmt_complejo(z))
            with col2:
                st.metric("f(z)", _fmt_complejo(fz))
            with col3:
                st.metric("f'(z)", _fmt_complejo(dfz))

            fig = _plot_complejo(
                [(z, "z"), (fz, "f(z)"), (dfz, "f'(z)")],
                color_texto,
                titulo=f"Derivada discreta de f(z) = {func_tipo}",
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Complejo", "Derivada",
                f"f'({_fmt_complejo(z)}) = {_fmt_complejo(dfz)}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la derivada compleja"):
            st.markdown(r"""
            El canon **no usa límites continuos**: usa diferencia discreta
            con paso $h = n \cdot u_9 = n \cdot 36°$.

            $$f'(z) \approx \frac{f(z+h) - f(z)}{h}$$

            - Para $f(z) = z^2$: $f'(z) = 2z$
            - Para $f(z) = z^3$: $f'(z) = 3z^2$
            """)

    # --------------------------------------------------------
    # 10. ¿ES HOLOMORFA?
    # --------------------------------------------------------
    elif tipo == "🔍 ¿Es holomorfa?":
        st.markdown("### 🔍 Verificar Holomorfía (Cauchy-Riemann)")
        st.markdown(r"**Condiciones:** $\partial u/\partial x = \partial v/\partial y$ y $\partial u/\partial y = -\partial v/\partial x$")

        func_tipo = st.selectbox(
            "Función f(z)",
            ["z²", "z³", "conjugado (NO holomorfa)"],
            key="com_hol_func"
        )

        col1, col2, col3 = st.columns(3)
        with col1:
            a = st.text_input("Re(z)", "1", key="com_hol_a")
        with col2:
            b = st.text_input("Im(z)", "0", key="com_hol_b")
        with col3:
            n_pasos = st.number_input("n_pasos", value=1, min_value=1, step=1, key="com_hol_n")

        try:
            if func_tipo == "z²":
                f = lambda z: producto_complejo(z, z)
            elif func_tipo == "z³":
                f = lambda z: producto_complejo(producto_complejo(z, z), z)
            else:
                f = lambda z: conjugado_complejo(z)

            z = _parse_complejo(a, b)
            holomorfa = es_holomorfa(f, z, n_pasos=n_pasos)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("f(z)", _fmt_complejo(f(z)))
            with col2:
                st.metric("¿Holomorfa?", "✅ Sí" if holomorfa else "❌ No")

            agregar_al_historial(
                "Complejo", "Holomorfía",
                f"{func_tipo} en {_fmt_complejo(z)}: {holomorfa}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la holomorfía"):
            st.markdown(r"""
            $f(z) = u(x, y) + i v(x, y)$ es **holomorfa** si cumple las
            ecuaciones de **Cauchy-Riemann**:

            $$\frac{\partial u}{\partial x} = \frac{\partial v}{\partial y}, \quad \frac{\partial u}{\partial y} = -\frac{\partial v}{\partial x}$$

            ### Contraejemplo
            $f(z) = \bar{z}$ **NO es holomorfa**: $u = x, v = -y$, entonces
            $\partial u/\partial x = 1 \neq \partial v/\partial y = -1$.
            """)

    # --------------------------------------------------------
    # 11. INTEGRAL DE CONTORNO
    # --------------------------------------------------------
    elif tipo == "⭕ Integral de contorno":
        st.markdown("### ⭕ Integral de Contorno Circular")
        st.markdown(r"**Fórmula:** $\oint_C f(z) \, dz$ sobre $|z - z_0| = r$")
        st.warning("⚠️ El canon **no integra continuo**: usa la retícula de 36°.")

        func_tipo = st.selectbox(
            "Función",
            ["z", "z²", "1/z"],
            key="com_int_func"
        )

        col1, col2, col3 = st.columns(3)
        with col1:
            cx = st.text_input("Centro Re", "0", key="com_int_cx")
            cy = st.text_input("Centro Im", "0", key="com_int_cy")
        with col2:
            radio = st.text_input("Radio", "1", key="com_int_r")
        with col3:
            n_pasos = st.number_input("Puntos retícula", value=9, min_value=1, step=1, key="com_int_n")

        try:
            if func_tipo == "z":
                f = lambda z: z
            elif func_tipo == "z²":
                f = lambda z: producto_complejo(z, z)
            else:
                def f(z):
                    if modulo_complejo_cuadrado(z) == 0:
                        return (Fraction(0), Fraction(0))
                    return division_compleja((1, 0), z)

            centro = _parse_complejo(cx, cy)
            radio_f = _parse_fraction(radio)

            integral = integral_contorno_circulo(
                f, centro=centro, radio=radio_f, n_pasos=int(n_pasos)
            )

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("∮ f(z) dz", _fmt_complejo(integral))
            with col2:
                st.metric("|∮|²", str(modulo_complejo_cuadrado(integral)))
            with col3:
                st.metric("Radio", str(radio_f))

            fig = _plot_complejo(
                [],
                color_texto,
                titulo=f"Contorno |z - ({cx}+{cy}i)| = {radio}",
                circulo=(centro, radio_f),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Complejo", "Contorno", f"∮={_fmt_complejo(integral)}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre las integrales de contorno"):
            st.markdown(r"""
            La integral de contorno se calcula parametrizando el círculo
            sobre la retícula de 36°:

            $$\oint_{|z - z_0| = r} f(z) \, dz \approx \sum_{k} f(z_k) \cdot \Delta z_k$$

            con $z_k = z_0 + r \cdot e_9^{i\theta_k}$, $\theta_k = k \cdot 36°$.
            """)

    # --------------------------------------------------------
    # 12. RESIDUO
    # --------------------------------------------------------
    elif tipo == "✨ Residuo":
        st.markdown("### ✨ Residuo en un Polo")
        st.markdown(r"**Fórmula:** $\text{Res}(f, z_0) = \frac{1}{2\pi_9 i} \oint f(z) \, dz$")

        st.info("Se calcula el residuo de f(z) = 1/(z - a) en z = a")

        col1, col2, col3 = st.columns(3)
        with col1:
            a_re = st.text_input("Polo Re", "0", key="com_res_ar")
            a_im = st.text_input("Polo Im", "0", key="com_res_ai")
        with col2:
            radio = st.text_input("Radio", "1/100", key="com_res_r")
        with col3:
            n_pasos = st.number_input("Puntos retícula", value=9, min_value=1, step=1, key="com_res_n")

        try:
            polo = _parse_complejo(a_re, a_im)
            radio_f = _parse_fraction(radio)

            def f(z):
                z_rel = (Fraction(z[0]) - polo[0], Fraction(z[1]) - polo[1])
                if modulo_complejo_cuadrado(z_rel) == 0:
                    return (Fraction(0), Fraction(0))
                return division_compleja((1, 0), z_rel)

            r = residuo(f, polo, radio=radio_f, n_pasos=int(n_pasos))

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Polo", _fmt_complejo(polo))
            with col2:
                st.metric("Res(f, z₀)", _fmt_complejo(r))
            with col3:
                st.metric("|Res|²", str(modulo_complejo_cuadrado(r)))

            fig = _plot_complejo(
                [(polo, "polo")],
                color_texto,
                titulo=f"Polo en {_fmt_complejo(polo)}",
                circulo=(polo, radio_f),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Complejo", "Residuo", f"Res={_fmt_complejo(r)}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre los residuos"):
            st.markdown(r"""
            El **residuo** de $f$ en un polo $z_0$ es el coeficiente $a_{-1}$
            de la serie de Laurent:

            $$\text{Res}(f, z_0) = \frac{1}{2\pi_9 i} \oint_{|z - z_0| = r} f(z) \, dz$$

            Para $f(z) = \frac{1}{z - a}$: $\text{Res}(f, a) = 1$.
            """)

    # --------------------------------------------------------
    # 13. TEOREMA DE RESIDUOS
    # --------------------------------------------------------
    elif tipo == "📚 Teorema de residuos":
        st.markdown("### 📚 Teorema de los Residuos")
        st.markdown(r"**Fórmula:** $\oint_C f(z) \, dz = 2\pi_9 i \sum_k \text{Res}(f, z_k)$")

        n_polos = st.slider("Número de polos", 1, 3, 1, key="com_tr_np")

        polos = []
        cols = st.columns(n_polos)
        for i, col in enumerate(cols):
            with col:
                pr = st.text_input(f"Re a{i+1}", str(i + 1), key=f"com_tr_pr_{i}")
                pi = st.text_input(f"Im a{i+1}", "0", key=f"com_tr_pi_{i}")
                try:
                    polos.append(_parse_complejo(pr, pi))
                except Exception:
                    polos.append((Fraction(0), Fraction(0)))

        col1, col2 = st.columns(2)
        with col1:
            radio = st.text_input("Radio", "1/100", key="com_tr_r")
        with col2:
            n_pasos = st.number_input("Puntos retícula", value=9, min_value=1, step=1, key="com_tr_n")

        try:
            radio_f = _parse_fraction(radio)

            def f(z):
                suma = (Fraction(0), Fraction(0))
                for polo in polos:
                    z_rel = (Fraction(z[0]) - polo[0], Fraction(z[1]) - polo[1])
                    if modulo_complejo_cuadrado(z_rel) == 0:
                        continue
                    suma = suma_compleja(suma, division_compleja((1, 0), z_rel))
                return suma

            resultado = teorema_residuos(f, polos, radio=radio_f, n_pasos=int(n_pasos))

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Número de polos", len(polos))
            with col2:
                st.metric("∮ f(z) dz", _fmt_complejo(resultado))

            data = []
            for polo in polos:
                data.append({
                    "Polo": _fmt_complejo(polo),
                    "Residuo": "1 + 0i",
                })
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            agregar_al_historial(
                "Complejo", "Teo. residuos",
                f"{len(polos)} polos, ∮={_fmt_complejo(resultado)}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre el teorema de los residuos"):
            st.markdown(r"""
            El **teorema de los residuos**:

            $$\oint_C f(z) \, dz = 2\pi_9 i \sum_{k=1}^{n} \text{Res}(f, z_k)$$

            Permite calcular integrales de contorno sumando residuos en
            lugar de integrar numéricamente.
            """)

    # --------------------------------------------------------
    # 14. exp₉ y log₉
    # --------------------------------------------------------
    else:
        st.markdown("### 🔢 Funciones exp₉ y log₉")
        st.markdown(r"**Funciones:** $e_9^z$, $\log_9(z)$")

        func_tipo = st.selectbox(
            "Función",
            ["e₉^z", "log₉(z)"],
            key="com_fn_func"
        )

        col1, col2 = st.columns(2)
        with col1:
            a = st.text_input("Re(z) — múltiplo de 36", "36", key="com_fn_a")
        with col2:
            b = st.text_input("Im(z) — múltiplo de 36", "0", key="com_fn_b")

        try:
            z = _parse_complejo(a, b)

            if func_tipo == "e₉^z":
                res = exp_complejo(z)
            else:
                res = log_complejo(z)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("z", _fmt_complejo(z))
            with col2:
                st.metric("Función", func_tipo)
            with col3:
                st.metric("Resultado", _fmt_complejo(res))

            fig = _plot_complejo(
                [(z, "z"), (res, "resultado")],
                color_texto,
                titulo=f"{func_tipo} en el plano complejo",
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Complejo", func_tipo,
                f"z={_fmt_complejo(z)} → {_fmt_complejo(res)}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre las funciones"):
            st.markdown(r"""
            ### Exponencial compleja
            $$9^z = 9^x \cdot (\cos_9(y) + i \sin_9(y))$$

            **Requiere** que x e y sean múltiplos de 36°.

            ### Logaritmo complejo
            $$\log_9(z) = \log_9|z| + i \arg_9(z)$$

            **Requiere** que $|z|^2$ sea potencia de 9 y el argumento esté
            en la retícula.
            """)

    # --------------------------------------------------------
    # CONSTANTES
    # --------------------------------------------------------
    st.markdown("---")
    with st.expander("📚 Constantes del análisis complejo"):
        try:
            constantes = constantes_analisis_complejo()
            data = [{"Constante": k, "Valor": v["valor"],
                     "Descripción": v["descripcion"]}
                    for k, v in constantes.items()]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
        except Exception:
            st.markdown(f"""
            | Constante | Valor | Descripción |
            |-----------|-------|-------------|
            | E₉ | 9 | Constante exponencial |
            | φ₉ | 16/9 | Razón áurea helicoidal |
            | π₉ | 256/81 | π helicoidal |
            | Θ₉ | {THETA9}° | Ángulo pleno |
            """)

    st.markdown("---")
    st.caption("🌌 Análisis Complejo — v2.4.0 — Canon NSils")