"""
Módulo Optimización Helicoidal.
Gradiente, raíces, restricciones, búsqueda lineal y optimización global.
"""
import streamlit as st
import numpy as np
import plotly.graph_objects as go
import pandas as pd

from base9 import (
    descenso_gradiente_helicoidal,
    gradiente_numerico_helicoidal,
    newton_helicoidal,
    biseccion_helicoidal,
    multiplicadores_lagrange_helicoidal,
    busqueda_lineal_helicoidal,
    PHI9, T9,
)
from base9.optimizacion import (
    descenso_gradiente_momentum,
    busqueda_ternaria_helicoidal,
    optimizacion_global_helicoidal,
    punto_silla_helicoidal,
    constantes_optimizacion,
    LR_9, MAX_ITER_9, TOL_9, MOMENTUM_9,
)
from .utils import agregar_al_historial


FUNCIONES_TEST = {
    "Cuadrática 1D: f(x) = x²": (
        lambda x: float(np.sum(np.array(x, dtype=float) ** 2)),
        lambda x: 2 * np.array(x, dtype=float),
    ),
    "Cuadrática 2D: f(x,y) = x² + 2y²": (
        lambda x: float(x[0] ** 2 + 2 * x[1] ** 2),
        lambda x: np.array([2 * x[0], 4 * x[1]]),
    ),
    "Helicoidal: f(x) = φ₉·x²": (
        lambda x: float(PHI9) * float(np.sum(np.array(x, dtype=float) ** 2)),
        lambda x: 2 * float(PHI9) * np.array(x, dtype=float),
    ),
    "Rosenbrock 2D": (
        lambda x: float((1 - x[0]) ** 2 + 100 * (x[1] - x[0] ** 2) ** 2),
        lambda x: np.array([
            -2 * (1 - x[0]) - 400 * x[0] * (x[1] - x[0] ** 2),
            200 * (x[1] - x[0] ** 2),
        ]),
    ),
}


