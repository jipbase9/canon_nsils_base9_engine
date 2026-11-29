# -*- coding: utf-8 -*-
"""
Módulo Química Helicoidal - INTERFAZ STREAMLIT.

Átomos, enlaces, reacciones y ácidos/bases en el canon Base 9.

NOTA CANÓNICA:
    Los cálculos usan $\text{Fraction}$. La UI convierte a $\text{float}$ SOLO
    para mostrar y graficar con $\text{plotly}$.
    El factor radial $\phi_9^{2r/324}$ solo se define en la retícula
    de $u_9 = 36$ ($r$ debe ser múltiplo de $36$).
"""

import streamlit as st
import numpy as np
import plotly.graph_objects as go

from base9 import (
    niveles_energia_atomico,
    configuracion_electronica,
    energia_enlace_coulomb_cuadrado,
    energia_enlace_covalente_cuadrado,
    longitud_enlace,
    angulo_enlace_helicoidal,
    velocidad_reaccion,
    ecuacion_arrhenius,
    equilibrio_kc,
    ley_henry,
    ley_raoult,
    entalpia_reaccion,
    entropia_reaccion,
    energia_libre_gibbs,
    espontaneidad,
    ph_desde_concentracion,
    poh_desde_concentracion,
    ph_desde_poh,
    constante_acidez_desde_Ka,
    buffer_hasselbalch,
    vida_media_primer_orden,
    vida_media_segundo_orden,
    PHI9, PI9, E9,
)
from base9.quimica import (
    numero_atomico_helicoidal,
    constante_equilibrio_gibbs,
    ph_neutro,
    constantes_quimicas,
    R_9, K_B_9, N_A_9, E_9_Q, E_ION_H_9,
    NIVELES_CANON, PH_NEUTRO_9,
)
from .utils import agregar_al_historial


# ============================================================
# CONSTANTES DE LA RETÍCULA ($u_9 = 36$, $\Theta_9 = 324$)
# ============================================================
U9 = 36
THETA9 = 324


# ============================================================
# HELPERS
# ============================================================

def _a_float(x):
    """Convierte $\text{Fraction}$/$\text{Decimal}$ a $\text{float}$ SOLO para mostrar/graficar."""
    try:
        return float(x)
    except (TypeError, ValueError):
        return x


def _ajustar_a_reticula(r):
    """Ajusta $r$ al múltiplo de $u_9 = 36$ más cercano (mínimo $36$)."""
    multiplo = round(r / U9) * U9
    if multiplo < U9:
        multiplo = U9
    return int(multiplo)


# ============================================================
# RENDER
# ============================================================

