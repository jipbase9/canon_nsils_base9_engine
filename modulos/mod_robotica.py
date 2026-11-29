"""
Módulo Robótica Helicoidal (v2.4 - Canónico).
Cinemática, dinámica, control y planificación en el canon Base 9.
"""
import streamlit as st
import numpy as np
import plotly.graph_objects as go
import pandas as pd
import math

# Canónico puro
from base9.robotica import (
    matriz_rotacion_helicoidal,
    transformacion_homogenea,
    cinematica_directa_2d,
    cinematica_directa_3d,
    matriz_dh_helicoidal,
    cinematica_inversa_2d_cuadrado,
    jacobiano_2d,
    determinante_jacobiano,
    es_singularidad,
    matriz_inercia_2d,
    terminos_coriolis_2d,
    terminos_gravitacionales_2d,
    PID_robot,
    interpolacion_lineal_helicoidal,
    trayectoria_espiral_canonica,
    resolucion_encoder,
    velocidad_motor_dc,
    fuerza_actuador_lineal,
    cinematica_diferencial,
    odometria,
    filtro_kalman_1d,
    constantes_robotica,
    THETA9_ROB, FACTOR_H9, G_9,
)

# Utilidades (math, numpy, scipy) para gráficos y LQR
from base9.robotica_utils import (
    cinematica_inversa_2d,
    ecuacion_dinamica,
    control_lqr,
    trayectoria_espiral,
    planificacion_trapezoidal,
)

from base9 import PHI9, PI9, THETA9, cos9, sin9
from .utils import agregar_al_historial


