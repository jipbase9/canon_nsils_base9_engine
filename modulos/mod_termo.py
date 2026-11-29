"""
Módulo Termodinámica Helicoidal (v2.6 - Canónico).
Leyes, gases, procesos, entropía, ciclos y transferencia de calor.
"""
import streamlit as st
import numpy as np
import plotly.graph_objects as go
import pandas as pd
from fractions import Fraction

from base9.termodinamica import (
    R_9, K_B_9, SIGMA_9, CERO_9, T_REF_9,
    log9_exacto,
    primera_ley, segunda_ley_entropia, tercera_ley,
    ley_cero, ley_cero_helicoidal,
    ecuacion_gases_ideales, energia_interna_gas_ideal, entalpia,
    proceso_isotermo, proceso_adiabatico,
    proceso_isocoro, proceso_isobaro, proceso_politropico,
    trabajo_isotermo,
    entropia_boltzmann, entropia_cambio_gas, entropia_mezcla,
    ciclo_carnot, trabajo_carnot,
    cop_refrigerador, cop_bomba_calor,
    conduccion_calor, conveccion_calor,
    radiacion_stefan_boltzmann, ley_newton_enfriamiento,
    energia_libre_helmholtz, energia_libre_gibbs,
    entalpia_libre, potencial_gran_canonico,
    constantes_termodinamicas,
)
from base9.constantes import PHI9, PI9, F0
from .utils import agregar_al_historial


# ============================================================
# FRONTERA: Fraction -> float
# ============================================================

