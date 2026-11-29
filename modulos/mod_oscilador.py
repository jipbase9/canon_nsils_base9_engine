"""
Módulo Streamlit: Oscilador Helicoidal Base 9.

Visualiza el oscilador helicoidal (radial + angular) con:
    - Tablas de valores exactos (Fraction)
    - Gráficos cartesianos y polares
    - Cinemática (velocidad, aceleración)
    - Dinámica (momento angular, energías)
    - Exportación a CSV
"""

import streamlit as st
import pandas as pd
import io

from base9.oscilador_helicoidal import (
    oscilador_radial,
    oscilador_radial_inverso,
    oscilador_angular,
    oscilador_helicoidal,
    velocidad_radial,
    aceleracion_radial,
    momento_angular,
    energia_cinetica_helicoidal,
    energia_radial,
    energia_total_helicoidal,
    periodo_helicoidal,
    frecuencia_helicoidal,
    PERIODO_ANGULAR_9,
    PASO_ANGULAR_9,
    N_PASOS_POR_CICLO,
)
from base9.constantes import PHI9, PSI9, PI9, THETA9, U9


def render(tema_actual="Oscuro"):
    st.title("🌀 Oscilador Helicoidal Base 9")
    st.markdown(
        "Un oscilador helicoidal **no** es un oscilador armónico simple. "
        "Tiene dos componentes simultáneas: **radial** (expansión/contracción) "
        "y **angular** (giro)."
    )

    st.markdown("---")

    # ========================================================
    # PARÁMETROS
    # ========================================================
    st.subheader("⚙️ Parámetros")

    col1, col2 = st.columns(2)
    with col1:
        r0 = st.number_input(
            "Radio inicial r₀",
            min_value=1,
            max_value=100,
            value=1,
            step=1,
            help="Radio inicial del oscilador",
        )
    with col2:
        n_pasos = st.slider(
            "Número de pasos",
            min_value=1,
            max_value=27,
            value=9,
            step=1,
            help="1 ciclo = 9 pasos (múltiplos de u₉ = 36°)",
        )

    # ========================================================
    # CONSTANTES
    # ========================================================
    st.subheader("📌 Constantes")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("φ₉", f"{PHI9}")
    col2.metric("ψ₉", f"{PSI9}")
    col3.metric("π₉", f"{PI9}")
    col4.metric("Θ₉", f"{THETA9}°")

    col1, col2, col3 = st.columns(3)
    col1.metric("Período", f"{periodo_helicoidal()}°")
    col2.metric("Frecuencia", f"{frecuencia_helicoidal()}")
    col3.metric("ω₉", "2")

    st.markdown("---")

    # ========================================================
    # CÁLCULOS (una sola vez)
    # ========================================================
    resultados = oscilador_helicoidal(r0, n_pasos)
    resultados_radial = oscilador_radial(r0, n_pasos)
    resultados_inverso = oscilador_radial_inverso(r0, n_pasos)
    resultados_angular = oscilador_angular(n_pasos)
    resultados_v = velocidad_radial(r0, n_pasos)
    resultados_a = aceleracion_radial(r0, n_pasos)
    resultados_L = momento_angular(r0, n_pasos)
    resultados_Ec = energia_cinetica_helicoidal(r0, n_pasos)
    resultados_Er = energia_radial(r0, n_pasos)
    resultados_Etot = energia_total_helicoidal(r0, n_pasos)

    # ========================================================
    # TABS
    # ========================================================
    tab_cine, tab_din, tab_graf, tab_exp = st.tabs(
        ["📈 Cinemática", "⚡ Dinámica", "📊 Gráficos", "💾 Exportar"]
    )

    # ========================================================
    # TAB 1: CINEMÁTICA
    # ========================================================
    with tab_cine:
        st.subheader("📈 Oscilador Radial (expansión)")
        st.latex(r"r(\theta) = r_0 \cdot \varphi_9^{\theta/36}")

        df_radial = pd.DataFrame(
            [(theta, str(r), round(float(r), 6)) for theta, r in resultados_radial],
            columns=["θ (°)", "r(θ) exacto", "r(θ) decimal"],
        )
        st.dataframe(df_radial, use_container_width=True, hide_index=True)

        st.markdown("---")

        st.subheader("📉 Oscilador Radial Inverso (contracción)")
        st.latex(r"r(\theta) = r_0 \cdot \psi_9^{\theta/36}")

        df_inverso = pd.DataFrame(
            [(theta, str(r), round(float(r), 6)) for theta, r in resultados_inverso],
            columns=["θ (°)", "r(θ) exacto", "r(θ) decimal"],
        )
        st.dataframe(df_inverso, use_container_width=True, hide_index=True)

        st.markdown("---")

        st.subheader("🔄 Oscilador Angular (giro)")
        st.latex(r"x(\theta) = \cos_9(\theta), \quad y(\theta) = \sin_9(\theta)")

        df_angular = pd.DataFrame(
            [
                (theta, str(x), str(y), round(float(x), 6), round(float(y), 6))
                for theta, x, y in resultados_angular
            ],
            columns=["θ (°)", "x₉ exacto", "y₉ exacto", "x₉ decimal", "y₉ decimal"],
        )
        st.dataframe(df_angular, use_container_width=True, hide_index=True)

        st.markdown("---")

        st.subheader("🌀 Oscilador Helicoidal Completo")
        st.latex(r"x(\theta) = r(\theta) \cdot \cos_9(\theta), \quad y(\theta) = r(\theta) \cdot \sin_9(\theta)")

        df = pd.DataFrame(
            [
                (
                    theta,
                    str(r),
                    str(x),
                    str(y),
                    round(float(r), 6),
                    round(float(x), 6),
                    round(float(y), 6),
                )
                for theta, r, x, y in resultados
            ],
            columns=["θ (°)", "r exacto", "x exacto", "y exacto", "r", "x", "y"],
        )
        st.dataframe(df, use_container_width=True, hide_index=True)

        st.markdown("---")

        st.subheader("📊 Velocidad Radial")
        st.latex(r"\frac{\Delta r}{\Delta \theta} = r(\theta_{k+1}) - r(\theta_k)")

        df_v = pd.DataFrame(
            [(theta, str(dr), round(float(dr), 6)) for theta, dr in resultados_v],
            columns=["θ (°)", "Δr exacto", "Δr decimal"],
        )
        st.dataframe(df_v, use_container_width=True, hide_index=True)

        st.markdown("---")

        st.subheader("📊 Aceleración Radial")
        st.latex(r"\frac{\Delta^2 r}{\Delta \theta^2} = r(\theta_{k+1}) - 2 r(\theta_k) + r(\theta_{k-1})")

        df_a = pd.DataFrame(
            [(theta, str(d2r), round(float(d2r), 6)) for theta, d2r in resultados_a],
            columns=["θ (°)", "Δ²r exacto", "Δ²r decimal"],
        )
        st.dataframe(df_a, use_container_width=True, hide_index=True)

    # ========================================================
    # TAB 2: DINÁMICA
    # ========================================================
    with tab_din:
        st.subheader("🌀 Momento Angular")
        st.latex(r"L(\theta) = r(\theta)^2 \cdot u_9")

        df_L = pd.DataFrame(
            [(theta, str(L), round(float(L), 6)) for theta, L in resultados_L],
            columns=["θ (°)", "L exacto", "L decimal"],
        )
        st.dataframe(df_L, use_container_width=True, hide_index=True)

        st.markdown("---")

        st.subheader("⚡ Energía Cinética")
        st.latex(r"E_c(\theta) = \frac{1}{2} \cdot (\Delta r)^2")

        df_Ec = pd.DataFrame(
            [(theta, str(Ec), round(float(Ec), 6)) for theta, Ec in resultados_Ec],
            columns=["θ (°)", "E_c exacto", "E_c decimal"],
        )
        st.dataframe(df_Ec, use_container_width=True, hide_index=True)

        st.markdown("---")

        st.subheader("⚡ Energía Radial (Potencial)")
        st.latex(r"E_r(\theta) = r(\theta)^2")

        df_Er = pd.DataFrame(
            [(theta, str(E), round(float(E), 6)) for theta, E in resultados_Er],
            columns=["θ (°)", "E_r exacto", "E_r decimal"],
        )
        st.dataframe(df_Er, use_container_width=True, hide_index=True)

        st.markdown("---")

        st.subheader("⚡ Energía Total")
        st.latex(r"E_{total}(\theta) = E_c(\theta) + E_r(\theta)")

        df_Etot = pd.DataFrame(
            [(theta, str(Etot), round(float(Etot), 6)) for theta, Etot in resultados_Etot],
            columns=["θ (°)", "E_total exacto", "E_total decimal"],
        )
        st.dataframe(df_Etot, use_container_width=True, hide_index=True)

    # ========================================================
    # TAB 3: GRÁFICOS
    # ========================================================
    with tab_graf:
        try:
            import matplotlib.pyplot as plt

            st.subheader("📊 Espiral Helicoidal (cartesiano)")
            fig1, ax1 = plt.subplots(figsize=(8, 8))
            xs = [float(x) for _, _, x, _ in resultados]
            ys = [float(y) for _, _, _, y in resultados]
            ax1.plot(xs, ys, "o-", color="#ffaa00", linewidth=2, markersize=6)
            ax1.plot(0, 0, "o", color="#ff5555", markersize=8)
            ax1.set_aspect("equal")
            ax1.grid(True, alpha=0.3)
            ax1.set_title(f"Oscilador Helicoidal (r₀ = {r0})")
            ax1.set_xlabel("x")
            ax1.set_ylabel("y")
            st.pyplot(fig1)

            st.markdown("---")

            st.subheader("📊 Comparación: Radial vs Inverso")
            fig2, ax2 = plt.subplots(figsize=(10, 5))
            thetas = [theta for theta, _ in resultados_radial]
            rs_radial = [float(r) for _, r in resultados_radial]
            rs_inverso = [float(r) for _, r in resultados_inverso]
            ax2.plot(thetas, rs_radial, "o-", color="#ffaa00", label="Radial (φ₉)", linewidth=2)
            ax2.plot(thetas, rs_inverso, "s-", color="#55aaff", label="Inverso (ψ₉)", linewidth=2)
            ax2.set_xlabel("θ (°)")
            ax2.set_ylabel("r(θ)")
            ax2.set_title("Expansión vs Contracción")
            ax2.grid(True, alpha=0.3)
            ax2.legend()
            st.pyplot(fig2)

            st.markdown("---")

            st.subheader("📊 Espiral Helicoidal (polar)")
            fig3, ax3 = plt.subplots(
                figsize=(8, 8), subplot_kw={"projection": "polar"}
            )
            thetas_rad = [theta * 3.14159265 / 180 for theta, _, _, _ in resultados]
            rs_polar = [float(r) for _, r, _, _ in resultados]
            ax3.plot(thetas_rad, rs_polar, "o-", color="#ffaa00", linewidth=2, markersize=6)
            ax3.set_title(f"Espiral Polar (r₀ = {r0})")
            st.pyplot(fig3)

        except ImportError:
            st.warning("matplotlib no está instalado. No se pueden mostrar los gráficos.")
            st.info("Instala con: pip install matplotlib")

    # ========================================================
    # TAB 4: EXPORTAR
    # ========================================================
    with tab_exp:
        st.subheader("💾 Exportar datos")

        data = []
        for k, (theta, r, x, y) in enumerate(resultados):
            data.append({
                "θ (°)": theta,
                "r (exacto)": str(r),
                "r (decimal)": round(float(r), 6),
                "x (exacto)": str(x),
                "x (decimal)": round(float(x), 6),
                "y (exacto)": str(y),
                "y (decimal)": round(float(y), 6),
                "Δr (exacto)": str(resultados_v[k][1]),
                "Δ²r (exacto)": str(resultados_a[k][1]),
                "L (exacto)": str(resultados_L[k][1]),
                "E_c (exacto)": str(resultados_Ec[k][1]),
                "E_r (exacto)": str(resultados_Er[k][1]),
                "E_total (exacto)": str(resultados_Etot[k][1]),
            })
        df_export = pd.DataFrame(data)
        st.dataframe(df_export, use_container_width=True, hide_index=True)

        csv_buffer = io.StringIO()
        df_export.to_csv(csv_buffer, index=False)
        st.download_button(
            label="📥 Descargar CSV",
            data=csv_buffer.getvalue(),
            file_name=f"oscilador_helicoidal_r0_{r0}_n_{n_pasos}.csv",
            mime="text/csv",
        )

    st.markdown("---")

    # ========================================================
    # EXPLICACIÓN
    # ========================================================
    with st.expander("📖 Explicación teórica"):
        st.markdown(r"""
        ### ¿Qué es un oscilador helicoidal?

        Un oscilador helicoidal **no es** un oscilador armónico simple.
        Tiene **dos componentes simultáneas**:

        **1. Componente radial (expansión/contracción):**
        - Expansión: $r(\theta) = r_0 \cdot \varphi_9^{\theta/36}$
        - Contracción: $r(\theta) = r_0 \cdot \psi_9^{\theta/36}$
        - Donde $\varphi_9 = 16/9$ y $\psi_9 = 3/16$

        **2. Componente angular (giro):**
        - $x(\theta) = \cos_9(\theta)$
        - $y(\theta) = \sin_9(\theta)$

        **3. Movimiento combinado (espiral):**
        - $x(\theta) = r(\theta) \cdot \cos_9(\theta)$
        - $y(\theta) = r(\theta) \cdot \sin_9(\theta)$

        ### Cinemática

        - **Velocidad radial:** $\Delta r / \Delta \theta$
        - **Aceleración radial:** $\Delta^2 r / \Delta \theta^2$

        ### Dinámica

        - **Momento angular:** $L = r^2 \cdot u_9$
        - **Energía cinética:** $E_c = (1/2) \cdot (\Delta r)^2$
        - **Energía radial (potencial):** $E_r = r^2$
        - **Energía total:** $E_{total} = E_c + E_r$

        ### Retícula discreta

        El oscilador solo se evalúa en los **9 ángulos** del sistema:
        $0°, 36°, 72°, 108°, 144°, 180°, 216°, 252°, 288°$ (y $324° = 0°$).

        Un ciclo completo = 9 pasos = 324°.

        ### Valores exactos

        Todos los valores son **fracciones exactas** (tipo `Fraction`).
        No hay redondeo, no hay floats, no hay pérdida de precisión.
        """)


render_oscilador = render