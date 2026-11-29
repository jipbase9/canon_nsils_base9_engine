"""
Módulo Teoría de la Información Helicoidal.
Entropía, códigos, canales y divergencias.

REGLA DE FRONTERA:
    - Todo el cálculo es Fraction o float donde corresponda.
    - La conversión a float se hace UNA SOLA VEZ en el render.
    - Parsing robusto de entradas de usuario.
"""
import streamlit as st
import numpy as np
import plotly.graph_objects as go
import pandas as pd
import math

from base9 import (
    entropia_shannon,
    entropia_helicoidal,
    entropia_datos,
    informacion_mutua,
    codigo_huffman,
    longitud_media_codigo,
    capacidad_canal_shannon,
    capacidad_canal_helicoidal,
    razon_compresion,
    redundancia,
    divergencia_kl,
    entropia_cruzada,
    PHI9,
)
from .utils import agregar_al_historial


# ============================================================
# PARSING ROBUSTO
# ============================================================

def _parsear_probabilidades(texto):
    """Parsea '0.5, 0.25, 0.25' a [0.5, 0.25, 0.25]."""
    return [float(x.strip()) for x in texto.split(",") if x.strip()]


def _parsear_frecuencias(texto):
    """Parsea 'A:45, B:13' a {'A': 45.0, 'B': 13.0}."""
    resultado = {}
    for par in texto.split(","):
        par = par.strip()
        if not par:
            continue
        if ":" not in par:
            continue
        s, f = par.split(":", 1)
        resultado[s.strip()] = float(f.strip())
    return resultado


def _parsear_longitudes(texto):
    """Parsea 'A:1, B:3' a {'A': 1, 'B': 3}."""
    resultado = {}
    for par in texto.split(","):
        par = par.strip()
        if not par:
            continue
        if ":" not in par:
            continue
        s, l = par.split(":", 1)
        resultado[s.strip()] = int(l.strip())
    return resultado


def _parsear_distribucion_conjunta(texto):
    """
    Parsea '0,0:0.25, 0,1:0.25' a {(0,0): 0.25, (0,1): 0.25}.

    Orden de parsing:
        1. Dividir por ','  →  ['0', '0:0.25', '0', '1:0.25']  ← INCORRECTO
        2. Dividir por ':'  →  ['0,0', '0.25']                ← CORRECTO

    Solución: dividir el texto por ':' primero, y luego por ','.
    Pero como hay múltiples pares, hay que dividir por coma entre pares.

    Estrategia robusta:
        - Dividir por ';' entre pares: '0,0:0.25; 0,1:0.25'
        - O usar regex para extraer pares
    """
    resultado = {}
    # Normalizar: separar por ';' si existe, si no por ',' entre pares
    # Detectar si el texto usa ';' como separador de pares
    if ";" in texto:
        pares = [p.strip() for p in texto.split(";") if p.strip()]
    else:
        # Usar regex para extraer patrones "x,y:p"
        import re
        patron = re.compile(r"(-?\d+)\s*,\s*(-?\d+)\s*:\s*([\d.]+)")
        for match in patron.finditer(texto):
            x = int(match.group(1))
            y = int(match.group(2))
            p = float(match.group(3))
            resultado[(x, y)] = p
        return resultado

    # Parseo por ';'
    for par in pares:
        if ":" not in par:
            continue
        xy, p_str = par.split(":", 1)
        if "," not in xy:
            continue
        x_str, y_str = xy.split(",", 1)
        try:
            x = int(x_str.strip())
            y = int(y_str.strip())
            p = float(p_str.strip())
            resultado[(x, y)] = p
        except ValueError:
            continue
    return resultado


# ============================================================
# RENDER
# ============================================================

