# -*- coding: utf-8 -*-
"""
Módulo Control Automático Helicoidal (v2.6 - Canónico).
Laplace, funciones de transferencia, PID, estabilidad y respuesta.
"""
import streamlit as st
import numpy as np
import plotly.graph_objects as go
import pandas as pd
from fractions import Fraction

from base9.control_automatico import (
    laplace_escalon,
    laplace_exponencial,
    laplace_seno,
    laplace_coseno,
    laplace_retardo,
    SistemaControl,
    sistema_primer_orden,
    sistema_segundo_orden,
    sistema_integrador,
    PID,
    criterio_routh_hurwitz,
    margen_ganancia,
    estabilidad_helicoidal,
    respuesta_escalon,
    tiempo_establecimiento,
    sobreimpulso,
    error_estado_estacionario,
    constantes_control,
    E9_CTRL,
    T_ESTAB_9,
    TOL_9_CTRL,
    PHI9,
    PI9,
)
from base9.constantes import THETA9, U9
from .utils import agregar_al_historial


# ============================================================
# HELPER: conversion Fraction -> float (SOLO para UI)
# ============================================================

def _a_float(x):
    """Convierte Fraction/Decimal a float SOLO para mostrar/graficar."""
    try:
        return float(x)
    except (TypeError, ValueError):
        return x


def _parse_fraction(texto):
    """Convierte '3/4' o '2' en Fraction. Rechaza decimales."""
    texto = texto.strip()
    if not texto:
        return Fraction(0)
    if "." in texto:
        raise ValueError(
            f"❌ El canon NO acepta decimales: '{texto}'."
        )
    if "/" in texto:
        num, den = texto.split("/", 1)
        return Fraction(int(num.strip()), int(den.strip()))
    return Fraction(int(texto))


# ============================================================
# RENDER
# ============================================================