def _salida(x):
    """Convierte Fraction a float para graficar."""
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
    st.markdown("## 💧 Termodinámica Helicoidal")
    st.markdown("Leyes, gases, procesos y ciclos en el canon Base 9.")
    st.caption("**Nota canónica:** los exponentes (γ, n) deben ser enteros.")

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    tipo = st.selectbox(
        "Selecciona una operación",
        [
            "🌡️ Primera ley (ΔU = Q - W)",
            "🔥 Segunda ley (ΔS = Q/T)",
            "❄️ Tercera ley y cero absoluto",
            "⚖️ Ley cero (equilibrio)",
            "💨 Ecuación de gases ideales",
            "🔋 Energía interna y entalpía",
            "📉 Procesos: isotermo, adiabático, isocoro, isobaro",
            "📈 Proceso politrópico y trabajo isotermo",
            "🌀 Entropía (Boltzmann, gas, mezcla)",
            "♻️ Ciclo de Carnot",
            "❄️ Refrigerador y bomba de calor",
            "🔥 Transferencia de calor (conducción, convección, radiación)",
            "🌡️ Ley de enfriamiento de Newton",
            "⚡ Potenciales termodinámicos",
        ],
        key="ter_tipo"
    )

    st.markdown("---")

    # --------------------------------------------------------
    # 1. PRIMERA LEY
    # --------------------------------------------------------
    if tipo == "🌡️ Primera ley (ΔU = Q - W)":
        st.markdown("### 🌡️ Primera Ley de la Termodinámica")
        st.markdown("**Fórmula:** $\\Delta U = Q - W$")
        st.caption("⚠️ Solo enteros o fracciones (ej: 100, 3/4). NO decimales.")

        col1, col2 = st.columns(2)
        with col1:
            Q = st.text_input("Calor absorbido Q", "100", key="ter_1l_Q")
        with col2:
            W = st.text_input("Trabajo realizado W", "40", key="ter_1l_W")

        try:
            Q_f = _parse_fraction(Q)
            W_f = _parse_fraction(W)
            dU = primera_ley(Q_f, W_f)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Q", str(Q_f))
            with col2:
                st.metric("W", str(W_f))
            with col3:
                st.metric("ΔU (exacto)", str(dU))

            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=["Q", "W", "ΔU"],
                y=[_salida(Q_f), _salida(W_f), _salida(dU)],
                marker_color=['#ff6b6b', '#4ecdc4', '#ffd700'],
                text=[str(Q_f), str(W_f), str(dU)],
                textposition='outside',
            ))
            fig.update_layout(
                title="Balance energético",
                yaxis_title="Energía",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Termo", "Primera ley", f"ΔU={dU}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 2. SEGUNDA LEY
    # --------------------------------------------------------
    elif tipo == "🔥 Segunda ley (ΔS = Q/T)":
        st.markdown("### 🔥 Segunda Ley: Cambio de Entropía")
        st.markdown("**Fórmula:** $\\Delta S = Q/T$")
        st.caption("⚠️ Solo enteros o fracciones (ej: 100, 3/4). NO decimales.")

        col1, col2 = st.columns(2)
        with col1:
            Q = st.text_input("Calor Q", "100", key="ter_2l_Q")
        with col2:
            T = st.text_input("Temperatura T", "300", key="ter_2l_T")

        try:
            Q_f = _parse_fraction(Q)
            T_f = _parse_fraction(T)
            dS = segunda_ley_entropia(Q_f, T_f)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Q", str(Q_f))
            with col2:
                st.metric("T", str(T_f))
            with col3:
                st.metric("ΔS (exacto)", str(dS))

            agregar_al_historial("Termo", "Segunda ley", f"ΔS={dS}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 3. TERCERA LEY
    # --------------------------------------------------------
    elif tipo == "❄️ Tercera ley y cero absoluto":
        st.markdown("### ❄️ Tercera Ley y Cero Absoluto")

        try:
            cero = tercera_ley()

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("0₉ (cero absoluto)", str(cero))
            with col2:
                st.metric("0₉ (decimal)", f"{_salida(cero):.4f}")
            with col3:
                st.metric("T referencia", str(T_REF_9))

            st.info(
                "💡 En el canon, el cero absoluto no es 0 sino 0₉ = 1."
            )

            agregar_al_historial("Termo", "Tercera ley", f"0₉={cero}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 4. LEY CERO
    # --------------------------------------------------------
    elif tipo == "⚖️ Ley cero (equilibrio)":
        st.markdown("### ⚖️ Ley Cero de la Termodinámica")

        col1, col2, col3 = st.columns(3)
        with col1:
            TA = st.text_input("T_A", "300", key="ter_l0_TA")
        with col2:
            TB = st.text_input("T_B", "300", key="ter_l0_TB")
        with col3:
            TC = st.text_input("T_C", "300", key="ter_l0_TC")

        try:
            eq = ley_cero(
                _parse_fraction(TA),
                _parse_fraction(TB),
                _parse_fraction(TC)
            )

            st.metric("¿Equilibrio?", "✅ Sí" if eq else "❌ No")

            agregar_al_historial("Termo", "Ley cero", f"equilibrio={eq}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 5. GASES IDEALES
    # --------------------------------------------------------
    elif tipo == "💨 Ecuación de gases ideales":
        st.markdown("### 💨 Ecuación de Gases Ideales")
        st.markdown(f"**Fórmula:** $P V = n R_9 T$ con $R_9 = {R_9}$")
        st.caption("⚠️ Solo enteros o fracciones (ej: 10, 3/4). NO decimales.")

        col1, col2, col3 = st.columns(3)
        with col1:
            P = st.text_input("P", "10", key="ter_gi_P")
        with col2:
            V = st.text_input("V", "2", key="ter_gi_V")
        with col3:
            n = st.text_input("n (moles)", "1", key="ter_gi_n")

        try:
            P_f = _parse_fraction(P)
            V_f = _parse_fraction(V)
            n_f = _parse_fraction(n)
            T = ecuacion_gases_ideales(P_f, V_f, n_f)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("P·V", str(P_f * V_f))
            with col2:
                st.metric("n·R₉", str(n_f * R_9))
            with col3:
                st.metric("T (exacto)", str(T))

            agregar_al_historial("Termo", "Gases ideales", f"T={T}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 6. ENERGÍA INTERNA Y ENTALPÍA
    # --------------------------------------------------------
    elif tipo == "🔋 Energía interna y entalpía":
        st.markdown("### 🔋 Energía Interna y Entalpía")

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            n = st.text_input("n", "1", key="ter_ei_n")
        with col2:
            Cv = st.text_input("Cv", "5", key="ter_ei_Cv")
        with col3:
            T = st.text_input("T", "300", key="ter_ei_T")
        with col4:
            P = st.text_input("P", "1", key="ter_ei_P")

        V = st.text_input("V", "9", key="ter_ei_V")

        try:
            n_f = _parse_fraction(n)
            Cv_f = _parse_fraction(Cv)
            T_f = _parse_fraction(T)
            P_f = _parse_fraction(P)
            V_f = _parse_fraction(V)

            U = energia_interna_gas_ideal(n_f, Cv_f, T_f)
            H = entalpia(U, P_f, V_f)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("U", str(U))
            with col2:
                st.metric("P·V", str(P_f * V_f))
            with col3:
                st.metric("H", str(H))

            agregar_al_historial("Termo", "Energía/entalpía", f"U={U}, H={H}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 7. PROCESOS
    # --------------------------------------------------------
    elif tipo == "📉 Procesos: isotermo, adiabático, isocoro, isobaro":
        st.markdown("### 📉 Procesos Termodinámicos")

        proceso = st.selectbox(
            "Proceso",
            ["Isotermo", "Adiabático (γ entero)", "Isocoro", "Isobaro"],
            key="ter_proc_sel"
        )

        if proceso == "Isotermo":
            st.markdown("**Isotermo:** $P_1 V_1 = P_2 V_2$ (T constante)")
            col1, col2, col3 = st.columns(3)
            with col1:
                P1 = st.text_input("P₁", "10", key="ter_proc_iso_P1")
            with col2:
                V1 = st.text_input("V₁", "2", key="ter_proc_iso_V1")
            with col3:
                V2 = st.text_input("V₂", "4", key="ter_proc_iso_V2")
            try:
                P1_f = _parse_fraction(P1)
                V1_f = _parse_fraction(V1)
                V2_f = _parse_fraction(V2)
                P2 = proceso_isotermo(P1_f, V1_f, V2_f)
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("P₁V₁", str(P1_f * V1_f))
                with col2:
                    st.metric("P₂", str(P2))

                # Curva P-V (visualización con floats)
                Vs = np.linspace(0.5 * float(V1_f), 3 * float(V1_f), 100)
                Ps = [_salida(P1_f * V1_f / Fraction(int(v * 10), 10)) for v in Vs]
                fig = go.Figure()
                fig.add_trace(go.Scatter(x=Vs, y=Ps, mode='lines',
                                          line=dict(color='#ffd700', width=3),
                                          name='P·V = cte'))
                fig.add_trace(go.Scatter(x=[float(V1_f)], y=[float(P1_f)], mode='markers',
                                          marker=dict(size=15, color='#4ecdc4'),
                                          name='1'))
                fig.add_trace(go.Scatter(x=[float(V2_f)], y=[_salida(P2)], mode='markers',
                                          marker=dict(size=15, color='#ff6b6b'),
                                          name='2'))
                fig.update_layout(
                    title="Proceso isotermo en diagrama P-V",
                    xaxis_title="V", yaxis_title="P",
                    height=450,
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color=color_texto),
                )
                st.plotly_chart(fig, use_container_width=True)
                agregar_al_historial("Termo", "Isotermo", f"P₂={P2}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        elif proceso == "Adiabático (γ entero)":
            st.markdown("**Adiabático:** $P_1 V_1^\\gamma = P_2 V_2^\\gamma$ con γ **entero**")
            st.caption("⚠️ γ debe ser entero. Para γ = φ₉ no es posible.")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                P1 = st.text_input("P₁", "10", key="ter_proc_ad_P1")
            with col2:
                V1 = st.text_input("V₁", "2", key="ter_proc_ad_V1")
            with col3:
                V2 = st.text_input("V₂", "4", key="ter_proc_ad_V2")
            with col4:
                gamma = st.number_input("γ (entero)", value=2, step=1, key="ter_proc_ad_g")
            try:
                P1_f = _parse_fraction(P1)
                V1_f = _parse_fraction(V1)
                V2_f = _parse_fraction(V2)
                P2 = proceso_adiabatico(P1_f, V1_f, V2_f, gamma=int(gamma))
                col1, col2 = st.columns(2)
                with col1:
                    st.metric(f"P₁V₁^{gamma}", str(P1_f * V1_f**int(gamma)))
                with col2:
                    st.metric("P₂", str(P2))

                # Curva P-V (visualización con floats)
                Vs = np.linspace(0.5 * float(V1_f), 3 * float(V1_f), 100)
                Ps = [_salida(P1_f * (V1_f / Fraction(int(v * 10), 10))**int(gamma)) for v in Vs]
                fig = go.Figure()
                fig.add_trace(go.Scatter(x=Vs, y=Ps, mode='lines',
                                          line=dict(color='#ff6b6b', width=3),
                                          name=f'P·V^{gamma} = cte'))
                fig.update_layout(
                    title=f"Proceso adiabático (γ={gamma}) en diagrama P-V",
                    xaxis_title="V", yaxis_title="P",
                    height=450,
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color=color_texto),
                )
                st.plotly_chart(fig, use_container_width=True)
                agregar_al_historial("Termo", "Adiabático", f"P₂={P2}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        elif proceso == "Isocoro":
            st.markdown("**Isocoro:** $P_1/T_1 = P_2/T_2$ (V constante)")
            col1, col2, col3 = st.columns(3)
            with col1:
                P1 = st.text_input("P₁", "10", key="ter_proc_ic_P1")
            with col2:
                T1 = st.text_input("T₁", "2", key="ter_proc_ic_T1")
            with col3:
                T2 = st.text_input("T₂", "4", key="ter_proc_ic_T2")
            try:
                P2 = proceso_isocoro(
                    _parse_fraction(P1),
                    _parse_fraction(T1),
                    _parse_fraction(T2)
                )
                st.metric("P₂", str(P2))
                agregar_al_historial("Termo", "Isocoro", f"P₂={P2}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        else:
            st.markdown("**Isobaro:** $V_1/T_1 = V_2/T_2$ (P constante)")
            col1, col2, col3 = st.columns(3)
            with col1:
                V1 = st.text_input("V₁", "10", key="ter_proc_ib_V1")
            with col2:
                T1 = st.text_input("T₁", "2", key="ter_proc_ib_T1")
            with col3:
                T2 = st.text_input("T₂", "4", key="ter_proc_ib_T2")
            try:
                V2 = proceso_isobaro(
                    _parse_fraction(V1),
                    _parse_fraction(T1),
                    _parse_fraction(T2)
                )
                st.metric("V₂", str(V2))
                agregar_al_historial("Termo", "Isobaro", f"V₂={V2}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 8. POLITRÓPICO Y TRABAJO ISOTERMO
    # --------------------------------------------------------
    elif tipo == "📈 Proceso politrópico y trabajo isotermo":
        st.markdown("### 📈 Proceso Politrópico y Trabajo Isotermo")

        modo = st.selectbox("Modo", ["Politrópico (n entero)", "Trabajo isotermo (ratio potencia de 9)"], key="ter_pol_modo")

        if modo == "Politrópico (n entero)":
            st.markdown("**Fórmula:** $P_1 V_1^n = P_2 V_2^n$ con n **entero**")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                P1 = st.text_input("P₁", "10", key="ter_pol_P1")
            with col2:
                V1 = st.text_input("V₁", "2", key="ter_pol_V1")
            with col3:
                V2 = st.text_input("V₂", "4", key="ter_pol_V2")
            with col4:
                n_idx = st.number_input("n (entero)", value=2, step=1, key="ter_pol_n")
            try:
                P2 = proceso_politropico(
                    _parse_fraction(P1),
                    _parse_fraction(V1),
                    _parse_fraction(V2),
                    n=int(n_idx)
                )
                st.metric("P₂", str(P2))
                agregar_al_historial("Termo", "Politrópico", f"P₂={P2}")
            except Exception as e:
                st.error(f"❌ Error: {e}")
        else:
            st.markdown("**Fórmula:** $W = n R_9 T \\log_9(V_2/V_1)$")
            st.caption("⚠️ V₂/V₁ debe ser potencia de 9: 9, 81, 729...")
            col1, col2, col3, col4, col5 = st.columns(5)
            with col1:
                n = st.text_input("n", "1", key="ter_ti_n")
            with col2:
                R = st.text_input("R₉", "1", key="ter_ti_R")
            with col3:
                T = st.text_input("T", "1", key="ter_ti_T")
            with col4:
                V1 = st.text_input("V₁", "1", key="ter_ti_V1")
            with col5:
                k_ret = st.slider("k (V₂ = V₁ · 9^k)", 1, 5, 2, key="ter_ti_k")
            try:
                n_f = _parse_fraction(n)
                R_f = _parse_fraction(R)
                T_f = _parse_fraction(T)
                V1_f = _parse_fraction(V1)
                V2_f = V1_f * (Fraction(9) ** int(k_ret))
                W = trabajo_isotermo(n_f, R_f, T_f, V1_f, V2_f)
                st.metric("W", str(W))
                st.info(f"V₂/V₁ = {V2_f}/{V1_f} = {V2_f // V1_f} = 9^{k_ret}")
                agregar_al_historial("Termo", "Trabajo isotermo", f"W={W}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 9. ENTROPÍA
    # --------------------------------------------------------
    elif tipo == "🌀 Entropía (Boltzmann, gas, mezcla)":
        st.markdown("### 🌀 Entropía")

        modo = st.selectbox(
            "Modo",
            ["Boltzmann (W potencia de 9)", "Cambio de gas (T₂/T₁ potencia de 9)"],
            key="ter_ent_modo"
        )

        if modo == "Boltzmann (W potencia de 9)":
            st.markdown("**Fórmula:** $S = k_B \\log_9(W)$")
            st.caption("⚠️ W debe ser potencia de 9: 9, 81, 729...")
            k_ret = st.slider("k (W = 9^k)", 1, 5, 2, key="ter_ent_k")
            try:
                W_f = Fraction(9) ** int(k_ret)
                S = entropia_boltzmann(W_f)
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("W", str(W_f))
                with col2:
                    st.metric("S", str(S))
                agregar_al_historial("Termo", "Boltzmann", f"S={S}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        else:
            st.markdown("**Fórmula:** $\\Delta S = n C_v \\log_9(T_2/T_1)$")
            st.caption("⚠️ T₂/T₁ debe ser potencia de 9.")
            col1, col2, col3 = st.columns(3)
            with col1:
                n = st.text_input("n", "1", key="ter_ent_n")
            with col2:
                Cv = st.text_input("Cv", "1", key="ter_ent_Cv")
            with col3:
                T1 = st.text_input("T₁", "1", key="ter_ent_T1")
            k_ret = st.slider("k (T₂ = T₁ · 9^k)", 1, 5, 2, key="ter_ent_T_k")
            try:
                n_f = _parse_fraction(n)
                Cv_f = _parse_fraction(Cv)
                T1_f = _parse_fraction(T1)
                T2_f = T1_f * (Fraction(9) ** int(k_ret))
                dS = entropia_cambio_gas(n_f, Cv_f, T1_f, T2_f)
                st.metric("ΔS", str(dS))
                st.info(f"T₂/T₁ = {T2_f}/{T1_f} = {T2_f // T1_f} = 9^{k_ret}")
                agregar_al_historial("Termo", "ΔS gas", f"ΔS={dS}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 10. CICLO DE CARNOT
    # --------------------------------------------------------
    elif tipo == "♻️ Ciclo de Carnot":
        st.markdown("### ♻️ Ciclo de Carnot")

        col1, col2 = st.columns(2)
        with col1:
            Tc = st.text_input("T caliente", "100", key="ter_car_Tc")
            Qc = st.text_input("Q caliente", "100", key="ter_car_Qc")
        with col2:
            Tf = st.text_input("T fría", "50", key="ter_car_Tf")
            k_ret = st.slider("k (Δθ = k · 36°)", 1, 9, 1, key="ter_car_k")
            dtheta = int(k_ret) * 36

        try:
            Tc_f = _parse_fraction(Tc)
            Tf_f = _parse_fraction(Tf)
            Qc_f = _parse_fraction(Qc)

            eta = ciclo_carnot(Tc_f, Tf_f, delta_theta=dtheta)
            W = trabajo_carnot(Qc_f, Tc_f, Tf_f, delta_theta=dtheta)
            Qf = Qc_f - W

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("η (exacto)", str(eta))
            with col2:
                st.metric("W", str(W))
            with col3:
                st.metric("Q_f cedido", str(Qf))

            agregar_al_historial("Termo", "Carnot", f"η={eta}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 11. REFRIGERADOR Y BOMBA
    # --------------------------------------------------------
    elif tipo == "❄️ Refrigerador y bomba de calor":
        st.markdown("### ❄️ Refrigerador y Bomba de Calor")

        col1, col2 = st.columns(2)
        with col1:
            Tf = st.text_input("T fría", "50", key="ter_cop_Tf")
        with col2:
            Tc = st.text_input("T caliente", "100", key="ter_cop_Tc")

        try:
            Tf_f = _parse_fraction(Tf)
            Tc_f = _parse_fraction(Tc)

            cop_r = cop_refrigerador(Tf_f, Tc_f)
            cop_b = cop_bomba_calor(Tf_f, Tc_f)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("COP refrigerador", str(cop_r))
            with col2:
                st.metric("COP bomba", str(cop_b))

            st.info(f"COP_bomba = COP_refrig + 1")

            agregar_al_historial("Termo", "COP", f"refrig={cop_r}, bomba={cop_b}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 12. TRANSFERENCIA
    # --------------------------------------------------------
    elif tipo == "🔥 Transferencia de calor (conducción, convección, radiación)":
        st.markdown("### 🔥 Transferencia de Calor")

        modo = st.selectbox(
            "Mecanismo",
            ["Conducción (Fourier)", "Convección (Newton)", "Radiación (Stefan-Boltzmann)"],
            key="ter_tc_modo"
        )

        if modo == "Conducción (Fourier)":
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                k = st.text_input("k", "2", key="ter_tc_k")
            with col2:
                A = st.text_input("A", "3", key="ter_tc_A")
            with col3:
                dT = st.text_input("ΔT", "4", key="ter_tc_dT")
            with col4:
                dx = st.text_input("Δx", "6", key="ter_tc_dx")
            try:
                q = conduccion_calor(
                    _parse_fraction(k),
                    _parse_fraction(A),
                    _parse_fraction(dT),
                    _parse_fraction(dx)
                )
                st.metric("Q/t", str(q))
                agregar_al_historial("Termo", "Conducción", f"Q/t={q}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        elif modo == "Convección (Newton)":
            col1, col2, col3 = st.columns(3)
            with col1:
                h = st.text_input("h", "2", key="ter_tc_h")
            with col2:
                A = st.text_input("A", "3", key="ter_tc_A2")
            with col3:
                dT = st.text_input("ΔT", "4", key="ter_tc_dT2")
            try:
                q = conveccion_calor(
                    _parse_fraction(h),
                    _parse_fraction(A),
                    _parse_fraction(dT)
                )
                st.metric("Q/t", str(q))
                agregar_al_historial("Termo", "Convección", f"Q/t={q}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        else:
            col1, col2, col3 = st.columns(3)
            with col1:
                eps = st.text_input("ε", "1", key="ter_tc_eps")
            with col2:
                A = st.text_input("A", "1", key="ter_tc_A3")
            with col3:
                T = st.text_input("T", "2", key="ter_tc_T")
            try:
                P = radiacion_stefan_boltzmann(
                    _parse_fraction(eps),
                    _parse_fraction(A),
                    _parse_fraction(T)
                )
                st.metric("P", str(P))
                agregar_al_historial("Termo", "Radiación", f"P={P}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 13. LEY DE NEWTON
    # --------------------------------------------------------
    elif tipo == "🌡️ Ley de enfriamiento de Newton":
        st.markdown("### 🌡️ Ley de Enfriamiento de Newton")
        st.markdown("**Fórmula:** $T(t) = T_{amb} + (T_0 - T_{amb}) e_9^{-kt/9}$")
        st.caption("⚠️ k·t/9 debe ser entero.")

        col1, col2, col3 = st.columns(3)
        with col1:
            T0 = st.text_input("T₀", "100", key="ter_nw_T0")
        with col2:
            Tamb = st.text_input("T ambiente", "20", key="ter_nw_Ta")
        with col3:
            k = st.number_input("k (entero)", value=1, step=1, key="ter_nw_k")

        k_ret = st.slider("k_t (t = k_t · 9 / k)", 1, 10, 1, key="ter_nw_k_t")
        t = int(k_ret) * 9 // int(k)

        st.info(f"t = {t}, k·t/9 = {int(k) * t // 9}")

        try:
            T = ley_newton_enfriamiento(
                _parse_fraction(T0),
                _parse_fraction(Tamb),
                Fraction(int(k)),
                Fraction(int(t))
            )
            st.metric("T(t) exacto", str(T))
            agregar_al_historial("Termo", "Newton", f"T={T}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 14. POTENCIALES
    # --------------------------------------------------------
    else:
        st.markdown("### ⚡ Potenciales Termodinámicos")

        col1, col2, col3 = st.columns(3)
        with col1:
            U = st.text_input("U", "10", key="ter_pot_U")
            T = st.text_input("T", "2", key="ter_pot_T")
        with col2:
            S = st.text_input("S", "3", key="ter_pot_S")
            P = st.text_input("P", "1", key="ter_pot_P")
        with col3:
            V = st.text_input("V", "2", key="ter_pot_V")
            mu = st.text_input("μ", "1", key="ter_pot_mu")
            N = st.text_input("N", "1", key="ter_pot_N")

        try:
            U_f = _parse_fraction(U)
            T_f = _parse_fraction(T)
            S_f = _parse_fraction(S)
            P_f = _parse_fraction(P)
            V_f = _parse_fraction(V)
            mu_f = _parse_fraction(mu)
            N_f = _parse_fraction(N)

            H = U_f + P_f * V_f
            F = energia_libre_helmholtz(U_f, T_f, S_f)
            G = energia_libre_gibbs(H, T_f, S_f)
            Omega = potencial_gran_canonico(U_f, T_f, S_f, mu_f, N_f)

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("H (entalpía)", str(H))
            with col2:
                st.metric("F (Helmholtz)", str(F))
            with col3:
                st.metric("G (Gibbs)", str(G))
            with col4:
                st.metric("Ω (gran canónico)", str(Omega))

            agregar_al_historial("Termo", "Potenciales", f"G={G}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # CONSTANTES
    # --------------------------------------------------------
    st.markdown("---")
    with st.expander("📚 Constantes termodinámicas del canon"):
        try:
            constantes = constantes_termodinamicas()
            data = [{"Constante": k, "Valor": v["valor"],
                     "Descripción": v["descripcion"]}
                    for k, v in constantes.items()]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
        except Exception:
            st.markdown(f"""
            | Constante | Valor | Descripción |
            |-----------|-------|-------------|
            | R₉ | {R_9} | Constante de gases |
            | k_B,9 | {K_B_9} | Boltzmann |
            | σ₉ | {SIGMA_9} | Stefan-Boltzmann |
            | 0₉ | {CERO_9} | Cero absoluto |
            | T_ref | {T_REF_9} | Temperatura de referencia |
            """)

    st.markdown("---")
    st.caption("💧 Termodinámica — v2.6.0 (Canónico) — Canon NSils")