"""
Módulo de render gráfico para el Motor Gráfico Base 9.

Este módulo es INTERFAZ (render), por lo que puede usar
matplotlib y numpy para visualización.

El cálculo interno usa base9.motor_grafico (canónico).
"""

import streamlit as st
import matplotlib.pyplot as plt
import numpy as np
from fractions import Fraction

from base9.motor_grafico import (
    F_REFRESH_9, RATE_9, RESOLUCION_9,
    NIVELES_COLOR_9, MATIZ_MAX_9,
    F_AUDIO_MIN_9, F_AUDIO_MAX_9,
    helicoidal_a_cartesiana,
    proyeccion_perspectiva,
    factor_proyeccion,
    matriz_rotacion_9,
    transformar_punto,
    poligono_helicoidal,
    espiral_helicoidal,
    fractal_helicoidal,
    tabla_colores,
    tabla_poligonos,
    tabla_tasas_refresco,
    tabla_binaural,
    indice_refraccion_9,
    ley_snell_9,
    itd_9,
    direccion_camara,
)


# ============================================================
# RENDER PRINCIPAL
# ============================================================

def render(tema_actual="Oscuro"):
    """Renderiza el motor gráfico con visualizaciones."""

    st.title("🎮 Motor Gráfico Helicoidal Base 9")
    st.markdown("---")

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🌀 Espiral",
        "🔷 Polígonos",
        "🎨 Colores",
        "📷 Cámara 3D",
        "🔊 Audio",
    ])

    # ============================================================
    # TAB 1: ESPIRAL HELICOIDAL
    # ============================================================
    with tab1:
        st.header("🌀 Espiral Helicoidal")

        col1, col2 = st.columns([1, 2])

        with col1:
            st.subheader("Parámetros")
            r0 = st.number_input("r₀,₉", value=9.0, min_value=0.1, key="esp_r0")
            theta_max = st.number_input("θ_max (°)", value=324.0,
                                         min_value=36.0, max_value=972.0,
                                         key="esp_theta")
            n_points = st.number_input("Puntos", value=1000,
                                        min_value=100, max_value=5000,
                                        key="esp_points")

        with col2:
            st.subheader("Visualización")

            # Generar espiral usando el motor canónico
            fig, ax = plt.subplots(figsize=(8, 8))

            thetas = np.linspace(0, theta_max, int(n_points))
            rs = []
            xs = []
            ys = []

            for theta in thetas:
                theta_frac = Fraction(theta).limit_denominator(10000)
                r_frac = espiral_helicoidal(r0, theta_frac)
                r = float(r_frac)
                rs.append(r)

                x = r * np.cos(np.radians(theta))
                y = r * np.sin(np.radians(theta))
                xs.append(x)
                ys.append(y)

            ax.plot(xs, ys, 'g-', linewidth=1.5, label=f'φ₉ = 16/9')
            ax.set_title(f'Espiral Helicoidal (θ_max = {theta_max}°)')
            ax.set_xlabel('x₉')
            ax.set_ylabel('y₉')
            ax.axis('equal')
            ax.grid(True, alpha=0.3)
            ax.legend()

            st.pyplot(fig)
            plt.close(fig)

        st.markdown("---")
        st.subheader("Fórmula")
        st.latex(r"r_9(\theta) = r_{0,9} \otimes \phi_9^{\theta/36}")

    # ============================================================
    # TAB 2: POLÍGONOS HELICOIDALES
    # ============================================================
    with tab2:
        st.header("🔷 Polígonos Helicoidales")

        col1, col2 = st.columns([1, 2])

        with col1:
            st.subheader("Parámetros")
            n_lados = st.slider("n lados", min_value=3, max_value=9, value=6,
                                 key="pol_n")
            radio = st.number_input("Radio", value=9.0, min_value=0.1,
                                     key="pol_r")

        with col2:
            st.subheader("Visualización")

            fig, ax = plt.subplots(figsize=(8, 8))

            # Calcular ángulo del polígono
            angulo_frac = poligono_helicoidal(n_lados)
            angulo = float(angulo_frac)

            # Generar polígono
            thetas = np.linspace(0, 2 * np.pi, n_lados + 1)
            xs = radio * np.cos(thetas)
            ys = radio * np.sin(thetas)

            ax.plot(xs, ys, 'b-', linewidth=2)
            ax.fill(xs, ys, alpha=0.2)
            ax.set_title(f'Polígono n={n_lados} (θ = {angulo}°)')
            ax.axis('equal')
            ax.grid(True, alpha=0.3)

            st.pyplot(fig)
            plt.close(fig)

        st.markdown("---")
        st.subheader("Tabla de polígonos")
        tabla = tabla_poligonos()
        datos = []
        for n, ang, nombre, freq in tabla:
            datos.append({
                "n": n,
                "Ángulo (°)": float(ang),
                "Polígono": nombre,
                "Frecuencia (Hz)": float(freq),
            })
        st.table(datos)

    # ============================================================
    # TAB 3: COLORES
    # ============================================================
    with tab3:
        st.header("🎨 Colores en Base 9")

        st.subheader("Tabla de colores canónicos")
        tabla = tabla_colores()

        # Mostrar colores visualmente
        cols = st.columns(3)
        for i, (nombre, rgb9, hsv9, freq) in enumerate(tabla):
            with cols[i % 3]:
                # Convertir RGB-9 a RGB-255 para matplotlib
                r = int(rgb9[0] * 255 / 8)
                g = int(rgb9[1] * 255 / 8)
                b = int(rgb9[2] * 255 / 8)
                color_hex = f"#{r:02x}{g:02x}{b:02x}"

                st.markdown(
                    f"""
                    <div style="
                        background-color: {color_hex};
                        padding: 20px;
                        border-radius: 10px;
                        text-align: center;
                        color: {'white' if sum(rgb9) < 12 else 'black'};
                        font-weight: bold;
                        margin-bottom: 10px;
                    ">
                        {nombre}<br>
                        RGB-9: {rgb9}<br>
                        {float(freq):.1f} Hz
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        st.markdown("---")
        st.subheader("Mezcla de colores")

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Color 1**")
            r1 = st.slider("R1", 0, 8, 8, key="mez_r1")
            g1 = st.slider("G1", 0, 8, 0, key="mez_g1")
            b1 = st.slider("B1", 0, 8, 0, key="mez_b1")
        with col2:
            st.markdown("**Color 2**")
            r2 = st.slider("R2", 0, 8, 0, key="mez_r2")
            g2 = st.slider("G2", 0, 8, 8, key="mez_g2")
            b2 = st.slider("B2", 0, 8, 0, key="mez_b2")

        # Mezcla simple
        r_mez = min(8, (r1 + r2) // 2)
        g_mez = min(8, (g1 + g2) // 2)
        b_mez = min(8, (b1 + b2) // 2)

        r255 = int(r_mez * 255 / 8)
        g255 = int(g_mez * 255 / 8)
        b255 = int(b_mez * 255 / 8)
        color_mez = f"#{r255:02x}{g255:02x}{b255:02x}"

        st.markdown(
            f"""
            <div style="
                background-color: {color_mez};
                padding: 40px;
                border-radius: 10px;
                text-align: center;
                color: {'white' if sum((r_mez, g_mez, b_mez)) < 12 else 'black'};
                font-weight: bold;
            ">
                Mezcla: RGB-9 = ({r_mez}, {g_mez}, {b_mez})
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ============================================================
    # TAB 4: CÁMARA 3D
    # ============================================================
    with tab4:
        st.header("📷 Cámara Helicoidal 3D")

        col1, col2 = st.columns([1, 2])

        with col1:
            st.subheader("Parámetros")
            theta_cam = st.slider("θ_c (°)", 0, 324, 36, key="cam_theta")
            phi_cam = st.slider("φ_c (°)", -90, 90, 0, key="cam_phi")
            fov = st.slider("FOV (°)", 30, 120, 60, key="cam_fov")

        with col2:
            st.subheader("Vista 3D")

            fig = plt.figure(figsize=(8, 8))
            ax = fig.add_subplot(111, projection='3d')

            # Generar una esfera de puntos
            u = np.linspace(0, 2 * np.pi, 30)
            v = np.linspace(0, np.pi, 15)
            x = 9 * np.outer(np.cos(u), np.sin(v))
            y = 9 * np.outer(np.sin(u), np.sin(v))
            z = 9 * np.outer(np.ones(np.size(u)), np.cos(v))

            ax.plot_surface(x, y, z, alpha=0.3, color='cyan')

            # Dirección de la cámara
            theta_frac = Fraction(theta_cam).limit_denominator(10000)
            phi_frac = Fraction(phi_cam).limit_denominator(10000)
            d = direccion_camara(theta_frac, phi_frac)

            # Usar matplotlib para visualización
            dx = float(d[0]) * 9
            dy = float(d[1]) * 9
            dz = float(d[2]) * 9

            ax.quiver(0, 0, 0, dx, dy, dz,
                      color='red', arrow_length_ratio=0.2, linewidth=3)
            ax.scatter([0], [0], [0], color='red', s=100)

            ax.set_title(f'Cámara (θ={theta_cam}°, φ={phi_cam}°)')
            ax.set_xlabel('x₉')
            ax.set_ylabel('y₉')
            ax.set_zlabel('z₉')

            st.pyplot(fig)
            plt.close(fig)

        st.markdown("---")
        st.subheader("Fórmula")
        st.latex(r"d_9 = (\cos_9\theta_c \cos_9\phi_c, \sin_9\theta_c \cos_9\phi_c, \sin_9\phi_c)")

    # ============================================================
    # TAB 5: AUDIO
    # ============================================================
    with tab5:
        st.header("🔊 Audio Binaural")

        st.subheader("Tabla de frecuencias binaurales")
        tabla = tabla_binaural()
        datos = []
        for f_izq, f_der, f_bin in tabla:
            datos.append({
                "f_izq,₉ (Hz)": str(f_izq),
                "f_der,₉ (Hz)": str(f_der),
                "f_bin,₉ (Hz)": str(f_bin),
            })
        st.table(datos)

        st.markdown("---")
        st.subheader("Visualización ITD")

        theta_itd = st.slider("θ (°)", 0, 324, 36, key="itd_theta")
        d9_itd = st.number_input("d₉ (m₉)", value=9.0, key="itd_d")

        theta_frac = Fraction(theta_itd).limit_denominator(10000)
        d9_frac = Fraction(d9_itd).limit_denominator(10000)
        itd = itd_9(theta_frac, d9_frac)

        st.success(f"**Δt₉ = {itd} s = {float(itd):.6f} s**")

        # Gráfico de ITD vs ángulo
        fig, ax = plt.subplots(figsize=(10, 4))
        thetas = np.linspace(0, 324, 100)
        itds = []
        for t in thetas:
            t_frac = Fraction(t).limit_denominator(10000)
            itd_val = itd_9(t_frac, d9_frac)
            itds.append(float(itd_val))

        ax.plot(thetas, itds, 'b-', linewidth=2)
        ax.axhline(y=0, color='k', linestyle='--', alpha=0.3)
        ax.axvline(x=theta_itd, color='r', linestyle='--', alpha=0.5)
        ax.set_title('ITD vs Ángulo')
        ax.set_xlabel('θ (°)')
        ax.set_ylabel('Δt₉ (s)')
        ax.grid(True, alpha=0.3)

        st.pyplot(fig)
        plt.close(fig)

    # ============================================================
    # PIE
    # ============================================================
    st.markdown("---")
    st.caption("Motor Gráfico Base 9 · Canon NSils · J. Inostroza P.")


if __name__ == "__main__":
    render()