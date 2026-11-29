"""
Módulo Electromagnetismo Helicoidal (v2.6 - Canónico).
Campos, ondas EM, circuitos y ecuaciones de Maxwell en Base 9.
"""
import streamlit as st
import numpy as np
import plotly.graph_objects as go
import pandas as pd
from fractions import Fraction

from base9.electromagnetismo import (
    EPSILON_0_9, MU_0_9, C_9, E_9, Z_0_9, K_E_9,
    fuerza_coulomb, campo_electrico, potencial_electrico,
    energia_potencial_electrica,
    ley_gauss_flujo, ley_gauss_campo,
    campo_magnetico_hilo, campo_magnetico_solenoide,
    campo_magnetico_espira,
    fem_inducida, flujo_magnetico,
    onda_em_1d, campo_magnetico_onda,
    vector_poynting_canonico,
    intensidad_onda_em, longitud_onda_em, frecuencia_corte,
    energia_campo_electrico, energia_campo_magnetico,
    densidad_energia_em, presion_radiacion,
    maxwell_gauss, maxwell_gauss_magnetico,
    maxwell_faraday, maxwell_ampere,
    ley_ohm, ley_kirchhoff_corriente, ley_kirchhoff_voltaje,
    impedancia_rc, impedancia_rl, impedancia_rlc,
    resonancia_lc_cuadrado, potencia_electrica, factor_potencia,
    ley_snell, coeficiente_reflexion, coeficiente_transmision,
    constantes_em,
)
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
    st.markdown("## ⚡ Electromagnetismo Helicoidal")
    st.markdown("Campos, ondas EM, circuitos y ecuaciones de Maxwell en Base 9.")
    st.caption("⚠️ Los resultados se muestran como fracciones exactas. Las gráficas son visualizaciones.")

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    tipo = st.selectbox(
        "Selecciona una operación",
        [
            "🔌 Ley de Coulomb",
            "📐 Ley de Gauss",
            "🧲 Ley de Ampère",
            "🔄 Ley de Faraday",
            "🌊 Ondas EM",
            "⚡ Energía del campo EM",
            "📜 Ecuaciones de Maxwell",
            "🔋 Circuitos (Ohm, Kirchhoff)",
            "📊 Impedancias (RC, RL, RLC)",
            "🎯 Resonancia LC",
            "💡 Ley de Snell y reflexión",
        ],
        key="em_tipo"
    )

    st.markdown("---")

    # --------------------------------------------------------
    # 1. LEY DE COULOMB
    # --------------------------------------------------------
    if tipo == "🔌 Ley de Coulomb":
        st.markdown("### 🔌 Ley de Coulomb")
        st.markdown(r"**Fórmula:** $F = K_{E,9} \cdot \frac{q_1 q_2}{r^2} \cdot \phi_9^k$")

        col1, col2, col3 = st.columns(3)
        with col1:
            q1 = st.text_input("q₁", "1", key="em_coul_q1")
        with col2:
            q2 = st.text_input("q₂", "1", key="em_coul_q2")
        with col3:
            r = st.text_input("r (múltiplo de 36)", "36", key="em_coul_r")

        try:
            q1_f = _parse_fraction(q1)
            q2_f = _parse_fraction(q2)
            r_f = _parse_fraction(r)
            F = fuerza_coulomb(q1_f, q2_f, r_f)

            st.metric("F (exacto)", str(F))
            st.metric("F (decimal)", f"{_salida(F):.6e}")

            agregar_al_historial("EM", "Coulomb", f"F={F}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 2. LEY DE GAUSS
    # --------------------------------------------------------
    elif tipo == "📐 Ley de Gauss":
        st.markdown("### 📐 Ley de Gauss")
        st.markdown(r"**Fórmula:** $\Phi_E = \frac{Q}{\epsilon_{0,9}}$ | $E = \frac{Q}{4\pi_9 \epsilon_{0,9} r^2}$")

        col1, col2 = st.columns(2)
        with col1:
            Q = st.text_input("Carga total Q", "1", key="em_gauss_Q")
        with col2:
            r = st.text_input("Radio r (múltiplo de 36)", "36", key="em_gauss_r")

        try:
            Q_f = _parse_fraction(Q)
            r_f = _parse_fraction(r)

            flujo = ley_gauss_flujo(Q_f)
            campo = ley_gauss_campo(Q_f, r_f)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Flujo Φ_E (exacto)", str(flujo))
            with col2:
                st.metric("Campo E (exacto)", str(campo))

            agregar_al_historial("EM", "Gauss", f"Φ={flujo}, E={campo}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 3. LEY DE AMPÈRE
    # --------------------------------------------------------
    elif tipo == "🧲 Ley de Ampère":
        st.markdown("### 🧲 Ley de Ampère")

        modo = st.selectbox("Configuración",
                             ["Hilo infinito", "Solenoide", "Espira"],
                             key="em_amp_modo")

        if modo == "Hilo infinito":
            col1, col2 = st.columns(2)
            with col1:
                I = st.text_input("Corriente I", "1", key="em_amp_I")
            with col2:
                r = st.text_input("Radio r", "36", key="em_amp_r")
            try:
                I_f = _parse_fraction(I)
                r_f = _parse_fraction(r)
                B = campo_magnetico_hilo(I_f, r_f)
                st.metric("B (exacto)", str(B))
                agregar_al_historial("EM", "Ampère hilo", f"B={B}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        elif modo == "Solenoide":
            col1, col2, col3 = st.columns(3)
            with col1:
                N = st.text_input("N espiras", "10", key="em_amp_N")
            with col2:
                I = st.text_input("Corriente I", "1", key="em_amp_I2")
            with col3:
                L = st.text_input("Longitud L", "1", key="em_amp_L")
            try:
                N_f = _parse_fraction(N)
                I_f = _parse_fraction(I)
                L_f = _parse_fraction(L)
                B = campo_magnetico_solenoide(N_f, I_f, L_f)
                st.metric("B (exacto)", str(B))
                agregar_al_historial("EM", "Ampère solenoide", f"B={B}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        else:
            col1, col2 = st.columns(2)
            with col1:
                I = st.text_input("Corriente I", "1", key="em_amp_I3")
            with col2:
                R = st.text_input("Radio R", "1", key="em_amp_R")
            try:
                I_f = _parse_fraction(I)
                R_f = _parse_fraction(R)
                B = campo_magnetico_espira(I_f, R_f)
                st.metric("B (exacto)", str(B))
                agregar_al_historial("EM", "Ampère espira", f"B={B}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 4. LEY DE FARADAY
    # --------------------------------------------------------
    elif tipo == "🔄 Ley de Faraday":
        st.markdown("### 🔄 Ley de Faraday")

        col1, col2 = st.columns(2)
        with col1:
            delta_flujo = st.text_input("ΔΦ (Wb)", "10", key="em_far_df")
        with col2:
            delta_t = st.text_input("Δt (s)", "2", key="em_far_dt")

        try:
            df_f = _parse_fraction(delta_flujo)
            dt_f = _parse_fraction(delta_t)
            fem = fem_inducida(df_f, dt_f)
            st.metric("FEM inducida (exacto)", str(fem))
            agregar_al_historial("EM", "Faraday", f"FEM={fem}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

        st.markdown("---")
        st.markdown("#### Flujo magnético")
        st.markdown(r"**Fórmula:** $\Phi = B \cdot A \cdot \cos_9(\theta)$")

        col1, col2, col3 = st.columns(3)
        with col1:
            B = st.text_input("B (T)", "1", key="em_far_B")
        with col2:
            A = st.text_input("A (m²)", "1", key="em_far_A")
        with col3:
            theta = st.slider("θ (°)", 0, 324, 0, step=36, key="em_far_th")

        try:
            B_f = _parse_fraction(B)
            A_f = _parse_fraction(A)
            flujo = flujo_magnetico(B_f, A_f, theta)
            st.metric("Φ (exacto)", str(flujo))
            agregar_al_historial("EM", "Flujo", f"Φ={flujo}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 5. ONDAS EM
    # --------------------------------------------------------
    elif tipo == "🌊 Ondas EM":
        st.markdown("### 🌊 Ondas Electromagnéticas")

        # Vector de Poynting
        st.markdown("#### Vector de Poynting")
        st.markdown(r"**Fórmula:** $\vec{S} = \frac{1}{\mu_{0,9}} \vec{E} \times \vec{B}$")

        col1, col2, col3, col4, col5, col6 = st.columns(6)
        with col1:
            Ex = st.text_input("E_x", "1", key="em_wave_Ex")
        with col2:
            Ey = st.text_input("E_y", "0", key="em_wave_Ey")
        with col3:
            Ez = st.text_input("E_z", "0", key="em_wave_Ez")
        with col4:
            Bx = st.text_input("B_x", "0", key="em_wave_Bx")
        with col5:
            By = st.text_input("B_y", "1", key="em_wave_By")
        with col6:
            Bz = st.text_input("B_z", "0", key="em_wave_Bz")

        try:
            S = vector_poynting_canonico(
                _parse_fraction(Ex), _parse_fraction(Ey), _parse_fraction(Ez),
                _parse_fraction(Bx), _parse_fraction(By), _parse_fraction(Bz)
            )
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("S_x", str(S[0]))
            with col2:
                st.metric("S_y", str(S[1]))
            with col3:
                st.metric("S_z", str(S[2]))
            agregar_al_historial("EM", "Poynting", f"S={S}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

        st.markdown("---")
        st.markdown("#### Intensidad y longitud de onda")

        col1, col2 = st.columns(2)
        with col1:
            E0 = st.text_input("E₀", "2", key="em_wave_E0")
        with col2:
            f = st.text_input("f (Hz)", "1", key="em_wave_f")

        try:
            E0_f = _parse_fraction(E0)
            f_f = _parse_fraction(f)
            I = intensidad_onda_em(E0_f)
            lam = longitud_onda_em(f_f)
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Intensidad I (exacto)", str(I))
            with col2:
                st.metric("Longitud λ (exacto)", str(lam))
            agregar_al_historial("EM", "Onda EM", f"I={I}, λ={lam}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 6. ENERGÍA DEL CAMPO EM
    # --------------------------------------------------------
    elif tipo == "⚡ Energía del campo EM":
        st.markdown("### ⚡ Energía del Campo EM")

        col1, col2, col3 = st.columns(3)
        with col1:
            E = st.text_input("E (V/m)", "1", key="em_energy_E")
        with col2:
            B = st.text_input("B (T)", "1", key="em_energy_B")
        with col3:
            V = st.text_input("Volumen V", "1", key="em_energy_V")

        try:
            E_f = _parse_fraction(E)
            B_f = _parse_fraction(B)
            V_f = _parse_fraction(V)

            U_E = energia_campo_electrico(E_f, V_f)
            U_B = energia_campo_magnetico(B_f, V_f)
            u = densidad_energia_em(E_f, B_f)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("U_E (exacto)", str(U_E))
            with col2:
                st.metric("U_B (exacto)", str(U_B))
            with col3:
                st.metric("Densidad u (exacto)", str(u))

            agregar_al_historial("EM", "Energía EM", f"u={u}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 7. ECUACIONES DE MAXWELL
    # --------------------------------------------------------
    elif tipo == "📜 Ecuaciones de Maxwell":
        st.markdown("### 📜 Ecuaciones de Maxwell")

        st.markdown("#### Ley de Gauss")
        rho = st.text_input("Densidad de carga ρ", "1", key="em_max_rho")
        try:
            rho_f = _parse_fraction(rho)
            div_E = maxwell_gauss(rho_f)
            st.metric("div E (exacto)", str(div_E))
        except Exception as e:
            st.error(f"❌ Error: {e}")

        st.markdown("#### Ley de Gauss magnética")
        st.metric("div B (exacto)", str(maxwell_gauss_magnetico()))

        st.markdown("#### Ley de Faraday")
        dB_dt = st.text_input("dB/dt", "1", key="em_max_dB")
        try:
            dB_f = _parse_fraction(dB_dt)
            rot_E = maxwell_faraday(dB_f)
            st.metric("rot E (exacto)", str(rot_E))
        except Exception as e:
            st.error(f"❌ Error: {e}")

        st.markdown("#### Ley de Ampère-Maxwell")
        col1, col2 = st.columns(2)
        with col1:
            J = st.text_input("J", "1", key="em_max_J")
        with col2:
            dE_dt = st.text_input("dE/dt", "1", key="em_max_dE")
        try:
            J_f = _parse_fraction(J)
            dE_f = _parse_fraction(dE_dt)
            rot_B = maxwell_ampere(J_f, dE_f)
            st.metric("rot B (exacto)", str(rot_B))
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 8. CIRCUITOS
    # --------------------------------------------------------
    elif tipo == "🔋 Circuitos (Ohm, Kirchhoff)":
        st.markdown("### 🔋 Circuitos")

        st.markdown("#### Ley de Ohm")
        col1, col2 = st.columns(2)
        with col1:
            V = st.text_input("V (V)", "9", key="em_ohm_V")
        with col2:
            R = st.text_input("R (Ω)", "3", key="em_ohm_R")
        try:
            V_f = _parse_fraction(V)
            R_f = _parse_fraction(R)
            I = ley_ohm(V_f, R_f)
            st.metric("I (exacto)", str(I))
        except Exception as e:
            st.error(f"❌ Error: {e}")

        st.markdown("#### Ley de Kirchhoff (corriente)")
        corrientes_str = st.text_input("Corrientes (coma)", "1, -1, 2, -2", key="em_kirch_I")
        try:
            corrientes = [_parse_fraction(c.strip()) for c in corrientes_str.split(",")]
            suma = ley_kirchhoff_corriente(corrientes)
            st.metric("Σ I (exacto)", str(suma))
        except Exception as e:
            st.error(f"❌ Error: {e}")

        st.markdown("#### Ley de Kirchhoff (voltaje)")
        voltajes_str = st.text_input("Voltajes (coma)", "5, -5", key="em_kirch_V")
        try:
            voltajes = [_parse_fraction(v.strip()) for v in voltajes_str.split(",")]
            suma = ley_kirchhoff_voltaje(voltajes)
            st.metric("Σ V (exacto)", str(suma))
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 9. IMPEDANCIAS
    # --------------------------------------------------------
    elif tipo == "📊 Impedancias (RC, RL, RLC)":
        st.markdown("### 📊 Impedancias")

        modo = st.selectbox("Tipo", ["RC", "RL", "RLC"], key="em_imp_modo")

        if modo == "RC":
            col1, col2, col3 = st.columns(3)
            with col1:
                R = st.text_input("R", "1", key="em_imp_R")
            with col2:
                C = st.text_input("C", "1", key="em_imp_C")
            with col3:
                omega = st.text_input("ω", "1", key="em_imp_w")
            try:
                Z = impedancia_rc(_parse_fraction(R), _parse_fraction(C), _parse_fraction(omega))
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Re(Z)", str(Z[0]))
                with col2:
                    st.metric("Im(Z)", str(Z[1]))
            except Exception as e:
                st.error(f"❌ Error: {e}")

        elif modo == "RL":
            col1, col2, col3 = st.columns(3)
            with col1:
                R = st.text_input("R", "1", key="em_imp_R2")
            with col2:
                L = st.text_input("L", "1", key="em_imp_L")
            with col3:
                omega = st.text_input("ω", "1", key="em_imp_w2")
            try:
                Z = impedancia_rl(_parse_fraction(R), _parse_fraction(L), _parse_fraction(omega))
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Re(Z)", str(Z[0]))
                with col2:
                    st.metric("Im(Z)", str(Z[1]))
            except Exception as e:
                st.error(f"❌ Error: {e}")

        else:
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                R = st.text_input("R", "1", key="em_imp_R3")
            with col2:
                L = st.text_input("L", "1", key="em_imp_L2")
            with col3:
                C = st.text_input("C", "1", key="em_imp_C2")
            with col4:
                omega = st.text_input("ω", "1", key="em_imp_w3")
            try:
                Z = impedancia_rlc(
                    _parse_fraction(R), _parse_fraction(L),
                    _parse_fraction(C), _parse_fraction(omega)
                )
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Re(Z)", str(Z[0]))
                with col2:
                    st.metric("Im(Z)", str(Z[1]))
            except Exception as e:
                st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 10. RESONANCIA LC
    # --------------------------------------------------------
    elif tipo == "🎯 Resonancia LC":
        st.markdown("### 🎯 Resonancia LC")
        st.markdown(r"**Fórmula:** $\omega_0^2 = \frac{1}{LC}$")

        col1, col2 = st.columns(2)
        with col1:
            L = st.text_input("L (H)", "1", key="em_res_L")
        with col2:
            C = st.text_input("C (F)", "1", key="em_res_C")

        try:
            L_f = _parse_fraction(L)
            C_f = _parse_fraction(C)
            w2 = resonancia_lc_cuadrado(L_f, C_f)
            st.metric("ω₀² (exacto)", str(w2))

            # Gráfico ω₀² vs L (con C fijo)
            Ls = [Fraction(i) for i in range(1, 11)]
            w2_vals = [_salida(resonancia_lc_cuadrado(Li, C_f)) for Li in Ls]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=[_salida(Li) for Li in Ls], y=w2_vals,
                mode='lines+markers',
                line=dict(color='#ffd700', width=3),
                marker=dict(size=10),
                name='ω₀²(L)'
            ))
            fig.update_layout(
                title=f"Resonancia LC (C={C_f})",
                xaxis_title="L", yaxis_title="ω₀²",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("EM", "Resonancia LC", f"ω₀²={w2}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 11. LEY DE SNELL Y REFLEXIÓN
    # --------------------------------------------------------
    else:
        st.markdown("### 💡 Ley de Snell y Reflexión")

        col1, col2, col3 = st.columns(3)
        with col1:
            n1 = st.text_input("n₁", "1", key="em_snell_n1")
        with col2:
            theta1 = st.slider("θ₁ (°)", 0, 324, 36, step=36, key="em_snell_th")
        with col3:
            n2 = st.text_input("n₂", "2", key="em_snell_n2")

        try:
            n1_f = _parse_fraction(n1)
            n2_f = _parse_fraction(n2)
            theta2 = ley_snell(n1_f, theta1, n2_f)

            R = coeficiente_reflexion(n1_f, n2_f)
            T = coeficiente_transmision(n1_f, n2_f)

            col1, col2, col3 = st.columns(3)
            with col1:
                if theta2 is not None:
                    st.metric("θ₂ (°)", f"{theta2}")
                else:
                    st.metric("θ₂ (°)", "No existe")
            with col2:
                st.metric("R (exacto)", str(R))
            with col3:
                st.metric("T (exacto)", str(T))

            agregar_al_historial("EM", "Snell", f"R={R}, T={T}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # CONSTANTES
    # --------------------------------------------------------
    st.markdown("---")
    with st.expander("📚 Constantes electromagnéticas del canon"):
        try:
            constantes = constantes_em()
            data = [{"Constante": k, "Valor": v["valor"],
                     "Descripción": v["descripcion"]}
                    for k, v in constantes.items()]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
        except Exception:
            st.markdown(f"""
            | Constante | Valor |
            |-----------|-------|
            | ε₀,₉ | {EPSILON_0_9} |
            | μ₀,₉ | {MU_0_9} |
            | c₉ | {C_9} |
            | e₉ | {E_9} |
            | Z₀,₉ | {Z_0_9} |
            | K_E,₉ | {K_E_9} |
            """)

    st.markdown("---")
    st.caption("⚡ Electromagnetismo — v2.6.0 (Canónico) — Canon NSils")


__all__ = ["render"]