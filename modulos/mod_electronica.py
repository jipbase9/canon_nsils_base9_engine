"""
Módulo Electrónica Helicoidal.
Circuitos, semiconductores, amplificadores y filtros.

REGLA DE FRONTERA:
    - Todo el cálculo es Fraction puro.
    - La conversión a float se hace UNA SOLA VEZ en el render.
    - Diodo: V/(n·V_T) debe ser entero.
    - Ganancia dB: A debe ser potencia de 9.
    - Impedancias: devuelven TUPLA (R, X), no complejo.
"""
import streamlit as st
import numpy as np
import plotly.graph_objects as go
import pandas as pd
from fractions import Fraction

from base9.electronica import (
    E9_ELEC, V_T_9, I_S_9,
    ley_ohm, potencia_electrica,
    resistencias_serie, resistencias_paralelo,
    capacitores_serie, capacitores_paralelo,
    inductores_serie, inductores_paralelo,
    divisor_voltaje, divisor_corriente,
    ley_kirchhoff_corriente, ley_kirchhoff_voltaje,
    corriente_diodo, corriente_transistor_emisor,
    corriente_base, ganancia_amplificador,
    ganancia_db_electronica, ancho_banda_ganancia,
    amplificador_inversor, amplificador_no_inversor,
    integrador_rc,
    filtro_rc_pasa_bajos, filtro_rl_pasa_altos,
    resonancia_cuadrado, factor_calidad_cuadrado,
    frecuencia_corte_9,
    impedancia_rc, impedancia_rl, impedancia_rlc,
    resonancia_lc_cuadrado,
    punto_q_transistor, transconductancia,
    rms_cuadrado, pico_desde_rms_cuadrado, factor_rizo,
    constantes_electronica,
)
from base9.constantes import PHI9, PI9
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


# ============================================================
# RENDER
# ============================================================

