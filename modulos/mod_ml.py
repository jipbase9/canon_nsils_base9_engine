"""
Módulo Machine Learning Helicoidal (v2.4).
Regresión, clasificación, redes neuronales y clustering.
"""
import streamlit as st
import numpy as np
import plotly.graph_objects as go
import pandas as pd
import math

from base9 import (
    regresion_lineal_helicoidal,
    predecir_lineal,
    sigmoide,
    regresion_logistica_helicoidal,
    predecir_logistica,
    RedNeuronalHelicoidal,
    k_means_helicoidal,
    mse,
    precision,
    matriz_confusion,
    PHI9, E9,
)
from base9.machine_learning import (
    rmse,
    recall,
    f1_score,
    normalizar_datos,
    validacion_cruzada,
    constantes_ml,
    LR_9_ML, N_ITER_9, SEMILLA_9, E9_ML,
)
from .utils import agregar_al_historial


# ------------------------------------------------------------
# Helpers
# ------------------------------------------------------------
def parsear_X_y(texto_X, texto_y):
    """Convierte texto a matrices numpy con validación."""
    filas = [f.strip() for f in texto_X.strip().split("\n") if f.strip()]
    if not filas:
        raise ValueError("X está vacío")
    X = np.array([[float(v) for v in fila.split(",")] for fila in filas])
    y_vals = [v.strip() for v in texto_y.split(",") if v.strip()]
    if not y_vals:
        raise ValueError("y está vacío")
    y = np.array([float(v) for v in y_vals])

    if len(X) != len(y):
        raise ValueError(
            f"X tiene {len(X)} muestras, pero y tiene {len(y)}. "
            f"Deben coincidir."
        )
    return X, y


