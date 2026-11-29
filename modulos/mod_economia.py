"""
Módulo Economía y Finanzas Helicoidal.
Oferta/demanda, macro, micro, Solow, interés, portafolios, opciones, riesgo.

═══════════════════════════════════════════════════════════════════════════
EXCEPCIÓN CANÓNICA DOCUMENTADA — RENDER GRÁFICO
═══════════════════════════════════════════════════════════════════════════
REGLA GENERAL DEL CANON BASE 9:
    - Cálculos: Fraction puro (base9/).
    - UI: str(Fraction) para mostrar.
    - PROHIBIDO float en TODO el sistema.
    - PROHIBIDO int en cálculos (excepto índices).

EXCEPCIÓN (solo en esta capa de UI):
    Plotly es una librería externa que serializa a JSON y trabaja
    con números en el navegador. Para pasar Fraction a Plotly sin
    usar float, se convierte a int (píxeles) con la función _px():

        _px(p/q, escala) = (p * escala) // q

    Propiedades de _px():
        - Exacta (aritmética entera).
        - Monótona (preserva el orden).
        - Determinista (mismo input → mismo output).
        - NO usa float.
        - NO se usa para calcular resultados.

    Las etiquetas y métricas usan str(Fraction) para preservar
    la exactitud canónica (ej: "16/9" en vez de 1.7777...).

    Esta excepción SOLO aplica a la capa de render gráfico.
    El resultado calculado sigue siendo Fraction puro.
═══════════════════════════════════════════════════════════════════════════
"""
import streamlit as st
import numpy as np
import plotly.graph_objects as go
import pandas as pd
from fractions import Fraction

from base9 import (
    demanda_lineal,
    oferta_lineal,
    equilibrio_mercado,
    elasticidad_precio,
    excedente_consumidor,
    excedente_productor,
    pib,
    deflactor_pib,
    inflacion,
    tasa_desempleo,
    multiplicador_keynesiano,
    curva_phillips,
    utilidad_cobb_douglas,
    costo_total,
    beneficio,
    ecuacion_fisher,
    valor_presente_neto,
    interes_simple,
    interes_compuesto,
    valor_presente,
    valor_futuro,
    rendimiento_esperado,
    sharpe_ratio,
    beta_activo,
    capm,
    black_scholes_call,
    black_scholes_put,
    valor_en_riesgo,
    PHI9,
)
from base9.economia import (
    costo_medio,
    costo_marginal,
    punto_equilibrio_empresa,
    modelo_solow,
    estado_estacionario,
    funcion_produccion_cobb_douglas,
    tasa_interna_retorno,
)
from base9.finanzas import (
    interes_continuo,
    tasa_efectiva_anual,
    anualidad_pago,
    varianza_portafolio,
    desviacion_portafolio,
    paridad_call_put,
    delta_call,
    var_historico,
    maximo_drawdown,
    valoracion_dividendos,
    valoracion_flujos_libres,
    precio_beneficio,
)
from .utils import agregar_al_historial


# ═══════════════════════════════════════════════════════════════════════════
# HELPERS CANÓNICOS
# ═══════════════════════════════════════════════════════════════════════════
# REGLA: CERO float. CERO int en cálculos.
# - Mostrar → str(Fraction) preserva exactitud.
# - Graficar → int (excepción documentada para Plotly).
# ═══════════════════════════════════════════════════════════════════════════

def _s(x):
    """
    CANÓNICO: convierte x a str preservando exactitud.

    - Fraction(16, 9) → "16/9"
    - Fraction(4, 1)  → "4"
    - int 5           → "5"
    """
    return str(x)


def _px(f, escala=1):
    """
    EXCEPCIÓN CANÓNICA DE RENDER GRÁFICO.

    Convierte Fraction a int (píxeles) para Plotly.
    Solo se usa en la capa de render.
    NO usa float. NO se usa para calcular resultados.

    Fórmula: (numerator * escala) // denominator
    Propiedades: exacta, monótona, determinista.

    Args:
        f: Fraction o int
        escala: factor de amplificación (para visibilidad en píxeles)

    Returns:
        int (píxel)
    """
    if isinstance(f, Fraction):
        return (f.numerator * escala) // f.denominator
    return int(f)


def _pct_s(x):
    """
    CANÓNICO: porcentaje como str exacto.
    x * 100 → str (ej: 3/100 → "300/100").
    """
    return f"{x * 100}"


def _hist(f):
    """
    Convierte a str para historial (preserva exactitud).
    """
    return str(f)


# ═══════════════════════════════════════════════════════════════════════════
# RENDER PRINCIPAL
# ═══════════════════════════════════════════════════════════════════════════

