"""
Módulo de interfaz para el Motor Gráfico Helicoidal Base 9.
"""

import streamlit as st
from fractions import Fraction

from base9.motor_grafico import (
    F_REFRESH_9 as F_REFRESH_9_C,
    RATE_9 as RATE_9_C,
    RESOLUCION_9 as RESOLUCION_9_C,
    NIVELES_COLOR_9 as NIVELES_COLOR_9_C,
    MATIZ_MAX_9 as MATIZ_MAX_9_C,
    F_AUDIO_MIN_9 as F_AUDIO_MIN_9_C,
    F_AUDIO_MAX_9 as F_AUDIO_MAX_9_C,
    F_MUESTREO_9 as F_MUESTREO_9_C,
    FPS_9 as FPS_9_C,
    coordenada_helicoidal,
    helicoidal_a_cartesiana,
    cartesiana_a_helicoidal,
    proyeccion_perspectiva,
    factor_proyeccion,
    matriz_rotacion_9,
    transformar_punto,
    tasa_refresco,
    tabla_tasas_refresco,
    rate_9,
    rate_por_refresh,
    resolucion_canonica,
    resolucion_desde_base10,
    poligono_helicoidal,
    tabla_poligonos,
    espiral_helicoidal,
    fractal_helicoidal,
    color_rgb9,
    color_hsv9,
    mezcla_colores,
    tabla_colores,
    indice_refraccion_9,
    ley_snell_9,
    tabla_refraccion,
    itd_9,
    ild_9,
    tabla_binaural,
    camara_9,
    direccion_camara,
)