def render(tema_actual):
    st.markdown("## ⚡ Electrónica Helicoidal")
    st.markdown("Circuitos, semiconductores y filtros en el canon Base 9.")
    st.caption("**Nota canónica:** todas las raíces se reformulan como cuadrados (Fraction).")

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    tipo = st.selectbox(
        "Selecciona una operación",
        [
            "🔌 Ley de Ohm y potencia",
            "🔗 Serie y paralelo",
            "📊 Divisor de voltaje/corriente",
            "⚖️ Leyes de Kirchhoff",
            "🔺 Diodo (Shockley)",
            "🔊 Transistor y ganancia",
            "🎛️ Amplificadores operacionales",
            "🎚️ Filtros RC/RL/RLC",
            "⚙️ Impedancias y resonancia",
            "📡 Conversiones (RMS, rizo)",
        ],
        key="ele_tipo"
    )

    st.markdown("---")

    # --------------------------------------------------------
    # 1. LEY DE OHM
    # --------------------------------------------------------
    if tipo == "🔌 Ley de Ohm y potencia":
        st.markdown("### 🔌 Ley de Ohm y Potencia Eléctrica")

        modo = st.selectbox("Calcular", ["V (voltaje)", "I (corriente)",
                                          "R (resistencia)", "P (potencia)"],
                             key="ele_ohm_modo")

        if modo == "V (voltaje)":
            col1, col2 = st.columns(2)
            with col1:
                I = st.number_input("I (A)", value=2, step=1, key="ele_ohm_I")
            with col2:
                R = st.number_input("R (Ω)", value=3, step=1, key="ele_ohm_R")
            try:
                V = ley_ohm(I=Fraction(int(I)), R=Fraction(int(R)))
                st.metric("V (exacto)", str(V))
                st.metric("V (decimal)", f"{_salida(V):.6f}")
                agregar_al_historial("Electrónica", "Ohm V", f"V={V}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        elif modo == "I (corriente)":
            col1, col2 = st.columns(2)
            with col1:
                V = st.number_input("V (V)", value=6, step=1, key="ele_ohm_V")
            with col2:
                R = st.number_input("R (Ω)", value=3, step=1, key="ele_ohm_R2")
            try:
                I = ley_ohm(V=Fraction(int(V)), R=Fraction(int(R)))
                st.metric("I (exacto)", str(I))
                st.metric("I (decimal)", f"{_salida(I):.6f}")
                agregar_al_historial("Electrónica", "Ohm I", f"I={I}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        elif modo == "R (resistencia)":
            col1, col2 = st.columns(2)
            with col1:
                V = st.number_input("V (V)", value=6, step=1, key="ele_ohm_V3")
            with col2:
                I = st.number_input("I (A)", value=2, step=1, key="ele_ohm_I3")
            try:
                R = ley_ohm(V=Fraction(int(V)), I=Fraction(int(I)))
                st.metric("R (exacto)", str(R))
                st.metric("R (decimal)", f"{_salida(R):.6f}")
                agregar_al_historial("Electrónica", "Ohm R", f"R={R}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        else:
            col1, col2 = st.columns(2)
            with col1:
                V = st.number_input("V (V)", value=2, step=1, key="ele_ohm_V4")
            with col2:
                I = st.number_input("I (A)", value=3, step=1, key="ele_ohm_I4")
            try:
                P = potencia_electrica(V=Fraction(int(V)), I=Fraction(int(I)))
                st.metric("P (exacto)", str(P))
                st.metric("P (decimal)", f"{_salida(P):.6f}")
                agregar_al_historial("Electrónica", "Potencia", f"P={P}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 2. SERIE Y PARALELO
    # --------------------------------------------------------
    elif tipo == "🔗 Serie y paralelo":
        st.markdown("### 🔗 Combinaciones Serie y Paralelo")

        componente = st.selectbox("Componente", ["Resistencias", "Capacitores", "Inductores"],
                                   key="ele_sp_comp")
        conexion = st.selectbox("Conexión", ["Serie", "Paralelo"], key="ele_sp_conn")

        st.markdown("**Valores (enteros separados por coma):**")
        valores_str = st.text_input("Valores", "1, 2, 3", key="ele_sp_val")

        try:
            valores = [Fraction(int(x.strip())) for x in valores_str.split(",") if x.strip()]

            if componente == "Resistencias":
                if conexion == "Serie":
                    R_eq = resistencias_serie(valores)
                else:
                    R_eq = resistencias_paralelo(valores)
            elif componente == "Capacitores":
                if conexion == "Serie":
                    R_eq = capacitores_serie(valores)
                else:
                    R_eq = capacitores_paralelo(valores)
            else:
                if conexion == "Serie":
                    R_eq = inductores_serie(valores)
                else:
                    R_eq = inductores_paralelo(valores)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("N componentes", len(valores))
            with col2:
                st.metric("Equivalente (exacto)", str(R_eq))
            with col3:
                st.metric("Equivalente (decimal)", f"{_salida(R_eq):.6f}")

            agregar_al_historial(
                "Electrónica", f"{componente} {conexion}",
                f"Eq={R_eq}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 3. DIVISORES
    # --------------------------------------------------------
    elif tipo == "📊 Divisor de voltaje/corriente":
        st.markdown("### 📊 Divisor de Voltaje y Corriente")

        modo = st.selectbox("Tipo", ["Voltaje", "Corriente"], key="ele_div_modo")

        if modo == "Voltaje":
            col1, col2, col3 = st.columns(3)
            with col1:
                Vin = st.number_input("V_in", value=9, step=1, key="ele_div_V")
            with col2:
                R1 = st.number_input("R₁", value=1, step=1, key="ele_div_R1")
            with col3:
                R2 = st.number_input("R₂", value=2, step=1, key="ele_div_R2")
            try:
                Vout = divisor_voltaje(Fraction(int(Vin)), Fraction(int(R1)), Fraction(int(R2)))
                st.metric("V_out (exacto)", str(Vout))
                st.metric("V_out (decimal)", f"{_salida(Vout):.6f}")
                agregar_al_historial("Electrónica", "Divisor V", f"Vout={Vout}")
            except Exception as e:
                st.error(f"❌ Error: {e}")
        else:
            col1, col2, col3 = st.columns(3)
            with col1:
                Iin = st.number_input("I_in", value=9, step=1, key="ele_div_I")
            with col2:
                R1 = st.number_input("R₁", value=1, step=1, key="ele_div_R1b")
            with col3:
                R2 = st.number_input("R₂", value=2, step=1, key="ele_div_R2b")
            try:
                I1 = divisor_corriente(Fraction(int(Iin)), Fraction(int(R1)), Fraction(int(R2)))
                st.metric("I₁ (exacto)", str(I1))
                st.metric("I₁ (decimal)", f"{_salida(I1):.6f}")
                agregar_al_historial("Electrónica", "Divisor I", f"I1={I1}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 4. KIRCHHOFF
    # --------------------------------------------------------
    elif tipo == "⚖️ Leyes de Kirchhoff":
        st.markdown("### ⚖️ Leyes de Kirchhoff")

        modo = st.selectbox("Ley", ["Corrientes (Σ I = 0)", "Voltajes (Σ V = 0)"],
                             key="ele_kirch_modo")

        st.markdown("**Valores (enteros, positivos entrantes, negativos salientes):**")
        vals_str = st.text_input("Valores", "1, -1, 2, -2", key="ele_kirch_vals")

        try:
            vals = [Fraction(int(x.strip())) for x in vals_str.split(",") if x.strip()]

            if modo.startswith("Corrientes"):
                suma = ley_kirchhoff_corriente(vals)
                nombre = "corrientes"
            else:
                suma = ley_kirchhoff_voltaje(vals)
                nombre = "voltajes"

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Σ", str(suma))
            with col2:
                st.metric("N valores", len(vals))
            with col3:
                st.metric("¿Válido?", "✅" if suma == 0 else "❌")

            agregar_al_historial("Electrónica", "Kirchhoff", f"Σ{nombre}={suma}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 5. DIODO (CORREGIDO: V/(n·V_T) entero)
    # --------------------------------------------------------
    elif tipo == "🔺 Diodo (Shockley)":
        st.markdown("### 🔺 Diodo de Shockley Helicoidal")
        st.markdown(r"**Fórmula:** $I = I_s \left(e_9^{V/V_T} - 1\right)$")
        st.caption("⚠️ El exponente V/V_T debe ser **entero**.")

        # k = V/V_T entero
        k_ret = st.slider("k = V/V_T (entero)", min_value=0, max_value=5,
                           value=1, step=1, key="ele_dio_k")
        V = Fraction(int(k_ret), 1) * V_T_9

        st.info(f"V = k · V_T = {k_ret} · {V_T_9} = {V} V")

        try:
            I = corriente_diodo(V)
            st.metric("I (exacto)", str(I))
            st.metric("I (decimal)", f"{_salida(I):.6e}")

            # Curva I-V con k entero
            ks = list(range(0, 6))
            Is_vals = [corriente_diodo(Fraction(k, 1) * V_T_9) for k in ks]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=ks, y=[_salida(i) for i in Is_vals],
                mode='lines+markers',
                line=dict(color='#ffd700', width=3),
                marker=dict(size=12),
                name='I(k)'
            ))
            fig.add_trace(go.Scatter(
                x=[int(k_ret)], y=[_salida(I)],
                mode='markers',
                marker=dict(size=20, color='#4ecdc4', symbol='star'),
                name=f'k={int(k_ret)}'
            ))
            fig.update_layout(
                title="Curva I-V del diodo (k = V/V_T entero)",
                xaxis_title="k = V/V_T", yaxis_title="I (A)",
                yaxis_type="log",
                height=450,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Electrónica", "Diodo", f"I={I}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 6. TRANSISTOR Y GANANCIA
    # --------------------------------------------------------
    elif tipo == "🔊 Transistor y ganancia":
        st.markdown("### 🔊 Transistor y Ganancia")

        modo = st.selectbox("Cálculo", ["I_C desde I_B", "I_B desde I_C",
                                          "Ganancia A", "Ganancia dB₉ (A potencia de 9)",
                                          "Punto Q"],
                             key="ele_tr_modo")

        if modo == "I_C desde I_B":
            col1, col2 = st.columns(2)
            with col1:
                IB = st.number_input("I_B (entero)", value=1, step=1, key="ele_tr_IB")
            with col2:
                beta = st.number_input("β (entero)", value=100, step=10, key="ele_tr_beta")
            try:
                IC = corriente_transistor_emisor(Fraction(int(IB)), Fraction(int(beta)))
                st.metric("I_C", str(IC))
                agregar_al_historial("Electrónica", "I_C", f"IC={IC}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        elif modo == "I_B desde I_C":
            col1, col2 = st.columns(2)
            with col1:
                IC = st.number_input("I_C (entero)", value=100, step=10, key="ele_tr_IC")
            with col2:
                beta = st.number_input("β (entero)", value=100, step=10, key="ele_tr_beta2")
            try:
                IB = corriente_base(Fraction(int(IC)), Fraction(int(beta)))
                st.metric("I_B", str(IB))
                agregar_al_historial("Electrónica", "I_B", f"IB={IB}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        elif modo == "Ganancia A":
            col1, col2 = st.columns(2)
            with col1:
                Vout = st.number_input("V_out (entero)", value=10, step=1, key="ele_tr_Vo")
            with col2:
                Vin = st.number_input("V_in (entero)", value=2, step=1, key="ele_tr_Vi")
            try:
                A = ganancia_amplificador(Fraction(int(Vout)), Fraction(int(Vin)))
                st.metric("A (exacto)", str(A))
                st.metric("A (decimal)", f"{_salida(A):.4f}")
                agregar_al_historial("Electrónica", "Ganancia", f"A={A}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        elif modo == "Ganancia dB₉ (A potencia de 9)":
            st.caption("⚠️ A debe ser potencia de 9: 9, 81, 729...")
            k_ret = st.slider("k (A = 9^k)", min_value=1, max_value=5,
                               value=1, step=1, key="ele_tr_k")
            A = Fraction(9 ** int(k_ret), 1)
            try:
                A_db = ganancia_db_electronica(A)
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("A", str(A))
                with col2:
                    st.metric("A (dB₉)", str(A_db))
                agregar_al_historial("Electrónica", "dB₉", f"{A_db}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        else:
            col1, col2, col3 = st.columns(3)
            with col1:
                Vcc = st.number_input("V_CC (entero)", value=10, step=1, key="ele_tr_Vcc")
            with col2:
                Ic = st.number_input("I_C (entero)", value=2, step=1, key="ele_tr_Ic")
            with col3:
                Rc = st.number_input("R_C (entero)", value=3, step=1, key="ele_tr_Rc")
            try:
                V_CE = punto_q_transistor(Fraction(int(Vcc)), Fraction(int(Ic)), Fraction(int(Rc)))
                st.metric("V_CE", str(V_CE))
                agregar_al_historial("Electrónica", "Punto Q", f"V_CE={V_CE}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 7. AMPLIFICADORES
    # --------------------------------------------------------
    elif tipo == "🎛️ Amplificadores operacionales":
        st.markdown("### 🎛️ Amplificadores Operacionales")

        modo = st.selectbox("Configuración",
                             ["Inversor", "No inversor", "Integrador RC"],
                             key="ele_amp_modo")

        if modo == "Inversor":
            col1, col2 = st.columns(2)
            with col1:
                Rin = st.number_input("R_in (entero)", value=2, step=1, key="ele_amp_Rin")
            with col2:
                Rf = st.number_input("R_f (entero)", value=10, step=1, key="ele_amp_Rf")
            try:
                A = amplificador_inversor(Fraction(int(Rin)), Fraction(int(Rf)))
                st.metric("A", str(A))
                agregar_al_historial("Electrónica", "Amp inversor", f"A={A}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        elif modo == "No inversor":
            col1, col2 = st.columns(2)
            with col1:
                Rin = st.number_input("R_in (entero)", value=2, step=1, key="ele_amp_Rin2")
            with col2:
                Rf = st.number_input("R_f (entero)", value=10, step=1, key="ele_amp_Rf2")
            try:
                A = amplificador_no_inversor(Fraction(int(Rin)), Fraction(int(Rf)))
                st.metric("A", str(A))
                agregar_al_historial("Electrónica", "Amp no inversor", f"A={A}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        else:
            col1, col2 = st.columns(2)
            with col1:
                R = st.number_input("R (entero)", value=1, step=1, key="ele_amp_R")
            with col2:
                C = st.number_input("C (entero)", value=1, step=1, key="ele_amp_C")
            try:
                fc = integrador_rc(Fraction(int(R)), Fraction(int(C)))
                st.metric("f_c (exacto)", str(fc))
                st.metric("f_c (decimal)", f"{_salida(fc):.6f}")
                agregar_al_historial("Electrónica", "Integrador", f"fc={fc}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 8. FILTROS
    # --------------------------------------------------------
    elif tipo == "🎚️ Filtros RC/RL/RLC":
        st.markdown("### 🎚️ Filtros Eléctricos")

        modo = st.selectbox("Tipo",
                             ["RC pasa bajos", "RL pasa altos", "RLC resonancia"],
                             key="ele_fil_modo")

        if modo == "RC pasa bajos":
            col1, col2 = st.columns(2)
            with col1:
                R = st.number_input("R (entero)", value=1, step=1, key="ele_fil_RC_R")
            with col2:
                C = st.number_input("C (entero)", value=1, step=1, key="ele_fil_RC_C")
            try:
                fc = filtro_rc_pasa_bajos(Fraction(int(R)), Fraction(int(C)))
                st.metric("f_c (exacto)", str(fc))
                st.metric("f_c (decimal)", f"{_salida(fc):.6f}")
                agregar_al_historial("Electrónica", "Filtro RC", f"fc={fc}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        elif modo == "RL pasa altos":
            col1, col2 = st.columns(2)
            with col1:
                R = st.number_input("R (entero)", value=1, step=1, key="ele_fil_RL_R")
            with col2:
                L = st.number_input("L (entero)", value=1, step=1, key="ele_fil_RL_L")
            try:
                fc = filtro_rl_pasa_altos(Fraction(int(R)), Fraction(int(L)))
                st.metric("f_c (exacto)", str(fc))
                st.metric("f_c (decimal)", f"{_salida(fc):.6f}")
                agregar_al_historial("Electrónica", "Filtro RL", f"fc={fc}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        else:
            col1, col2, col3 = st.columns(3)
            with col1:
                L = st.number_input("L (entero)", value=1, step=1, key="ele_fil_RLC_L")
            with col2:
                C = st.number_input("C (entero)", value=1, step=1, key="ele_fil_RLC_C")
            with col3:
                R = st.number_input("R (entero)", value=1, step=1, key="ele_fil_RLC_R")
            try:
                f2 = resonancia_cuadrado(Fraction(int(L)), Fraction(int(C)))
                Q2 = factor_calidad_cuadrado(Fraction(int(R)), Fraction(int(L)), Fraction(int(C)))

                col1, col2 = st.columns(2)
                with col1:
                    st.metric("f₀² (exacto)", str(f2))
                with col2:
                    st.metric("Q² (exacto)", str(Q2))

                agregar_al_historial("Electrónica", "Filtro RLC", f"f²={f2}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 9. IMPEDANCIAS (CORREGIDO: TUPLA, no complejo)
    # --------------------------------------------------------
    elif tipo == "⚙️ Impedancias y resonancia":
        st.markdown("### ⚙️ Impedancias Complejas")
        st.caption("⚠️ Las impedancias se devuelven como **tuplas (R, X)**, no como números complejos.")

        modo = st.selectbox("Tipo", ["RC", "RL", "RLC", "Resonancia LC"],
                             key="ele_imp_modo")

        if modo == "Resonancia LC":
            col1, col2 = st.columns(2)
            with col1:
                L = st.number_input("L (entero)", value=2, step=1, key="ele_imp_LC_L")
            with col2:
                C = st.number_input("C (entero)", value=3, step=1, key="ele_imp_LC_C")
            try:
                w2 = resonancia_lc_cuadrado(Fraction(int(L)), Fraction(int(C)))
                st.metric("ω₀² (exacto)", str(w2))
                st.metric("ω₀² (decimal)", f"{_salida(w2):.6f}")
                agregar_al_historial("Electrónica", "Resonancia", f"ω²={w2}")
            except Exception as e:
                st.error(f"❌ Error: {e}")
        else:
            col1, col2, col3 = st.columns(3)
            with col1:
                R = st.number_input("R (entero)", value=1, step=1, key="ele_imp_R")
            with col2:
                if modo in ["RL", "RLC"]:
                    L = st.number_input("L (entero)", value=2, step=1, key="ele_imp_L")
                else:
                    L = None
            with col3:
                if modo in ["RC", "RLC"]:
                    C = st.number_input("C (entero)", value=3, step=1, key="ele_imp_C")
                else:
                    C = None

            omega = st.number_input("ω (entero)", value=4, step=1, key="ele_imp_w")

            try:
                if modo == "RC":
                    Z = impedancia_rc(Fraction(int(R)), Fraction(int(C)), Fraction(int(omega)))
                elif modo == "RL":
                    Z = impedancia_rl(Fraction(int(R)), Fraction(int(L)), Fraction(int(omega)))
                else:
                    Z = impedancia_rlc(Fraction(int(R)), Fraction(int(L)),
                                        Fraction(int(C)), Fraction(int(omega)))

                # Z es TUPLA (R, X)
                R_val, X_val = Z

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("R (real)", str(R_val))
                with col2:
                    st.metric("X (imaginario)", str(X_val))
                with col3:
                    st.metric("Z", f"({R_val}, {X_val})")

                agregar_al_historial("Electrónica", f"Impedancia {modo}", f"Z={Z}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 10. CONVERSIONES
    # --------------------------------------------------------
    else:
        st.markdown("### 📡 Conversiones Eléctricas")

        modo = st.selectbox("Conversión",
                             ["Pico ↔ RMS", "Factor de rizo", "Frecuencia corte 9"],
                             key="ele_conv_modo")

        if modo == "Pico ↔ RMS":
            col1, col2 = st.columns(2)
            with col1:
                Vp = st.number_input("V_pico (entero)", value=2, step=1, key="ele_conv_Vp")
            with col2:
                Vr = st.number_input("V_rms (entero)", value=1, step=1, key="ele_conv_Vr")
            try:
                v2_rms = rms_cuadrado(Fraction(int(Vp)))
                v2_pico = pico_desde_rms_cuadrado(Fraction(int(Vr)))

                col1, col2 = st.columns(2)
                with col1:
                    st.metric("V_rms² desde pico", str(v2_rms))
                with col2:
                    st.metric("V_pico² desde rms", str(v2_pico))

                agregar_al_historial("Electrónica", "Pico-RMS", f"Vrms²={v2_rms}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        elif modo == "Factor de rizo":
            col1, col2 = st.columns(2)
            with col1:
                V_rizo = st.number_input("V_rizo (entero)", value=1, step=1, key="ele_conv_Vr")
            with col2:
                V_dc = st.number_input("V_dc (entero)", value=10, step=1, key="ele_conv_Vdc")
            try:
                r = factor_rizo(Fraction(int(V_rizo)), Fraction(int(V_dc)))
                st.metric("Factor rizo (exacto)", str(r))
                st.metric("Factor rizo (decimal)", f"{_salida(r):.6f}")
                agregar_al_historial("Electrónica", "Rizo", f"r={r}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        else:
            # f_9 = f_c · φ₉^k con k entero
            col1, col2 = st.columns(2)
            with col1:
                fc = st.number_input("f_c (entero)", value=1, step=1, key="ele_conv_fc")
            with col2:
                k_ret = st.slider("k (entero)", min_value=0, max_value=5,
                                   value=0, step=1, key="ele_conv_k")
            try:
                f9 = frecuencia_corte_9(Fraction(int(fc)), k=int(k_ret))
                st.metric("f_c", str(Fraction(int(fc))))
                st.metric("f₉ (exacto)", str(f9))
                st.metric("f₉ (decimal)", f"{_salida(f9):.6f}")
                agregar_al_historial("Electrónica", "f_corte 9", f"f9={f9}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # CONSTANTES
    # --------------------------------------------------------
    st.markdown("---")
    with st.expander("📚 Constantes de electrónica del canon"):
        try:
            constantes = constantes_electronica()
            data = [{"Constante": k, "Valor": v["valor"],
                     "Descripción": v["descripcion"]}
                    for k, v in constantes.items()]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
        except Exception:
            st.markdown(f"""
            | Constante | Valor | Descripción |
            |-----------|-------|-------------|
            | e₉ | {E9_ELEC} | Constante exponencial |
            | V_T,9 | {V_T_9} | Voltaje térmico |
            | I_s,9 | {I_S_9} | Corriente de saturación |
            | φ₉ | 16/9 | Razón áurea |
            | π₉ | 256/81 | π helicoidal |
            """)

    st.markdown("---")
    st.caption("⚡ Electrónica — v2.4.0 — Canon NSils")