def render(tema_actual):
    st.markdown("## 🎯 Optimización Helicoidal")
    st.markdown("Minimización, raíces y búsqueda en el canon Base 9.")

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    tipo = st.selectbox(
        "Selecciona un método",
        [
            "📉 Descenso de gradiente",
            "💨 Gradiente con momentum",
            "🔍 Gradiente numérico",
            "🎯 Newton-Raphson",
            "✂️ Bisección",
            "🔺 Búsqueda ternaria",
            "⛓️ Multiplicadores de Lagrange",
            "📏 Búsqueda lineal (Armijo)",
            "🌐 Optimización global",
            "🏔️ Clasificar punto crítico",
        ],
        key="opt_tipo"
    )

    st.markdown("---")

    # --------------------------------------------------------
    # 1. DESCENSO DE GRADIENTE
    # --------------------------------------------------------
    if tipo == "📉 Descenso de gradiente":
        st.markdown("### 📉 Descenso de Gradiente Helicoidal")
        st.markdown("**Fórmula:** $x_{k+1} = x_k - lr \\cdot \\nabla f(x_k) \\cdot \\phi_9^{k/324}$")

        nombre_func = st.selectbox(
            "Función objetivo",
            list(FUNCIONES_TEST.keys()),
            key="opt_dg_func"
        )

        col1, col2, col3 = st.columns(3)
        with col1:
            x0_1 = st.number_input("x₀", value=5.0, step=0.5, key="opt_dg_x0")
            x0_2 = st.number_input("y₀", value=5.0, step=0.5, key="opt_dg_y0")
        with col2:
            lr = st.number_input(
                "Tasa de aprendizaje", value=float(LR_9),
                format="%.4f", key="opt_dg_lr"
            )
            n_iter = st.slider("Iteraciones", 10, 500, MAX_ITER_9, key="opt_dg_nit")
        with col3:
            tol = st.number_input(
                "Tolerancia", value=float(TOL_9),
                format="%.10f", key="opt_dg_tol"
            )

        try:
            f, grad_f = FUNCIONES_TEST[nombre_func]
            x0 = np.array([x0_1, x0_2])
            x_opt, hist = descenso_gradiente_helicoidal(
                f, grad_f, x0, lr=lr, n_iter=n_iter, tol=tol
            )
            hist_arr = np.array(hist)
            valores = [f(h) for h in hist]

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("x óptimo", f"[{x_opt[0]:.6f}, {x_opt[1]:.6f}]")
            with col2:
                st.metric("f(x óptimo)", f"{f(x_opt):.8f}")
            with col3:
                st.metric("Iteraciones", len(hist) - 1)

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                y=valores, mode='lines+markers',
                line=dict(color='#4ecdc4', width=3),
                marker=dict(size=6, color='#ffd700'),
                name='f(x_k)'
            ))
            fig.update_layout(
                title="Convergencia de f(x_k)",
                xaxis_title="Iteración k",
                yaxis_title="f(x_k)",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            if hist_arr.shape[1] >= 2:
                fig2 = go.Figure()
                fig2.add_trace(go.Scatter(
                    x=hist_arr[:, 0], y=hist_arr[:, 1],
                    mode='lines+markers',
                    line=dict(color='#ff6b6b', width=2),
                    marker=dict(size=6),
                    name='Trayectoria'
                ))
                fig2.add_trace(go.Scatter(
                    x=[hist_arr[0, 0]], y=[hist_arr[0, 1]],
                    mode='markers', marker=dict(size=15, color='#4ecdc4'),
                    name='Inicio'
                ))
                fig2.add_trace(go.Scatter(
                    x=[hist_arr[-1, 0]], y=[hist_arr[-1, 1]],
                    mode='markers', marker=dict(size=15, color='#ffd700'),
                    name='Óptimo'
                ))
                fig2.update_layout(
                    title="Trayectoria en el plano",
                    xaxis_title="x", yaxis_title="y",
                    height=500,
                    yaxis=dict(scaleanchor="x", scaleratio=1),
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color=color_texto),
                )
                st.plotly_chart(fig2, use_container_width=True)

            with st.expander("📋 Historial de iteraciones (últimas 10)"):
                data = [
                    {"k": i, "f(x_k)": f"{f(h):.8f}",
                     "x_k": f"[{h[0]:.4f}, {h[1]:.4f}]"}
                    for i, h in enumerate(hist[-10:])
                ]
                st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            agregar_al_historial(
                "Optimización", "Descenso gradiente",
                f"f*={f(x_opt):.6f} en {len(hist)-1} iters"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre el descenso de gradiente"):
            st.markdown("""
            El **descenso de gradiente helicoidal** añade un factor de escala
            que crece con las iteraciones:

            $$x_{k+1} = x_k - lr \\cdot \\nabla f(x_k) \\cdot \\phi_9^{k/324}$$

            ### Constantes del canon
            - `LR_9 = 1/10`
            - `MAX_ITER_9 = 100`
            - `TOL_9 = 1/10⁸`
            """)

    # --------------------------------------------------------
    # 2. GRADIENTE CON MOMENTUM
    # --------------------------------------------------------
    elif tipo == "💨 Gradiente con momentum":
        st.markdown("### 💨 Descenso con Momentum Helicoidal")
        st.markdown("**Fórmula:** $v_{k+1} = m \\cdot v_k + lr \\cdot \\nabla f(x_k) \\cdot \\phi_9^{k/324}$")

        nombre_func = st.selectbox(
            "Función objetivo",
            list(FUNCIONES_TEST.keys()),
            key="opt_mom_func"
        )

        col1, col2, col3 = st.columns(3)
        with col1:
            x0_1 = st.number_input("x₀", value=5.0, step=0.5, key="opt_mom_x0")
            x0_2 = st.number_input("y₀", value=5.0, step=0.5, key="opt_mom_y0")
        with col2:
            lr = st.number_input(
                "lr", value=float(LR_9), format="%.4f", key="opt_mom_lr"
            )
            momentum = st.slider(
                "Momentum", 0.0, 0.99, float(MOMENTUM_9), step=0.01,
                key="opt_mom_m"
            )
        with col3:
            n_iter = st.slider("Iteraciones", 10, 500, MAX_ITER_9, key="opt_mom_nit")

        try:
            f, grad_f = FUNCIONES_TEST[nombre_func]
            x0 = np.array([x0_1, x0_2])
            x_opt, hist = descenso_gradiente_momentum(
                f, grad_f, x0, lr=lr, momentum=momentum, n_iter=n_iter
            )
            valores = [f(h) for h in hist]

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("x óptimo", f"[{x_opt[0]:.6f}, {x_opt[1]:.6f}]")
            with col2:
                st.metric("f(x óptimo)", f"{f(x_opt):.8f}")
            with col3:
                st.metric("Iteraciones", len(hist) - 1)

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                y=valores, mode='lines+markers',
                line=dict(color='#4ecdc4', width=3),
                name='f(x_k) con momentum'
            ))
            fig.update_layout(
                title="Convergencia con momentum",
                xaxis_title="Iteración", yaxis_title="f(x_k)",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Optimización", "Momentum",
                f"f*={f(x_opt):.6f}, m={momentum}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre el momentum"):
            st.markdown("""
            El **momentum** acumula la dirección de descenso:

            $$v_{k+1} = m \\cdot v_k + lr \\cdot \\nabla f(x_k) \\cdot \\phi_9^{k/324}$$
            $$x_{k+1} = x_k - v_{k+1}$$

            **MOMENTUM₉ = 9/10** por defecto en el canon.
            """)

    # --------------------------------------------------------
    # 3. GRADIENTE NUMÉRICO
    # --------------------------------------------------------
    elif tipo == "🔍 Gradiente numérico":
        st.markdown("### 🔍 Gradiente Numérico Helicoidal")
        st.markdown("**Fórmula:** $\\nabla f_i = \\frac{f(x+h) - f(x-h)}{2h} \\cdot \\phi_9^{\\sum x / 324}$")

        nombre_func = st.selectbox(
            "Función",
            list(FUNCIONES_TEST.keys()),
            key="opt_gn_func"
        )

        col1, col2, col3 = st.columns(3)
        with col1:
            x0_1 = st.number_input("x", value=1.0, step=0.1, key="opt_gn_x")
        with col2:
            x0_2 = st.number_input("y", value=1.0, step=0.1, key="opt_gn_y")
        with col3:
            h = st.number_input("Paso h", value=1e-6, format="%.10f", key="opt_gn_h")

        try:
            f, grad_f = FUNCIONES_TEST[nombre_func]
            x = np.array([x0_1, x0_2])
            g_num = gradiente_numerico_helicoidal(f, x, h=h)
            g_ana = np.array(grad_f(x))

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("∇f numérico", f"[{g_num[0]:.6f}, {g_num[1]:.6f}]")
            with col2:
                st.metric("∇f analítico", f"[{g_ana[0]:.6f}, {g_ana[1]:.6f}]")
            with col3:
                error = np.linalg.norm(g_num - g_ana)
                st.metric("Error ||∇num - ∇ana||", f"{error:.6e}")

            st.metric("||∇f||", f"{np.linalg.norm(g_num):.6f}")

            agregar_al_historial(
                "Optimización", "Gradiente numérico",
                f"||∇f||={np.linalg.norm(g_num):.4f}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre el gradiente numérico"):
            st.markdown("""
            Aproximación por **diferencias centrales**:

            $$\\nabla f_i \\approx \\frac{f(x + h \\cdot e_i) - f(x - h \\cdot e_i)}{2h} \\cdot \\phi_9^{\\sum x_j / 324}$$
            """)

    # --------------------------------------------------------
    # 4. NEWTON-RAPHSON
    # --------------------------------------------------------
    elif tipo == "🎯 Newton-Raphson":
        st.markdown("### 🎯 Newton-Raphson Helicoidal")
        st.markdown("**Fórmula:** $x_{k+1} = x_k - \\frac{f(x_k)}{f'(x_k)} \\cdot \\phi_9^{k/324}$")

        funcs_newton = {
            "f(x) = x² - 4": (lambda x: x ** 2 - 4, lambda x: 2 * x),
            "f(x) = x³ - x - 2": (lambda x: x ** 3 - x - 2,
                                    lambda x: 3 * x ** 2 - 1),
            "f(x) = e^x - 3": (lambda x: np.exp(x) - 3, lambda x: np.exp(x)),
        }

        nombre_f = st.selectbox(
            "Función", list(funcs_newton.keys()), key="opt_new_f"
        )

        col1, col2, col3 = st.columns(3)
        with col1:
            x0 = st.number_input("x₀", value=2.0, step=0.1, key="opt_new_x0")
        with col2:
            n_iter = st.slider("Iteraciones", 5, 100, MAX_ITER_9, key="opt_new_nit")
        with col3:
            tol = st.number_input(
                "Tolerancia", value=float(TOL_9), format="%.10f", key="opt_new_tol"
            )

        try:
            f, df = funcs_newton[nombre_f]
            raiz = newton_helicoidal(f, df, x0, n_iter=n_iter, tol=tol)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Raíz aproximada", f"{raiz:.8f}")
            with col2:
                st.metric("f(raíz)", f"{f(raiz):.2e}")
            with col3:
                st.metric("x₀", f"{x0:.4f}")

            xs = np.linspace(x0 - 3, x0 + 3, 400)
            ys = [f(x) for x in xs]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=xs, y=ys, mode='lines',
                line=dict(color='#4ecdc4', width=3),
                name='f(x)'
            ))
            fig.add_hline(y=0, line_dash="dash", line_color="#888")
            fig.add_trace(go.Scatter(
                x=[raiz], y=[f(raiz)],
                mode='markers',
                marker=dict(size=18, color='#ffd700', symbol='x'),
                name=f'raíz ≈ {raiz:.4f}'
            ))
            fig.update_layout(
                title="Newton-Raphson Helicoidal",
                xaxis_title="x", yaxis_title="f(x)",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Optimización", "Newton",
                f"raíz≈{raiz:.6f}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre Newton-Raphson"):
            st.markdown("""
            El método de **Newton-Raphson helicoidal** converge cuadráticamente
            con factor φ₉^(k/324):

            $$x_{k+1} = x_k - \\frac{f(x_k)}{f'(x_k)} \\cdot \\phi_9^{k/324}$$
            """)

    # --------------------------------------------------------
    # 5. BISECCIÓN
    # --------------------------------------------------------
    elif tipo == "✂️ Bisección":
        st.markdown("### ✂️ Bisección Helicoidal")
        st.markdown("**Método:** divide el intervalo [a, b] a la mitad")

        funcs_bis = {
            "f(x) = x² - 4": lambda x: x ** 2 - 4,
            "f(x) = x³ - x - 2": lambda x: x ** 3 - x - 2,
            "f(x) = e^x - 3": lambda x: np.exp(x) - 3,
        }

        nombre_f = st.selectbox(
            "Función", list(funcs_bis.keys()), key="opt_bis_f"
        )

        col1, col2, col3 = st.columns(3)
        with col1:
            a = st.number_input("a", value=0.0, step=0.5, key="opt_bis_a")
        with col2:
            b = st.number_input("b", value=3.0, step=0.5, key="opt_bis_b")
        with col3:
            n_iter = st.slider("Iteraciones", 5, 200, MAX_ITER_9, key="opt_bis_nit")

        try:
            f = funcs_bis[nombre_f]
            raiz = biseccion_helicoidal(f, a, b, n_iter=n_iter)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Raíz", f"{raiz:.8f}")
            with col2:
                st.metric("f(raíz)", f"{f(raiz):.2e}")
            with col3:
                st.metric("Signos", f"f(a)={f(a):.3f}, f(b)={f(b):.3f}")

            xs = np.linspace(a - 0.5, b + 0.5, 400)
            ys = [f(x) for x in xs]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=xs, y=ys, mode='lines',
                line=dict(color='#4ecdc4', width=3), name='f(x)'
            ))
            fig.add_hline(y=0, line_dash="dash", line_color="#888")
            fig.add_vline(x=raiz, line_dash="dot", line_color="#ffd700")
            fig.add_trace(go.Scatter(
                x=[raiz], y=[0],
                mode='markers',
                marker=dict(size=18, color='#ffd700'),
                name=f'raíz ≈ {raiz:.4f}'
            ))
            fig.update_layout(
                title="Bisección Helicoidal",
                xaxis_title="x", yaxis_title="f(x)",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Optimización", "Bisección",
                f"raíz≈{raiz:.6f}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la bisección"):
            st.markdown("""
            El método de **bisección** requiere $f(a) \\cdot f(b) < 0$:

            $$c = \\frac{a + b}{2}$$

            Convergencia lineal con factor 1/2.
            """)

    # --------------------------------------------------------
    # 6. BÚSQUEDA TERNARIA
    # --------------------------------------------------------
    elif tipo == "🔺 Búsqueda ternaria":
        st.markdown("### 🔺 Búsqueda Ternaria Helicoidal")
        st.markdown("**División en tercios con T₉ = 1/3** (NO √5)")

        nombre_func = st.selectbox(
            "Función", list(FUNCIONES_TEST.keys()), key="opt_ter_func"
        )

        col1, col2, col3 = st.columns(3)
        with col1:
            a = st.number_input("a", value=-5.0, step=0.5, key="opt_ter_a")
        with col2:
            b = st.number_input("b", value=5.0, step=0.5, key="opt_ter_b")
        with col3:
            n_iter = st.slider("Iteraciones", 5, 200, MAX_ITER_9, key="opt_ter_nit")

        try:
            f, _ = FUNCIONES_TEST[nombre_func]
            f_escalar = lambda x: f(np.array([x, 0]))
            x_opt = busqueda_ternaria_helicoidal(f_escalar, a, b, n_iter=n_iter)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("x óptimo", f"{x_opt:.8f}")
            with col2:
                st.metric("f(x óptimo)", f"{f_escalar(x_opt):.8f}")
            with col3:
                st.metric("T₉", str(T9))

            xs = np.linspace(a, b, 400)
            ys = [f_escalar(x) for x in xs]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=xs, y=ys, mode='lines',
                line=dict(color='#4ecdc4', width=3), name='f(x)'
            ))
            fig.add_trace(go.Scatter(
                x=[x_opt], y=[f_escalar(x_opt)],
                mode='markers',
                marker=dict(size=18, color='#ffd700'),
                name=f'óptimo ≈ {x_opt:.4f}'
            ))
            fig.update_layout(
                title="Búsqueda Ternaria Helicoidal",
                xaxis_title="x", yaxis_title="f(x)",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Optimización", "Búsqueda ternaria",
                f"x*≈{x_opt:.6f}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la búsqueda ternaria"):
            st.markdown("""
            La **búsqueda ternaria** divide el intervalo en 3 partes usando
            **T₉ = 1/3** (constante del canon), NO √5:

            $$m_1 = a + \\frac{b - a}{3}, \\quad m_2 = b - \\frac{b - a}{3}$$

            Convergencia lineal con factor 2/3.
            """)

    # --------------------------------------------------------
    # 7. MULTIPLICADORES DE LAGRANGE
    # --------------------------------------------------------
    elif tipo == "⛓️ Multiplicadores de Lagrange":
        st.markdown("### ⛓️ Multiplicadores de Lagrange Helicoidal")
        st.markdown("**Problema:** minimizar $f(x)$ sujeto a $g(x) = 0$")

        st.info(
            "Usa f(x,y) = x² + 2y² con restricción g(x,y) = x + y - 1 = 0"
        )

        col1, col2, col3 = st.columns(3)
        with col1:
            x0 = st.number_input("x₀", value=2.0, step=0.5, key="opt_lag_x0")
        with col2:
            y0 = st.number_input("y₀", value=2.0, step=0.5, key="opt_lag_y0")
        with col3:
            lr = st.number_input(
                "lr", value=0.01, format="%.4f", key="opt_lag_lr"
            )

        n_iter = st.slider("Iteraciones", 100, 5000, 1000, step=100, key="opt_lag_nit")

        try:
            f = lambda x: float(x[0] ** 2 + 2 * x[1] ** 2)
            g = lambda x: float(x[0] + x[1] - 1)

            x_opt, lam = multiplicadores_lagrange_helicoidal(
                f, g, np.array([x0, y0]), lr=lr, n_iter=n_iter
            )

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("x óptimo", f"[{x_opt[0]:.6f}, {x_opt[1]:.6f}]")
            with col2:
                st.metric("λ (multiplicador)", f"{lam:.6f}")
            with col3:
                st.metric("g(x óptimo)", f"{g(x_opt):.2e}")

            st.metric("f(x óptimo)", f"{f(x_opt):.6f}")

            agregar_al_historial(
                "Optimización", "Lagrange",
                f"f*={f(x_opt):.4f}, λ={lam:.4f}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre los multiplicadores de Lagrange"):
            st.markdown("""
            El **lagrangiano** es:

            $$\\mathcal{L}(x, \\lambda) = f(x) + \\lambda \\cdot g(x)$$

            Actualización alternada:

            $$x \\leftarrow x - lr \\cdot (\\nabla f + \\lambda \\nabla g)$$
            $$\\lambda \\leftarrow \\lambda + lr \\cdot g(x)$$
            """)

    # --------------------------------------------------------
    # 8. BÚSQUEDA LINEAL
    # --------------------------------------------------------
    elif tipo == "📏 Búsqueda lineal (Armijo)":
        st.markdown("### 📏 Búsqueda Lineal con Condición de Armijo")
        st.markdown("**Criterio:** $f(x + t \\cdot d) \\leq f(x) + \\beta \\cdot t \\cdot \\nabla f \\cdot d$")

        nombre_func = st.selectbox(
            "Función", list(FUNCIONES_TEST.keys()), key="opt_lin_func"
        )

        col1, col2, col3 = st.columns(3)
        with col1:
            x0 = st.number_input("x₀", value=2.0, step=0.5, key="opt_lin_x0")
            y0 = st.number_input("y₀", value=2.0, step=0.5, key="opt_lin_y0")
        with col2:
            dx = st.number_input("Dirección dx", value=-1.0, step=0.1, key="opt_lin_dx")
            dy = st.number_input("Dirección dy", value=-1.0, step=0.1, key="opt_lin_dy")
        with col3:
            alpha = st.slider("α (reducción)", 0.1, 0.9, 0.5, step=0.05, key="opt_lin_a")
            beta = st.slider("β (Armijo)", 0.01, 0.5, 0.1, step=0.01, key="opt_lin_b")

        try:
            f, _ = FUNCIONES_TEST[nombre_func]
            x = np.array([x0, y0])
            d = np.array([dx, dy])

            t = busqueda_lineal_helicoidal(f, x, d, alpha=alpha, beta=beta)
            x_new = x + t * d

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Paso t", f"{t:.8f}")
            with col2:
                st.metric("f(x)", f"{f(x):.6f}")
            with col3:
                st.metric("f(x + t·d)", f"{f(x_new):.6f}")

            ts = np.linspace(0, 2, 200)
            valores = [f(x + ti * d) for ti in ts]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=ts, y=valores, mode='lines',
                line=dict(color='#4ecdc4', width=3),
                name='f(x + t·d)'
            ))
            fig.add_trace(go.Scatter(
                x=[t], y=[f(x_new)],
                mode='markers',
                marker=dict(size=18, color='#ffd700'),
                name=f't ≈ {t:.4f}'
            ))
            fig.update_layout(
                title="Búsqueda lineal a lo largo de d",
                xaxis_title="t", yaxis_title="f(x + t·d)",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Optimización", "Búsqueda lineal",
                f"t*={t:.6f}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la búsqueda lineal"):
            st.markdown("""
            La **condición de Armijo** asegura una reducción suficiente:

            $$f(x + t \\cdot d) \\leq f(x) + \\beta \\cdot t \\cdot \\nabla f(x) \\cdot d$$

            El paso se reduce geométricamente: $t \\leftarrow \\alpha \\cdot t$
            hasta satisfacer la condición.
            """)

    # --------------------------------------------------------
    # 9. OPTIMIZACIÓN GLOBAL
    # --------------------------------------------------------
    elif tipo == "🌐 Optimización global":
        st.markdown("### 🌐 Optimización Global por Búsqueda Aleatoria")
        st.markdown("**Método:** evalúa `n_puntos` aleatorios en el dominio")

        nombre_func = st.selectbox(
            "Función", list(FUNCIONES_TEST.keys()), key="opt_glb_func"
        )

        col1, col2, col3 = st.columns(3)
        with col1:
            min_x = st.number_input("x mín", value=-5.0, step=0.5, key="opt_glb_xmin")
            max_x = st.number_input("x máx", value=5.0, step=0.5, key="opt_glb_xmax")
        with col2:
            min_y = st.number_input("y mín", value=-5.0, step=0.5, key="opt_glb_ymin")
            max_y = st.number_input("y máx", value=5.0, step=0.5, key="opt_glb_ymax")
        with col3:
            n_puntos = st.slider("Puntos", 100, 5000, 500, step=100, key="opt_glb_n")
            semilla = st.number_input("Semilla", value=0, step=1, key="opt_glb_seed")

        try:
            f, _ = FUNCIONES_TEST[nombre_func]
            bounds = [(min_x, max_x), (min_y, max_y)]
            x_mejor, f_mejor = optimizacion_global_helicoidal(
                f, bounds, n_puntos=n_puntos, semilla=int(semilla)
            )

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("x mejor", f"[{x_mejor[0]:.6f}, {x_mejor[1]:.6f}]")
            with col2:
                st.metric("f mejor", f"{f_mejor:.8f}")
            with col3:
                st.metric("Puntos evaluados", n_puntos)

            # Mapa de calor aproximado
            nx = 60
            xs = np.linspace(min_x, max_x, nx)
            ys = np.linspace(min_y, max_y, nx)
            Z = np.array([[f(np.array([xi, yi])) for xi in xs] for yi in ys])

            fig = go.Figure()
            fig.add_trace(go.Contour(
                x=xs, y=ys, z=Z,
                colorscale='Viridis',
                contours=dict(showlabels=True),
            ))
            fig.add_trace(go.Scatter(
                x=[x_mejor[0]], y=[x_mejor[1]],
                mode='markers',
                marker=dict(size=18, color='#ffd700', symbol='x'),
                name='Óptimo global'
            ))
            fig.update_layout(
                title="Mapa de la función y óptimo global",
                xaxis_title="x", yaxis_title="y",
                height=500,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Optimización", "Global",
                f"f*={f_mejor:.6f}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la optimización global"):
            st.markdown("""
            La **búsqueda aleatoria** muestrea puntos uniformemente en el
            dominio:

            $$x_i \\sim U([a_1, b_1] \\times [a_2, b_2] \\times \\dots)$$

            Se queda con el $x_i$ que minimiza $f$. Es un método de
            fuerza bruta útil para funciones no convexas.
            """)

    # --------------------------------------------------------
    # 10. CLASIFICAR PUNTO CRÍTICO
    # --------------------------------------------------------
    else:
        st.markdown("### 🏔️ Clasificar Punto Crítico")
        st.markdown("**Método:** analiza los autovalores del Hessiano")

        nombre_func = st.selectbox(
            "Función", list(FUNCIONES_TEST.keys()), key="opt_crit_func"
        )

        col1, col2 = st.columns(2)
        with col1:
            x0 = st.number_input("x", value=0.0, step=0.5, key="opt_crit_x")
        with col2:
            y0 = st.number_input("y", value=0.0, step=0.5, key="opt_crit_y")

        h = st.number_input("Paso h", value=1e-4, format="%.6f", key="opt_crit_h")

        try:
            f, _ = FUNCIONES_TEST[nombre_func]
            x = np.array([x0, y0])
            clasificacion = punto_silla_helicoidal(f, x, h=h)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("f(x)", f"{f(x):.6f}")
            with col2:
                emoji = {"mínimo": "🟢", "máximo": "🔴", "silla": "🟡"}[clasificacion]
                st.metric("Clasificación", f"{emoji} {clasificacion}")

            agregar_al_historial(
                "Optimización", "Punto crítico",
                f"{clasificacion} en [{x0}, {y0}]"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la clasificación de puntos críticos"):
            st.markdown("""
            Se calcula el **Hessiano** numéricamente:

            $$H_{ij} = \\frac{f(x + h e_i + h e_j) - f(x + h e_i - h e_j) - f(x - h e_i + h e_j) + f(x - h e_i - h e_j)}{4h^2}$$

            Y se clasifica según los autovalores de $H$:

            | Autovalores | Clasificación |
            |-------------|---------------|
            | Todos > 0 | 🟢 Mínimo |
            | Todos < 0 | 🔴 Máximo |
            | Signos mixtos | 🟡 Silla |
            """)

    # --------------------------------------------------------
    # CONSTANTES DEL CANON
    # --------------------------------------------------------
    st.markdown("---")
    with st.expander("📚 Constantes de optimización del canon"):
        try:
            constantes = constantes_optimizacion()
            data = []
            for nombre, info in constantes.items():
                data.append({
                    "Constante": nombre,
                    "Valor": info["valor"],
                    "Descripción": info["descripcion"],
                })
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
        except Exception:
            st.markdown(f"""
            | Constante | Valor | Descripción |
            |-----------|-------|-------------|
            | LR₉ | {LR_9} | Tasa de aprendizaje |
            | MAX_ITER₉ | {MAX_ITER_9} | Iteraciones máximas |
            | TOL₉ | {TOL_9} | Tolerancia |
            | MOMENTUM₉ | {MOMENTUM_9} | Factor de momentum |
            | T₉ | {T9} | Constante temporal (ternaria) |
            | φ₉ | 16/9 | Razón áurea helicoidal |
            """)

    st.markdown("---")
    st.caption("🎯 Optimización — v2.3.0 — Canon NSils")