def render(tema_actual="Oscuro"):
    """Renderiza el módulo del motor gráfico."""

    st.title("🎮 Motor Gráfico Helicoidal Base 9")
    st.markdown("---")

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📐 Constantes",
        "🖥️ Renderizado",
        "🎨 Colores",
        "🔊 Audio",
        "📷 Cámara",
    ])

    # ============================================================
    # TAB 1: CONSTANTES
    # ============================================================
    with tab1:
        st.header("📐 Constantes del Motor Gráfico")

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Renderizado")
            st.markdown(f"""
            | Parámetro | Valor |
            |---|---|
            | Tasa refresco | {F_REFRESH_9_C} Hz |
            | Rate | {RATE_9_C} = 16/9 = φ₉ |
            | Resolución | {RESOLUCION_9_C} = 3¹⁰ |
            | FPS | {FPS_9_C} |
            """)

        with col2:
            st.subheader("Audio y color")
            st.markdown(f"""
            | Parámetro | Valor |
            |---|---|
            | Niveles color | {NIVELES_COLOR_9_C} |
            | Matiz | {MATIZ_MAX_9_C}° |
            | Audio min | {float(F_AUDIO_MIN_9_C)} Hz |
            | Audio max | {float(F_AUDIO_MAX_9_C)} Hz |
            | Muestreo | {F_MUESTREO_9_C} Hz |
            """)

        st.markdown("---")
        st.subheader("Tabla de tasas de refresco")
        tabla = tabla_tasas_refresco()
        datos = []
        for n, freq, app in tabla:
            datos.append({
                "n": n,
                "Frecuencia (Hz)": str(freq),
                "Aplicación": app,
            })
        st.table(datos)

    # ============================================================
    # TAB 2: RENDERIZADO
    # ============================================================
    with tab2:
        st.header("🖥️ Renderizado")

        st.subheader("Proyección perspectiva")

        col1, col2, col3 = st.columns(3)
        with col1:
            x9 = st.number_input("x₉", value=1.0, key="x9_proj")
        with col2:
            y9 = st.number_input("y₉", value=1.0, key="y9_proj")
        with col3:
            z9 = st.number_input("z₉", value=2.0, min_value=0.01, key="z9_proj")

        if z9 > 0:
            x9_frac = Fraction(x9).limit_denominator(10000)
            y9_frac = Fraction(y9).limit_denominator(10000)
            z9_frac = Fraction(z9).limit_denominator(10000)
            f9 = factor_proyeccion(36)
            xp, yp = proyeccion_perspectiva(x9_frac, y9_frac, z9_frac, f9)
            st.success(f"**x_pantalla = {xp}**")
            st.success(f"**y_pantalla = {yp}**")

        st.markdown("---")
        st.subheader("Matriz de rotación")

        theta9 = st.number_input("θ₉ (°)", value=36.0, key="theta9_rot")
        theta9_frac = Fraction(theta9).limit_denominator(10000)
        m = matriz_rotacion_9(theta9_frac)
        st.info(f"**R₉(θ) = [[{m[0]}, {m[1]}], [{m[2]}, {m[3]}]]**")

        st.markdown("---")
        st.subheader("Polígonos helicoidales")

        n_input = st.number_input("n lados", min_value=3, max_value=9, value=3, key="n_pol")
        angulo = poligono_helicoidal(n_input)
        st.success(f"**θ_n,₉ = {angulo}°**")

    # ============================================================
    # TAB 3: COLORES
    # ============================================================
    with tab3:
        st.header("🎨 Colores en Base 9")

        st.subheader("Tabla de colores canónicos")
        tabla = tabla_colores()
        datos = []
        for nombre, rgb9, hsv9, freq in tabla:
            datos.append({
                "Color": nombre,
                "RGB-9": str(rgb9),
                "HSV-9": str(hsv9),
                "Frecuencia (Hz)": str(freq),
            })
        st.table(datos)

        st.markdown("---")
        st.subheader("Mezcla de colores")

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Color 1**")
            r1 = st.slider("R1", 0, 8, 8, key="r1")
            g1 = st.slider("G1", 0, 8, 0, key="g1")
            b1 = st.slider("B1", 0, 8, 0, key="b1")
        with col2:
            st.markdown("**Color 2**")
            r2 = st.slider("R2", 0, 8, 0, key="r2")
            g2 = st.slider("G2", 0, 8, 8, key="g2")
            b2 = st.slider("B2", 0, 8, 0, key="b2")

        mezcla = mezcla_colores((r1, g1, b1), (r2, g2, b2))
        st.success(f"**Mezcla = {mezcla}**")

    # ============================================================
    # TAB 4: AUDIO
    # ============================================================
    with tab4:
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
        st.subheader("ITD helicoidal")

        theta9_itd = st.number_input("θ₉ (°)", value=36.0, key="theta9_itd")
        d9_itd = st.number_input("d₉ (m₉)", value=9.0, key="d9_itd")

        theta9_frac = Fraction(theta9_itd).limit_denominator(10000)
        d9_frac = Fraction(d9_itd).limit_denominator(10000)
        itd = itd_9(theta9_frac, d9_frac)
        st.success(f"**Δt₉ = {itd} s**")

    # ============================================================
    # TAB 5: CÁMARA
    # ============================================================
    with tab5:
        st.header("📷 Cámara Helicoidal")

        st.subheader("Posición")
        col1, col2, col3 = st.columns(3)
        with col1:
            r_c = st.number_input("r_c,₉", value=9.0, key="r_c")
        with col2:
            theta_c = st.number_input("θ_c,₉ (°)", value=36.0, key="theta_c")
        with col3:
            z_c = st.number_input("z_c,₉", value=81.0, key="z_c")

        cam = camara_9(r_c, theta_c, z_c)
        st.info(f"**C₉ = {cam}**")

        st.markdown("---")
        st.subheader("Dirección")

        col1, col2 = st.columns(2)
        with col1:
            theta_dir = st.number_input("θ_dir (°)", value=0.0, key="theta_dir")
        with col2:
            phi_dir = st.number_input("φ_dir (°)", value=0.0, key="phi_dir")

        theta_dir_frac = Fraction(theta_dir).limit_denominator(10000)
        phi_dir_frac = Fraction(phi_dir).limit_denominator(10000)
        d = direccion_camara(theta_dir_frac, phi_dir_frac)
        st.success(f"**d₉ = {d}**")

    # ============================================================
    # PIE
    # ============================================================
    st.markdown("---")
    st.caption("Motor Gráfico Helicoidal Base 9 · Canon NSils · J. Inostroza P.")


if __name__ == "__main__":
    render()