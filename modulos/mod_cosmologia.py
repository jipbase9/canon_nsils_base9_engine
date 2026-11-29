"""
Módulo Cosmología Helicoidal (v2.6 - Canónico).
Hubble, Friedmann, redshift, CMB, nucleosíntesis y estructura a gran escala.
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from fractions import Fraction

from base9.cosmologia import (
    H0_9, G_9, C_9, T_CMB_9,
    OMEGA_MATERIA, OMEGA_RADIACION, OMEGA_VACIO, OMEGA_TOTAL,
    N_ESPECTRAL, X_HIDROGENO, Y_HELIO,
    constante_hubble, densidad_critica, parametro_densidad,
    parametro_densidad_materia, parametro_densidad_radiacion,
    parametro_densidad_vacio, densidad_total,
    ecuacion_friedmann,
    factor_escala, factor_escala_vacio,
    factor_escala_materia_cuadrado, factor_escala_radiacion_cuadrado,
    edad_universo,
    redshift, factor_escala_desde_z, velocidad_recesion,
    temperatura_cmb, temperatura_universo,
    abundancia_hidrogeno, abundancia_helio,
    densidad_materia_oscura, densidad_energia_oscura,
    densidad_energia_9, escalado_densidad,
    funcion_correlacion, espectro_potencia,
    horizonte_particula, horizonte_evento,
    distancia_comovil, tiempo_conformacional,
    constantes_cosmologicas,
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


def _parse_fraction(texto):
    """
    Convierte '3/4' o '2' en Fraction.
    RECHAZA decimales explícitamente.
    """
    texto = texto.strip()
    if not texto:
        return Fraction(0)
    if "." in texto:
        raise ValueError(
            f"❌ El canon NO acepta decimales: '{texto}'. "
            f"Usa un entero o fracción (ej: '1' o '1/2')."
        )
    if "/" in texto:
        num, den = texto.split("/", 1)
        return Fraction(int(num.strip()), int(den.strip()))
    return Fraction(int(texto))


# ============================================================
# RENDER
# ============================================================

def render(tema_actual):
    st.markdown("## 🌌 Cosmología Helicoidal")
    st.markdown("Hubble, Friedmann, redshift, CMB y estructura a gran escala en Base 9.")
    st.caption("**Nota canónica:** todos los valores son `Fraction` exactos.")

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    tipo = st.selectbox(
        "Selecciona una operación",
        [
            "🌌 Constante de Hubble",
            "⚖️ Densidad crítica y Ω",
            "🌊 Factor de escala",
            "📅 Edad del universo",
            "🔴 Redshift",
            "🌡️ Temperatura y CMB",
            "🧪 Nucleosíntesis primordial",
            "🕸️ Estructura a gran escala",
            "🌐 Horizontes cosmológicos",
        ],
        key="cos_tipo"
    )

    st.markdown("---")

    # --------------------------------------------------------
    # 1. CONSTANTE DE HUBBLE
    # --------------------------------------------------------
    if tipo == "🌌 Constante de Hubble":
        st.markdown("### 🌌 Constante de Hubble")
        st.markdown(r"**Valor canónico:** $H_{0,9} = 1/9$")
        st.caption("⚠️ \(H_{0,9}\) es una **frecuencia angular de expansión**, no la constante de Hubble euclidiana (km/s/Mpc).")

        try:
            H0 = constante_hubble()
            edad = edad_universo(H0)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("H₀,₉ (exacto)", str(H0))
            with col2:
                st.metric("Edad del universo", str(edad))

            agregar_al_historial("Cosmología", "Hubble", f"H₀={H0}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 2. DENSIDAD CRÍTICA Y Ω
    # --------------------------------------------------------
    elif tipo == "⚖️ Densidad crítica y Ω":
        st.markdown("### ⚖️ Densidad Crítica y Parámetros Ω")
        st.markdown(r"**Fórmula:** $\rho_c = \frac{3 H_0^2}{8 \pi_9 G_9}$")

        try:
            rho_c = densidad_critica()
            omega_m = parametro_densidad_materia()
            omega_r = parametro_densidad_radiacion()
            omega_v = parametro_densidad_vacio()
            omega_t = densidad_total()

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("ρ_c (exacto)", str(rho_c))
            with col2:
                st.metric("Ω_m (exacto)", str(omega_m))
            with col3:
                st.metric("Ω_Λ (exacto)", str(omega_v))

            data = [
                {"Componente": "Materia (Ω_m)", "Valor": str(omega_m)},
                {"Componente": "Radiación (Ω_r)", "Valor": str(omega_r)},
                {"Componente": "Vacío (Ω_Λ)", "Valor": str(omega_v)},
                {"Componente": "Total (Ω_total)", "Valor": str(omega_t)},
            ]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            fig = go.Figure(data=[go.Pie(
                labels=["Materia", "Energía oscura"],
                values=[_salida(omega_m), _salida(omega_v)],
                marker_colors=['#4ecdc4', '#ffd700'],
            )])
            fig.update_layout(
                title="Composición del universo",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Cosmología", "Densidad", f"ρ_c={rho_c}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 3. FACTOR DE ESCALA
    # --------------------------------------------------------
    elif tipo == "🌊 Factor de escala":
        st.markdown("### 🌊 Factor de Escala")
        st.markdown(r"**De Sitter:** $a(t) = 9^{H_0 t/9}$")
        st.caption(
            "⚠️ Para que $H_0 \\cdot t / 9$ sea **entero**, "
            "t debe ser múltiplo de 81."
        )

        k_ret = st.slider(
            "k (t = k · 81)",
            min_value=1, max_value=10, value=1, step=1,
            key="cos_fa_k"
        )
        t = int(k_ret) * 81

        st.info(f"**t = {t}**  →  H₀·t/9 = (1/9)·{t}/9 = **{t // 81}** ✅")

        try:
            t_f = Fraction(int(t), 1)
            H0_f = Fraction(1, 9)

            a = factor_escala(t_f, H0_f)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("t", int(t))
            with col2:
                st.metric("H₀·t/9", str(H0_f * t_f / 9))
            with col3:
                st.metric("a(t) exacto", str(a))

            # Tabla de valores exactos
            data = []
            for i in range(1, 11):
                t_i = i * 81
                try:
                    a_i = factor_escala(Fraction(t_i, 1), H0_f)
                    data.append({"t": t_i, "a(t)": str(a_i)})
                except Exception:
                    data.append({"t": t_i, "a(t)": "Error"})
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            # Gráfica (visualización con floats)
            ts = [81 * i for i in range(1, 11)]
            a_vals = []
            for t_i in ts:
                try:
                    a_i = factor_escala(Fraction(int(t_i), 1), H0_f)
                    a_vals.append(_salida(a_i))
                except Exception:
                    a_vals.append(None)

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=ts, y=a_vals,
                mode='lines+markers',
                line=dict(color='#ffd700', width=3),
                marker=dict(size=10),
                name='a(t) de Sitter'
            ))
            fig.add_trace(go.Scatter(
                x=[int(t)], y=[_salida(a)],
                mode='markers',
                marker=dict(size=20, color='#4ecdc4', symbol='star'),
                name=f't={int(t)}'
            ))
            fig.update_layout(
                title="Factor de escala (universo de de Sitter)",
                xaxis_title="t", yaxis_title="a(t)",
                yaxis_type="log",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Cosmología", "Factor escala", f"a={a}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 4. EDAD DEL UNIVERSO
    # --------------------------------------------------------
    elif tipo == "📅 Edad del universo":
        st.markdown("### 📅 Edad del Universo")
        st.markdown(r"**Fórmula:** $t_0 = 1/H_{0,9} = 9$")

        try:
            edad = edad_universo()

            col1, col2 = st.columns(2)
            with col1:
                st.metric("H₀,₉", str(H0_9))
            with col2:
                st.metric("Edad t₀", str(edad))

            st.success(f"✅ t₀ = {edad} (unidades del canon)")

            agregar_al_historial("Cosmología", "Edad", f"t₀={edad}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 5. REDSHIFT
    # --------------------------------------------------------
    elif tipo == "🔴 Redshift":
        st.markdown("### 🔴 Corrimiento al Rojo")
        st.markdown(r"**Fórmula:** $z = 1/a - 1$")

        col1, col2 = st.columns(2)
        with col1:
            a = st.text_input("Factor de escala a (fracción)", "1/2",
                              key="cos_rs_a")
        with col2:
            c = st.text_input("c₉ (entero)", "9", key="cos_rs_c")

        try:
            a_f = _parse_fraction(a)
            c_f = _parse_fraction(c)

            if a_f == 0:
                st.error("❌ a no puede ser 0")
            else:
                z = redshift(a_f)
                v_rec = velocidad_recesion(z, c_f)
                a_from_z = factor_escala_desde_z(z)

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("a", str(a_f))
                with col2:
                    st.metric("z (exacto)", str(z))
                with col3:
                    st.metric("v_recesión (exacto)", str(v_rec))

                st.metric("Verificación a = 1/(1+z)", str(a_from_z))

                agregar_al_historial("Cosmología", "Redshift", f"z={z}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 6. TEMPERATURA Y CMB
    # --------------------------------------------------------
    elif tipo == "🌡️ Temperatura y CMB":
        st.markdown("### 🌡️ Temperatura y CMB")
        st.markdown(r"**Fórmula:** $T(a) = T_0 / a$")

        col1, col2 = st.columns(2)
        with col1:
            a = st.text_input("Factor de escala a", "1", key="cos_cmb_a")
        with col2:
            T0 = st.text_input("T₀ (CMB, entero)", str(T_CMB_9),
                                key="cos_cmb_T0")

        try:
            a_f = _parse_fraction(a)
            T0_f = _parse_fraction(T0)

            if a_f == 0:
                st.error("❌ a no puede ser 0")
            else:
                T = temperatura_universo(a_f, T0_f)
                T_cmb = temperatura_cmb()

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("T_CMB,₉", str(T_cmb))
                with col2:
                    st.metric("a", str(a_f))
                with col3:
                    st.metric("T(a) (exacto)", str(T))

                agregar_al_historial("Cosmología", "CMB", f"T={T}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 7. NUCLEOSÍNTESIS
    # --------------------------------------------------------
    elif tipo == "🧪 Nucleosíntesis primordial":
        st.markdown("### 🧪 Nucleosíntesis Primordial")

        try:
            X = abundancia_hidrogeno()
            Y = abundancia_helio()

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Hidrógeno X", str(X))
            with col2:
                st.metric("Helio Y", str(Y))
            with col3:
                st.metric("X + Y", str(X + Y))

            fig = go.Figure(data=[go.Pie(
                labels=["Hidrógeno", "Helio"],
                values=[_salida(X), _salida(Y)],
                marker_colors=['#4ecdc4', '#ffd700'],
            )])
            fig.update_layout(
                title="Abundancias primordiales",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Cosmología", "Nucleosíntesis", f"X={X}, Y={Y}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 8. ESTRUCTURA A GRAN ESCALA
    # --------------------------------------------------------
    elif tipo == "🕸️ Estructura a gran escala":
        st.markdown("### 🕸️ Estructura a Gran Escala")
        st.markdown(r"**Función de correlación:** $\xi(r) \propto (r/r_0)^{-n}$")

        col1, col2, col3 = st.columns(3)
        with col1:
            r0 = st.text_input("Escala r₀ (entero)", "1", key="cos_ee_r0")
        with col2:
            n = st.text_input("Exponente n (entero)", "2", key="cos_ee_n")
        with col3:
            r_max = st.text_input("r máximo (entero)", "10", key="cos_ee_rmax")

        try:
            r0_f = _parse_fraction(r0)
            n_i = int(_parse_fraction(n))
            r_max_i = int(_parse_fraction(r_max))

            rs = list(range(1, r_max_i + 1))
            xi = [funcion_correlacion(Fraction(r), r0_f, n_i) for r in rs]

            data = [{"r": r, "ξ(r)": str(xi[i])} for i, r in enumerate(rs)]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=rs, y=[_salida(x) for x in xi],
                mode='lines+markers',
                line=dict(color='#ffd700', width=3),
                name='ξ(r)'
            ))
            fig.update_layout(
                title=f"Función de correlación (n={n_i})",
                xaxis_title="r", yaxis_title="ξ(r)",
                yaxis_type="log",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            # Espectro de potencia
            ks = list(range(1, r_max_i + 1))
            try:
                Pk = [espectro_potencia(Fraction(k), Fraction(n_i)) for k in ks]
                data_pk = [{"k": k, "P(k)": str(Pk[i])} for i, k in enumerate(ks)]
                st.dataframe(pd.DataFrame(data_pk), use_container_width=True, hide_index=True)

                fig2 = go.Figure()
                fig2.add_trace(go.Scatter(
                    x=ks, y=[_salida(x) for x in Pk],
                    mode='lines+markers',
                    line=dict(color='#4ecdc4', width=3),
                    name='P(k)'
                ))
                fig2.update_layout(
                    title=f"Espectro de potencia P(k) ∝ k^{n_i}",
                    xaxis_title="k", yaxis_title="P(k)",
                    yaxis_type="log",
                    height=400,
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color=color_texto),
                )
                st.plotly_chart(fig2, use_container_width=True)
            except Exception:
                st.warning("Espectro de potencia requiere n entero")

            agregar_al_historial("Cosmología", "Estructura", f"n={n_i}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 9. HORIZONTES
    # --------------------------------------------------------
    else:
        st.markdown("### 🌐 Horizontes Cosmológicos")
        st.markdown(r"**Fórmulas:** $d_H = c_9 t$, $d_{evento} = c_9 / H_{0,9}$")

        col1, col2 = st.columns(2)
        with col1:
            t = st.text_input("Tiempo t (entero)", "9", key="cos_hor_t")
            c = st.text_input("c₉ (entero)", "9", key="cos_hor_c")
        with col2:
            z = st.text_input("Redshift z (fracción)", "1/2", key="cos_hor_z")
            H0 = st.text_input("H₀,₉ (fracción)", str(H0_9), key="cos_hor_H0")

        try:
            t_f = _parse_fraction(t)
            z_f = _parse_fraction(z)
            c_f = _parse_fraction(c)
            H0_f = _parse_fraction(H0)

            dH = horizonte_particula(t_f, c_f)
            dE = horizonte_evento(H0_f, c_f)
            dC = distancia_comovil(z_f, H0_f, c_f)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("d_H (partícula)", str(dH))
            with col2:
                st.metric("d_evento", str(dE))
            with col3:
                st.metric("d_comóvil(z)", str(dC))

            agregar_al_historial("Cosmología", "Horizontes", f"dH={dH}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # CONSTANTES
    # --------------------------------------------------------
    st.markdown("---")
    with st.expander("📚 Constantes cosmológicas del canon"):
        try:
            constantes = constantes_cosmologicas()
            data = [{"Constante": k, "Valor": v["valor"],
                     "Descripción": v["descripcion"]}
                    for k, v in constantes.items()]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
        except Exception:
            st.markdown(f"""
            | Constante | Valor | Descripción |
            |-----------|-------|-------------|
            | H₀,₉ | {H0_9} | Hubble |
            | G₉ | {G_9} | Gravitacional |
            | c₉ | {C_9} | Velocidad de la luz |
            | T_CMB,₉ | {T_CMB_9} | Temperatura CMB |
            | Ω_m | {OMEGA_MATERIA} | Materia |
            | Ω_Λ | {OMEGA_VACIO} | Energía oscura |
            """)

    st.markdown("---")
    st.caption("🌌 Cosmología — v2.6.0 (Canónico) — Canon NSils")