def render(tema_actual):
    st.markdown("## Química Helicoidal")
    st.markdown("Átomos, enlaces, reacciones y ácidos/bases en el canon Base 9.")
    st.caption(r"**Nota canónica:** los cálculos usan $\text{Fraction}$. La UI convierte a $\text{float}$ solo para graficar.")

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    tipo = st.selectbox(
        "Selecciona una operación",
        [
            "Niveles de energía atómicos",
            "Configuración electrónica",
            "Energía de enlace (Coulomb)^2",
            "Energía de enlace covalente^2",
            "Longitud y ángulo de enlace",
            "Velocidad de reacción",
            "Ecuación de Arrhenius",
            "Equilibrio Kc",
            "Leyes de Henry y Raoult",
            "Termoquímica (dH, dS, dG)",
            "Ácidos y bases (pH9, pOH9)",
            "Buffer de Henderson-Hasselbalch",
            "Cinética (vida media)",
        ],
        key="quim_tipo",
    )

    st.markdown("---")

    # --------------------------------------------------------
    # 1. NIVELES DE ENERGÍA ($E_n$)
    # --------------------------------------------------------
    if tipo == "Niveles de energía atómicos":
        st.markdown("### Niveles de Energía Atómicos")
        st.markdown(r"**Fórmula:** $E_n = -13.6 \cdot \frac{Z^2}{n^2} \cdot \frac{81}{256}\text{ eV}$")

        col1, col2 = st.columns(2)
        with col1:
            Z = st.number_input("Número atómico $Z$", value=1, step=1, min_value=1,
                                max_value=27, key="quim_niv_Z")
        with col2:
            n_max = st.slider("Nivel máximo $n$", 1, 27, 9, key="quim_niv_nmax")

        try:
            niveles = {}
            for n in NIVELES_CANON:
                if n <= n_max:
                    niveles[n] = niveles_energia_atomico(n, Z)

            filas_niveles = [
                f"| ${n}$ | ${_a_float(E):.6f}$ |"
                for n, E in sorted(niveles.items())
            ]
            st.markdown("| $n$ | $E_n\ (\text{eV})$ |\n|---|---|\n" + "\n".join(filas_niveles))

            ns = list(niveles.keys())
            Es = [_a_float(E) for E in niveles.values()]

            fig = go.Figure()
            for n, E in zip(ns, Es):
                fig.add_trace(go.Scatter(
                    x=[0, 1], y=[E, E],
                    mode='lines',
                    line=dict(color='#4ecdc4', width=3),
                    showlegend=False,
                ))
                fig.add_annotation(x=1.05, y=E, text=f"n={n}",
                                   showarrow=False, font=dict(color=color_texto))
            fig.update_layout(
                title=f"Niveles de energía (Z={Z})",
                xaxis=dict(showticklabels=False),
                yaxis_title="Energía (eV)",
                height=500,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            col1, col2, col3 = st.columns(3)
            with col1:
                E1 = niveles.get(1, 0)
                st.metric("$E_1$", f"{_a_float(E1):.4f} eV")
            with col2:
                st.metric("$Z$", Z)
            with col3:
                st.metric("$E_{\\text{ion},H9}$", f"{_a_float(E_ION_H_9):.4f} eV")

            agregar_al_historial("Química", "Niveles", f"Z={Z}, n_max={n_max}")
        except Exception as e:
            st.error(f"Error: {e}")

        with st.expander("Sobre los niveles atómicos"):
            st.markdown(r"""
            ### Fórmula
            $$E_n = -13.6 \cdot \frac{Z^2}{n^2} \cdot \frac{81}{256}\text{ eV}$$

            ### Niveles permitidos del canon
            $$n \in \{1, 2, 3, 4, 6, 8, 9, 12, 16, 18, 24, 27\}$$
            """)

    # --------------------------------------------------------
    # 2. CONFIGURACIÓN ELECTRÓNICA
    # --------------------------------------------------------
    elif tipo == "Configuración electrónica":
        st.markdown("### Configuración Electrónica")

        n_electrones = st.number_input("Número de electrones", value=11,
                                       min_value=1, max_value=50, step=1,
                                       key="quim_conf_n")

        try:
            config = configuracion_electronica(int(n_electrones))

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Electrones", int(n_electrones))
            with col2:
                st.metric("Orbitales usados", len(config))

            notacion = " ".join(f"{orb}{oc}" for orb, oc in config)
            st.code(notacion, language="text")

            filas_config = [f"| ${orb}$ | ${oc}$ |" for orb, oc in config]
            st.markdown("| Orbital | Electrones |\n|---|---|\n" + "\n".join(filas_config))

            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=[orb for orb, _ in config],
                y=[oc for _, oc in config],
                marker_color='#ffd700',
                text=[str(oc) for _, oc in config],
                textposition='outside',
            ))
            fig.update_layout(
                title=f"Distribución electrónica ({n_electrones} e-)",
                xaxis_title="Orbital", yaxis_title="Electrones",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Química", "Configuración", f"{n_electrones} e-")
        except Exception as e:
            st.error(f"Error: {e}")

    # --------------------------------------------------------
    # 3. ENERGÍA DE ENLACE ($\text{Coulomb}^2$)
    # --------------------------------------------------------
    elif tipo == "Energía de enlace (Coulomb)^2":
        st.markdown("### Energía de Enlace $(\text{Coulomb})^2$")
        st.markdown(r"**Fórmula canónica:** $E^2 = \left(\frac{k_9 q_1 q_2}{r}\right)^2 \cdot \phi_9^{2r/324}$")
        st.caption(r"El canon devuelve el cuadrado de la energía ($E^2$, evita la raíz).")

        st.info(
            rf"**Restricción canónica:** el factor radial $\phi_9^{{2r/324}}$ "
            rf"solo se define en la retícula de $u_9 = {U9}$. "
            rf"Por lo tanto, **$r$ debe ser múltiplo de ${U9}$**."
        )

        col1, col2, col3 = st.columns(3)
        with col1:
            q1 = st.number_input("Carga $q_1$", value=1.0, step=0.1, key="quim_cb_q1")
        with col2:
            q2 = st.number_input("Carga $q_2$", value=-1.0, step=0.1, key="quim_cb_q2")
        with col3:
            r_raw = st.number_input(
                rf"Distancia $r$ (múltiplo de ${U9}$)",
                value=float(U9),
                step=float(U9),
                min_value=float(U9),
                key="quim_cb_r",
                help=rf"Debe ser múltiplo de $u_9 = {U9}$ (retícula helicoidal)",
            )

        r_ajustado = _ajustar_a_reticula(r_raw)
        if r_ajustado != r_raw:
            st.warning(
                rf"$r = {r_raw}$ no es múltiplo de ${U9}$. "
                rf"Se ajustó automáticamente a $r = {r_ajustado}$."
            )
            r = r_ajustado
        else:
            r = r_raw

        try:
            E2 = energia_enlace_coulomb_cuadrado(q1, q2, r)
            factor = _a_float(PHI9) ** (2 * r / THETA9)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("$E^2$ (exacto)", f"${E2}$")
            with col2:
                st.metric("$E^2$ (decimal)", f"{_a_float(E2):.6f}")
            with col3:
                st.metric("$r$ usado", rf"${r}\ (= {r//U9} \cdot u_9)$")

            st.markdown(
                rf"**Factor radial:** $\phi_9^{{2 \cdot {r}/{THETA9}}} "
                rf"= \phi_9^{{{2*r}/{THETA9}}} = {factor:.6f}$"
            )

            r_min = U9
            r_max = 10 * U9
            rs = np.arange(r_min, r_max + 1, U9)
            E2s = []
            for ri in rs:
                try:
                    E2s.append(_a_float(energia_enlace_coulomb_cuadrado(q1, q2, int(ri))))
                except Exception:
                    E2s.append(np.nan)

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=rs, y=E2s, mode='lines+markers',
                line=dict(color='#ff6b6b', width=3),
                marker=dict(size=10, color='#ff6b6b'),
                name='E^2(r) en retícula'
            ))
            fig.add_trace(go.Scatter(
                x=[r], y=[_a_float(E2)],
                mode='markers',
                marker=dict(size=20, color='#ffd700', symbol='star'),
                name=f'r={r}'
            ))
            fig.update_layout(
                title=f"Energía^2 de enlace vs r (múltiplos de u9 = {U9})",
                xaxis_title=f"r (múltiplos de {U9})",
                yaxis_title="E^2",
                height=450,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Química", "Coulomb^2", f"E^2={E2}, r={r}")
        except Exception as e:
            st.error(f"Error: {e}")
            st.caption(rf"Sugerencia: prueba con $r$ múltiplo de ${U9}$ (${U9}$, ${2*U9}$, ${3*U9}$, $\dots$).")

        with st.expander("Sobre el enlace de Coulomb"):
            st.markdown(rf"""
            ### Energía de Coulomb (cuadrado)
            $$E^2 = \left(\frac{{k_9 q_1 q_2}}{{r}}\right)^2 \cdot \phi_9^{{2r/324}}$$

            - Cargas opuestas: $E^2 > 0$
            - Mismas cargas: también $E^2 > 0$
            - El **signo** se pierde al elevar al cuadrado

            ### Restricción de la retícula
            El factor radial $\phi_9^{{2r/324}}$ **solo se define** cuando $r$
            es múltiplo de $u_9 = {U9}$.

            **Valores válidos de $r$:** ${U9}$, ${2*U9}$, ${3*U9}$, ${4*U9}$, $\dots$
            """)

    # --------------------------------------------------------
    # 4. ENERGÍA DE ENLACE COVALENTE ($E^2$)
    # --------------------------------------------------------
    elif tipo == "Energía de enlace covalente^2":
        st.markdown("### Energía de Enlace Covalente $^2$")
        st.markdown(r"**Fórmula:** $E^2 = E_A \cdot E_B$")

        col1, col2 = st.columns(2)
        with col1:
            EA = st.number_input("$E_A$", value=4.0, step=0.1, key="quim_cv_EA")
        with col2:
            EB = st.number_input("$E_B$", value=9.0, step=0.1, key="quim_cv_EB")

        try:
            E2 = energia_enlace_covalente_cuadrado(EA, EB)
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("$E_A$", EA)
            with col2:
                st.metric("$E_B$", EB)
            with col3:
                st.metric("$E^2$ (enlace)", f"${E2}$")
            agregar_al_historial("Química", "Covalente^2", f"E^2={E2}")
        except Exception as e:
            st.error(f"Error: {e}")

        with st.expander("Sobre el enlace covalente"):
            st.markdown(r"""
            La **energía de enlace covalente $^2$** (media geométrica al cuadrado):

            $$E^2 = E_A \cdot E_B$$

            Es equivalente a $(E_A \cdot E_B)$ — la raíz de la media geométrica
            no se calcula en el canon.
            """)

    # --------------------------------------------------------
    # 5. LONGITUD Y ÁNGULO DE ENLACE
    # --------------------------------------------------------
    elif tipo == "Longitud y ángulo de enlace":
        st.markdown("### Longitud y Ángulo de Enlace")
        modo = st.selectbox("Tipo", ["Longitud", "Ángulo"], key="quim_len_modo")

        if modo == "Longitud":
            st.markdown(r"**Fórmula:** $r = r_0 \cdot \phi_9^{-1/9} \cdot f$")
            col1, col2 = st.columns(2)
            with col1:
                r0 = st.number_input("$r_0$", value=1.0, step=0.1, key="quim_len_r0")
            with col2:
                factor = st.number_input("Factor $f$", value=1.0, step=0.1, key="quim_len_f")
            try:
                r = longitud_enlace(r0, factor)
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("$r$", f"${r}$")
                with col2:
                    st.metric(r"$\phi_9^{-1/9}$", f"{_a_float(PHI9)**(-1/9):.6f}")
                agregar_al_historial("Química", "Longitud", f"r={r}")
            except Exception as e:
                st.error(f"Error: {e}")
        else:
            st.markdown("**Ángulo según número de pares de electrones**")
            n = st.slider("Pares de electrones", 2, 6, 4, key="quim_len_n")
            try:
                ang = angulo_enlace_helicoidal(n)
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Pares", n)
                with col2:
                    st.metric("Ángulo", rf"${ang}^\circ$")
                filas_ang = [
                    f"| ${k}$ | ${angulo_enlace_helicoidal(k)}^\circ$ |"
                    for k in [2, 3, 4, 5, 6]
                ]
                st.markdown("| Pares | Ángulo |\n|---|---|\n" + "\n".join(filas_ang))
                agregar_al_historial("Química", "Ángulo", f"{ang} deg")
            except Exception as e:
                st.error(f"Error: {e}")

    # --------------------------------------------------------
    # 6. VELOCIDAD DE REACCIÓN
    # --------------------------------------------------------
    elif tipo == "Velocidad de reacción":
        st.markdown("### Velocidad de Reacción")
        st.markdown(r"**Fórmula:** $v = k [A]^a [B]^b$")

        col1, col2 = st.columns(2)
        with col1:
            k = st.number_input("Constante $k$", value=1.0, step=0.1, key="quim_vel_k")
            a_orden = st.number_input("Orden de $A$ ($a$)", value=1.0, step=0.5, key="quim_vel_oa")
        with col2:
            A_conc = st.number_input("$[A]$", value=1.0, step=0.1, key="quim_vel_A")
            B_conc = st.number_input("$[B]$", value=1.0, step=0.1, key="quim_vel_B")

        b_orden = st.number_input("Orden de $B$ ($b$)", value=1.0, step=0.5, key="quim_vel_ob")

        try:
            v = velocidad_reaccion(k, [A_conc, B_conc], [a_orden, b_orden])
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("$v$", f"${v}$")
            with col2:
                st.metric("Orden total", f"${a_orden + b_orden}$")
            with col3:
                st.metric("$k$", k)
            agregar_al_historial("Química", "Velocidad", f"v={v}")
        except Exception as e:
            st.error(f"Error: {e}")

    # --------------------------------------------------------
    # 7. ARRHENIUS
    # --------------------------------------------------------
    elif tipo == "Ecuación de Arrhenius":
        st.markdown("### Ecuación de Arrhenius Helicoidal")
        st.markdown(r"**Fórmula:** $k = A \cdot e_9^{-E_a/(R_9 T)}$")
        st.caption(r"**Nota canónica:** $-E_a/(R_9 T)$ debe ser entero para resultado exacto.")

        col1, col2 = st.columns(2)
        with col1:
            A = st.number_input("Factor $A$", value=1.0, step=0.1, key="quim_arr_A")
            Ea = st.number_input("Energía de activación $E_a$", value=81.0,
                                 step=9.0, key="quim_arr_Ea")
        with col2:
            T = st.number_input("Temperatura $T$", value=81.0, step=9.0,
                                min_value=1.0, key="quim_arr_T")
            R = st.number_input("$R_9$", value=1.0, step=0.5, key="quim_arr_R")

        try:
            k = ecuacion_arrhenius(A, Ea, T, R)
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("$k$", f"{_a_float(k):.6e}")
            with col2:
                exp_val = -Ea / (R * T)
                st.metric(r"$-E_a/(R_9 T)$", f"{exp_val:.4f}")
            with col3:
                st.metric("$T$", f"{T:.1f}")

            # Graficar solo valores donde el exponente es entero
            Ts = np.linspace(100, 1000, 50)
            ks = []
            for ti in Ts:
                try:
                    ks.append(_a_float(ecuacion_arrhenius(A, Ea, ti, R)))
                except Exception:
                    ks.append(np.nan)

            fig = go.Figure()
            fig.add_trace(go.Scatter(x=Ts, y=ks, mode='lines+markers',
                                     line=dict(color='#ffd700', width=3),
                                     marker=dict(size=6),
                                     name='k(T)'))
            fig.add_trace(go.Scatter(x=[T], y=[_a_float(k)], mode='markers',
                                     marker=dict(size=15, color='#4ecdc4'),
                                     name=f'T={T}'))
            fig.update_layout(
                title=f"Arrhenius (Ea={Ea})",
                xaxis_title="T", yaxis_title="k(T)",
                height=450,
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)
            agregar_al_historial("Química", "Arrhenius", f"k={_a_float(k):.4e}")
        except Exception as e:
            st.error(f"Error: {e}")
            st.info(
                r"Sugerencia: el canon exige que $-E_a/(R_9 T)$ sea entero. "
                r"Prueba con $E_a = 81$, $T = 81$, $R_9 = 1 \implies \text{exponente} = -1$."
            )

        with st.expander("Sobre Arrhenius"):
            st.markdown(r"""
            ### Ecuación de Arrhenius
            $$k = A \cdot e_9^{-E_a/(R_9 T)}$$

            ### Restricción canónica
            El exponente $-E_a/(R_9 T)$ debe ser **entero** para que el
            resultado sea exacto en $\text{Fraction}$.

            ### Valores válidos de ejemplo
            - $E_a = 81, R_9 = 1, T = 81 \implies \text{exponente} = -1$
            - $E_a = 162, R_9 = 1, T = 81 \implies \text{exponente} = -2$
            - $E_a = 729, R_9 = 9, T = 81 \implies \text{exponente} = -1$
            """)

    # --------------------------------------------------------
    # 8. EQUILIBRIO $K_c$
    # --------------------------------------------------------
    elif tipo == "Equilibrio Kc":
        st.markdown("### Constante de Equilibrio $K_c$")
        st.markdown(r"**Fórmula:** $K_c = \frac{\prod [\text{productos}]}{\prod [\text{reactivos}]}$")

        col1, col2 = st.columns(2)
        with col1:
            productos_str = st.text_input("Productos (coma)", "1.0, 1.0", key="quim_kc_prod")
        with col2:
            reactivos_str = st.text_input("Reactivos (coma)", "0.5, 0.5", key="quim_kc_reac")

        try:
            productos = [float(x.strip()) for x in productos_str.split(",") if x.strip()]
            reactivos = [float(x.strip()) for x in reactivos_str.split(",") if x.strip()]
            Kc = equilibrio_kc(productos, reactivos)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("$K_c$", f"{_a_float(Kc):.6f}")
            with col2:
                st.metric("Productos", str(productos))
            with col3:
                st.metric("Reactivos", str(reactivos))

            if _a_float(Kc) > 1:
                st.info("Favorece productos")
            elif _a_float(Kc) < 1:
                st.info("Favorece reactivos")
            else:
                st.info("Equilibrio")

            agregar_al_historial("Química", "Kc", f"Kc={Kc}")
        except Exception as e:
            st.error(f"Error: {e}")

    # --------------------------------------------------------
    # 9. HENRY Y RAOULT
    # --------------------------------------------------------
    elif tipo == "Leyes de Henry y Raoult":
        st.markdown("### Leyes de Henry y Raoult")
        modo = st.selectbox("Ley", ["Henry", "Raoult"], key="quim_hr_modo")

        if modo == "Henry":
            st.markdown(r"**Fórmula:** $C = k_H \cdot P$")
            col1, col2 = st.columns(2)
            with col1:
                kH = st.number_input("$k_H$", value=1.0, step=0.1, key="quim_hr_kH")
            with col2:
                P = st.number_input("Presión $P$", value=1.0, step=0.1, key="quim_hr_P")
            try:
                C = ley_henry(kH, P)
                st.metric("$C$", f"${C}$")
                agregar_al_historial("Química", "Henry", f"C={C}")
            except Exception as e:
                st.error(f"Error: {e}")
        else:
            st.markdown(r"**Fórmula:** $P = (1 - x_{\text{soluto}}) \cdot P_{\text{puro}}$")
            col1, col2 = st.columns(2)
            with col1:
                x_sol = st.number_input("$x_{\\text{soluto}}$", value=0.1, step=0.05,
                                        min_value=0.0, max_value=1.0, key="quim_hr_x")
            with col2:
                P_puro = st.number_input("$P_{\\text{puro}}$", value=1.0, step=0.1, key="quim_hr_Pp")
            try:
                P = ley_raoult(x_sol, P_puro)
                st.metric("$P$", f"${P}$")
                agregar_al_historial("Química", "Raoult", f"P={P}")
            except Exception as e:
                st.error(f"Error: {e}")

    # --------------------------------------------------------
    # 10. TERMOQUÍMICA ($\Delta H, \Delta S, \Delta G$)
    # --------------------------------------------------------
    elif tipo == "Termoquímica (dH, dS, dG)":
        st.markdown("### Termoquímica")
        st.markdown(r"**Fórmulas:** $\Delta H = \sum H_p - \sum H_r$ | $\Delta G = \Delta H - T\Delta S$")

        col1, col2, col3 = st.columns(3)
        with col1:
            Hp_str = st.text_input("$H$ productos", "100, 50", key="quim_tq_Hp")
        with col2:
            Hr_str = st.text_input("$H$ reactivos", "80, 40", key="quim_tq_Hr")
        with col3:
            T = st.number_input("Temperatura $T$", value=300.0, step=10.0, key="quim_tq_T")

        Sp_str = st.text_input("$S$ productos", "50, 30", key="quim_tq_Sp")
        Sr_str = st.text_input("$S$ reactivos", "40, 20", key="quim_tq_Sr")

        try:
            Hp = [float(x.strip()) for x in Hp_str.split(",") if x.strip()]
            Hr = [float(x.strip()) for x in Hr_str.split(",") if x.strip()]
            Sp = [float(x.strip()) for x in Sp_str.split(",") if x.strip()]
            Sr = [float(x.strip()) for x in Sr_str.split(",") if x.strip()]

            dH = entalpia_reaccion(Hp, Hr)
            dS = entropia_reaccion(Sp, Sr)
            dG = energia_libre_gibbs(dH, T, dS)
            esp = espontaneidad(dG)

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric(r"$\Delta H$", f"${dH}$")
            with col2:
                st.metric(r"$\Delta S$", f"${dS}$")
            with col3:
                st.metric(r"$\Delta G$", f"${dG}$")
            with col4:
                st.metric("Espontaneidad", str(esp))

            dH_f = _a_float(dH)
            dS_f = _a_float(dS)
            dG_f = _a_float(dG)

            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=["dH", "T*dS", "dG"],
                y=[dH_f, T * dS_f, dG_f],
                marker_color=['#ff6b6b', '#4ecdc4', '#ffd700'],
                text=[f"{v:.2f}" for v in [dH_f, T * dS_f, dG_f]],
                textposition='outside',
            ))
            fig.update_layout(
                title="Balance termoquímico",
                yaxis_title="Energía",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Química", "Termoquímica", f"dG={dG}, {esp}")
        except Exception as e:
            st.error(f"Error: {e}")

    # --------------------------------------------------------
    # 11. ÁCIDOS Y BASES ($\text{pH}_9, \text{pOH}_9$)
    # --------------------------------------------------------
    elif tipo == "Ácidos y bases (pH9, pOH9)":
        st.markdown("### Ácidos y Bases Helicoidales")
        st.markdown(r"**Fórmula:** $\text{pH}_9 = -\log_9([\text{H}^+])$ | $\text{pH}_9 + \text{pOH}_9 = 9$")
        st.caption(r"**Nota canónica:** $[\text{H}^+]$ debe ser potencia de $9$ para resultado exacto.")

        modo = st.selectbox(
            "Modo",
            ["pH desde [H+]", "pOH desde [OH-]", "pH desde pOH", "pKa"],
            key="quim_ph_modo",
        )

        if modo == "pH desde [H+]":
            opciones = {
                r"$9^0 = 1$": 1.0,
                r"$9^{-1} = \frac{1}{9} = 0.111\dots$": 1/9,
                r"$9^{-2} = \frac{1}{81} = 0.0123\dots$": 1/81,
                r"$9^{-3} = \frac{1}{729} = 0.00137\dots$": 1/729,
                r"$9^{-4} = \frac{1}{6561} = 0.000152\dots$": 1/6561,
            }
            sel = st.selectbox(r"Concentración $[\text{H}^+]$", list(opciones.keys()),
                               key="quim_ph_H_opciones")
            H_conc = opciones[sel]

            try:
                ph = ph_desde_concentracion(H_conc)
                pOH = ph_desde_poh(ph)
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric(r"$\text{pH}_9$", f"${ph}$")
                with col2:
                    st.metric(r"$\text{pOH}_9$", f"${pOH}$")
                with col3:
                    ph_f = _a_float(ph)
                    st.metric("Tipo",
                              "Ácido" if ph_f < 4.5 else ("Base" if ph_f > 4.5 else "Neutro"))
                agregar_al_historial("Química", "pH", f"pH={ph}")
            except Exception as e:
                st.error(f"Error: {e}")

        elif modo == "pOH desde [OH-]":
            opciones = {
                r"$9^0 = 1$": 1.0,
                r"$9^{-1} = \frac{1}{9} = 0.111\dots$": 1/9,
                r"$9^{-2} = \frac{1}{81} = 0.0123\dots$": 1/81,
                r"$9^{-3} = \frac{1}{729} = 0.00137\dots$": 1/729,
                r"$9^{-4} = \frac{1}{6561} = 0.000152\dots$": 1/6561,
            }
            sel = st.selectbox(r"Concentración $[\text{OH}^-]$", list(opciones.keys()),
                               key="quim_ph_OH_opciones")
            OH_conc = opciones[sel]

            try:
                pOH = poh_desde_concentracion(OH_conc)
                ph = ph_desde_poh(pOH)
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric(r"$\text{pOH}_9$", f"${pOH}$")
                with col2:
                    st.metric(r"$\text{pH}_9$", f"${ph}$")
                with col3:
                    ph_f = _a_float(ph)
                    st.metric("Tipo",
                              "Ácido" if ph_f < 4.5 else ("Base" if ph_f > 4.5 else "Neutro"))
                agregar_al_historial("Química", "pOH", f"pOH={pOH}")
            except Exception as e:
                st.error(f"Error: {e}")

        elif modo == "pH desde pOH":
            pOH = st.number_input(r"$\text{pOH}$", value=4.5, step=0.5, key="quim_ph_pOH")
            try:
                ph = ph_desde_poh(pOH)
                col1, col2 = st.columns(2)
                with col1:
                    st.metric(r"$\text{pOH}$", f"{pOH:.4f}")
                with col2:
                    st.metric(r"$\text{pH}$", f"${ph}$")
                agregar_al_historial("Química", "pH<-pOH", f"pH={ph}")
            except Exception as e:
                st.error(f"Error: {e}")

        else:
            opciones_Ka = {
                r"$9^{-1} = \frac{1}{9}$": 1/9,
                r"$9^{-2} = \frac{1}{81}$": 1/81,
                r"$9^{-3} = \frac{1}{729}$": 1/729,
                r"$9^{-4} = \frac{1}{6561}$": 1/6561,
            }
            sel = st.selectbox(r"$K_a$", list(opciones_Ka.keys()),
                               key="quim_ph_Ka_opciones")
            Ka = opciones_Ka[sel]
            try:
                pKa = constante_acidez_desde_Ka(Ka)
                st.metric(r"$\text{p}K_a$", f"${pKa}$")
                agregar_al_historial("Química", "pKa", f"pKa={pKa}")
            except Exception as e:
                st.error(f"Error: {e}")

        with st.expander("Sobre ácidos y bases"):
            st.markdown(rf"""
            ### $\text{pH}$ helicoidal
            $$\text{pH}_9 = -\log_9([\text{H}^+])$$

            ### Relación $\text{pH}$–$\text{pOH}$
            $$\text{pH}_9 + \text{pOH}_9 = 9$$

            ### $\text{pH}$ neutro
            $$\text{pH}_{{\text{neutro}}} = {PH_NEUTRO_9} = 4.5$$
            """)

    # --------------------------------------------------------
    # 12. HENDERSON-HASSELBALCH
    # --------------------------------------------------------
    elif tipo == "Buffer de Henderson-Hasselbalch":
        st.markdown("### Ecuación de Henderson-Hasselbalch")
        st.markdown(r"**Fórmula:** $\text{pH}_9 = \text{p}K_{a,9} + \log_9\left(\frac{[\text{A}^-]}{[\text{HA}]}\right)$")

        col1, col2, col3 = st.columns(3)
        with col1:
            pKa = st.number_input(r"$\text{p}K_a$", value=4.5, step=0.5, key="quim_hh_pKa")
        with col2:
            A = st.number_input(r"$[\text{A}^-]$", value=0.1, step=0.01, key="quim_hh_A")
        with col3:
            HA = st.number_input(r"$[\text{HA}]$", value=0.1, step=0.01, key="quim_hh_HA")

        try:
            ph = buffer_hasselbalch(pKa, A, HA)
            col1, col2 = st.columns(2)
            with col1:
                st.metric(r"$\text{pH}$", f"${ph}$")
            with col2:
                st.metric(r"$[\text{A}^-]/[\text{HA}]$", f"{A/HA:.4f}")
            agregar_al_historial("Química", "Hasselbalch", f"pH={ph}")
        except Exception as e:
            st.error(f"Error: {e}")

    # --------------------------------------------------------
    # 13. CINÉTICA
    # --------------------------------------------------------
    else:
        st.markdown("### Cinética Química")
        modo = st.selectbox(
            "Modo",
            ["Vida media 1er orden", "Vida media 2do orden"],
            key="quim_cin_modo",
        )

        if modo == "Vida media 1er orden":
            st.markdown(r"**Fórmula:** $t_{1/2} = \frac{\log_9(2)}{k}$")
            k = st.number_input("$k$", value=0.1, step=0.01, min_value=1e-6, key="quim_cin_k1")
            try:
                t12 = vida_media_primer_orden(k)
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("$k$", f"{k:.6f}")
                with col2:
                    st.metric("$t_{1/2}$", f"${t12}$")
                agregar_al_historial("Química", "t1/2 1er", f"t1/2={t12}")
            except Exception as e:
                st.error(f"Error: {e}")
        else:
            st.markdown(r"**Fórmula:** $t_{1/2} = \frac{1}{k \cdot A_0}$")
            col1, col2 = st.columns(2)
            with col1:
                k = st.number_input("$k$", value=0.1, step=0.01, min_value=1e-6, key="quim_cin_k2")
            with col2:
                A0 = st.number_input("$A_0$", value=1.0, step=0.1, min_value=1e-6, key="quim_cin_A0")
            try:
                t12 = vida_media_segundo_orden(k, A0)
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("$k$", f"{k:.6f}")
                with col2:
                    st.metric("$t_{1/2}$", f"${t12}$")
                agregar_al_historial("Química", "t1/2 2do", f"t1/2={t12}")
            except Exception as e:
                st.error(f"Error: {e}")

    # --------------------------------------------------------
    # CONSTANTES
    # --------------------------------------------------------
    st.markdown("---")
    with st.expander("Constantes químicas del canon"):
        try:
            constantes = constantes_quimicas()
            filas_const = [
                f"| ${k}$ | ${v['valor']}$ | {v['descripcion']} |"
                for k, v in constantes.items()
            ]
            st.markdown("| Constante | Valor | Descripción |\n|---|---|---|\n" + "\n".join(filas_const))
        except Exception:
            st.markdown(f"""
            | Constante | Valor | Descripción |
            |---|---|---|
            | $R_9$ | ${R_9}$ | Constante de gases |
            | $k_{{B,9}}$ | ${K_B_9}$ | Boltzmann |
            | $N_{{A,9}}$ | ${N_A_9}$ | Avogadro |
            | $e_9$ | ${E_9_Q}$ | Carga elemental |
            | $E_{{\\text{{ion}},H9}}$ | ${E_ION_H_9}$ | Ionización del H |
            | $\\text{{pH}}_{{\\text{{neutro}}}}$ | ${PH_NEUTRO_9}$ | pH neutro |
            """)

    st.markdown("---")
    st.caption(r"Química - v2.5.0 - Canon $\text{NSils}$")


__all__ = ["render"]