def render(tema_actual):
    st.markdown("## 🤖 Robótica Helicoidal")
    st.markdown("Cinemática, dinámica, control y planificación en Base 9.")
    st.caption("⚠️ Los resultados se muestran como fracciones exactas. Las gráficas son visualizaciones.")

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    tipo = st.selectbox(
        "Selecciona una operación",
        [
            "📐 Cinemática directa 2D",
            "🌐 Cinemática directa 3D",
            "🔄 Cinemática inversa 2D",
            "📊 Jacobiano y singularidades",
            "⚙️ Dinámica (M, C, G)",
            "🎛️ Control PID",
            "🎯 Control LQR",
            "📍 Interpolación y trayectorias",
            "📡 Sensores y actuadores",
            "🚗 Robot diferencial y odometría",
            "🎯 Filtro de Kalman 1D",
            "📚 Matriz DH helicoidal",
        ],
        key="rob_tipo"
    )

    st.markdown("---")

    # --------------------------------------------------------
    # 1. CINEMÁTICA DIRECTA 2D
    # --------------------------------------------------------
    if tipo == "📐 Cinemática directa 2D":
        st.markdown("### 📐 Cinemática Directa 2D")
        st.markdown("**Robot planar de 2 eslabones** con $\\cos_9$ y $\\sin_9$ del canon")

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            t1 = st.number_input("θ₁ (°)", value=36, step=36, key="rob_cd2_t1")
        with col2:
            t2 = st.number_input("θ₂ (°)", value=72, step=36, key="rob_cd2_t2")
        with col3:
            L1 = st.number_input("L₁", value=1.0, step=0.1, key="rob_cd2_L1")
        with col4:
            L2 = st.number_input("L₂", value=0.8, step=0.1, key="rob_cd2_L2")

        try:
            x, y = cinematica_directa_2d(t1, t2, L1, L2)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("x (exacto)", str(x))
            with col2:
                st.metric("y (exacto)", str(y))
            with col3:
                st.metric("r² (exacto)", str(x**2 + y**2))

            # Gráfica (visualización, usa float)
            t1_i = int(t1) % 324
            t12_i = (int(t1) + int(t2)) % 324
            x1 = float(L1) * float(cos9(t1_i))
            y1 = float(L1) * float(sin9(t1_i))
            x2 = x1 + float(L2) * float(cos9(t12_i))
            y2 = y1 + float(L2) * float(sin9(t12_i))

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=[0, x1, x2], y=[0, y1, y2],
                mode='lines+markers',
                line=dict(color='#ffd700', width=4),
                marker=dict(size=14, color='#4ecdc4', line=dict(color='#fff', width=2)),
                name='Brazo'
            ))
            fig.add_trace(go.Scatter(
                x=[x2], y=[y2],
                mode='markers',
                marker=dict(size=20, color='#ff6b6b', symbol='x'),
                name='Efector final'
            ))
            fig.add_hline(y=0, line_dash="dash", line_color="#888")
            fig.add_vline(x=0, line_dash="dash", line_color="#888")
            fig.update_layout(
                title=f"Cinemática directa (θ₁={t1}°, θ₂={t2}°)",
                xaxis_title="x", yaxis_title="y",
                height=550,
                yaxis=dict(scaleanchor="x", scaleratio=1),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Robótica", "Cinemática 2D", f"efector=({x}, {y})")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 2. CINEMÁTICA DIRECTA 3D
    # --------------------------------------------------------
    elif tipo == "🌐 Cinemática directa 3D":
        st.markdown("### 🌐 Cinemática Directa 3D")

        col1, col2, col3 = st.columns(3)
        with col1:
            t1 = st.number_input("θ₁ (°)", value=36, step=36, key="rob_cd3_t1")
            t2 = st.number_input("θ₂ (°)", value=72, step=36, key="rob_cd3_t2")
            t3 = st.number_input("θ₃ (°)", value=36, step=36, key="rob_cd3_t3")
        with col2:
            L1 = st.number_input("L₁", value=1.0, step=0.1, key="rob_cd3_L1")
            L2 = st.number_input("L₂", value=0.8, step=0.1, key="rob_cd3_L2")
        with col3:
            L3 = st.number_input("L₃", value=0.6, step=0.1, key="rob_cd3_L3")

        try:
            x, y, z = cinematica_directa_3d(t1, t2, t3, L1, L2, L3)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("x", str(x))
            with col2:
                st.metric("y", str(y))
            with col3:
                st.metric("z", str(z))

            # Gráfica 3D
            fig = go.Figure()
            fig.add_trace(go.Scatter3d(
                x=[0, float(x)], y=[0, float(y)], z=[0, float(z)],
                mode='lines+markers',
                line=dict(color='#ffd700', width=6),
                marker=dict(size=8, color='#4ecdc4'),
                name='Brazo'
            ))
            fig.add_trace(go.Scatter3d(
                x=[float(x)], y=[float(y)], z=[float(z)],
                mode='markers',
                marker=dict(size=12, color='#ff6b6b', symbol='x'),
                name='Efector'
            ))
            fig.update_layout(
                title="Cinemática directa 3D",
                scene=dict(
                    xaxis_title='X', yaxis_title='Y', zaxis_title='Z',
                    aspectmode='cube',
                    bgcolor='rgba(0,0,0,0)',
                ),
                height=600,
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Robótica", "Cinemática 3D", f"efector=({x}, {y}, {z})")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 3. CINEMÁTICA INVERSA 2D
    # --------------------------------------------------------
    elif tipo == "🔄 Cinemática inversa 2D":
        st.markdown("### 🔄 Cinemática Inversa 2D (reformulada)")
        st.markdown("**Devuelve cos(θ₂) y sin²(θ₂) (sin raíces)**")

        col1, col2 = st.columns(2)
        with col1:
            x = st.number_input("x", value=1, step=1, key="rob_ci_x")
            y = st.number_input("y", value=0, step=1, key="rob_ci_y")
        with col2:
            L1 = st.number_input("L₁", value=1.0, step=0.1, key="rob_ci_L1")
            L2 = st.number_input("L₂", value=0.8, step=0.1, key="rob_ci_L2")

        try:
            r = cinematica_inversa_2d_cuadrado(x, y, L1, L2)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("r²", str(r["r2"]))
            with col2:
                st.metric("cos(θ₂)", str(r["cos_theta2"]))
            with col3:
                st.metric("sin²(θ₂)", str(r["sin_theta2_cuadrado"]))

            agregar_al_historial("Robótica", "Cinemática inversa", f"cos θ₂ = {r['cos_theta2']}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 4. JACOBIANO Y SINGULARIDADES
    # --------------------------------------------------------
    elif tipo == "📊 Jacobiano y singularidades":
        st.markdown("### 📊 Jacobiano y Singularidades")

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            t1 = st.number_input("θ₁ (°)", value=36, step=36, key="rob_jac_t1")
        with col2:
            t2 = st.number_input("θ₂ (°)", value=72, step=36, key="rob_jac_t2")
        with col3:
            L1 = st.number_input("L₁", value=1.0, step=0.1, key="rob_jac_L1")
        with col4:
            L2 = st.number_input("L₂", value=0.8, step=0.1, key="rob_jac_L2")

        try:
            J = jacobiano_2d(t1, t2, L1, L2)
            det = determinante_jacobiano(J)
            sing = es_singularidad(J)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("det(J)", str(det))
            with col2:
                st.metric("¿Singular?", "⚠️ Sí" if sing else "✅ No")
            with col3:
                st.metric("Traza de J", str(J[0][0] + J[1][1]))

            # Mostrar matriz J como fracciones
            data = [
                {"Fila": 1, "Col 1": str(J[0][0]), "Col 2": str(J[0][1])},
                {"Fila": 2, "Col 1": str(J[1][0]), "Col 2": str(J[1][1])},
            ]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            agregar_al_historial("Robótica", "Jacobiano", f"det(J)={det}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 5. DINÁMICA
    # --------------------------------------------------------
    elif tipo == "⚙️ Dinámica (M, C, G)":
        st.markdown("### ⚙️ Dinámica del Robot")
        st.markdown("**Ecuación:** $M(q)\\ddot{q} + C(q,\\dot{q}) + G(q) = \\tau$")

        col1, col2, col3 = st.columns(3)
        with col1:
            m1 = st.number_input("m₁ (kg)", value=1.0, step=0.1, key="rob_din_m1")
            m2 = st.number_input("m₂ (kg)", value=1.0, step=0.1, key="rob_din_m2")
        with col2:
            L1 = st.number_input("L₁", value=1.0, step=0.1, key="rob_din_L1")
            L2 = st.number_input("L₂", value=0.8, step=0.1, key="rob_din_L2")
        with col3:
            t2 = st.number_input("θ₂ (°)", value=72, step=36, key="rob_din_t2")
            t1 = st.number_input("θ₁ (°)", value=36, step=36, key="rob_din_t1")

        col1, col2 = st.columns(2)
        with col1:
            dq1 = st.number_input("θ̇₁ (rad/s)", value=0.5, step=0.1, key="rob_din_dq1")
            dq2 = st.number_input("θ̇₂ (rad/s)", value=0.3, step=0.1, key="rob_din_dq2")
        with col2:
            tau1 = st.number_input("τ₁ (Nm)", value=10.0, step=1.0, key="rob_din_tau1")
            tau2 = st.number_input("τ₂ (Nm)", value=5.0, step=1.0, key="rob_din_tau2")

        try:
            M = matriz_inercia_2d(m1, m2, L1, L2, t2)
            C = terminos_coriolis_2d(m2, L1, L2, t2, dq1, dq2)
            G = terminos_gravitacionales_2d(m1, m2, L1, L2, t1, t2)

            st.markdown("**Matriz de inercia M (exacta):**")
            st.dataframe(pd.DataFrame(M, columns=["M11", "M12"], index=["M21", "M22"]), use_container_width=True)

            st.markdown("**Coriolis + centrífugo C (exacto):**")
            st.write([str(c) for c in C])

            st.markdown("**Gravitacional G (exacto):**")
            st.write([str(g) for g in G])

            # Aceleración (usa numpy para resolver)
            M_f = np.array(M, dtype=float)
            C_f = np.array(C, dtype=float)
            G_f = np.array(G, dtype=float)
            tau = np.array([tau1, tau2])
            qdd = ecuacion_dinamica(M_f, C_f, G_f, tau)

            st.metric("q̈ (aceleración)", f"[{qdd[0]:.4f}, {qdd[1]:.4f}]")
            st.caption("(Resuelto con numpy para la UI, no es un resultado canónico)")

            agregar_al_historial("Robótica", "Dinámica", f"q̈=[{qdd[0]:.2f}, {qdd[1]:.2f}]")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 6. CONTROL PID
    # --------------------------------------------------------
    elif tipo == "🎛️ Control PID":
        st.markdown("### 🎛️ Control PID de Robot")

        col1, col2, col3 = st.columns(3)
        with col1:
            Kp = st.number_input("Kp", value=2.0, step=0.1, key="rob_pid_Kp")
        with col2:
            Ki = st.number_input("Ki", value=0.5, step=0.1, key="rob_pid_Ki")
        with col3:
            Kd = st.number_input("Kd", value=0.1, step=0.01, key="rob_pid_Kd")

        col1, col2, col3 = st.columns(3)
        with col1:
            sp = st.number_input("Setpoint", value=1.0, step=0.1, key="rob_pid_sp")
        with col2:
            t_max = st.number_input("Tiempo máximo", value=5.0, step=0.5, key="rob_pid_tmax")
        with col3:
            dt = st.number_input("dt", value=0.01, step=0.001, key="rob_pid_dt")

        try:
            from fractions import Fraction
            pid = PID_robot(Fraction(int(Kp*100), 100),
                            Fraction(int(Ki*100), 100),
                            Fraction(int(Kd*100), 100))
            n = int(t_max / dt)
            ts = np.linspace(0, t_max, n)
            ys = np.zeros(n)

            dt_frac = Fraction(int(dt*1000), 1000)
            sp_frac = Fraction(int(sp*100), 100)

            for i in range(1, n):
                med = Fraction(int(ys[i-1]*100), 100)
                u = pid.calcular(sp_frac, med, dt_frac)
                ys[i] = ys[i-1] + float(dt) * (-ys[i-1] + float(u))

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("y final", f"{ys[-1]:.6f}")
            with col2:
                st.metric("Setpoint", sp)
            with col3:
                st.metric("Error final", f"{sp - ys[-1]:.6f}")

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=ts, y=ys, mode='lines',
                line=dict(color='#4ecdc4', width=3),
                name='y(t)'
            ))
            fig.add_hline(y=sp, line_dash="dash", line_color="#ffd700",
                          annotation_text=f"setpoint={sp}")
            fig.update_layout(
                title=f"Control PID (Kp={Kp}, Ki={Ki}, Kd={Kd})",
                xaxis_title="t", yaxis_title="y(t)",
                height=450,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Robótica", "PID", f"y_final={ys[-1]:.4f}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 7. CONTROL LQR
    # --------------------------------------------------------
    elif tipo == "🎯 Control LQR":
        st.markdown("### 🎯 Control LQR Helicoidal")
        st.markdown("**Objetivo:** minimizar $J = \\int (x^T Q x + u^T R u) dt$")

        st.markdown("**Matriz A (filas separadas por `;`):**")
        A_str = st.text_input("A", "0,1;-1,-1", key="rob_lqr_A")
        st.markdown("**Matriz B (filas separadas por `;`):**")
        B_str = st.text_input("B", "0;1", key="rob_lqr_B")
        st.markdown("**Matriz Q (filas separadas por `;`):**")
        Q_str = st.text_input("Q", "1,0;0,1", key="rob_lqr_Q")
        st.markdown("**Matriz R:**")
        R_str = st.text_input("R", "1", key="rob_lqr_R")

        try:
            A = np.array([[float(v) for v in fila.split(",")] for fila in A_str.split(";")])
            B = np.array([[float(v) for v in fila.split(",")] for fila in B_str.split(";")])
            Q = np.array([[float(v) for v in fila.split(",")] for fila in Q_str.split(";")])
            R = np.array([[float(v) for v in fila.split(",")] for fila in R_str.split(";")])

            K = control_lqr(A, B, Q, R)

            st.markdown("**Ganancia K:**")
            st.dataframe(pd.DataFrame(K), use_container_width=True, hide_index=True)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Forma K", f"{K.shape}")
            with col2:
                st.metric("||K||", f"{np.linalg.norm(K):.4f}")

            agregar_al_historial("Robótica", "LQR", f"||K||={np.linalg.norm(K):.4f}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 8. INTERPOLACIÓN Y TRAYECTORIAS
    # --------------------------------------------------------
    elif tipo == "📍 Interpolación y trayectorias":
        st.markdown("### 📍 Interpolación y Trayectorias")

        modo = st.selectbox(
            "Tipo",
            ["Interpolación lineal", "Trayectoria espiral", "Planificación trapezoidal"],
            key="rob_traj_modo"
        )

        if modo == "Interpolación lineal":
            col1, col2, col3 = st.columns(3)
            with col1:
                q0 = st.number_input("q₀", value=0, step=1, key="rob_traj_q0")
                qf = st.number_input("q_f", value=10, step=1, key="rob_traj_qf")
            with col2:
                T = st.number_input("T (s)", value=10, step=1, key="rob_traj_T")

            try:
                # Tabla de fracciones exactas
                pasos = []
                for k in range(T + 1):
                    q = interpolacion_lineal_helicoidal(q0, qf, k, T)
                    pasos.append({"k": k, "q(k)": str(q)})
                st.dataframe(pd.DataFrame(pasos), use_container_width=True, hide_index=True)

                # Gráfica (solo visualización)
                ts = np.linspace(0, T, 100)
                qs = [float(interpolacion_lineal_helicoidal(q0, qf, int(t), int(T))) for t in ts]

                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=ts, y=qs, mode='lines',
                    line=dict(color='#4ecdc4', width=3),
                    name='q(t)'
                ))
                fig.update_layout(
                    title="Interpolación lineal helicoidal",
                    xaxis_title="t", yaxis_title="q(t)",
                    height=450,
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color=color_texto),
                )
                st.plotly_chart(fig, use_container_width=True)

                agregar_al_historial("Robótica", "Interpolación", f"q0={q0}, qf={qf}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        elif modo == "Trayectoria espiral":
            col1, col2 = st.columns(2)
            with col1:
                r0 = st.number_input("r₀", value=1, step=1, key="rob_traj_r0")
                n = st.slider("Puntos", 50, 1000, 324, key="rob_traj_n")
            with col2:
                theta_max = st.number_input("θ máx (°)", value=324, step=36, key="rob_traj_thmax")

            try:
                # Tabla de fracciones exactas (motor canónico)
                pasos = trayectoria_espiral_canonica(r0, n)
                data = [{"k": k, "r": str(r), "θ (°)": str(theta)} for k, (r, theta) in enumerate(pasos)]
                st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

                # Gráfica de la espiral (visualización)
                rs_np, thetas_np = trayectoria_espiral(float(r0), float(theta_max), n)
                xs = rs_np * np.cos(np.radians(thetas_np))
                ys = rs_np * np.sin(np.radians(thetas_np))

                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=xs, y=ys, mode='lines',
                    line=dict(color='#ffd700', width=3),
                    name='Espiral'
                ))
                fig.update_layout(
                    title=f"Trayectoria espiral (r₀={r0})",
                    xaxis_title="x", yaxis_title="y",
                    height=550,
                    yaxis=dict(scaleanchor="x", scaleratio=1),
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color=color_texto),
                )
                st.plotly_chart(fig, use_container_width=True)

                agregar_al_historial("Robótica", "Espiral", f"r0={r0}, n={n}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        else:
            col1, col2 = st.columns(2)
            with col1:
                q0 = st.number_input("q₀", value=0, step=1, key="rob_trap_q0")
                qf = st.number_input("q_f", value=10, step=1, key="rob_trap_qf")
            with col2:
                v_max = st.number_input("v_max", value=5, step=1, key="rob_trap_v")
                a_max = st.number_input("a_max", value=10, step=1, key="rob_trap_a")

            try:
                T_total = planificacion_trapezoidal(float(q0), float(qf), float(v_max), float(a_max), T=10.0)
                st.metric("Tiempo total", f"{T_total:.4f} s")
                st.metric("Distancia", f"{abs(qf - q0):.4f}")

                agregar_al_historial("Robótica", "Trapezoidal", f"T_total={T_total:.4f}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 9. SENSORES Y ACTUADORES
    # --------------------------------------------------------
    elif tipo == "📡 Sensores y actuadores":
        st.markdown("### 📡 Sensores y Actuadores")

        modo = st.selectbox(
            "Componente",
            ["Encoder", "Motor DC", "Actuador lineal"],
            key="rob_sens_modo"
        )

        if modo == "Encoder":
            st.markdown("**Fórmula:** $\\Delta\\theta = 324° / 9^n$")
            n_bits = st.slider("Dígitos nonarios", 1, 10, 3, key="rob_sens_nbits")
            try:
                res = resolucion_encoder(n_bits)
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Resolución (exacta)", str(res))
                with col2:
                    st.metric("Cuentas", f"{9**n_bits}")
                agregar_al_historial("Robótica", "Encoder", f"res={res}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        elif modo == "Motor DC":
            st.markdown("**Fórmula:** $\\omega = (V - RI)/K_e$")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                V = st.number_input("V (V)", value=12, step=1, key="rob_sens_V")
            with col2:
                I = st.number_input("I (A)", value=1, step=1, key="rob_sens_I")
            with col3:
                R = st.number_input("R (Ω)", value=1, step=1, key="rob_sens_R")
            with col4:
                Ke = st.number_input("K_e", value=1, step=1, key="rob_sens_Ke")
            try:
                w = velocidad_motor_dc(V, I, R, Ke)
                st.metric("ω (exacta)", str(w))
                agregar_al_historial("Robótica", "Motor DC", f"ω={w}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        else:
            st.markdown("**Fórmula:** $F = P \\cdot A$")
            col1, col2 = st.columns(2)
            with col1:
                P = st.number_input("P (Pa)", value=1, step=1, key="rob_sens_P")
            with col2:
                A = st.number_input("A (m²)", value=1, step=1, key="rob_sens_A")
            try:
                F = fuerza_actuador_lineal(P, A)
                st.metric("F (exacta)", str(F))
                agregar_al_historial("Robótica", "Actuador", f"F={F}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 10. ROBOT DIFERENCIAL Y ODOMETRÍA
    # --------------------------------------------------------
    elif tipo == "🚗 Robot diferencial y odometría":
        st.markdown("### 🚗 Robot Diferencial y Odometría")

        modo = st.selectbox("Cálculo", ["Cinemática diferencial", "Odometría"],
                             key="rob_dif_modo")

        if modo == "Cinemática diferencial":
            st.markdown("**Fórmulas:** $v = (v_L + v_R)/2$ | $\\omega = (v_R - v_L)/L$")
            col1, col2, col3 = st.columns(3)
            with col1:
                vL = st.number_input("v_L (m/s)", value=1, step=1, key="rob_dif_vL")
            with col2:
                vR = st.number_input("v_R (m/s)", value=3, step=1, key="rob_dif_vR")
            with col3:
                L = st.number_input("L (m)", value=2, step=1, key="rob_dif_L")
            try:
                v, omega = cinematica_diferencial(vL, vR, L)
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("v lineal (exacta)", str(v))
                with col2:
                    st.metric("ω angular (exacta)", str(omega))
                agregar_al_historial("Robótica", "Diferencial", f"v={v}, ω={omega}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        else:
            st.markdown("**Actualiza la posición con $x, y, \\theta$**")
            col1, col2, col3 = st.columns(3)
            with col1:
                x = st.number_input("x", value=0, step=1, key="rob_odo_x")
                y = st.number_input("y", value=0, step=1, key="rob_odo_y")
            with col2:
                theta = st.number_input("θ (°)", value=0, step=36, key="rob_odo_theta")
                v = st.number_input("v (m/s)", value=1, step=1, key="rob_odo_v")
            with col3:
                omega = st.number_input("ω (rad/s)", value=0, step=1, key="rob_odo_w")
                dt = st.number_input("dt (s)", value=1, step=1, key="rob_odo_dt")

            try:
                x_new, y_new, theta_new = odometria(x, y, int(theta), v, omega, int(dt))
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("x_new (exacto)", str(x_new))
                with col2:
                    st.metric("y_new (exacto)", str(y_new))
                with col3:
                    st.metric("θ_new", str(theta_new))
                agregar_al_historial("Robótica", "Odometría", f"x={x_new}, y={y_new}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 11. FILTRO DE KALMAN
    # --------------------------------------------------------
    elif tipo == "🎯 Filtro de Kalman 1D":
        st.markdown("### 🎯 Filtro de Kalman 1D")

        col1, col2, col3 = st.columns(3)
        with col1:
            x = st.number_input("x (estado)", value=0, step=1, key="rob_kal_x")
            P = st.number_input("P (covarianza)", value=1, step=1, key="rob_kal_P")
        with col2:
            z = st.number_input("z (medición)", value=1, step=1, key="rob_kal_z")
            A = st.number_input("A", value=1, step=1, key="rob_kal_A")
        with col3:
            H = st.number_input("H", value=1, step=1, key="rob_kal_H")
            Q = st.number_input("Q (ruido proceso)", value=0, step=1, key="rob_kal_Q")
            R = st.number_input("R (ruido medición)", value=1, step=1, key="rob_kal_R")

        try:
            from fractions import Fraction
            x_new, P_new = filtro_kalman_1d(
                Fraction(x), Fraction(P), Fraction(z),
                Fraction(A), Fraction(H), Fraction(Q), Fraction(R)
            )
            col1, col2 = st.columns(2)
            with col1:
                st.metric("x_new (exacto)", str(x_new))
            with col2:
                st.metric("P_new (exacto)", str(P_new))
            agregar_al_historial("Robótica", "Kalman", f"x={x_new}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 12. MATRIZ DH
    # --------------------------------------------------------
    else:
        st.markdown("### 📚 Matriz Denavit-Hartenberg Helicoidal")
        st.markdown("**Usa $\\cos_9$ y $\\sin_9$ del canon**")

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            a = st.number_input("a", value=1, step=1, key="rob_dh_a")
        with col2:
            alpha = st.number_input("α (°)", value=0, step=36, key="rob_dh_alpha")
        with col3:
            d = st.number_input("d", value=0, step=1, key="rob_dh_d")
        with col4:
            theta = st.number_input("θ (°)", value=36, step=36, key="rob_dh_theta")

        try:
            T = matriz_dh_helicoidal(a, alpha, d, theta)
            st.markdown("**Matriz DH (4×4) exacta:**")
            st.dataframe(pd.DataFrame(T), use_container_width=True, hide_index=True)

            # Determinante y traza exactos
            det_T = (T[0][0]*T[1][1]*T[2][2] - T[0][0]*T[1][2]*T[2][1]
                     - T[0][1]*T[1][0]*T[2][2] + T[0][1]*T[1][2]*T[2][0]
                     + T[0][2]*T[1][0]*T[2][1] - T[0][2]*T[1][1]*T[2][0])
            traza_T = T[0][0] + T[1][1] + T[2][2] + T[3][3]

            col1, col2 = st.columns(2)
            with col1:
                st.metric("det(T) (exacto)", str(det_T))
            with col2:
                st.metric("Traza (exacta)", str(traza_T))

            agregar_al_historial("Robótica", "Matriz DH", f"a={a}, α={alpha}°, d={d}, θ={theta}°")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # CONSTANTES DEL CANON
    # --------------------------------------------------------
    st.markdown("---")
    with st.expander("📚 Constantes de robótica del canon"):
        try:
            constantes = constantes_robotica()
            data = [{"Constante": k, "Valor": v["valor"],
                     "Descripción": v["descripcion"]}
                    for k, v in constantes.items()]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
        except Exception:
            st.markdown(f"""
            | Constante | Valor | Descripción |
            |-----------|-------|-------------|
            | Θ₉ | {THETA9_ROB}° | Ángulo pleno |
            | Factor H₉ | {FACTOR_H9} | Factor helicoidal |
            | G₉ | {G_9} | Gravedad helicoidal |
            | φ₉ | 16/9 | Razón áurea |
            | π₉ | 256/81 | π helicoidal |
            """)

    st.markdown("---")
    st.caption("🤖 Robótica — v2.4.0 (Canónico) — Canon NSils")