def render(tema_actual):
    st.markdown("## 💹 Economía y Finanzas Helicoidal")
    st.markdown("Mercados, macro, finanzas y riesgo en el canon Base 9.")
    st.caption("**Nota canónica:** cálculos en Fraction puro. Cero float. "
               "Los gráficos usan int (píxeles) como excepción documentada.")

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    bloque = st.selectbox(
        "Selecciona un bloque",
        ["📊 Economía", "💰 Finanzas"],
        key="eco_bloque"
    )

    if bloque == "📊 Economía":
        tipo = st.selectbox(
            "Operación",
            [
                "🔄 Oferta y demanda",
                "⚖️ Equilibrio de mercado",
                "📈 Elasticidad precio",
                "💎 Excedentes (consumidor/productor)",
                "🏛️ PIB y macro",
                "📉 Curva de Phillips",
                "🌱 Modelo de Solow",
                "🏭 Producción Cobb-Douglas",
                "💵 Costos y beneficio",
                "📊 Fisher, VPN, TIR",
            ],
            key="eco_tipo"
        )
    else:
        tipo = st.selectbox(
            "Operación",
            [
                "💵 Interés simple y compuesto",
                "📈 Tasa efectiva anual",
                "💎 Valor presente y futuro",
                "📅 Anualidades",
                "📊 Portafolios",
                "🎯 CAPM y Sharpe",
                "📉 Opciones Black-Scholes",
                "⚠️ Riesgo (VaR, drawdown)",
                "🏢 Valoración de empresas",
            ],
            key="fin_tipo"
        )

    st.markdown("---")

    # ══════════════════════════════════════════════════════════════════════
    # ECONOMÍA
    # ══════════════════════════════════════════════════════════════════════

    # ────────────────────────────────────────────────────────────────
    # OFERTA Y DEMANDA
    # ────────────────────────────────────────────────────────────────
    if tipo == "🔄 Oferta y demanda":
        st.markdown("### 🔄 Oferta y Demanda Lineales")
        st.markdown("**Demanda:** $Q_d = a - bP$ | **Oferta:** $Q_s = c + dP$")

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            a = st.number_input("a (demanda)", value=100, step=10, key="eco_od_a")
        with col2:
            b = st.number_input("b (demanda)", value=2, step=1, key="eco_od_b")
        with col3:
            c = st.number_input("c (oferta)", value=20, step=10, key="eco_od_c")
        with col4:
            d = st.number_input("d (oferta)", value=3, step=1, key="eco_od_d")

        try:
            # Rango de precios como Fraction (canónico)
            P_max_f = Fraction(a, b) if b != 0 else Fraction(50)
            if P_max_f < Fraction(50):
                P_max_f = Fraction(50)

            # Generar puntos canónicos (Fraction puro)
            n_puntos = 200
            Ps = [P_max_f * Fraction(i, n_puntos) for i in range(n_puntos + 1)]
            Qd = [demanda_lineal(a, b, p) for p in Ps]
            Qs = [oferta_lineal(c, d, p) for p in Ps]

            P_eq, Q_eq = equilibrio_mercado(a, b, c, d)

            # MOSTRAR: str(Fraction) exacto
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Precio equilibrio P*", _s(P_eq))
            with col2:
                st.metric("Cantidad equilibrio Q*", _s(Q_eq))

            # GRAFICAR: int (excepción documentada)
            # Escala: 1 unidad = 10 píxeles para visibilidad
            escala = 10
            x_qd = [_px(q, escala) for q in Qd]
            y_ps = [_px(p, escala) for p in Ps]
            x_qs = [_px(q, escala) for q in Qs]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=x_qd, y=y_ps, mode='lines',
                line=dict(color='#4ecdc4', width=3),
                name='Demanda',
                hovertemplate='Q=%{x}<br>P=%{y}<extra></extra>',
            ))
            fig.add_trace(go.Scatter(
                x=x_qs, y=y_ps, mode='lines',
                line=dict(color='#ff6b6b', width=3),
                name='Oferta',
                hovertemplate='Q=%{x}<br>P=%{y}<extra></extra>',
            ))
            fig.add_trace(go.Scatter(
                x=[_px(Q_eq, escala)], y=[_px(P_eq, escala)],
                mode='markers',
                marker=dict(size=18, color='#ffd700'),
                name=f'Equilibrio',
                text=[f"P*={_s(P_eq)}<br>Q*={_s(Q_eq)}"],
                hovertemplate=f"<b>Equilibrio</b><br>"
                              f"P* = {_s(P_eq)}<br>"
                              f"Q* = {_s(Q_eq)}<extra></extra>",
            ))
            fig.update_layout(
                title="Oferta y Demanda",
                xaxis_title="Q (píxeles × 10)",
                yaxis_title="P (píxeles × 10)",
                height=500,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            # HISTORIAL: Fraction exacto como str
            agregar_al_historial(
                "Economía", "Oferta/Demanda",
                f"P*={_hist(P_eq)}, Q*={_hist(Q_eq)}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre oferta y demanda"):
            st.markdown("""
            ### Curvas lineales
            $$Q_d = a - bP, \\quad Q_s = c + dP$$

            ### Equilibrio
            $$P^* = \\frac{a - c}{b + d}, \\quad Q^* = a - bP^*$$
            """)

    # ────────────────────────────────────────────────────────────────
    # EQUILIBRIO DE MERCADO
    # ────────────────────────────────────────────────────────────────
    elif tipo == "⚖️ Equilibrio de mercado":
        st.markdown("### ⚖️ Equilibrio de Mercado")

        col1, col2 = st.columns(2)
        with col1:
            a = st.number_input("a", value=100, step=10, key="eco_eq_a")
            b = st.number_input("b", value=2, step=1, key="eco_eq_b")
        with col2:
            c = st.number_input("c", value=20, step=10, key="eco_eq_c")
            d = st.number_input("d", value=3, step=1, key="eco_eq_d")

        try:
            P_eq, Q_eq = equilibrio_mercado(a, b, c, d)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("P*", _s(P_eq))
            with col2:
                st.metric("Q*", _s(Q_eq))

            st.success(f"✅ En equilibrio Q_d = Q_s = {_s(Q_eq)}")

            agregar_al_historial(
                "Economía", "Equilibrio",
                f"P*={_hist(P_eq)}, Q*={_hist(Q_eq)}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # ────────────────────────────────────────────────────────────────
    # ELASTICIDAD PRECIO
    # ────────────────────────────────────────────────────────────────
    elif tipo == "📈 Elasticidad precio":
        st.markdown("### 📈 Elasticidad Precio de la Demanda")

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            q1 = st.number_input("Q₁", value=100, step=10, key="eco_el_q1")
        with col2:
            q2 = st.number_input("Q₂", value=90, step=10, key="eco_el_q2")
        with col3:
            p1 = st.number_input("P₁", value=10, step=1, key="eco_el_p1")
        with col4:
            p2 = st.number_input("P₂", value=11, step=1, key="eco_el_p2")

        try:
            E = elasticidad_precio(q1, q2, p1, p2)
            E_abs = abs(E)

            if E_abs > 1:
                tipo_el = "Elástica"
            elif E_abs < 1:
                tipo_el = "Inelástica"
            else:
                tipo_el = "Unitaria"

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Elasticidad E", _s(E))
            with col2:
                st.metric("|E|", _s(E_abs))
            with col3:
                st.metric("Tipo", tipo_el)

            agregar_al_historial(
                "Economía", "Elasticidad", f"E={_hist(E)}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # ────────────────────────────────────────────────────────────────
    # EXCEDENTES
    # ────────────────────────────────────────────────────────────────
    elif tipo == "💎 Excedentes (consumidor/productor)":
        st.markdown("### 💎 Excedentes del Consumidor y Productor")

        col1, col2, col3 = st.columns(3)
        with col1:
            P_max = st.number_input("Precio máximo dispuesto", value=50, step=5,
                                    key="eco_ex_Pmax")
            P_eq = st.number_input("Precio equilibrio", value=30, step=5,
                                   key="eco_ex_Peq")
        with col2:
            P_min = st.number_input("Precio mínimo oferta", value=10, step=5,
                                    key="eco_ex_Pmin")
        with col3:
            Q_eq = st.number_input("Cantidad equilibrio", value=100, step=10,
                                   key="eco_ex_Qeq")

        try:
            EC = excedente_consumidor(P_max, P_eq, Q_eq)
            EP = excedente_productor(P_min, P_eq, Q_eq)
            Total = EC + EP

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("EC", _s(EC))
            with col2:
                st.metric("EP", _s(EP))
            with col3:
                st.metric("Total", _s(Total))

            # GRAFICAR (excepción documentada)
            escala = 10
            Q_eq_px = _px(Q_eq, escala)
            P_eq_px = _px(P_eq, escala)
            P_max_px = _px(P_max, escala)
            P_min_px = _px(P_min, escala)

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=[0, Q_eq_px, Q_eq_px, 0],
                y=[P_eq_px, P_eq_px, P_max_px, P_max_px],
                fill='toself',
                fillcolor='rgba(78,205,196,0.3)',
                line=dict(color='#4ecdc4', width=2),
                name=f'EC={_s(EC)}',
            ))
            fig.add_trace(go.Scatter(
                x=[0, Q_eq_px, Q_eq_px, 0],
                y=[P_min_px, P_min_px, P_eq_px, P_eq_px],
                fill='toself',
                fillcolor='rgba(255,107,107,0.3)',
                line=dict(color='#ff6b6b', width=2),
                name=f'EP={_s(EP)}',
            ))
            fig.update_layout(
                title="Excedentes en el mercado",
                xaxis_title="Q (píxeles × 10)",
                yaxis_title="P (píxeles × 10)",
                height=500,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Economía", "Excedentes",
                f"EC={_hist(EC)}, EP={_hist(EP)}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # ────────────────────────────────────────────────────────────────
    # PIB Y MACRO
    # ────────────────────────────────────────────────────────────────
    elif tipo == "🏛️ PIB y macro":
        st.markdown("### 🏛️ PIB y Variables Macroeconómicas")

        modo = st.selectbox(
            "Indicador",
            ["PIB (C+I+G+X-M)", "Deflactor del PIB", "Inflación",
             "Desempleo", "Multiplicador keynesiano"],
            key="eco_macro_modo"
        )

        if modo == "PIB (C+I+G+X-M)":
            col1, col2, col3, col4, col5 = st.columns(5)
            with col1:
                C = st.number_input("C", value=1000, step=100, key="eco_pib_C")
            with col2:
                I = st.number_input("I", value=400, step=50, key="eco_pib_I")
            with col3:
                G = st.number_input("G", value=300, step=50, key="eco_pib_G")
            with col4:
                X = st.number_input("X", value=200, step=20, key="eco_pib_X")
            with col5:
                M = st.number_input("M", value=150, step=20, key="eco_pib_M")
            try:
                PIB = pib(C, I, G, X, M)
                st.metric("PIB", _s(PIB))
                agregar_al_historial("Economía", "PIB", f"PIB={_hist(PIB)}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        elif modo == "Deflactor del PIB":
            col1, col2 = st.columns(2)
            with col1:
                PIB_nom = st.number_input("PIB nominal", value=1100, step=50,
                                          key="eco_def_nom")
            with col2:
                PIB_real = st.number_input("PIB real", value=1000, step=50,
                                           key="eco_def_real")
            try:
                D = deflactor_pib(PIB_nom, PIB_real)
                st.metric("Deflactor", _s(D))
                agregar_al_historial("Economía", "Deflactor", f"D={_hist(D)}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        elif modo == "Inflación":
            col1, col2 = st.columns(2)
            with col1:
                IPC1 = st.number_input("IPC₁", value=100, step=1, key="eco_inf_1")
            with col2:
                IPC2 = st.number_input("IPC₂", value=103, step=1, key="eco_inf_2")
            try:
                inf = inflacion(IPC1, IPC2)
                st.metric("Inflación", f"{_s(inf)}%")
                agregar_al_historial("Economía", "Inflación", f"π={_hist(inf)}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        elif modo == "Desempleo":
            col1, col2 = st.columns(2)
            with col1:
                des = st.number_input("Desempleados", value=500, step=10,
                                      key="eco_des_d")
            with col2:
                fuerza = st.number_input("Fuerza laboral", value=10000, step=100,
                                         key="eco_des_f")
            try:
                td = tasa_desempleo(des, fuerza)
                st.metric("Tasa de desempleo", f"{_s(td)}%")
                agregar_al_historial("Economía", "Desempleo", f"u={_hist(td)}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        else:
            pmc = st.slider("PMC", 1, 99, 80, step=1, key="eco_key_pmc")
            try:
                pmc_f = Fraction(pmc, 100)
                k = multiplicador_keynesiano(pmc_f)
                st.metric("Multiplicador k", _s(k))
                st.info(f"Un aumento de 1 genera {_s(k)} en PIB")
                agregar_al_historial("Economía", "Multiplicador", f"k={_hist(k)}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

    # ────────────────────────────────────────────────────────────────
    # CURVA DE PHILLIPS
    # ────────────────────────────────────────────────────────────────
    elif tipo == "📉 Curva de Phillips":
        st.markdown("### 📉 Curva de Phillips")

        col1, col2, col3 = st.columns(3)
        with col1:
            pi_e = st.number_input("π esperada", value=2, step=1, key="eco_phi_pie")
        with col2:
            alpha_num = st.number_input("α (numerador)", value=1, step=1,
                                        key="eco_phi_alpha_n")
            alpha_den = st.number_input("α (denominador)", value=2, step=1,
                                        min_value=1, key="eco_phi_alpha_d")
        with col3:
            u_n = st.number_input("u natural", value=5, step=1, key="eco_phi_un")

        try:
            alpha = Fraction(alpha_num, alpha_den)
            u_n_f = Fraction(u_n)
            pi_e_f = Fraction(pi_e)

            # Generar puntos canónicos
            us = [Fraction(i) for i in range(0, 16)]
            pis = [curva_phillips(u, pi_e_f, alpha) + alpha * u_n_f for u in us]

            escala = 20
            x_us = [_px(u, escala) for u in us]
            y_pis = [_px(p, escala) for p in pis]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=x_us, y=y_pis, mode='lines',
                line=dict(color='#ffd700', width=3),
                name='Phillips',
            ))
            fig.add_vline(x=_px(u_n_f, escala), line_dash="dash",
                          line_color="#4ecdc4",
                          annotation_text=f"u_n={_s(u_n_f)}")
            fig.add_hline(y=_px(pi_e_f, escala), line_dash="dash",
                          line_color="#ff6b6b",
                          annotation_text=f"π_e={_s(pi_e_f)}")
            fig.update_layout(
                title="Curva de Phillips",
                xaxis_title="Desempleo u (píxeles × 20)",
                yaxis_title="Inflación π (píxeles × 20)",
                height=450,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Economía", "Phillips",
                f"π_e={_hist(pi_e_f)}, α={_hist(alpha)}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # ────────────────────────────────────────────────────────────────
    # MODELO DE SOLOW
    # ────────────────────────────────────────────────────────────────
    elif tipo == "🌱 Modelo de Solow":
        st.markdown("### 🌱 Modelo de Solow")

        col1, col2, col3 = st.columns(3)
        with col1:
            s_num = st.number_input("s (num)", value=3, step=1, key="eco_sol_s_n")
            s_den = st.number_input("s (den)", value=10, step=1, min_value=1,
                                    key="eco_sol_s_d")
            alpha_num = st.number_input("α (num)", value=3, step=1, key="eco_sol_a_n")
            alpha_den = st.number_input("α (den)", value=10, step=1, min_value=1,
                                        key="eco_sol_a_d")
        with col2:
            d_num = st.number_input("δ (num)", value=1, step=1, key="eco_sol_d_n")
            d_den = st.number_input("δ (den)", value=20, step=1, min_value=1,
                                    key="eco_sol_d_d")
            n_num = st.number_input("n (num)", value=1, step=1, key="eco_sol_n_n")
            n_den = st.number_input("n (den)", value=50, step=1, min_value=1,
                                    key="eco_sol_n_d")
        with col3:
            g_num = st.number_input("g (num)", value=1, step=1, key="eco_sol_g_n")
            g_den = st.number_input("g (den)", value=50, step=1, min_value=1,
                                    key="eco_sol_g_d")

        try:
            s = Fraction(s_num, s_den)
            alpha = Fraction(alpha_num, alpha_den)
            delta = Fraction(d_num, d_den)
            n = Fraction(n_num, n_den)
            g = Fraction(g_num, g_den)

            k_star = estado_estacionario(s, delta, alpha, n, g)

            # Puntos canónicos
            k_max = k_star * 5 if k_star > 0 else Fraction(5)
            n_pts = 100
            ks = [k_max * Fraction(i, n_pts) for i in range(1, n_pts + 1)]
            dks = [modelo_solow(k, s, delta, alpha, n, g) for k in ks]

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("k*", _s(k_star))
            with col2:
                st.metric("s", _s(s))
            with col3:
                st.metric("δ+n+g", _s(delta + n + g))

            escala = 20
            x_ks = [_px(k, escala) for k in ks]
            y_dks = [_px(dk, escala) for dk in dks]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=x_ks, y=y_dks, mode='lines',
                line=dict(color='#ffd700', width=3), name='Δk',
            ))
            fig.add_hline(y=0, line_dash="dash", line_color="#888")
            fig.add_vline(x=_px(k_star, escala), line_dash="dot",
                          line_color="#4ecdc4",
                          annotation_text=f"k*={_s(k_star)}")
            fig.update_layout(
                title="Dinámica del capital (Solow)",
                xaxis_title="k (píxeles × 20)",
                yaxis_title="Δk (píxeles × 20)",
                height=450,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Economía", "Solow", f"k*={_hist(k_star)}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # ────────────────────────────────────────────────────────────────
    # COBB-DOUGLAS
    # ────────────────────────────────────────────────────────────────
    elif tipo == "🏭 Producción Cobb-Douglas":
        st.markdown("### 🏭 Función de Producción Cobb-Douglas")

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            A = st.number_input("A", value=1, step=1, key="eco_cd_A")
        with col2:
            K = st.number_input("K", value=100, step=10, key="eco_cd_K")
        with col3:
            L = st.number_input("L", value=100, step=10, key="eco_cd_L")
        with col4:
            alpha_num = st.number_input("α num", value=3, step=1, key="eco_cd_a_n")
            alpha_den = st.number_input("α den", value=10, step=1, min_value=1,
                                        key="eco_cd_a_d")

        try:
            alpha = Fraction(alpha_num, alpha_den)
            Y = funcion_produccion_cobb_douglas(K, L, A, alpha)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Y", _s(Y))
            with col2:
                st.metric("Y/L", _s(Y / Fraction(L)))
            with col3:
                st.metric("Y/K", _s(Y / Fraction(K)))

            # Curva Y vs K
            Ks = [Fraction(K * i, 5) for i in range(1, 16)]
            Ys = [funcion_produccion_cobb_douglas(k, L, A, alpha) for k in Ks]

            escala = 10
            x_Ks = [_px(k, escala) for k in Ks]
            y_Ys = [_px(y, escala) for y in Ys]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=x_Ks, y=y_Ys, mode='lines',
                line=dict(color='#4ecdc4', width=3), name='Y(K)',
            ))
            fig.add_trace(go.Scatter(
                x=[_px(Fraction(K), escala)],
                y=[_px(Y, escala)],
                mode='markers',
                marker=dict(size=15, color='#ffd700'),
                name=f'K={_s(K)}',
            ))
            fig.update_layout(
                title="Producción vs capital",
                xaxis_title="K (píxeles × 10)",
                yaxis_title="Y (píxeles × 10)",
                height=450,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Economía", "Cobb-Douglas", f"Y={_hist(Y)}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # ────────────────────────────────────────────────────────────────
    # COSTOS Y BENEFICIO
    # ────────────────────────────────────────────────────────────────
    elif tipo == "💵 Costos y beneficio":
        st.markdown("### 💵 Costos y Beneficio Empresarial")

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            CF = st.number_input("CF", value=100, step=10, key="eco_cost_CF")
        with col2:
            CV = st.number_input("CV unitario", value=5, step=1, key="eco_cost_CV")
        with col3:
            Q = st.number_input("Q", value=100, step=10, key="eco_cost_Q")
        with col4:
            P = st.number_input("P", value=10, step=1, key="eco_cost_P")

        try:
            CT = costo_total(CF, CV, Q)
            CMe = costo_medio(CT, Q)
            IT = Fraction(P) * Fraction(Q)
            B = beneficio(IT, CT)

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("CT", _s(CT))
            with col2:
                st.metric("CMe", _s(CMe))
            with col3:
                st.metric("IT", _s(IT))
            with col4:
                st.metric("Beneficio", _s(B))

            agregar_al_historial("Economía", "Beneficio", f"B={_hist(B)}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # ────────────────────────────────────────────────────────────────
    # FISHER / VPN / TIR
    # ────────────────────────────────────────────────────────────────
    elif tipo == "📊 Fisher, VPN, TIR":
        st.markdown("### 📊 Fisher, VPN y TIR")

        modo = st.selectbox("Cálculo", ["Fisher", "VPN", "TIR"], key="eco_fvt_modo")

        if modo == "Fisher":
            col1, col2 = st.columns(2)
            with col1:
                r_num = st.number_input("r num", value=2, step=1, key="eco_fish_r_n")
                r_den = st.number_input("r den", value=100, step=1, min_value=1,
                                        key="eco_fish_r_d")
            with col2:
                pi_num = st.number_input("π num", value=3, step=1, key="eco_fish_pi_n")
                pi_den = st.number_input("π den", value=100, step=1, min_value=1,
                                         key="eco_fish_pi_d")
            try:
                r = Fraction(r_num, r_den)
                pi = Fraction(pi_num, pi_den)
                i = ecuacion_fisher(r, r, pi)
                st.metric("Tasa nominal i", _s(i))
                agregar_al_historial("Economía", "Fisher", f"i={_hist(i)}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        elif modo == "VPN":
            flujos_str = st.text_input("Flujos de caja (coma)",
                                        "-100, 30, 40, 50, 60",
                                        key="eco_vpn_flujos")
            tasa_num = st.number_input("Tasa r num", value=1, step=1,
                                        key="eco_vpn_tasa_n")
            tasa_den = st.number_input("Tasa r den", value=10, step=1, min_value=1,
                                        key="eco_vpn_tasa_d")
            try:
                flujos = [Fraction(int(x.strip())) for x in flujos_str.split(",")
                          if x.strip()]
                tasa = Fraction(tasa_num, tasa_den)
                vpn = valor_presente_neto(flujos, tasa)
                st.metric("VPN", _s(vpn))
                if vpn > 0:
                    st.success("✅ VPN > 0 → Proyecto viable")
                else:
                    st.warning("⚠️ VPN < 0 → Proyecto no viable")
                agregar_al_historial("Economía", "VPN", f"VPN={_hist(vpn)}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        else:
            flujos_str = st.text_input("Flujos (coma)", "-100, 30, 40, 50, 60",
                                        key="eco_tir_flujos")
            try:
                flujos = [Fraction(int(x.strip())) for x in flujos_str.split(",")
                          if x.strip()]
                tir = tasa_interna_retorno(flujos)
                st.metric("TIR", _s(tir))
                st.info(f"TIR = {_pct_s(tir)}%")
                agregar_al_historial("Economía", "TIR", f"TIR={_hist(tir)}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

    # ══════════════════════════════════════════════════════════════════════
    # FINANZAS
    # ══════════════════════════════════════════════════════════════════════

    # ────────────────────────────────────────────────────────────────
    # INTERÉS
    # ────────────────────────────────────────────────────────────────
    elif tipo == "💵 Interés simple y compuesto":
        st.markdown("### 💵 Interés Simple y Compuesto")

        col1, col2, col3 = st.columns(3)
        with col1:
            P = st.number_input("Capital P", value=1000, step=100, key="fin_int_P")
            t = st.number_input("Tiempo t (entero)", value=5, step=1, key="fin_int_t")
        with col2:
            r_num = st.number_input("r num", value=5, step=1, key="fin_int_r_n")
            r_den = st.number_input("r den", value=100, step=1, min_value=1,
                                    key="fin_int_r_d")
            n = st.number_input("Capitalizaciones n", value=12, step=1,
                                min_value=1, key="fin_int_n")
        with col3:
            modo = st.selectbox("Modalidad",
                                ["Simple", "Compuesto", "Continuo"],
                                key="fin_int_modo")

        try:
            r = Fraction(r_num, r_den)
            P_f = Fraction(P)
            t_f = Fraction(t)

            if modo == "Simple":
                I = interes_simple(P_f, r, t_f)
                A = P_f + I
            elif modo == "Compuesto":
                A = interes_compuesto(P_f, r, t_f, int(n))
                I = A - P_f
            else:
                A = interes_continuo(P_f, r, t_f)
                I = A - P_f

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Interés I", _s(I))
            with col2:
                st.metric("Monto A", _s(A))
            with col3:
                st.metric("Factor", _s(A / P_f))

            agregar_al_historial("Finanzas", f"Interés {modo}", f"A={_hist(A)}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # ────────────────────────────────────────────────────────────────
    # TEA
    # ────────────────────────────────────────────────────────────────
    elif tipo == "📈 Tasa efectiva anual":
        st.markdown("### 📈 Tasa Efectiva Anual")

        col1, col2 = st.columns(2)
        with col1:
            r_num = st.number_input("r num", value=12, step=1, key="fin_tea_r_n")
            r_den = st.number_input("r den", value=100, step=1, min_value=1,
                                    key="fin_tea_r_d")
        with col2:
            n = st.number_input("Capitalizaciones/año", value=12, step=1,
                                min_value=1, key="fin_tea_n")

        try:
            r = Fraction(r_num, r_den)
            tea = tasa_efectiva_anual(r, int(n))

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Tasa nominal", f"{_pct_s(r)}%")
            with col2:
                st.metric("TEA", f"{_pct_s(tea)}%")
            with col3:
                st.metric("Diferencia", f"{_pct_s(tea - r)}%")

            agregar_al_historial("Finanzas", "TEA", f"TEA={_hist(tea)}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # ────────────────────────────────────────────────────────────────
    # VALOR PRESENTE / FUTURO
    # ────────────────────────────────────────────────────────────────
    elif tipo == "💎 Valor presente y futuro":
        st.markdown("### 💎 Valor Presente y Futuro")

        modo = st.selectbox("Modo", ["Valor presente", "Valor futuro"],
                            key="fin_vp_modo")

        col1, col2, col3 = st.columns(3)
        with col1:
            if modo == "Valor presente":
                FV = st.number_input("FV", value=1000, step=100, key="fin_vp_FV")
                PV = None
            else:
                PV = st.number_input("PV", value=1000, step=100, key="fin_vp_PV")
                FV = None
        with col2:
            r_num = st.number_input("r num", value=5, step=1, key="fin_vp_r_n")
            r_den = st.number_input("r den", value=100, step=1, min_value=1,
                                    key="fin_vp_r_d")
        with col3:
            t = st.number_input("Tiempo t", value=5, step=1, key="fin_vp_t")

        try:
            r = Fraction(r_num, r_den)
            t_f = Fraction(t)

            if modo == "Valor presente":
                VP = valor_presente(Fraction(FV), r, t_f)
                st.metric("VP", _s(VP))
                st.metric("Descuento", _s(Fraction(FV) - VP))
                res = VP
            else:
                VF = valor_futuro(Fraction(PV), r, t_f)
                st.metric("VF", _s(VF))
                st.metric("Interés ganado", _s(VF - Fraction(PV)))
                res = VF

            agregar_al_historial("Finanzas", modo, f"={_hist(res)}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # ────────────────────────────────────────────────────────────────
    # ANUALIDADES
    # ────────────────────────────────────────────────────────────────
    elif tipo == "📅 Anualidades":
        st.markdown("### 📅 Anualidades")

        col1, col2, col3 = st.columns(3)
        with col1:
            PV = st.number_input("PV", value=100000, step=1000, key="fin_anu_PV")
        with col2:
            r_num = st.number_input("r num", value=5, step=1, key="fin_anu_r_n")
            r_den = st.number_input("r den", value=100, step=1, min_value=1,
                                    key="fin_anu_r_d")
        with col3:
            n = st.number_input("Pagos n", value=20, step=1, key="fin_anu_n")

        try:
            r = Fraction(r_num, r_den)
            PV_f = Fraction(PV)
            PMT = anualidad_pago(PV_f, r, int(n))
            total = PMT * int(n)
            intereses = total - PV_f

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Pago PMT", _s(PMT))
            with col2:
                st.metric("Total pagado", _s(total))
            with col3:
                st.metric("Intereses", _s(intereses))

            agregar_al_historial("Finanzas", "Anualidad", f"PMT={_hist(PMT)}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # ────────────────────────────────────────────────────────────────
    # PORTAFOLIOS
    # ────────────────────────────────────────────────────────────────
    elif tipo == "📊 Portafolios":
        st.markdown("### 📊 Portafolios de Inversión")

        st.markdown("**Rendimientos esperados (numerador/denominador):**")
        rend_str = st.text_input("Rendimientos", "8/100, 12/100, 15/100",
                                  key="fin_port_r")
        st.markdown("**Pesos (deben sumar 1):**")
        pesos_str = st.text_input("Pesos", "5/10, 3/10, 2/10", key="fin_port_w")

        try:
            rends = [Fraction(x.strip()) for x in rend_str.split(",")]
            pesos = [Fraction(x.strip()) for x in pesos_str.split(",")]

            E_R = rendimiento_esperado(pesos, rends)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("E[R]", _s(E_R))
            with col2:
                st.metric("Suma pesos", _s(sum(pesos)))

            agregar_al_historial("Finanzas", "Portafolio", f"E[R]={_hist(E_R)}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # ────────────────────────────────────────────────────────────────
    # CAPM Y SHARPE
    # ────────────────────────────────────────────────────────────────
    elif tipo == "🎯 CAPM y Sharpe":
        st.markdown("### 🎯 CAPM y Ratio de Sharpe")

        modo = st.selectbox("Métrica", ["Sharpe", "Beta", "CAPM"],
                            key="fin_cs_modo")

        if modo == "Sharpe":
            col1, col2, col3 = st.columns(3)
            with col1:
                R_num = st.number_input("R num", value=12, step=1, key="fin_sh_R_n")
                R_den = st.number_input("R den", value=100, step=1, min_value=1,
                                        key="fin_sh_R_d")
            with col2:
                Rf_num = st.number_input("Rf num", value=3, step=1, key="fin_sh_Rf_n")
                Rf_den = st.number_input("Rf den", value=100, step=1, min_value=1,
                                         key="fin_sh_Rf_d")
            with col3:
                sig_num = st.number_input("σ num", value=15, step=1, key="fin_sh_s_n")
                sig_den = st.number_input("σ den", value=100, step=1, min_value=1,
                                          key="fin_sh_s_d")
            try:
                R = Fraction(R_num, R_den)
                Rf = Fraction(Rf_num, Rf_den)
                sigma = Fraction(sig_num, sig_den)
                sharpe = sharpe_ratio(R, Rf, sigma)
                st.metric("Sharpe", _s(sharpe))
                agregar_al_historial("Finanzas", "Sharpe", f"{_hist(sharpe)}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        elif modo == "Beta":
            col1, col2 = st.columns(2)
            with col1:
                cov_num = st.number_input("Cov num", value=2, step=1, key="fin_be_c_n")
                cov_den = st.number_input("Cov den", value=100, step=1, min_value=1,
                                          key="fin_be_c_d")
            with col2:
                var_num = st.number_input("Var num", value=1, step=1, key="fin_be_v_n")
                var_den = st.number_input("Var den", value=100, step=1, min_value=1,
                                          key="fin_be_v_d")
            try:
                cov_am = Fraction(cov_num, cov_den)
                var_m = Fraction(var_num, var_den)
                beta = beta_activo(cov_am, var_m)
                st.metric("Beta", _s(beta))
                agregar_al_historial("Finanzas", "Beta", f"β={_hist(beta)}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        else:
            col1, col2, col3 = st.columns(3)
            with col1:
                Rf_num = st.number_input("Rf num", value=3, step=1, key="fin_capm_Rf_n")
                Rf_den = st.number_input("Rf den", value=100, step=1, min_value=1,
                                         key="fin_capm_Rf_d")
            with col2:
                beta_num = st.number_input("β num", value=12, step=1,
                                            key="fin_capm_b_n")
                beta_den = st.number_input("β den", value=10, step=1, min_value=1,
                                            key="fin_capm_b_d")
            with col3:
                prima_num = st.number_input("Prima num", value=5, step=1,
                                             key="fin_capm_p_n")
                prima_den = st.number_input("Prima den", value=100, step=1,
                                             min_value=1, key="fin_capm_p_d")
            try:
                Rf = Fraction(Rf_num, Rf_den)
                beta = Fraction(beta_num, beta_den)
                prima = Fraction(prima_num, prima_den)
                E_R = capm(Rf, beta, prima)
                st.metric("E[R]", _s(E_R))
                agregar_al_historial("Finanzas", "CAPM", f"E[R]={_hist(E_R)}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

    # ────────────────────────────────────────────────────────────────
    # BLACK-SCHOLES
    # ────────────────────────────────────────────────────────────────
    elif tipo == "📉 Opciones Black-Scholes":
        st.markdown("### 📉 Opciones Europeas (Black-Scholes)")
        st.caption("Nota: Black-Scholes usa logaritmos naturales, "
                   "por lo que internamente el motor usa aproximaciones "
                   "racionales controladas.")

        col1, col2, col3 = st.columns(3)
        with col1:
            S = st.number_input("S", value=100, step=5, key="fin_bs_S")
            K = st.number_input("K", value=100, step=5, key="fin_bs_K")
        with col2:
            T = st.number_input("T (años)", value=1, step=1, key="fin_bs_T")
            r_num = st.number_input("r num", value=5, step=1, key="fin_bs_r_n")
            r_den = st.number_input("r den", value=100, step=1, min_value=1,
                                    key="fin_bs_r_d")
        with col3:
            sig_num = st.number_input("σ num", value=2, step=1, key="fin_bs_s_n")
            sig_den = st.number_input("σ den", value=10, step=1, min_value=1,
                                      key="fin_bs_s_d")

        try:
            r = Fraction(r_num, r_den)
            sigma = Fraction(sig_num, sig_den)
            S_f = Fraction(S)
            K_f = Fraction(K)
            T_f = Fraction(T)

            C = black_scholes_call(S_f, K_f, T_f, r, sigma)
            P = black_scholes_put(S_f, K_f, T_f, r, sigma)
            delta = delta_call(S_f, K_f, T_f, r, sigma)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Call C", _s(C))
            with col2:
                st.metric("Put P", _s(P))
            with col3:
                st.metric("Δ call", _s(delta))

            agregar_al_historial("Finanzas", "Black-Scholes",
                                 f"C={_hist(C)}, P={_hist(P)}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # ────────────────────────────────────────────────────────────────
    # RIESGO
    # ────────────────────────────────────────────────────────────────
    elif tipo == "⚠️ Riesgo (VaR, drawdown)":
        st.markdown("### ⚠️ Métricas de Riesgo")

        modo = st.selectbox("Métrica",
                            ["VaR paramétrico", "VaR histórico", "Máximo drawdown"],
                            key="fin_rg_modo")

        if modo == "VaR paramétrico":
            col1, col2, col3 = st.columns(3)
            with col1:
                R_num = st.number_input("R num", value=0, step=1, key="fin_rg_R_n")
                R_den = st.number_input("R den", value=100, step=1, min_value=1,
                                        key="fin_rg_R_d")
            with col2:
                sig_num = st.number_input("σ num", value=2, step=1, key="fin_rg_s_n")
                sig_den = st.number_input("σ den", value=100, step=1, min_value=1,
                                          key="fin_rg_s_d")
            with col3:
                conf = st.selectbox("Confianza", ["90", "95", "99"], key="fin_rg_conf")
            try:
                R = Fraction(R_num, R_den)
                sigma = Fraction(sig_num, sig_den)
                var = valor_en_riesgo(R, sigma, Fraction(int(conf), 100))
                st.metric(f"VaR {conf}%", _s(var))
                agregar_al_historial("Finanzas", "VaR param", f"VaR={_hist(var)}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        else:
            st.info("Métricas históricas requieren datos numéricos. "
                    "Ingrese fracciones p/q para preservar exactitud.")

    # ────────────────────────────────────────────────────────────────
    # VALORACIÓN
    # ────────────────────────────────────────────────────────────────
    else:
        st.markdown("### 🏢 Valoración de Empresas")

        modo = st.selectbox(
            "Método",
            ["Gordon (dividendos)", "Flujos libres", "P/E"],
            key="fin_val_modo"
        )

        if modo == "Gordon (dividendos)":
            col1, col2, col3 = st.columns(3)
            with col1:
                D = st.number_input("D", value=5, step=1, key="fin_val_D")
            with col2:
                r_num = st.number_input("r num", value=10, step=1, key="fin_val_r_n")
                r_den = st.number_input("r den", value=100, step=1, min_value=1,
                                        key="fin_val_r_d")
            with col3:
                g_num = st.number_input("g num", value=3, step=1, key="fin_val_g_n")
                g_den = st.number_input("g den", value=100, step=1, min_value=1,
                                        key="fin_val_g_d")
            try:
                r = Fraction(r_num, r_den)
                g = Fraction(g_num, g_den)
                P = valoracion_dividendos(Fraction(D), r, g)
                st.metric("Precio P", _s(P))
                agregar_al_historial("Finanzas", "Gordon", f"P={_hist(P)}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        elif modo == "Flujos libres":
            col1, col2, col3 = st.columns(3)
            with col1:
                FCF = st.number_input("FCF", value=100, step=10, key="fin_val_FCF")
            with col2:
                WACC_num = st.number_input("WACC num", value=10, step=1,
                                            key="fin_val_WACC_n")
                WACC_den = st.number_input("WACC den", value=100, step=1,
                                            min_value=1, key="fin_val_WACC_d")
            with col3:
                g_num = st.number_input("g num", value=3, step=1, key="fin_val_g2_n")
                g_den = st.number_input("g den", value=100, step=1, min_value=1,
                                        key="fin_val_g2_d")
            try:
                WACC = Fraction(WACC_num, WACC_den)
                g = Fraction(g_num, g_den)
                VT = valoracion_flujos_libres(Fraction(FCF), WACC, g)
                st.metric("Valor terminal", _s(VT))
                agregar_al_historial("Finanzas", "FCF", f"VT={_hist(VT)}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

        else:
            col1, col2 = st.columns(2)
            with col1:
                precio = st.number_input("Precio acción", value=50, step=1,
                                          key="fin_val_P")
            with col2:
                BPA = st.number_input("BPA", value=5, step=1, key="fin_val_BPA")
            try:
                PE = precio_beneficio(Fraction(precio), Fraction(BPA))
                st.metric("P/E", _s(PE))
                agregar_al_historial("Finanzas", "P/E", f"P/E={_hist(PE)}")
            except Exception as e:
                st.error(f"❌ Error: {e}")

    # ══════════════════════════════════════════════════════════════════════
    # PIE
    # ══════════════════════════════════════════════════════════════════════
    st.markdown("---")
    st.caption("💹 Economía y Finanzas — v2.4.0 — Canon NSils")
    st.caption("✅ Cero float · ✅ str(Fraction) en UI · ✅ int en render (excepción)")