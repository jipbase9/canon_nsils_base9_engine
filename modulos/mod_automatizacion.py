# -*- coding: utf-8 -*-
"""
Módulo Automatización Helicoidal (v2.7 - Canónico).
Sensores, controladores, actuadores, redes industriales,
SCADA/HMI, robótica industrial, Industria 4.0,
ecuación diferencial del lazo y estabilidad helicoidal.

Corrección v2.7:
    - Se corrigió el gráfico de la Ecuación Diferencial del Lazo para
      soportar valores negativos de t_max (retroceso temporal), evitando
      el error 'list index out of range'.
    - Se mantiene la interpolación visual (np.linspace) para que la curva
      sea suave y continua.
"""
import streamlit as st
import numpy as np
import plotly.graph_objects as go
import pandas as pd
from fractions import Fraction

from base9 import (
    PHI9, PI9, THETA9, CS9,
    THETA9_AU, FACTOR_H9, CERO_9,
    NIVELES_SCADA_9, ZONAS_HMI_9, GDL_MAX_9, ESTACIONES_9,
    resolucion_encoder,
    resolucion_potenciometro,
    respuesta_termopar, resistencia_rtd,
    sensor_presion, caudal,
    acondicionamiento_filtro_rc,
    ganancia_amplificador_instrumentacion,
    PLC_helicoidal, PID_helicoidal,
    sintonizacion_ziegler_nichols, control_difuso,
    velocidad_motor_dc,
    paso_motor_paso_a_paso,
    fuerza_cilindro, frecuencia_variador,
    latencia_red, ancho_banda_modbus,
    throughput_ethernet, tiempo_ciclo_scada,
    niveles_scada, resolucion_hmi, zonas_hmi,
    grados_libertad_max, estaciones_manufactura,
    throughput_celula,
    tecnologias_industria_4_0, tipos_dispositivos_iiot,
    gemelo_digital, latencia_iiot,
    ecuacion_diferencial_lazo, es_estable_helicoidal,
    matriz_pid_helicoidal,
    constantes_automatizacion,
)
from .utils import agregar_al_historial


# ============================================================
# FRONTERA: Fraction -> float (UNICO punto de conversion)
# ============================================================

def _salida(x):
    """Convierte Fraction a float para graficar."""
    try:
        return float(x)
    except (TypeError, ValueError):
        return x