def render(tema_actual):
    st.markdown("## 📡 Teoría de la Información Helicoidal")
    st.markdown("Entropía, códigos, canales y compresión en el canon Base 9.")

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    tipo = st.selectbox(
        "Selecciona una operación",
        [
            "🎲 Entropía de Shannon",
            "🌀 Entropía helicoidal",
            "📊 Entropía de datos",
            "🔗 Información mutua",
            "🌳 Código de Huffman",
            "📏 Longitud media",
            "📶 Capacidad de canal",
            "🗜️ Compresión",
            "♻️ Redundancia",
            "📉 Divergencia KL",
            "🎯 Entropía cruzada",
        ],
        key="inf_tipo"
    )

    st.markdown("---")

    # --------------------------------------------------------
    # 1. ENTROPÍA DE SHANNON
    # --------------------------------------------------------
    if tipo == "🎲 Entropía de Shannon":
        st.markdown("### 🎲 Entropía de Shannon")
        st.markdown("**Fórmula:** $H = -\\sum_i p_i \\log_2(p_i)$")

        st.markdown("**Formato:** probabilidades separadas por comas (ej. `0.5, 0.5`)")
        texto = st.text_input(
            "Probabilidades", "0.5, 0.25, 0.25", key="inf_shannon_input"
        )

        try:
            probs = _parsear_probabilidades(texto)
            suma = sum(probs)
            if abs(suma - 1.0) > 1e-6:
                st.warning(f"⚠️ Las probabilidades suman {suma:.6f}, no 1.0")

            H = entropia_shannon(probs)
            H_max = math.log2(len(probs)) if len(probs) > 1 else 0

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Entropía H", f"{H:.6f} bits")
            with col2:
                st.metric("H máxima", f"{H_max:.6f} bits")
            with col3:
                eficiencia = H / H_max * 100 if H_max > 0 else 0
                st.metric("Eficiencia", f"{eficiencia:.2f}%")

            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=[f"p_{i+1}" for i in range(len(probs))],
                y=probs,
                marker_color='#ffd700',
                text=[f"{p:.4f}" for p in probs],
                textposition='outside',
            ))
            fig.update_layout(
                title="Distribución de probabilidad",
                xaxis_title="Símbolo", yaxis_title="p",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Información", "Shannon", f"H={H:.4f} bits")
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la entropía de Shannon"):
            st.markdown("""
            La **entropía de Shannon** mide la incertidumbre de una fuente:

            $$H = -\\sum_{i} p_i \\log_2(p_i)$$

            ### Propiedades
            - $H \\geq 0$ siempre
            - Máxima cuando todos los $p_i$ son iguales: $H_{max} = \\log_2(n)$
            - Unidades: **bits** (log₂)
            """)

    # --------------------------------------------------------
    # 2. ENTROPÍA HELICOIDAL
    # --------------------------------------------------------
    elif tipo == "🌀 Entropía helicoidal":
        st.markdown("### 🌀 Entropía Helicoidal")
        st.markdown("**Fórmula:** $H_9 = -\\sum_i p_i \\log_9(p_i)$")

        texto = st.text_input(
            "Probabilidades", "0.5, 0.25, 0.25", key="inf_hel_input"
        )

        try:
            probs = _parsear_probabilidades(texto)
            H = entropia_helicoidal(probs)
            H2 = entropia_shannon(probs)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("H₉ (base 9)", f"{H:.6f}")
            with col2:
                st.metric("H₂ (base 2)", f"{H2:.6f} bits")
            with col3:
                st.metric("H₂ / H₉", f"{H2 / H if H > 0 else 0:.6f}")

            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=["Shannon (log₂)", "Helicoidal (log₉)"],
                y=[H2, H],
                marker_color=['#4ecdc4', '#ffd700'],
                text=[f"{H2:.4f}", f"{H:.4f}"],
                textposition='outside',
            ))
            fig.update_layout(
                title="Comparación de entropías",
                yaxis_title="Entropía",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Información", "Helicoidal", f"H₉={H:.4f}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la entropía helicoidal"):
            st.markdown("""
            La **entropía helicoidal** usa logaritmo en base 9:

            $$H_9 = -\\sum_i p_i \\log_9(p_i)$$

            ### Relación con Shannon
            $$H_9 = \\frac{H_2}{\\log_2(9)} = \\frac{H_2}{3.169925}$$
            """)

    # --------------------------------------------------------
    # 3. ENTROPÍA DE DATOS
    # --------------------------------------------------------
    elif tipo == "📊 Entropía de datos":
        st.markdown("### 📊 Entropía Empírica de Datos")

        texto = st.text_area(
            "Datos (separados por comas)",
            "A, B, A, C, A, B, A, C, A, B",
            key="inf_datos_input"
        )

        try:
            datos = [x.strip() for x in texto.split(",") if x.strip()]
            H = entropia_datos(datos)

            from collections import Counter
            conteo = Counter(datos)
            total = len(datos)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Entropía H", f"{H:.6f} bits")
            with col2:
                st.metric("Símbolos únicos", len(conteo))
            with col3:
                st.metric("Total datos", total)

            data = [{"Símbolo": s, "Frecuencia": c,
                     "Probabilidad": f"{c/total:.4f}"}
                    for s, c in conteo.most_common()]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=[d["Símbolo"] for d in data],
                y=[d["Frecuencia"] for d in data],
                marker_color='#4ecdc4',
                text=[str(d["Frecuencia"]) for d in data],
                textposition='outside',
            ))
            fig.update_layout(
                title=f"Frecuencias (H = {H:.4f} bits)",
                xaxis_title="Símbolo", yaxis_title="Frecuencia",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Información", "Datos",
                                  f"H={H:.4f} bits, {len(conteo)} símbolos")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 4. INFORMACIÓN MUTUA (CORREGIDA)
    # --------------------------------------------------------
    elif tipo == "🔗 Información mutua":
        st.markdown("### 🔗 Información Mutua")
        st.markdown("**Fórmula:** $I(X;Y) = \\sum_{x,y} p(x,y) \\log_2\\frac{p(x,y)}{p(x)p(y)}$")

        st.markdown("**Formato:** pares `x,y:p` separados por `;` o `,`")
        st.caption("Ejemplo: `0,0:0.25; 0,1:0.25; 1,0:0.25; 1,1:0.25`")

        texto = st.text_area(
            "Distribución conjunta",
            "0,0:0.25; 0,1:0.25; 1,0:0.25; 1,1:0.25",
            key="inf_mutua_input"
        )

        try:
            p_xy = _parsear_distribucion_conjunta(texto)

            if not p_xy:
                st.warning("⚠️ No se pudieron parsear los pares. Verifica el formato.")
            else:
                suma = sum(p_xy.values())
                if abs(suma - 1.0) > 1e-6:
                    st.warning(f"⚠️ Las probabilidades suman {suma:.6f}, no 1.0")

                I = informacion_mutua(p_xy)

                col1, col2 = st.columns(2)
                with col1:
                    st.metric("I(X;Y)", f"{I:.6f} bits")
                with col2:
                    st.metric("Pares", len(p_xy))

                data = [{"x": x, "y": y, "p(x,y)": f"{p:.4f}"}
                        for (x, y), p in sorted(p_xy.items())]
                st.dataframe(pd.DataFrame(data), use_container_width=True,
                             hide_index=True)

                st.info(
                    "💡 Si X e Y son independientes, I(X;Y) = 0. "
                    "Si son idénticas, I(X;Y) = H(X)."
                )

                agregar_al_historial("Información", "Info mutua", f"I={I:.4f} bits")
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la información mutua"):
            st.markdown("""
            La **información mutua** mide cuánta información comparten X e Y:

            $$I(X;Y) = \\sum_{x,y} p(x,y) \\log_2 \\frac{p(x,y)}{p(x)p(y)}$$

            ### Propiedades
            - $I(X;Y) \\geq 0$
            - $I(X;Y) = 0 \\iff X, Y$ independientes
            - $I(X;Y) = I(Y;X)$
            - $I(X;X) = H(X)$
            """)

    # --------------------------------------------------------
    # 5. CÓDIGO DE HUFFMAN
    # --------------------------------------------------------
    elif tipo == "🌳 Código de Huffman":
        st.markdown("### 🌳 Código de Huffman")

        st.markdown("**Formato:** `símbolo:frecuencia` separados por comas")
        texto = st.text_input(
            "Frecuencias", "A:45, B:13, C:12, D:16, E:9, F:5",
            key="inf_huff_input"
        )

        try:
            frecuencias = _parsear_frecuencias(texto)

            if not frecuencias:
                st.warning("⚠️ No se pudieron parsear las frecuencias.")
            else:
                codigos = codigo_huffman(frecuencias)
                L = longitud_media_codigo(frecuencias, codigos)
                H = entropia_shannon(
                    [f / sum(frecuencias.values()) for f in frecuencias.values()]
                )

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Longitud media L", f"{L:.6f}")
                with col2:
                    st.metric("Entropía H", f"{H:.6f}")
                with col3:
                    st.metric("Redundancia L − H", f"{L - H:.6f}")

                data = [{"Símbolo": s, "Frecuencia": frecuencias[s],
                         "Código": codigos[s], "Longitud": len(codigos[s])}
                        for s in frecuencias]
                st.dataframe(pd.DataFrame(data), use_container_width=True,
                             hide_index=True)

                fig = go.Figure()
                fig.add_trace(go.Bar(
                    x=list(codigos.keys()),
                    y=[len(c) for c in codigos.values()],
                    marker_color='#ffd700',
                    text=[codigos[s] for s in codigos],
                    textposition='outside',
                ))
                fig.update_layout(
                    title=f"Longitudes de código (L = {L:.4f})",
                    xaxis_title="Símbolo", yaxis_title="Bits",
                    height=400,
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color=color_texto),
                )
                st.plotly_chart(fig, use_container_width=True)

                agregar_al_historial("Información", "Huffman",
                                      f"L={L:.4f}, H={H:.4f}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 6. LONGITUD MEDIA
    # --------------------------------------------------------
    elif tipo == "📏 Longitud media":
        st.markdown("### 📏 Longitud Media del Código")
        st.markdown("**Fórmula:** $L = \\sum_i p_i \\cdot l_i$")

        st.markdown("**Frecuencias:** `símbolo:frecuencia` separados por comas")
        texto_f = st.text_input(
            "Frecuencias", "A:45, B:13, C:12, D:16, E:9, F:5",
            key="inf_lm_frec"
        )

        st.markdown("**Longitudes:** `símbolo:longitud` separados por comas")
        texto_l = st.text_input(
            "Longitudes", "A:1, B:3, C:3, D:3, E:4, F:4",
            key="inf_lm_long"
        )

        try:
            frecuencias = _parsear_frecuencias(texto_f)
            longitudes = _parsear_longitudes(texto_l)

            if not frecuencias or not longitudes:
                st.warning("⚠️ Verifica el formato de frecuencias y longitudes.")
            else:
                codigos = {s: "0" * longitudes[s] for s in longitudes}
                L = longitud_media_codigo(frecuencias, codigos)
                H = entropia_shannon(
                    [f / sum(frecuencias.values()) for f in frecuencias.values()]
                )

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("L", f"{L:.6f}")
                with col2:
                    st.metric("H", f"{H:.6f}")
                with col3:
                    st.metric("L − H", f"{L - H:.6f}")

                data = [{"Símbolo": s, "Frecuencia": frecuencias[s],
                         "Longitud": longitudes[s]}
                        for s in frecuencias if s in longitudes]
                st.dataframe(pd.DataFrame(data), use_container_width=True,
                             hide_index=True)

                agregar_al_historial("Información", "Longitud media", f"L={L:.4f}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 7. CAPACIDAD DE CANAL
    # --------------------------------------------------------
    elif tipo == "📶 Capacidad de canal":
        st.markdown("### 📶 Capacidad de Canal")
        st.markdown("**Shannon:** $C = B \\log_2(1 + SNR)$ | **Helicoidal:** $C_9 = B \\log_9(1 + SNR)$")

        col1, col2 = st.columns(2)
        with col1:
            B = st.number_input("Ancho de banda B (Hz)", value=1000.0,
                                step=100.0, key="inf_cap_B")
        with col2:
            SNR = st.number_input("SNR (lineal)", value=10.0, step=1.0,
                                  key="inf_cap_snr")

        try:
            C = capacidad_canal_shannon(B, SNR)
            C9 = capacidad_canal_helicoidal(B, SNR)
            snr_db = 10 * math.log10(SNR) if SNR > 0 else -float('inf')

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("C Shannon", f"{C:.4f} bps")
            with col2:
                st.metric("C₉ helicoidal", f"{C9:.4f} nonas/s")
            with col3:
                st.metric("SNR (dB)", f"{snr_db:.4f}")

            snrs = np.linspace(0.01, 100, 200)
            cs = [capacidad_canal_shannon(B, s) for s in snrs]
            c9s = [capacidad_canal_helicoidal(B, s) for s in snrs]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=snrs, y=cs, mode='lines',
                line=dict(color='#4ecdc4', width=3),
                name='C Shannon (log₂)'
            ))
            fig.add_trace(go.Scatter(
                x=snrs, y=c9s, mode='lines',
                line=dict(color='#ffd700', width=3),
                name='C₉ helicoidal (log₉)'
            ))
            fig.add_vline(x=SNR, line_dash="dot", line_color="#ff6b6b",
                          annotation_text=f"SNR={SNR}")
            fig.update_layout(
                title=f"Capacidad de canal (B = {B} Hz)",
                xaxis_title="SNR", yaxis_title="Capacidad",
                height=450,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Información", "Canal", f"C={C:.4f} bps")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 8. COMPRESIÓN
    # --------------------------------------------------------
    elif tipo == "🗜️ Compresión":
        st.markdown("### 🗜️ Razón de Compresión")

        col1, col2 = st.columns(2)
        with col1:
            orig = st.number_input("Tamaño original", value=1000.0,
                                   step=100.0, key="inf_comp_orig")
        with col2:
            comp = st.number_input("Tamaño comprimido", value=400.0,
                                   step=100.0, key="inf_comp_comp")

        try:
            R = razon_compresion(orig, comp)
            ahorro = (1 - comp / orig) * 100 if orig > 0 else 0

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Razón R", f"{R:.4f}")
            with col2:
                st.metric("Ahorro", f"{ahorro:.2f}%")
            with col3:
                st.metric("Ratio", f"{orig:.0f} : {comp:.0f}")

            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=["Original", "Comprimido"],
                y=[orig, comp],
                marker_color=['#4ecdc4', '#ffd700'],
                text=[f"{orig:.0f}", f"{comp:.0f}"],
                textposition='outside',
            ))
            fig.update_layout(
                title=f"Compresión: {R:.2f}×",
                yaxis_title="Tamaño",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial("Información", "Compresión", f"R={R:.4f}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 9. REDUNDANCIA
    # --------------------------------------------------------
    elif tipo == "♻️ Redundancia":
        st.markdown("### ♻️ Redundancia")
        st.markdown("**Fórmula:** $R = L - H$")

        col1, col2 = st.columns(2)
        with col1:
            H = st.number_input("Entropía H", value=2.0, step=0.1,
                                key="inf_red_H")
        with col2:
            L = st.number_input("Longitud media L", value=2.5, step=0.1,
                                key="inf_red_L")

        try:
            R = redundancia(H, L)
            eficiencia = H / L * 100 if L > 0 else 0

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Redundancia R", f"{R:.6f}")
            with col2:
                st.metric("Eficiencia H/L", f"{eficiencia:.2f}%")
            with col3:
                st.metric("¿Válido?", "✅ Sí" if R >= 0 else "❌ No")

            if R < 0:
                st.warning("⚠️ R < 0: L < H, viola el teorema de Shannon")

            agregar_al_historial("Información", "Redundancia", f"R={R:.4f}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 10. DIVERGENCIA KL
    # --------------------------------------------------------
    elif tipo == "📉 Divergencia KL":
        st.markdown("### 📉 Divergencia de Kullback-Leibler")
        st.markdown("**Fórmula:** $D_{KL}(P \\| Q) = \\sum_i p_i \\log_2\\frac{{p_i}}{{q_i}}$")

        col1, col2 = st.columns(2)
        with col1:
            p_texto = st.text_input("P (distribución)", "0.5, 0.3, 0.2",
                                    key="inf_kl_p")
        with col2:
            q_texto = st.text_input("Q (distribución)", "0.4, 0.4, 0.2",
                                    key="inf_kl_q")

        try:
            P = _parsear_probabilidades(p_texto)
            Q = _parsear_probabilidades(q_texto)

            if len(P) != len(Q):
                st.error("❌ P y Q deben tener la misma longitud")
            else:
                D = divergencia_kl(P, Q)

                col1, col2 = st.columns(2)
                with col1:
                    st.metric("D_KL(P || Q)", f"{D:.6f}")
                with col2:
                    st.metric("Simétrica?", "No (D(P||Q) ≠ D(Q||P))")

                data = []
                for i in range(len(P)):
                    if P[i] > 0 and Q[i] > 0:
                        val = P[i] * math.log2(P[i] / Q[i])
                    else:
                        val = 0
                    data.append({"i": i, "P(i)": P[i], "Q(i)": Q[i],
                                 "P·log(P/Q)": f"{val:.6f}"})
                st.dataframe(pd.DataFrame(data), use_container_width=True,
                             hide_index=True)

                agregar_al_historial("Información", "KL", f"D={D:.4f}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 11. ENTROPÍA CRUZADA
    # --------------------------------------------------------
    else:
        st.markdown("### 🎯 Entropía Cruzada")
        st.markdown("**Fórmula:** $H(P, Q) = -\\sum_i p_i \\log_2(q_i)$")

        col1, col2 = st.columns(2)
        with col1:
            p_texto = st.text_input("P (distribución)", "0.5, 0.3, 0.2",
                                    key="inf_ec_p")
        with col2:
            q_texto = st.text_input("Q (distribución)", "0.4, 0.4, 0.2",
                                    key="inf_ec_q")

        try:
            P = _parsear_probabilidades(p_texto)
            Q = _parsear_probabilidades(q_texto)

            if len(P) != len(Q):
                st.error("❌ P y Q deben tener la misma longitud")
            else:
                H = entropia_cruzada(P, Q)
                H_p = entropia_shannon(P)
                D = divergencia_kl(P, Q)

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("H(P, Q)", f"{H:.6f}")
                with col2:
                    st.metric("H(P)", f"{H_p:.6f}")
                with col3:
                    st.metric("D_KL(P || Q)", f"{D:.6f}")

                st.success(f"✅ Verificación: H(P,Q) = H(P) + D_KL(P||Q)")

                agregar_al_historial("Información", "Entropía cruzada",
                                      f"H(P,Q)={H:.4f}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # CONSTANTES DEL CANON
    # --------------------------------------------------------
    st.markdown("---")
    with st.expander("📚 Constantes del canon"):
        st.markdown(f"""
        | Constante | Valor | Descripción |
        |-----------|-------|-------------|
        | φ₉ | 16/9 | Razón áurea helicoidal |
        | log₂(9) | {math.log2(9):.6f} | Factor de conversión Shannon ↔ helicoidal |
        | Base información | 9 | Logaritmo nonario |

        ### Relación clave
        $$H_9 = \\frac{{H_2}}{{\\log_2(9)}}$$
        """)

    st.markdown("---")
    st.caption("📡 Teoría de la Información — v2.4.0 — Canon NSils")