def render(tema_actual):
    st.markdown("## 🤖 Machine Learning Helicoidal")
    st.markdown("Regresión, clasificación, redes y clustering en Base 9.")
    st.caption(
        "⚠️ **Excepción canónica documentada:** en ML los pesos son floats "
        "por la naturaleza del descenso de gradiente. El canon se usa en el "
        "factor helicoidal φ₉^(k/324) y las constantes."
    )

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    tipo = st.selectbox(
        "Selecciona una operación",
        [
            "📈 Regresión lineal",
            "🔮 Predecir lineal",
            "🌀 Sigmoide",
            "🎯 Regresión logística",
            "🔮 Predecir logística",
            "🧠 Red neuronal",
            "🎨 K-means",
            "📊 MSE / RMSE",
            "✅ Precisión / Recall / F1",
            "🔲 Matriz de confusión",
        ],
        key="ml_tipo"
    )

    st.markdown("---")

    # --------------------------------------------------------
    # 1. REGRESIÓN LINEAL
    # --------------------------------------------------------
    if tipo == "📈 Regresión lineal":
        st.markdown("### 📈 Regresión Lineal Helicoidal")
        st.markdown("**Fórmula:** $\\hat{y} = Xw + b$ con factor $\\phi_9^{k/324}$")

        st.markdown("**X (una fila por muestra, valores separados por coma):**")
        texto_X = st.text_area(
            "Matriz X",
            "1\n2\n3\n4\n5",
            key="ml_rl_X", height=100
        )
        st.markdown("**y (vector objetivo):**")
        texto_y = st.text_input("Vector y", "2, 4, 6, 8, 10", key="ml_rl_y")

        col1, col2, col3 = st.columns(3)
        with col1:
            lr = st.number_input("Learning rate", value=float(LR_9_ML),
                                 format="%.4f", key="ml_rl_lr")
        with col2:
            n_iter = st.slider("Iteraciones", 10, 5000, 500, step=10, key="ml_rl_nit")
        with col3:
            st.metric("φ₉ factor", f"{float(PHI9):.6f}")

        try:
            X, y = parsear_X_y(texto_X, texto_y)
            w, b, hist = regresion_lineal_helicoidal(X, y, lr=lr, n_iter=n_iter)
            y_pred = predecir_lineal(X, w, b)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("w", f"[{', '.join(f'{v:.4f}' for v in w)}]")
            with col2:
                st.metric("b", f"{b:.4f}")
            with col3:
                st.metric("MSE final", f"{hist[-1]:.6f}")

            # Gráfico regresión (solo si X tiene 1 columna)
            if X.shape[1] == 1:
                x_plot = np.linspace(X.min(), X.max(), 100).reshape(-1, 1)
                y_plot = predecir_lineal(x_plot, w, b)

                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=X.flatten(), y=y,
                    mode='markers',
                    marker=dict(size=12, color='#4ecdc4'),
                    name='Datos reales'
                ))
                fig.add_trace(go.Scatter(
                    x=x_plot.flatten(), y=y_plot,
                    mode='lines',
                    line=dict(color='#ffd700', width=3),
                    name='Regresión'
                ))
                fig.update_layout(
                    title=f"Regresión Lineal (w={w[0]:.4f}, b={b:.4f})",
                    xaxis_title="x", yaxis_title="y",
                    height=450,
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color=color_texto),
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info(
                    f"ℹ️ X tiene {X.shape[1]} columnas. "
                    f"Gráfico disponible solo para 1 feature."
                )

            # Curva de pérdida
            fig2 = go.Figure()
            fig2.add_trace(go.Scatter(
                y=hist, mode='lines',
                line=dict(color='#ff6b6b', width=3),
                name='MSE'
            ))
            fig2.update_layout(
                title="Convergencia del MSE",
                xaxis_title="Iteración", yaxis_title="MSE",
                height=350,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig2, use_container_width=True)

            agregar_al_historial(
                "ML", "Regresión lineal",
                f"w={w}, b={b:.4f}, MSE={hist[-1]:.4f}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 2. PREDECIR LINEAL
    # --------------------------------------------------------
    elif tipo == "🔮 Predecir lineal":
        st.markdown("### 🔮 Predecir con Modelo Lineal")
        st.markdown("**Fórmula:** $\\hat{y} = Xw + b$")

        st.markdown("**X (una fila por muestra):**")
        texto_X = st.text_area("X", "1, 2\n3, 4\n5, 6", key="ml_pl_X", height=100)

        col1, col2 = st.columns(2)
        with col1:
            w_texto = st.text_input("Pesos w (coma)", "0.5, 0.3", key="ml_pl_w")
        with col2:
            b = st.number_input("Bias b", value=0.0, step=0.1, key="ml_pl_b")

        try:
            filas = [f.strip() for f in texto_X.strip().split("\n") if f.strip()]
            X = np.array([[float(v) for v in fila.split(",")] for fila in filas])
            w = np.array([float(v.strip()) for v in w_texto.split(",")])
            y_pred = predecir_lineal(X, w, b)

            data = [{"Muestra": i + 1, "Predicción": f"{v:.6f}"}
                    for i, v in enumerate(y_pred)]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            agregar_al_historial(
                "ML", "Predecir lineal",
                f"{len(y_pred)} predicciones"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 3. SIGMOIDE
    # --------------------------------------------------------
    elif tipo == "🌀 Sigmoide":
        st.markdown("### 🌀 Función Sigmoide Helicoidal")
        st.markdown("**Fórmula:** $\\sigma_9(z) = \\frac{1}{1 + e_9^{-z}}$ con $e_9 = 9$")

        col1, col2 = st.columns(2)
        with col1:
            z_min = st.number_input("z mínimo", value=-5.0, step=0.5, key="ml_sig_zmin")
        with col2:
            z_max = st.number_input("z máximo", value=5.0, step=0.5, key="ml_sig_zmax")

        z_eval = st.number_input("Evaluar en z", value=0.0, step=0.1, key="ml_sig_z")

        try:
            zs = np.linspace(z_min, z_max, 300)
            ys = sigmoide(zs)
            y_eval = float(sigmoide(z_eval))

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("σ₉(z)", f"{y_eval:.6f}")
            with col2:
                st.metric("e₉", f"{float(E9_ML):.4f}")
            with col3:
                st.metric("σ₉(0)", f"{float(sigmoide(0.0)):.6f}")

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=zs, y=ys, mode='lines',
                line=dict(color='#4ecdc4', width=3),
                name='σ₉(z)'
            ))
            fig.add_trace(go.Scatter(
                x=[z_eval], y=[y_eval],
                mode='markers',
                marker=dict(size=15, color='#ffd700'),
                name=f'z={z_eval}'
            ))
            fig.add_hline(y=0.5, line_dash="dash", line_color="#888")
            fig.update_layout(
                title="Sigmoide Helicoidal",
                xaxis_title="z", yaxis_title="σ₉(z)",
                height=450,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "ML", "Sigmoide",
                f"σ₉({z_eval})={y_eval:.4f}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 4. REGRESIÓN LOGÍSTICA
    # --------------------------------------------------------
    elif tipo == "🎯 Regresión logística":
        st.markdown("### 🎯 Regresión Logística Helicoidal")
        st.markdown("**Modelo:** $P(y=1|x) = \\sigma_9(Xw + b)$")

        st.markdown("**X (una fila por muestra):**")
        texto_X = st.text_area("X", "1, 2\n2, 1\n3, 3\n4, 3\n5, 5\n6, 4",
                               key="ml_log_X", height=100)
        st.markdown("**y (etiquetas 0/1):**")
        texto_y = st.text_input("y", "0, 0, 0, 1, 1, 1", key="ml_log_y")

        col1, col2 = st.columns(2)
        with col1:
            lr = st.number_input("Learning rate", value=float(LR_9_ML),
                                 format="%.4f", key="ml_log_lr")
        with col2:
            n_iter = st.slider("Iteraciones", 10, 5000, 1000, step=10,
                               key="ml_log_nit")

        try:
            X, y = parsear_X_y(texto_X, texto_y)
            w, b, hist = regresion_logistica_helicoidal(
                X, y, lr=lr, n_iter=n_iter
            )
            y_pred = predecir_logistica(X, w, b)
            acc = precision(y, y_pred)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("w", f"[{', '.join(f'{v:.4f}' for v in w)}]")
            with col2:
                st.metric("b", f"{b:.4f}")
            with col3:
                st.metric("Precisión", f"{acc:.4f}")

            # Frontera de decisión (si X tiene 2 columnas)
            if X.shape[1] == 2:
                x_min, x_max = X[:, 0].min() - 1, X[:, 0].max() + 1
                y_min, y_max = X[:, 1].min() - 1, X[:, 1].max() + 1
                xx, yy = np.meshgrid(
                    np.linspace(x_min, x_max, 100),
                    np.linspace(y_min, y_max, 100)
                )
                grid = np.c_[xx.ravel(), yy.ravel()]
                probs = sigmoide(grid @ w + b).reshape(xx.shape)

                fig = go.Figure()
                fig.add_trace(go.Contour(
                    x=np.linspace(x_min, x_max, 100),
                    y=np.linspace(y_min, y_max, 100),
                    z=probs,
                    colorscale='Viridis',
                    opacity=0.6,
                    showscale=False,
                ))
                colores = ['#ff6b6b' if yi == 0 else '#4ecdc4' for yi in y]
                fig.add_trace(go.Scatter(
                    x=X[:, 0], y=X[:, 1],
                    mode='markers',
                    marker=dict(size=14, color=colores,
                                line=dict(color='#fff', width=2)),
                    name='Datos'
                ))
                fig.update_layout(
                    title=f"Frontera de decisión (acc={acc:.4f})",
                    xaxis_title="x₁", yaxis_title="x₂",
                    height=500,
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color=color_texto),
                )
                st.plotly_chart(fig, use_container_width=True)

            # Curva de pérdida
            fig2 = go.Figure()
            fig2.add_trace(go.Scatter(
                y=hist, mode='lines',
                line=dict(color='#ffd700', width=3),
                name='Cross-entropy'
            ))
            fig2.update_layout(
                title="Convergencia (cross-entropy loss)",
                xaxis_title="Iteración", yaxis_title="Loss",
                height=350,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig2, use_container_width=True)

            agregar_al_historial(
                "ML", "Regresión logística",
                f"acc={acc:.4f}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 5. PREDECIR LOGÍSTICA
    # --------------------------------------------------------
    elif tipo == "🔮 Predecir logística":
        st.markdown("### 🔮 Predecir con Modelo Logístico")

        st.markdown("**X (una fila por muestra):**")
        texto_X = st.text_area("X", "1, 2\n3, 4\n5, 6", key="ml_plog_X", height=100)

        col1, col2 = st.columns(2)
        with col1:
            w_texto = st.text_input("Pesos w", "0.5, 0.3", key="ml_plog_w")
        with col2:
            b = st.number_input("Bias b", value=-2.0, step=0.1, key="ml_plog_b")

        try:
            filas = [f.strip() for f in texto_X.strip().split("\n") if f.strip()]
            X = np.array([[float(v) for v in fila.split(",")] for fila in filas])
            w = np.array([float(v.strip()) for v in w_texto.split(",")])
            y_pred = predecir_logistica(X, w, b)
            probs = sigmoide(X @ w + b)

            data = [{"Muestra": i + 1,
                     "P(y=1)": f"{probs[i]:.6f}",
                     "Predicción": int(y_pred[i])}
                    for i in range(len(y_pred))]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            agregar_al_historial(
                "ML", "Predecir logística",
                f"{len(y_pred)} predicciones"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 6. RED NEURONAL
    # --------------------------------------------------------
    elif tipo == "🧠 Red neuronal":
        st.markdown("### 🧠 Red Neuronal Helicoidal")
        st.markdown("**Arquitectura:** 1 capa oculta con activación `tanh`, salida `σ₉`")

        st.markdown("**X (una fila por muestra):**")
        texto_X = st.text_area("X", "0, 0\n0, 1\n1, 0\n1, 1",
                               key="ml_nn_X", height=100)
        st.markdown("**y (etiquetas 0/1):**")
        texto_y = st.text_input("y", "0, 1, 1, 0", key="ml_nn_y")

        col1, col2, col3 = st.columns(3)
        with col1:
            n_oculta = st.slider("Neuronas ocultas", 2, 16, 4, key="ml_nn_oc")
        with col2:
            lr = st.number_input("Learning rate", value=float(LR_9_ML),
                                 format="%.4f", key="ml_nn_lr")
        with col3:
            n_iter = st.slider("Iteraciones", 10, 5000, 1000, step=10,
                               key="ml_nn_nit")

        try:
            X, y = parsear_X_y(texto_X, texto_y)
            n_entrada = X.shape[1]
            n_salida = 1

            red = RedNeuronalHelicoidal(
                n_entrada, n_oculta, n_salida, semilla=SEMILLA_9
            )
            hist = red.entrenar(X, y, lr=lr, n_iter=n_iter)
            y_pred = red.predecir(X).flatten()
            acc = precision(y, y_pred)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Arquitectura",
                          f"{n_entrada} → {n_oculta} → {n_salida}")
            with col2:
                st.metric("Precisión", f"{acc:.4f}")
            with col3:
                st.metric("Loss final", f"{hist[-1]:.6f}")

            # Curva de pérdida
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                y=hist, mode='lines',
                line=dict(color='#4ecdc4', width=3),
                name='Loss'
            ))
            fig.update_layout(
                title="Convergencia de la red neuronal",
                xaxis_title="Iteración", yaxis_title="Loss",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            # Tabla de predicciones
            data = [{"Muestra": i + 1,
                     "y real": int(y[i]),
                     "y pred": int(y_pred[i]),
                     "¿Correcto?": "✅" if y[i] == y_pred[i] else "❌"}
                    for i in range(len(y))]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            agregar_al_historial(
                "ML", "Red neuronal",
                f"acc={acc:.4f}, {n_oculta} ocultas"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 7. K-MEANS (CON NORMALIZACIÓN)
    # --------------------------------------------------------
    elif tipo == "🎨 K-means":
        st.markdown("### 🎨 K-means Helicoidal")
        st.markdown("**Objetivo:** agrupar datos en k clusters")
        st.caption("⚠️ Los datos se normalizan automáticamente antes de agrupar.")

        st.markdown("**X (una fila por muestra, al menos 2 columnas):**")
        texto_X = st.text_area(
            "X",
            "1, 1\n1.5, 2\n3, 4\n5, 7\n3.5, 5\n4.5, 5\n3.5, 4.5",
            key="ml_km_X", height=150
        )

        col1, col2, col3 = st.columns(3)
        with col1:
            k = st.slider("Clusters k", 2, 6, 2, key="ml_km_k")
        with col2:
            n_iter = st.slider("Iteraciones", 10, 500, 100, step=10, key="ml_km_nit")
        with col3:
            semilla = st.number_input("Semilla", value=SEMILLA_9, step=1,
                                      key="ml_km_seed")

        try:
            filas = [f.strip() for f in texto_X.strip().split("\n") if f.strip()]
            X = np.array([[float(v) for v in fila.split(",")] for fila in filas])

            if X.shape[1] < 2:
                raise ValueError("X debe tener al menos 2 columnas")

            # Normalizar
            X_norm, media, std = normalizar_datos(X)

            centroides, etiquetas = k_means_helicoidal(
                X_norm, k=k, n_iter=n_iter, semilla=int(semilla)
            )

            # Desnormalizar centroides para mostrar en escala original
            centroides_orig = centroides * std + media

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Clusters", k)
            with col2:
                st.metric("Puntos", len(X))

            # Gráfico
            fig = go.Figure()
            palette = ['#ffd700', '#4ecdc4', '#a29bfe',
                       '#fd79a8', '#55efc4', '#fab1a0']

            for j in range(k):
                mask = etiquetas == j
                fig.add_trace(go.Scatter(
                    x=X[mask, 0], y=X[mask, 1],
                    mode='markers',
                    marker=dict(size=12, color=palette[j % len(palette)]),
                    name=f'Cluster {j}'
                ))

            fig.add_trace(go.Scatter(
                x=centroides_orig[:, 0], y=centroides_orig[:, 1],
                mode='markers',
                marker=dict(size=22, color='#ff6b6b', symbol='x',
                            line=dict(color='#fff', width=3)),
                name='Centroides'
            ))
            fig.update_layout(
                title=f"K-means con {k} clusters (normalizado)",
                xaxis_title="x₁", yaxis_title="x₂",
                height=500,
                yaxis=dict(scaleanchor="x", scaleratio=1),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            # Tabla centroides
            data = [{"Cluster": j,
                     "Centroide": str([round(v, 4) for v in centroides_orig[j]]),
                     "Tamaño": int(np.sum(etiquetas == j))}
                    for j in range(k)]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            agregar_al_historial(
                "ML", "K-means",
                f"k={k}, {len(X)} puntos (normalizado)"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 8. MSE / RMSE
    # --------------------------------------------------------
    elif tipo == "📊 MSE / RMSE":
        st.markdown("### 📊 Métricas de Regresión")
        st.markdown("**MSE:** $\\frac{1}{n}\\sum(y_i - \\hat{y}_i)^2$ | **RMSE:** $\\sqrt{\\text{MSE}}$")

        st.markdown("**y real:**")
        y_real_str = st.text_input("y real", "2, 4, 6, 8, 10", key="ml_mse_yr")
        st.markdown("**y predicho:**")
        y_pred_str = st.text_input("y pred", "2.1, 3.9, 6.2, 7.8, 10.1",
                                    key="ml_mse_yp")

        try:
            y_real = np.array([float(v.strip()) for v in y_real_str.split(",")])
            y_pred = np.array([float(v.strip()) for v in y_pred_str.split(",")])

            if len(y_real) != len(y_pred):
                raise ValueError("y real y y pred deben tener el mismo tamaño")

            m = mse(y_real, y_pred)
            r = rmse(y_real, y_pred)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("MSE", f"{m:.6f}")
            with col2:
                st.metric("RMSE", f"{r:.6f}")
            with col3:
                st.metric("Muestras", len(y_real))

            # Gráfico
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=list(range(len(y_real))), y=y_real,
                mode='lines+markers',
                line=dict(color='#4ecdc4', width=3),
                marker=dict(size=10),
                name='y real'
            ))
            fig.add_trace(go.Scatter(
                x=list(range(len(y_pred))), y=y_pred,
                mode='lines+markers',
                line=dict(color='#ffd700', width=3, dash='dash'),
                marker=dict(size=10),
                name='y pred'
            ))
            fig.update_layout(
                title=f"Comparación (MSE={m:.4f}, RMSE={r:.4f})",
                xaxis_title="Muestra", yaxis_title="y",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "ML", "MSE/RMSE",
                f"MSE={m:.4f}, RMSE={r:.4f}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 9. PRECISIÓN / RECALL / F1
    # --------------------------------------------------------
    elif tipo == "✅ Precisión / Recall / F1":
        st.markdown("### ✅ Métricas de Clasificación")

        st.markdown("**y real (0/1):**")
        y_real_str = st.text_input("y real", "1, 1, 0, 1, 0, 1, 0, 0",
                                    key="ml_pre_yr")
        st.markdown("**y predicho (0/1):**")
        y_pred_str = st.text_input("y pred", "1, 1, 0, 0, 0, 1, 1, 0",
                                    key="ml_pre_yp")

        try:
            y_real = np.array([int(v.strip()) for v in y_real_str.split(",")])
            y_pred = np.array([int(v.strip()) for v in y_pred_str.split(",")])

            if len(y_real) != len(y_pred):
                raise ValueError("y real y y pred deben tener el mismo tamaño")

            acc = precision(y_real, y_pred)
            rec = recall(y_real, y_pred)
            f1 = f1_score(y_real, y_pred)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Precisión (accuracy)", f"{acc:.4f}")
            with col2:
                st.metric("Recall", f"{rec:.4f}")
            with col3:
                st.metric("F1-score", f"{f1:.4f}")

            # Tabla de resultados
            data = [{"Muestra": i + 1, "y real": int(y_real[i]),
                     "y pred": int(y_pred[i]),
                     "¿Correcto?": "✅" if y_real[i] == y_pred[i] else "❌"}
                    for i in range(len(y_real))]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            agregar_al_historial(
                "ML", "Métricas clasif",
                f"acc={acc:.4f}, F1={f1:.4f}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 10. MATRIZ DE CONFUSIÓN
    # --------------------------------------------------------
    else:
        st.markdown("### 🔲 Matriz de Confusión")
        st.markdown("**Estructura:** TP, TN, FP, FN")

        st.markdown("**y real (0/1):**")
        y_real_str = st.text_input("y real", "1, 1, 0, 1, 0, 1, 0, 0",
                                    key="ml_conf_yr")
        st.markdown("**y predicho (0/1):**")
        y_pred_str = st.text_input("y pred", "1, 1, 0, 0, 0, 1, 1, 0",
                                    key="ml_conf_yp")

        try:
            y_real = np.array([int(v.strip()) for v in y_real_str.split(",")])
            y_pred = np.array([int(v.strip()) for v in y_pred_str.split(",")])

            if len(y_real) != len(y_pred):
                raise ValueError("y real y y pred deben tener el mismo tamaño")

            mc = matriz_confusion(y_real, y_pred)
            acc = precision(y_real, y_pred)

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("TP", mc["TP"])
            with col2:
                st.metric("TN", mc["TN"])
            with col3:
                st.metric("FP", mc["FP"])
            with col4:
                st.metric("FN", mc["FN"])

            # Heatmap
            z = [[mc["TN"], mc["FP"]], [mc["FN"], mc["TP"]]]
            fig = go.Figure(data=go.Heatmap(
                z=z,
                x=["Pred 0", "Pred 1"],
                y=["Real 0", "Real 1"],
                colorscale='Viridis',
                text=[[str(v) for v in fila] for fila in z],
                texttemplate="%{text}",
                textfont={"size": 24},
            ))
            fig.update_layout(
                title=f"Matriz de confusión (acc={acc:.4f})",
                height=450,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "ML", "Matriz confusión",
                f"TP={mc['TP']}, TN={mc['TN']}, FP={mc['FP']}, FN={mc['FN']}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # CONSTANTES DEL CANON
    # --------------------------------------------------------
    st.markdown("---")
    with st.expander("📚 Constantes de ML del canon"):
        try:
            constantes = constantes_ml()
            data = [{"Constante": k, "Valor": v["valor"],
                     "Descripción": v["descripcion"]}
                    for k, v in constantes.items()]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
        except Exception:
            st.markdown(f"""
            | Constante | Valor | Descripción |
            |-----------|-------|-------------|
            | LR₉ | {LR_9_ML} | Tasa de aprendizaje |
            | N_ITER₉ | {N_ITER_9} | Iteraciones |
            | SEMILLA₉ | {SEMILLA_9} | Semilla aleatoria |
            | e₉ | {E9_ML} | Constante exponencial |
            | φ₉ | 16/9 | Razón áurea helicoidal |
            """)

    st.markdown("---")
    st.caption("🤖 Machine Learning — v2.4.0 (Canónico) — Canon NSils")