def _salida_lista(lista):
    """Convierte una lista de Fraction a lista de float."""
    return [_salida(x) for x in lista]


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
    st.markdown("## ⚙️ Automatización Helicoidal")
    st.markdown("Sensores, controladores, redes e Industria 4.0 en Base 9.")
    st.caption("⚠️ Los resultados se muestran como fracciones exactas. Las gráficas son visualizaciones.")

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    tipo = st.selectbox(
        "Selecciona una operación",
        [
            "Sensores y acondicionamiento",
            "PID y sintonización",
            "PLC y control difuso",
            "Actuadores",
            "Redes industriales",
            "SCADA y HMI",
            "Robótica industrial",
            "Industria 4.0 y IIoT",
            "Ecuación diferencial del lazo",
            "Estabilidad helicoidal",
        ],
        key="aut_tipo",
    )

    st.markdown("---")

    # --------------------------------------------------------
    # 1. SENSORES
    # --------------------------------------------------------
    if tipo == "Sensores y acondicionamiento":
        st.markdown("### Sensores y Acondicionamiento")

        modo = st.selectbox(
            "Sensor",
            ["Encoder", "Potenciómetro", "Termopar", "RTD",
             "Presión", "Caudal", "Filtro RC", "Amp. instrumentación"],
            key="aut_sens_modo",
        )

        if modo == "Encoder":
            st.markdown(r"**Fórmula canónica:** $\Delta\theta = 324° / 9^n$")
            n_bits = st.slider("Dígitos nonarios n", 1, 9, 4, key="aut_sens_nb")
            try:
                res = resolucion_encoder(n_bits)
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Resolución (exacta)", str(res))
                with col2:
                    st.metric("Cuentas", f"{9**n_bits}")
                agregar_al_historial("Automatización", "Encoder", f"res={res}")
            except Exception as e:
                st.error(f"Error: {e}")

        elif modo == "Potenciómetro":
            st.markdown(r"**Fórmula canónica:** $\Delta L = L / 9^n$")
            col1, col2 = st.columns(2)
            with col1:
                L = st.text_input("Longitud L", "100", key="aut_sens_L")
            with col2:
                n_bits = st.slider("Dígitos nonarios n", 1, 9, 4, key="aut_sens_nb2")
            try:
                res = resolucion_potenciometro(_parse_fraction(L), n_bits)
                st.metric("Resolución (exacta)", str(res))
                agregar_al_historial("Automatización", "Potenciómetro", f"res={res}")
            except Exception as e:
                st.error(f"Error: {e}")

        elif modo == "Termopar":
            st.markdown(r"**Fórmula:** $V = \alpha (T_1 - T_2)$")
            col1, col2, col3 = st.columns(3)
            with col1:
                alpha = st.text_input("alpha (V/°C)", "41/1000000", key="aut_sens_alpha")
            with col2:
                T1 = st.text_input("T1 (°C)", "100", key="aut_sens_T1")
            with col3:
                T2 = st.text_input("T2 (°C)", "25", key="aut_sens_T2")
            try:
                V = respuesta_termopar(
                    _parse_fraction(alpha),
                    _parse_fraction(T1),
                    _parse_fraction(T2)
                )
                st.metric("V (exacto)", str(V))
                agregar_al_historial("Automatización", "Termopar", f"V={V}")
            except Exception as e:
                st.error(f"Error: {e}")

        elif modo == "RTD":
            st.markdown(r"**Fórmula:** $R(T) = R_0 (1 + \alpha T)$")
            col1, col2, col3 = st.columns(3)
            with col1:
                R0 = st.text_input("R0 (Ohm)", "100", key="aut_sens_R0")
            with col2:
                alpha = st.text_input("alpha (1/°C)", "385/100000", key="aut_sens_a2")
            with col3:
                T = st.text_input("T (°C)", "25", key="aut_sens_T3")
            try:
                R = resistencia_rtd(
                    _parse_fraction(R0),
                    _parse_fraction(alpha),
                    _parse_fraction(T)
                )
                st.metric("R(T) (exacto)", str(R))
                agregar_al_historial("Automatización", "RTD", f"R={R}")
            except Exception as e:
                st.error(f"Error: {e}")

        elif modo == "Presión":
            st.markdown(r"**Fórmula:** $P = F/A$")
            col1, col2 = st.columns(2)
            with col1:
                F = st.text_input("F (N)", "1000", key="aut_sens_F")
            with col2:
                A = st.text_input("A (m²)", "1/100", key="aut_sens_A")
            try:
                P = sensor_presion(_parse_fraction(F), _parse_fraction(A))
                st.metric("P (exacto)", str(P))
                agregar_al_historial("Automatización", "Presión", f"P={P}")
            except Exception as e:
                st.error(f"Error: {e}")

        elif modo == "Caudal":
            st.markdown(r"**Fórmula:** $Q = A \cdot v$")
            col1, col2 = st.columns(2)
            with col1:
                A = st.text_input("A (m²)", "1/100", key="aut_sens_A2")
            with col2:
                v = st.text_input("v (m/s)", "2", key="aut_sens_v")
            try:
                Q = caudal(_parse_fraction(A), _parse_fraction(v))
                st.metric("Q (exacto)", str(Q))
                agregar_al_historial("Automatización", "Caudal", f"Q={Q}")
            except Exception as e:
                st.error(f"Error: {e}")

        elif modo == "Filtro RC":
            st.markdown(r"**Fórmula:** $f_c = 1/(2\pi_9 R C)$")
            col1, col2 = st.columns(2)
            with col1:
                R = st.text_input("R (Ohm)", "1000", key="aut_sens_Rc")
            with col2:
                C = st.text_input("C (F)", "1/1000000", key="aut_sens_C")
            try:
                fc = acondicionamiento_filtro_rc(
                    _parse_fraction(R),
                    _parse_fraction(C)
                )
                st.metric("f_c (exacto)", str(fc))
                agregar_al_historial("Automatización", "Filtro RC", f"fc={fc}")
            except Exception as e:
                st.error(f"Error: {e}")

        else:
            st.markdown(r"**Fórmula canónica:** $G = (1 + 2 R_{gain}/R_1) \cdot (R_3/R_2)$")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                Rg = st.text_input("R_gain (Ohm)", "10000", key="aut_sens_Rg")
            with col2:
                R1 = st.text_input("R1 (Ohm)", "10000", key="aut_sens_R1")
            with col3:
                R2 = st.text_input("R2 (Ohm)", "10000", key="aut_sens_R2")
            with col4:
                R3 = st.text_input("R3 (Ohm)", "100000", key="aut_sens_R3")
            try:
                G = ganancia_amplificador_instrumentacion(
                    _parse_fraction(Rg),
                    _parse_fraction(R2),
                    _parse_fraction(R3),
                    _parse_fraction(R1)
                )
                st.metric("G (exacto)", str(G))
                agregar_al_historial("Automatización", "Amp. instrum.", f"G={G}")
            except Exception as e:
                st.error(f"Error: {e}")

    # --------------------------------------------------------
    # 2. PID Y SINTONIZACIÓN
    # --------------------------------------------------------
    elif tipo == "PID y sintonización":
        st.markdown("### PID y Sintonización")
        st.markdown(r"**Ley:** $u = (K_p e + K_i \int e + K_d \dot{e}) \cdot \varphi_9^{dt/324}$")

        modo = st.selectbox(
            "Modo",
            ["Simulación PID", "Ziegler-Nichols", "Matriz PID helicoidal"],
            key="aut_pid_modo",
        )

        if modo == "Simulación PID":
            col1, col2, col3 = st.columns(3)
            with col1:
                Kp = st.text_input("Kp", "2", key="aut_pid_Kp")
            with col2:
                Ki = st.text_input("Ki", "1/2", key="aut_pid_Ki")
            with col3:
                Kd = st.text_input("Kd", "1/10", key="aut_pid_Kd")

            col1, col2, col3 = st.columns(3)
            with col1:
                sp = st.text_input("Setpoint", "1", key="aut_pid_sp")
            with col2:
                t_max = st.text_input("Tiempo máximo", "5", key="aut_pid_tmax")
            with col3:
                dt = st.number_input("dt", value=36, step=36, key="aut_pid_dt")

            try:
                pid = PID_helicoidal(
                    _parse_fraction(Kp),
                    _parse_fraction(Ki),
                    _parse_fraction(Kd)
                )
                t_max_f = _parse_fraction(t_max)
                sp_f = _parse_fraction(sp)
                dt_f = Fraction(int(dt))

                n = int(t_max_f / dt_f)
                ts = [Fraction(i * int(dt)) for i in range(n)]
                ys = []
                y = Fraction(0)
                for t in ts:
                    ys.append(y)
                    u = pid.calcular(sp_f, y, dt_f)
                    y = y + Fraction(1, 10) * (Fraction(-1) * y + u)

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("y final", str(ys[-1]))
                with col2:
                    st.metric("Setpoint", str(sp_f))
                with col3:
                    st.metric("Error final", str(sp_f - ys[-1]))

                # Gráfica (visualización con floats)
                ts_float = [_salida(t) for t in ts]
                ys_float = [_salida(y) for y in ys]

                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=ts_float, y=ys_float,
                    mode='lines+markers',
                    line=dict(color='#4ecdc4', width=3),
                    marker=dict(size=6),
                    name='y(t)',
                ))
                fig.add_hline(y=_salida(sp_f), line_dash="dash", line_color="#ffd700",
                              annotation_text=f"setpoint={sp_f}")
                fig.update_layout(
                    title=f"Control PID",
                    xaxis_title="t", yaxis_title="y(t)",
                    height=450,
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color=color_texto),
                )
                st.plotly_chart(fig, use_container_width=True)

                agregar_al_historial("Automatización", "PID", f"y_final={ys[-1]}")
            except Exception as e:
                st.error(f"Error: {e}")

        elif modo == "Ziegler-Nichols":
            st.markdown("**Método:** Ziegler-Nichols (oscilación continua)")
            col1, col2 = st.columns(2)
            with col1:
                Ku = st.text_input("K_u (ganancia última)", "10", key="aut_zn_Ku")
            with col2:
                Tu = st.text_input("T_u (período último)", "2", key="aut_zn_Tu")

            try:
                Kp, Ki, Kd = sintonizacion_ziegler_nichols(
                    _parse_fraction(Ku),
                    _parse_fraction(Tu)
                )

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Kp (exacto)", str(Kp))
                with col2:
                    st.metric("Ki (exacto)", str(Ki))
                with col3:
                    st.metric("Kd (exacto)", str(Kd))

                data = [
                    {"Parámetro": "K_u", "Valor": str(_parse_fraction(Ku))},
                    {"Parámetro": "T_u", "Valor": str(_parse_fraction(Tu))},
                    {"Parámetro": "Kp", "Valor": str(Kp)},
                    {"Parámetro": "Ki", "Valor": str(Ki)},
                    {"Parámetro": "Kd", "Valor": str(Kd)},
                ]
                st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

                agregar_al_historial("Automatización", "Ziegler-Nichols",
                                      f"Kp={Kp}, Ki={Ki}, Kd={Kd}")
            except Exception as e:
                st.error(f"Error: {e}")

        else:
            st.markdown("**Matriz de ganancias del PID helicoidal (Tratado Cap. 5)**")
            st.markdown(r"$K = \begin{pmatrix} K_p & -K_i \cdot 9/8 \\ K_d & K_p \end{pmatrix} \cdot \varphi_9^{dt/324}$")

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                Kp = st.text_input("Kp", "2", key="aut_mat_Kp")
            with col2:
                Ki = st.text_input("Ki", "1/2", key="aut_mat_Ki")
            with col3:
                Kd = st.text_input("Kd", "1/10", key="aut_mat_Kd")
            with col4:
                dt = st.number_input("dt", value=36, step=36, key="aut_mat_dt")

            try:
                K = matriz_pid_helicoidal(
                    _parse_fraction(Kp),
                    _parse_fraction(Ki),
                    _parse_fraction(Kd),
                    int(dt)
                )

                # Mostrar matriz como fracciones
                data = [
                    {"Fila": i + 1, "Col 1": str(K[i][0]), "Col 2": str(K[i][1])}
                    for i in range(2)
                ]
                st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

                agregar_al_historial("Automatización", "Matriz PID", f"K={K}")
            except Exception as e:
                st.error(f"Error: {e}")

    # --------------------------------------------------------
    # 3. PLC Y CONTROL DIFUSO
    # --------------------------------------------------------
    elif tipo == "PLC y control difuso":
        st.markdown("### PLC y Control Difuso")

        modo = st.selectbox(
            "Modo",
            ["PLC helicoidal", "Control difuso"],
            key="aut_ctrl_modo",
        )

        if modo == "PLC helicoidal":
            st.markdown("**PLC con lógica de 9 valores**")

            try:
                plc = PLC_helicoidal()

                st.markdown("**Entradas:**")
                col1, col2 = st.columns(2)
                with col1:
                    e1 = st.number_input("Entrada 1", value=1, step=1, key="aut_plc_e1")
                with col2:
                    e2 = st.number_input("Entrada 2", value=0, step=1, key="aut_plc_e2")

                plc.entradas["E1"] = e1
                plc.entradas["E2"] = e2

                def instr_and():
                    plc.escribir_salida("S1", min(plc.leer_entrada("E1"),
                                                    plc.leer_entrada("E2")))

                plc.agregar_instruccion(instr_and)
                plc.ejecutar()

                col1, col2 = st.columns(2)
                with col1:
                    st.metric("E1", plc.leer_entrada("E1"))
                with col2:
                    st.metric("E2", plc.leer_entrada("E2"))

                st.markdown("**Salida S1 = E1 AND E2:**")
                st.metric("S1", plc.salidas.get("S1", 0))

                agregar_al_historial("Automatización", "PLC",
                                      f"S1={plc.salidas.get('S1', 0)}")
            except Exception as e:
                st.error(f"Error: {e}")

        else:
            st.markdown("**Controlador difuso con reglas ponderadas**")

            x = st.text_input("Entrada x", "1/2", key="aut_dif_x")

            def conjunto_bajo(v):
                return max(0, 1 - v)

            def conjunto_alto(v):
                return max(0, v)

            try:
                x_f = _parse_fraction(x)
                w_bajo = conjunto_bajo(float(x_f))
                w_alto = conjunto_alto(float(x_f))
                total = w_bajo + w_alto
                salida_manual = (w_bajo * 0.0 + w_alto * 1.0) / total if total > 0 else 0

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("x", str(x_f))
                with col2:
                    st.metric("μ_bajo", f"{w_bajo:.4f}")
                with col3:
                    st.metric("μ_alto", f"{w_alto:.4f}")

                st.metric("Salida difusa", f"{salida_manual:.4f}")

                agregar_al_historial("Automatización", "Difuso",
                                      f"salida={salida_manual:.4f}")
            except Exception as e:
                st.error(f"Error: {e}")

    # --------------------------------------------------------
    # 4. ACTUADORES
    # --------------------------------------------------------
    elif tipo == "Actuadores":
        st.markdown("### Actuadores")

        modo = st.selectbox(
            "Tipo",
            ["Motor DC", "Motor paso a paso", "Cilindro", "Variador"],
            key="aut_act_modo",
        )

        if modo == "Motor DC":
            st.markdown(r"**Fórmula:** $\omega = (V - RI)/K_e$")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                V = st.text_input("V", "12", key="aut_act_V")
            with col2:
                I = st.text_input("I", "1", key="aut_act_I")
            with col3:
                R = st.text_input("R", "1", key="aut_act_R")
            with col4:
                Ke = st.text_input("K_e", "1/10", key="aut_act_Ke")
            try:
                w = velocidad_motor_dc(
                    _parse_fraction(V),
                    _parse_fraction(I),
                    _parse_fraction(R),
                    _parse_fraction(Ke)
                )
                st.metric("ω (exacto)", str(w))
                agregar_al_historial("Automatización", "Motor DC", f"ω={w}")
            except Exception as e:
                st.error(f"Error: {e}")

        elif modo == "Motor paso a paso":
            st.markdown(r"**Fórmula canónica:** $\Delta\theta = 324° / N$")
            N = st.number_input("Número de pasos", value=200, step=10, key="aut_act_N")
            try:
                paso = paso_motor_paso_a_paso(N)
                st.metric("Paso angular (exacto)", str(paso))
                agregar_al_historial("Automatización", "Paso a paso", f"paso={paso}")
            except Exception as e:
                st.error(f"Error: {e}")

        elif modo == "Cilindro":
            st.markdown(r"**Fórmula:** $F = P \cdot A$")
            col1, col2 = st.columns(2)
            with col1:
                P = st.text_input("P (Pa)", "1000000", key="aut_act_P")
            with col2:
                A = st.text_input("A (m²)", "1/100", key="aut_act_A")
            try:
                F = fuerza_cilindro(_parse_fraction(P), _parse_fraction(A))
                st.metric("F (exacto)", str(F))
                agregar_al_historial("Automatización", "Cilindro", f"F={F}")
            except Exception as e:
                st.error(f"Error: {e}")

        else:
            st.markdown(r"**Fórmula:** $f_{out} = f_{in} (1 + V_{ctrl}/V_{max})$")
            col1, col2, col3 = st.columns(3)
            with col1:
                f_in = st.text_input("f_in (Hz)", "50", key="aut_act_fin")
            with col2:
                V_ctrl = st.text_input("V_ctrl", "5", key="aut_act_Vc")
            with col3:
                V_max = st.text_input("V_max", "10", key="aut_act_Vm")
            try:
                f_out = frecuencia_variador(
                    _parse_fraction(f_in),
                    _parse_fraction(V_ctrl),
                    _parse_fraction(V_max)
                )
                st.metric("f_out (exacto)", str(f_out))
                agregar_al_historial("Automatización", "Variador", f"f_out={f_out}")
            except Exception as e:
                st.error(f"Error: {e}")

    # --------------------------------------------------------
    # 5. REDES INDUSTRIALES
    # --------------------------------------------------------
    elif tipo == "Redes industriales":
        st.markdown("### Redes Industriales")

        modo = st.selectbox(
            "Métrica",
            ["Latencia", "Modbus", "Ethernet", "SCADA"],
            key="aut_red_modo",
        )

        if modo == "Latencia":
            st.markdown(r"**Fórmula:** $t = d / c_{s,9}$")
            col1, col2 = st.columns(2)
            with col1:
                d = st.text_input("Distancia (m)", "1000", key="aut_red_d")
            with col2:
                c = st.text_input("Velocidad (m/s)", "342", key="aut_red_c")
            try:
                t = latencia_red(_parse_fraction(d), _parse_fraction(c))
                st.metric("Latencia (exacta)", str(t))
                agregar_al_historial("Automatización", "Latencia", f"t={t}")
            except Exception as e:
                st.error(f"Error: {e}")

        elif modo == "Modbus":
            st.markdown(r"**Fórmula:** $BW = n_{bits} \cdot f$")
            col1, col2 = st.columns(2)
            with col1:
                n_bits = st.number_input("n_bits", value=16, step=1, key="aut_red_nb")
            with col2:
                f = st.text_input("f (Hz)", "9600", key="aut_red_f")
            try:
                BW = ancho_banda_modbus(n_bits, _parse_fraction(f))
                st.metric("BW (exacto)", str(BW))
                agregar_al_historial("Automatización", "Modbus", f"BW={BW}")
            except Exception as e:
                st.error(f"Error: {e}")

        elif modo == "Ethernet":
            st.markdown(r"**Fórmula:** $\eta = payload / (payload + overhead)$")
            col1, col2 = st.columns(2)
            with col1:
                payload = st.text_input("Payload (bytes)", "1000", key="aut_red_p")
            with col2:
                overhead = st.text_input("Overhead", "9", key="aut_red_o")
            try:
                eta = throughput_ethernet(
                    _parse_fraction(payload),
                    _parse_fraction(overhead)
                )
                st.metric("Eficiencia (exacta)", str(eta))
                agregar_al_historial("Automatización", "Ethernet", f"eta={eta}")
            except Exception as e:
                st.error(f"Error: {e}")

        else:
            st.markdown(r"**Fórmula:** $T_{ciclo} = n \cdot t_{var}$")
            col1, col2 = st.columns(2)
            with col1:
                n_var = st.number_input("N variables", value=1000, step=100, key="aut_red_nv")
            with col2:
                t_var = st.text_input("t por variable (s)", "1/1000", key="aut_red_tv")
            try:
                Tc = tiempo_ciclo_scada(n_var, _parse_fraction(t_var))
                st.metric("T_ciclo (exacto)", str(Tc))
                agregar_al_historial("Automatización", "SCADA ciclo", f"Tc={Tc}")
            except Exception as e:
                st.error(f"Error: {e}")

    # --------------------------------------------------------
    # 6. SCADA Y HMI
    # --------------------------------------------------------
    elif tipo == "SCADA y HMI":
        st.markdown("### SCADA y HMI")

        modo = st.selectbox(
            "Componente",
            ["Niveles SCADA", "Resolución HMI", "Zonas HMI"],
            key="aut_scada_modo",
        )

        if modo == "Niveles SCADA":
            try:
                niveles = niveles_scada()
                st.metric("Niveles", len(niveles))
                data = [{"Nivel": i + 1, "Nombre": n}
                        for i, n in enumerate(niveles)]
                st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

                fig = go.Figure()
                fig.add_trace(go.Bar(
                    x=niveles, y=list(range(len(niveles), 0, -1)),
                    marker_color='#4ecdc4',
                    text=list(range(len(niveles), 0, -1)),
                    textposition='outside',
                ))
                fig.update_layout(
                    title="Pirámide SCADA (9 niveles)",
                    xaxis_title="Nivel", yaxis_title="Altura",
                    height=450,
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color=color_texto),
                )
                st.plotly_chart(fig, use_container_width=True)

                agregar_al_historial("Automatización", "Niveles SCADA",
                                      f"{len(niveles)} niveles")
            except Exception as e:
                st.error(f"Error: {e}")

        elif modo == "Resolución HMI":
            st.markdown(r"**Fórmula canónica:** $R = 9^n$")
            n = st.slider("n (dígitos nonarios)", 1, 9, 4, key="aut_scada_n")
            try:
                R = resolucion_hmi(n)
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Resolución", f"{R}")
                with col2:
                    st.metric("n", n)
                agregar_al_historial("Automatización", "Resolución HMI", f"R={R}")
            except Exception as e:
                st.error(f"Error: {e}")

        else:
            try:
                zonas = zonas_hmi()
                st.metric("Zonas", len(zonas))
                data = [{"Zona": i + 1, "Nombre": z}
                        for i, z in enumerate(zonas)]
                st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
                agregar_al_historial("Automatización", "Zonas HMI", f"{len(zonas)} zonas")
            except Exception as e:
                st.error(f"Error: {e}")

    # --------------------------------------------------------
    # 7. ROBÓTICA INDUSTRIAL
    # --------------------------------------------------------
    elif tipo == "Robótica industrial":
        st.markdown("### Robótica Industrial")

        modo = st.selectbox(
            "Aspecto",
            ["Grados de libertad", "Estaciones de manufactura",
             "Throughput de célula"],
            key="aut_ri_modo",
        )

        if modo == "Grados de libertad":
            try:
                n = grados_libertad_max()
                st.metric("Grados de libertad máx", n)
                st.info(f"El canon permite hasta **{n} grados de libertad** por robot.")
                agregar_al_historial("Automatización", "GDL", f"{n}")
            except Exception as e:
                st.error(f"Error: {e}")

        elif modo == "Estaciones de manufactura":
            try:
                est = estaciones_manufactura()
                st.metric("Estaciones", len(est))
                data = [{"#": i + 1, "Estación": e} for i, e in enumerate(est)]
                st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
                agregar_al_historial("Automatización", "Estaciones", f"{len(est)} estaciones")
            except Exception as e:
                st.error(f"Error: {e}")

        else:
            st.markdown(r"**Fórmula canónica:** $Th = 9 / T_{ciclo}$")
            T_ciclo = st.text_input("T_ciclo (s)", "10", key="aut_ri_T")
            try:
                Th = throughput_celula(_parse_fraction(T_ciclo))
                st.metric("Throughput (exacto)", str(Th))
                agregar_al_historial("Automatización", "Throughput", f"Th={Th}")
            except Exception as e:
                st.error(f"Error: {e}")

    # --------------------------------------------------------
    # 8. INDUSTRIA 4.0
    # --------------------------------------------------------
    elif tipo == "Industria 4.0 y IIoT":
        st.markdown("### Industria 4.0 y IIoT")

        modo = st.selectbox(
            "Aspecto",
            ["Tecnologías", "Dispositivos IIoT", "Gemelo digital",
             "Latencia IIoT"],
            key="aut_i40_modo",
        )

        if modo == "Tecnologías":
            try:
                techs = tecnologias_industria_4_0()
                st.metric("Tecnologías", len(techs))
                data = [{"#": i + 1, "Tecnología": t} for i, t in enumerate(techs)]
                st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
                agregar_al_historial("Automatización", "Industria 4.0", f"{len(techs)} techs")
            except Exception as e:
                st.error(f"Error: {e}")

        elif modo == "Dispositivos IIoT":
            try:
                dispositivos = tipos_dispositivos_iiot()
                st.metric("Tipos de dispositivos", len(dispositivos))
                data = [{"#": i + 1, "Dispositivo": d}
                        for i, d in enumerate(dispositivos)]
                st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
                agregar_al_historial("Automatización", "IIoT", f"{len(dispositivos)} tipos")
            except Exception as e:
                st.error(f"Error: {e}")

        elif modo == "Gemelo digital":
            st.markdown(r"**Fórmula canónica:** $GD = modelo \oplus datos$")
            col1, col2 = st.columns(2)
            with col1:
                modelo = st.text_input("Modelo", "1", key="aut_i40_mod")
            with col2:
                datos = st.text_input("Datos reales", "1/2", key="aut_i40_dat")
            try:
                gd = gemelo_digital(
                    _parse_fraction(modelo),
                    _parse_fraction(datos)
                )
                st.metric("Gemelo digital (exacto)", str(gd))
                agregar_al_historial("Automatización", "Gemelo digital", f"GD={gd}")
            except Exception as e:
                st.error(f"Error: {e}")

        else:
            st.markdown(r"**Fórmula:** $t = d/c_{s,9}$")
            col1, col2 = st.columns(2)
            with col1:
                d = st.text_input("Distancia (m)", "100", key="aut_i40_d")
            with col2:
                c = st.text_input("Velocidad (m/s)", "342", key="aut_i40_c")
            try:
                t = latencia_iiot(_parse_fraction(d), _parse_fraction(c))
                st.metric("Latencia IIoT (exacta)", str(t))
                agregar_al_historial("Automatización", "Latencia IIoT", f"t={t}")
            except Exception as e:
                st.error(f"Error: {e}")

    # --------------------------------------------------------
    # 9. ECUACIÓN DIFERENCIAL DEL LAZO (CORREGIDO PARA NEGATIVOS)
    # --------------------------------------------------------
    elif tipo == "Ecuación diferencial del lazo":
        st.markdown("### Ecuación Diferencial del Lazo")
        st.markdown(r"**Fórmula:** $\frac{d^2y}{dt^2} + \frac{80}{81}y = 0$")

        col1, col2, col3 = st.columns(3)
        with col1:
            y0 = st.text_input("y(0)", "1", key="aut_edl_y0")
        with col2:
            dy0 = st.text_input("y'(0)", "0", key="aut_edl_dy0")
        with col3:
            t_max = st.number_input("t_max", value=324, step=36, key="aut_edl_tmax")

        try:
            if t_max == 0:
                st.warning("t_max no puede ser 0.")
            else:
                # 1. Cálculo exacto en los nodos canónicos (cada 36°)
                paso = 36 if t_max > 0 else -36
                ts_nodos = [Fraction(i) for i in range(0, int(t_max) + paso, paso)]
                ys_nodos = [ecuacion_diferencial_lazo(_parse_fraction(y0), _parse_fraction(dy0), int(t))
                            for t in ts_nodos]

                col1, col2 = st.columns(2)
                with col1:
                    st.metric("y(0)", str(ecuacion_diferencial_lazo(_parse_fraction(y0), _parse_fraction(dy0), 0)))
                with col2:
                    st.metric(f"y({t_max})", str(ys_nodos[-1] if t_max > 0 else ys_nodos[0]))

                # 2. INTERPOLACIÓN VISUAL (Curva Suave)
                t_vals_float = np.linspace(float(t_max), 0, 1000) if t_max < 0 else np.linspace(0, float(t_max), 1000)
                
                omega = np.sqrt(80/81)
                y_vals_float = float(_parse_fraction(y0)) * np.cos(omega * t_vals_float)

                # 3. Gráfica
                fig = go.Figure()
                
                fig.add_trace(go.Scatter(
                    x=t_vals_float, y=y_vals_float, mode='lines',
                    line=dict(color='#ffd700', width=3),
                    name='Solución continua (visual)',
                ))
                
                ts_nodos_float = [float(t) for t in ts_nodos]
                ys_nodos_float = [float(y) for y in ys_nodos]
                
                fig.add_trace(go.Scatter(
                    x=ts_nodos_float, y=ys_nodos_float, mode='markers',
                    marker=dict(color='#ff6b6b', size=8, symbol='diamond'),
                    name='Nodos Canónicos (c/36°)',
                ))
                
                fig.update_layout(
                    title="Solución de la Ecuación Diferencial del Lazo",
                    xaxis_title="t", yaxis_title="y(t)",
                    height=450,
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color=color_texto),
                    legend=dict(orientation="h", y=1.1)
                )
                st.plotly_chart(fig, use_container_width=True)

                agregar_al_historial("Automatización", "Ec. diferencial",
                                      f"y0={y0}, dy0={dy0}, t_max={t_max}")
        except Exception as e:
            st.error(f"Error: {e}")

    # --------------------------------------------------------
    # 10. ESTABILIDAD HELICOIDAL
    # --------------------------------------------------------
    else:
        st.markdown("### Estabilidad Helicoidal")
        st.markdown("**Criterio:** todos los coeficientes con el mismo signo")

        st.markdown("**Denominador (coeficientes separados por coma):**")
        den_str = st.text_input("Coeficientes", "1, 2, 1", key="aut_est_den")

        try:
            den = [_parse_fraction(x.strip()) for x in den_str.split(",") if x.strip()]
            estable = es_estable_helicoidal(den)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Grado", len(den) - 1)
            with col2:
                st.metric("¿Estable?", "✅ Sí" if estable else "❌ No")

            data = [{"Coeficiente": i, "Valor": str(c)}
                    for i, c in enumerate(den)]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            agregar_al_historial("Automatización", "Estabilidad", f"estable={estable}")
        except Exception as e:
            st.error(f"Error: {e}")

    # --------------------------------------------------------
    # CONSTANTES
    # --------------------------------------------------------
    st.markdown("---")
    with st.expander("📚 Constantes de automatización del canon"):
        try:
            constantes = constantes_automatizacion()
            data = [{"Constante": k, "Valor": v["valor"],
                     "Descripción": v["descripcion"]}
                    for k, v in constantes.items()]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
        except Exception:
            st.markdown(f"""
            | Constante | Valor | Descripción |
            |-----------|-------|-------------|
            | Θ₉ | {THETA9_AU}° | Ángulo pleno |
            | 0₉ | {CERO_9} | Cero helicoidal (0₉ = 1) |
            | Niveles SCADA | {NIVELES_SCADA_9} | Arquitectura |
            | Zonas HMI | {ZONAS_HMI_9} | Interfaz |
            | GDL máx | {GDL_MAX_9} | Grados de libertad |
            | Estaciones | {ESTACIONES_9} | Célula manufactura |
            | c_s,9 | {CS9} | Velocidad comunicación |
            """)

    st.markdown("---")
    st.caption("⚙️ Automatización — v2.7.0 (Canónico) — Canon NSils")


__all__ = ["render"]