def render(tema_actual):
    st.markdown("## 🎛️ Control Automático Helicoidal")
    st.markdown("Laplace, PID, estabilidad y respuesta en el canon Base 9.")
    st.caption("**Nota canónica:** los cálculos usan Fraction. La UI convierte a float solo para graficar.")

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    tipo = st.selectbox(
        "Selecciona una operación",
        [
            "Transformada de Laplace",
            "Sistema de primer orden",
            "Sistema de segundo orden",
            "Sistema integrador",
            "Sistema con retardo",
            "Simulación PID",
            "Estabilidad (Routh-Hurwitz)",
            "Respuesta al escalón",
            "Métricas de respuesta",
        ],
        key="ctrl_tipo",
    )

    st.markdown("---")

    # --------------------------------------------------------
    # 1. TRANSFORMADA DE LAPLACE
    # --------------------------------------------------------
    if tipo == "Transformada de Laplace":
        st.markdown("### Transformada de Laplace Helicoidal")
        st.markdown(r"**Fórmula:** $F(s) = \int_0^{\infty} f(t) e_9^{-st/9} dt$")

        funcion = st.selectbox(
            "Función",
            ["Escalón (1)", "Exponencial e^(-at)", "Seno (omega)", "Coseno (omega)"],
            key="ctrl_lap_func",
        )

        s = st.text_input("Parámetro s", "1", key="ctrl_lap_s")

        try:
            s_f = _parse_fraction(s)

            if funcion == "Escalón (1)":
                F = laplace_escalon(s_f)
                formula = "1/s"
            elif funcion == "Exponencial e^(-at)":
                a = st.text_input("a", "1", key="ctrl_lap_a")
                F = laplace_exponencial(s_f, _parse_fraction(a))
                formula = f"1/(s + {_parse_fraction(a)})"
            elif funcion == "Seno (omega)":
                omega = st.text_input("omega", "1", key="ctrl_lap_w1")
                F = laplace_seno(s_f, _parse_fraction(omega))
                formula = "omega/(s^2 + omega^2)"
            else:
                omega = st.text_input("omega", "1", key="ctrl_lap_w2")
                F = laplace_coseno(s_f, _parse_fraction(omega))
                formula = "s/(s^2 + omega^2)"

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Función", funcion)
            with col2:
                st.metric("Fórmula", formula)
            with col3:
                st.metric("F(s) (exacto)", str(F))

            # Gráfico F(s) vs s (visualización)
            ss = np.linspace(0.1, 10, 200)
            if funcion == "Escalón (1)":
                Fs = [laplace_escalon(si) for si in ss]
            elif funcion == "Exponencial e^(-at)":
                Fs = [laplace_exponencial(si, _parse_fraction(a)) for si in ss]
            elif funcion == "Seno (omega)":
                Fs = [laplace_seno(si, _parse_fraction(omega)) for si in ss]
            else:
                Fs = [laplace_coseno(si, _parse_fraction(omega)) for si in ss]

            Fs_float = [_a_float(f) for f in Fs]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=ss, y=Fs_float, mode='lines',
                line=dict(color='#ffd700', width=3),
                name='F(s)',
            ))
            fig.add_trace(go.Scatter(
                x=[_a_float(s_f)], y=[_a_float(F)],
                mode='markers',
                marker=dict(size=15, color='#4ecdc4'),
                name=f's={s_f}',
            ))
            fig.update_layout(
                title=f"Transformada de Laplace: {formula}",
                xaxis_title="s", yaxis_title="F(s)",
                height=450,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Control", "Laplace", f"F({s_f})={F}")
        except Exception as e:
            st.error(f"Error: {e}")

    # --------------------------------------------------------
    # 2. SISTEMA DE PRIMER ORDEN
    # --------------------------------------------------------
    elif tipo == "Sistema de primer orden":
        st.markdown("### Sistema de Primer Orden")
        st.markdown(r"**Función:** $G(s) = \frac{K}{\tau s + 1}$")

        col1, col2 = st.columns(2)
        with col1:
            K = st.text_input("Ganancia K", "1", key="ctrl_p1_K")
        with col2:
            tau = st.text_input("Constante de tiempo tau", "1", key="ctrl_p1_tau")

        try:
            K_f = _parse_fraction(K)
            tau_f = _parse_fraction(tau)
            G = sistema_primer_orden(K_f, tau_f)
            polos = G.polos_reales()
            ganancia_dc = G.ganancia_dc()

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Ganancia DC", str(ganancia_dc))
            with col2:
                st.metric("Polos", str([str(p) for p in polos]) if polos else "None")
            with col3:
                st.metric("Estable", "✅ Sí" if estabilidad_helicoidal(G) else "❌ No")

            # Respuesta al escalón (tabla exacta)
            resultados = respuesta_escalon(G, n_pasos=20)
            data = [{"k": i, "t (°)": str(t), "y(t)": str(y)}
                    for i, (t, y) in enumerate(resultados)]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            # Gráfica (visualización con floats)
            t_float = [_a_float(t) for t, y in resultados]
            y_float = [_a_float(y) for t, y in resultados]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=t_float, y=y_float, mode='lines+markers',
                line=dict(color='#4ecdc4', width=3),
                marker=dict(size=8),
                name='y(t)',
            ))
            fig.add_hline(y=_a_float(K_f), line_dash="dash", line_color="#ffd700",
                          annotation_text=f"K={K_f}")
            fig.update_layout(
                title=f"Respuesta al escalón (K={K_f}, tau={tau_f})",
                xaxis_title="t", yaxis_title="y(t)",
                height=450,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Control", "Primer orden", f"K={K_f}, tau={tau_f}")
        except Exception as e:
            st.error(f"Error: {e}")

    # --------------------------------------------------------
    # 3. SISTEMA DE SEGUNDO ORDEN
    # --------------------------------------------------------
    elif tipo == "Sistema de segundo orden":
        st.markdown("### Sistema de Segundo Orden")
        st.markdown(r"**Función:** $G(s) = \frac{K\omega_n^2}{s^2 + 2\zeta\omega_n s + \omega_n^2}$")

        col1, col2, col3 = st.columns(3)
        with col1:
            K = st.text_input("K", "1", key="ctrl_p2_K")
        with col2:
            wn = st.text_input("omega_n", "1", key="ctrl_p2_wn")
        with col3:
            zeta = st.text_input("zeta", "1/2", key="ctrl_p2_zeta")

        try:
            K_f = _parse_fraction(K)
            wn_f = _parse_fraction(wn)
            zeta_f = _parse_fraction(zeta)
            G = sistema_segundo_orden(K_f, wn_f, zeta_f)
            polos = G.polos_reales()

            col1, col2 = st.columns(2)
            with col1:
                polos_str = str([str(p) for p in polos]) if polos else "Complejos"
                st.metric("Polos reales", polos_str)
            with col2:
                st.metric("Estable", "✅ Sí" if estabilidad_helicoidal(G) else "❌ No")

            # Respuesta (tabla exacta)
            resultados = respuesta_escalon(G, n_pasos=30)
            data = [{"k": i, "t (°)": str(t), "y(t)": str(y)}
                    for i, (t, y) in enumerate(resultados)]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            # Gráfica (visualización con floats)
            t_float = [_a_float(t) for t, y in resultados]
            y_float = [_a_float(y) for t, y in resultados]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=t_float, y=y_float, mode='lines+markers',
                line=dict(color='#4ecdc4', width=3),
                marker=dict(size=8),
                name='y(t)',
            ))
            fig.add_hline(y=_a_float(K_f), line_dash="dash", line_color="#ffd700",
                          annotation_text=f"valor final ~ {K_f}")
            fig.update_layout(
                title=f"Respuesta al escalón (omega_n={wn_f}, zeta={zeta_f})",
                xaxis_title="t", yaxis_title="y(t)",
                height=450,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Control", "Segundo orden", f"wn={wn_f}, zeta={zeta_f}")
        except Exception as e:
            st.error(f"Error: {e}")

    # --------------------------------------------------------
    # 4. INTEGRADOR
    # --------------------------------------------------------
    elif tipo == "Sistema integrador":
        st.markdown("### Sistema Integrador")
        st.markdown(r"**Función:** $G(s) = K/s$")

        K = st.text_input("Ganancia K", "1", key="ctrl_int_K")

        try:
            K_f = _parse_fraction(K)
            G = sistema_integrador(K_f)
            polos = G.polos_reales()
            g_dc = G.ganancia_dc()

            col1, col2, col3 = st.columns(3)
            with col1:
                if g_dc is None:
                    st.metric("Ganancia DC", "∞ (polo en 0)")
                else:
                    st.metric("Ganancia DC", str(g_dc))
            with col2:
                st.metric("Polos", str([str(p) for p in polos]) if polos else "None")
            with col3:
                st.metric("Tipo", "Integrador")

            # Respuesta (tabla exacta)
            resultados = respuesta_escalon(G, n_pasos=20)
            data = [{"k": i, "t (°)": str(t), "y(t)": str(y)}
                    for i, (t, y) in enumerate(resultados)]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            agregar_al_historial("Control", "Integrador", f"K={K_f}")
        except Exception as e:
            st.error(f"Error: {e}")

    # --------------------------------------------------------
    # 5. RETARDO
    # --------------------------------------------------------
    elif tipo == "Sistema con retardo":
        st.markdown("### Sistema con Retardo")
        st.markdown(r"**Función:** $G(s) = e_9^{-\tau s/9}$")
        st.caption("NOTA: el exponente -tau*s/9 debe ser entero.")

        col1, col2 = st.columns(2)
        with col1:
            s = st.text_input("s", "1", key="ctrl_ret_s")
            tau = st.text_input("Retardo tau (múltiplo de 9)", "9", key="ctrl_ret_tau")
        with col2:
            st.metric("e_9", f"{_a_float(E9_CTRL):.4f}")
            st.caption(f"-tau*s/9 = {-_a_float(_parse_fraction(tau)) * _a_float(_parse_fraction(s)) / 9:.4f}")

        try:
            s_f = _parse_fraction(s)
            tau_f = _parse_fraction(tau)
            val = laplace_retardo(s_f, tau_f)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("G(s) (exacto)", str(val))
            with col2:
                st.metric("tau", str(tau_f))

            # Curva G vs tau (visualización)
            taus = [9 * i for i in range(1, 11)]
            vals = []
            for ti in taus:
                try:
                    vals.append(_a_float(laplace_retardo(s_f, Fraction(ti))))
                except Exception:
                    vals.append(None)

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=taus, y=vals, mode='lines+markers',
                line=dict(color='#4ecdc4', width=3),
                marker=dict(size=8),
                name=f'G({s_f}, tau)',
            ))
            fig.update_layout(
                title=f"Retardo e_9^(-tau*s/9) para s={s_f}",
                xaxis_title="tau", yaxis_title="G",
                height=450,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Control", "Retardo", f"tau={tau_f}, G={val}")
        except Exception as e:
            st.error(f"Error: {e}")

    # --------------------------------------------------------
    # 6. PID
    # --------------------------------------------------------
    elif tipo == "Simulación PID":
        st.markdown("### Simulación PID Helicoidal")
        st.markdown(r"**Fórmula:** $u(t) = (K_p e + K_i \int e\,dt + K_d \frac{de}{dt}) \cdot \varphi_9^{dt/36}$")

        col1, col2, col3 = st.columns(3)
        with col1:
            Kp = st.text_input("Kp", "1", key="ctrl_pid_Kp")
        with col2:
            Ki = st.text_input("Ki", "1/2", key="ctrl_pid_Ki")
        with col3:
            Kd = st.text_input("Kd", "1/10", key="ctrl_pid_Kd")

        col1, col2, col3 = st.columns(3)
        with col1:
            setpoint = st.text_input("Setpoint", "1", key="ctrl_pid_sp")
        with col2:
            dt = st.number_input("dt (múltiplo de 36)", value=36, step=36, key="ctrl_pid_dt")
        with col3:
            n_pasos = st.number_input("n_pasos", value=20, step=1, key="ctrl_pid_n")

        try:
            Kp_f = _parse_fraction(Kp)
            Ki_f = _parse_fraction(Ki)
            Kd_f = _parse_fraction(Kd)
            sp_f = _parse_fraction(setpoint)
            dt_f = Fraction(int(dt))

            pid = PID(Kp_f, Ki_f, Kd_f)
            ys = []
            t_vals = []

            y = Fraction(0)
            for i in range(int(n_pasos)):
                u = pid.calcular(sp_f, y, dt_f)
                ys.append(y)
                t_vals.append(i * int(dt))
                # Integración canónica con Fraction y retícula de 36°
                y = y + Fraction(1, 10) * u

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Setpoint", str(sp_f))
            with col2:
                st.metric("y final (exacto)", str(ys[-1]))
            with col3:
                st.metric("Error final (exacto)", str(sp_f - ys[-1]))

            # Gráfica (visualización con floats)
            t_float = [_a_float(t) for t in t_vals]
            y_float = [_a_float(y) for y in ys]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=t_float, y=y_float, mode='lines+markers',
                line=dict(color='#4ecdc4', width=3),
                marker=dict(size=8),
                name='y(t)',
            ))
            fig.add_hline(y=_a_float(sp_f), line_dash="dash", line_color="#ffd700",
                          annotation_text=f"setpoint={sp_f}")
            fig.update_layout(
                title=f"Control PID (Kp={Kp_f}, Ki={Ki_f}, Kd={Kd_f})",
                xaxis_title="t", yaxis_title="y(t)",
                height=450,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Control", "PID",
                                 f"Kp={Kp_f}, Ki={Ki_f}, Kd={Kd_f}, y_final={ys[-1]}")
        except Exception as e:
            st.error(f"Error: {e}")

    # --------------------------------------------------------
    # 7. ESTABILIDAD
    # --------------------------------------------------------
    elif tipo == "Estabilidad (Routh-Hurwitz)":
        st.markdown("### Criterio de Routh-Hurwitz")
        st.markdown("**Criterio:** todos los coeficientes del polinomio > 0")
        st.caption("Solo se admiten grados ≤ 2.")

        st.markdown("**Denominador (coeficientes separados por coma):**")
        texto = st.text_input("Coeficientes", "1, 3, 2", key="ctrl_est_den")

        try:
            den = [_parse_fraction(x.strip()) for x in texto.split(",") if x.strip()]
            estable = criterio_routh_hurwitz(den)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Grado", len(den) - 1)
            with col2:
                st.metric("¿Estable?", "✅ Sí" if estable else "❌ No")
            with col3:
                st.metric("Coeficientes", str([str(c) for c in den]))

            data = [{"Coef": f"a_{i}", "Valor": str(c)}
                    for i, c in enumerate(den)]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            agregar_al_historial("Control", "Routh-Hurwitz",
                                 f"grado={len(den)-1}, estable={estable}")
        except Exception as e:
            st.error(f"Error: {e}")

    # --------------------------------------------------------
    # 8. RESPUESTA AL ESCALÓN
    # --------------------------------------------------------
    elif tipo == "Respuesta al escalón":
        st.markdown("### Respuesta al Escalón")

        col1, col2 = st.columns(2)
        with col1:
            K = st.text_input("Ganancia K", "1", key="ctrl_resp_K")
        with col2:
            tau = st.text_input("tau", "1", key="ctrl_resp_tau")

        n_pasos = st.number_input("n_pasos", value=20, step=1, min_value=5, key="ctrl_resp_n")

        try:
            K_f = _parse_fraction(K)
            tau_f = _parse_fraction(tau)
            G = sistema_primer_orden(K_f, tau_f)
            resultados = respuesta_escalon(G, n_pasos=int(n_pasos))

            data = [{"k": i, "t (°)": str(t), "y(t)": str(y)}
                    for i, (t, y) in enumerate(resultados)]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("y final (exacto)", str(resultados[-1][1]))
            with col2:
                st.metric("y máximo (exacto)", str(max(y for t, y in resultados)))
            with col3:
                st.metric("Estable", "✅ Sí" if estabilidad_helicoidal(G) else "❌ No")

            # Gráfica (visualización con floats)
            t_float = [_a_float(t) for t, y in resultados]
            y_float = [_a_float(y) for t, y in resultados]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=t_float, y=y_float, mode='lines+markers',
                line=dict(color='#ffd700', width=3),
                marker=dict(size=8),
                name='y(t)',
            ))
            fig.update_layout(
                title="Respuesta al escalón",
                xaxis_title="t", yaxis_title="y(t)",
                height=450,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Control", "Respuesta", f"y_final={resultados[-1][1]}")
        except Exception as e:
            st.error(f"Error: {e}")

    # --------------------------------------------------------
    # 9. MÉTRICAS
    # --------------------------------------------------------
    else:
        st.markdown("### Métricas de Respuesta")

        col1, col2 = st.columns(2)
        with col1:
            K = st.text_input("Ganancia K", "1", key="ctrl_met_K")
        with col2:
            tau = st.text_input("tau", "1", key="ctrl_met_tau")

        n_pasos = st.number_input("n_pasos", value=20, step=1, min_value=5, key="ctrl_met_n")

        try:
            K_f = _parse_fraction(K)
            tau_f = _parse_fraction(tau)
            G = sistema_primer_orden(K_f, tau_f)
            resultados = respuesta_escalon(G, n_pasos=int(n_pasos))

            t_lista = [t for t, y in resultados]
            y_lista = [y for t, y in resultados]

            ts = tiempo_establecimiento(y_lista, t_lista)
            os_pct = sobreimpulso(y_lista)
            ess = error_estado_estacionario(y_lista, t_lista)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Tiempo establecimiento (exacto)", str(ts))
            with col2:
                st.metric("Sobreimpulso (exacto)", str(os_pct))
            with col3:
                st.metric("Error estacionario (exacto)", str(ess))

            # Gráfica (visualización con floats)
            t_float = [_a_float(t) for t in t_lista]
            y_float = [_a_float(y) for y in y_lista]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=t_float, y=y_float, mode='lines+markers',
                line=dict(color='#4ecdc4', width=3),
                marker=dict(size=8),
                name='y(t)',
            ))
            fig.add_vline(x=_a_float(ts), line_dash="dash", line_color="#ffd700",
                          annotation_text=f"ts={ts}")
            fig.update_layout(
                title="Métricas de respuesta",
                xaxis_title="t", yaxis_title="y(t)",
                height=450,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Control", "Métricas",
                                 f"ts={ts}, OS={os_pct}")
        except Exception as e:
            st.error(f"Error: {e}")

    # --------------------------------------------------------
    # CONSTANTES DEL CANON
    # --------------------------------------------------------
    st.markdown("---")
    with st.expander("📚 Constantes de control del canon"):
        try:
            constantes = constantes_control()
            data = [{"Constante": k, "Valor": v["valor"],
                     "Descripción": v["descripcion"]}
                    for k, v in constantes.items()]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
        except Exception:
            st.markdown(f"""
            | Constante | Valor | Descripción |
            |-----------|-------|-------------|
            | e_9 | {E9_CTRL} | Constante exponencial |
            | T_estab | {T_ESTAB_9} | Tolerancia establecimiento |
            | TOL | {TOL_9_CTRL} | Tolerancia general |
            | φ₉ | 16/9 | Razón áurea |
            | π₉ | 256/81 | π helicoidal |
            """)

    st.markdown("---")
    st.caption("🎛️ Control Automático — v2.6.0 (Canónico) — Canon NSils")


__all__ = ["render"]