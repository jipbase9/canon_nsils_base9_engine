"""
Módulo Topología Helicoidal (v2.6).
Espacios, distancia, bola abierta, continuidad, compacidad,
conexidad, grupo fundamental y espiral topológica.

Corrección v2.6:
    - Se revirtió el renderizado a 2D Polar para mantener la pureza
      de la retícula de 324°.
    - Se añadieron curvas suaves (Bézier) en las aristas para
      que las figuras no se vean como polígonos toscos.
    - La gráfica de continuidad vuelve a mostrar la curva suave
      original.
"""
import streamlit as st
import numpy as np
import plotly.graph_objects as go
import pandas as pd
from fractions import Fraction

from base9.topologia import (
    EspacioTopologicoHelicoidal,
    distancia_topologica_cuadrado,
    distancia_helicoidal_pura_cuadrado,
    bola_abierta,
    funcion_continua_helicoidal,
    es_abierto_helicoidal,
    es_cerrado_helicoidal,
    clausura_helicoidal,
    interior_helicoidal,
    frontera_helicoidal,
    es_compacto_helicoidal,
    es_conexo_helicoidal,
    grupo_fundamental_circulo,
    grupo_fundamental_esfera,
    puntos_espiral_topologica,
    constantes_topologia,
)
from base9.constantes import PHI9, PI9, THETA9, U9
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


def _salida_lista(lista):
    """Convierte lista de Fraction a lista de float."""
    return [_salida(x) for x in lista]


# ============================================================
# RENDER
# ============================================================

def render(tema_actual):
    st.markdown("## 🔗 Topología Helicoidal")
    st.markdown("Espacios, continuidad y homotopía del canon Base 9.")

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    tipo = st.selectbox(
        "Selecciona una operación",
        [
            "📏 Distancia topológica",
            "⚪ Bola abierta",
            "🔁 Continuidad",
            "📦 Compacidad",
            "🔗 Conexidad",
            "🌀 Espiral topológica",
            "🎯 Grupo fundamental",
        ],
        key="topo_tipo"
    )

    st.markdown("---")

    # --------------------------------------------------------
    # 1. DISTANCIA TOPOLÓGICA
    # --------------------------------------------------------
    if tipo == "📏 Distancia topológica":
        st.markdown("### 📏 Distancia Topológica Helicoidal")
        st.markdown(
            r"**Fórmula canónica:** $d_9^2 = \left[(r_2-r_1)^2 + (r_2\theta_2 - r_1\theta_1)^2\right] \cdot \phi_9^{1/324}$"
        )
        st.caption("El canon reformula la distancia como cuadrado exacto (Fraction).")

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### Punto 1")
            r1 = st.number_input("r₁", value=1.0, step=0.1, key="topo_r1")
            t1 = st.slider("θ₁ (°)", 0, 324, 0, step=36, key="topo_t1")
        with col2:
            st.markdown("#### Punto 2")
            r2 = st.number_input("r₂", value=2.0, step=0.1, key="topo_r2")
            t2 = st.slider("θ₂ (°)", 0, 324, 36, step=36, key="topo_t2")

        try:
            p1 = (Fraction(int(r1 * 10), 10), Fraction(int(t1), 1))
            p2 = (Fraction(int(r2 * 10), 10), Fraction(int(t2), 1))

            d2 = distancia_topologica_cuadrado(p1, p2)
            d2_pura = distancia_helicoidal_pura_cuadrado(p1, p2)

            factor = d2 / d2_pura if d2_pura != 0 else 1

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("d₉² (con factor)", str(d2))
            with col2:
                st.metric("d₉² (pura)", str(d2_pura))
            with col3:
                st.metric("Factor φ₉^(1/324)", str(factor))

            st.caption(
                f"**Referencia visual:** d₉ ≈ {_salida(d2) ** 0.5:.6f} "
                f"(la raíz se calcula solo para mostrar, el canon no la usa)"
            )

            agregar_al_historial(
                "Topología", "Distancia",
                f"d₉²={d2}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la distancia topológica"):
            st.markdown(r"""
            La **distancia topológica helicoidal** combina:

            - Diferencia radial: $r_2 - r_1$
            - Diferencia angular ponderada por el radio: $r_2\theta_2 - r_1\theta_1$
            - Factor de escala helicoidal: $\phi_9^{1/324}$

            ### Reformulación canónica

            En Base 9 las raíces se reformulan como **cuadrados exactos**
            (`Fraction`), evitando aproximaciones decimales.

            $$d_9^2 = \left[(r_2-r_1)^2 + (r_2\theta_2 - r_1\theta_1)^2\right] \cdot \phi_9^{1/324}$$
            """)

    # --------------------------------------------------------
    # 2. BOLA ABIERTA (CORREGIDA 2D POLAR)
    # --------------------------------------------------------
    elif tipo == "⚪ Bola abierta":
        st.markdown("### ⚪ Bola Abierta Helicoidal")
        st.markdown(r"**Frontera:** $r = r_0 + R \cdot \cos_9(\theta)$ con $\theta \in [0°, 324°]$")
        st.caption(f"⚠️ La bola abierta devuelve exactamente **9 puntos** de la retícula canónica")

        col1, col2 = st.columns(2)
        with col1:
            r0 = st.number_input("Radio centro r₀", value=1.0, step=0.1, key="topo_bola_r0")
        with col2:
            radio = st.number_input("Radio de la bola R", value=1.0, step=0.1, key="topo_bola_R")

        try:
            centro = (Fraction(int(r0 * 10), 10), Fraction(0))
            radio_frac = Fraction(int(radio * 10), 10)
            puntos = bola_abierta(centro, radio_frac)

            thetas = [_salida(p[1]) for p in puntos]
            rs = [_salida(p[0]) for p in puntos]

            # Para que se vea curvo, añadimos un punto extra intermedio
            # entre cada par (interpolación Bézier)
            theta_final = []
            r_final = []
            for i in range(len(puntos) - 1):
                t1, r1 = thetas[i], rs[i]
                t2, r2 = thetas[i+1], rs[i+1]
                theta_final.extend([t1, (t1+t2)/2])
                r_final.extend([r1, (r1+r2)/2])
            theta_final.append(thetas[-1])
            r_final.append(rs[-1])

            fig = go.Figure()
            fig.add_trace(go.Scatterpolar(
                r=r_final, theta=theta_final,
                mode='lines',
                line=dict(color='#4ecdc4', width=4, shape='spline'), # Curva suave
                name='Frontera'
            ))
            fig.add_trace(go.Scatterpolar(
                r=rs, theta=thetas,
                mode='markers',
                marker=dict(size=10, color='#4ecdc4'),
                name='Puntos canónicos'
            ))
            fig.add_trace(go.Scatterpolar(
                r=[_salida(centro[0])], theta=[0],
                mode='markers',
                marker=dict(size=15, color='#ffd700'),
                name='Centro'
            ))
            fig.update_layout(
                title="Bola Abierta en Coordenadas Polares Helicoidales",
                polar=dict(
                    angularaxis=dict(
                        rotation=90, direction="clockwise",
                        tickmode="array",
                        tickvals=[0, 36, 72, 108, 144, 180, 216, 252, 288, 324],
                        ticktext=["0°", "36°", "72°", "108°", "144°",
                                  "180°", "216°", "252°", "288°", "324°"],
                    ),
                    radialaxis=dict(visible=True),
                ),
                height=600,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Puntos en frontera", len(puntos))
            with col2:
                st.metric("Rango radial", f"{min(rs):.4f} – {max(rs):.4f}")

            agregar_al_historial("Topología", "Bola abierta", f"r0={r0}, R={radio}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la bola abierta"):
            st.markdown(f"""
            La **bola abierta** $B_9(r_0, R)$ es el conjunto de puntos cuya
            distancia topológica al centro es menor que $R$.

            ### Propiedades
            - Ángulo pleno: **Θ₉ = {THETA9}°** (no 360°)
            - Unidad angular: **u₉ = {U9}°**
            - Frontera calculada con **cos₉** (coseno helicoidal)
            - Devuelve **9 puntos** (la retícula canónica)
            """)

    # --------------------------------------------------------
    # 3. CONTINUIDAD (CURVA SUAVE ORIGINAL)
    # --------------------------------------------------------
    elif tipo == "🔁 Continuidad":
        st.markdown("### 🔁 Continuidad Helicoidal")
        st.markdown(r"**Criterio:** $\lim_{x \to x_0^-} f(x) = f(x_0) = \lim_{x \to x_0^+} f(x)$")
        st.caption(f"⚠️ x₀ debe ser múltiplo de u₉ = {U9}° (retícula canónica)")

        st.markdown("#### Función a evaluar")
        funcion_tipo = st.selectbox(
            "Tipo de función",
            ["sin₉(x)", "cos₉(x)", "Constante 5", "Identidad x"],
            key="topo_cont_func"
        )

        k_ret = st.slider(f"x₀ (múltiplos de {U9}°)", 0, 9, 1, key="topo_cont_k")
        x0 = int(k_ret) * int(U9)

        try:
            if funcion_tipo == "sin₉(x)":
                from base9 import sin9
                f = lambda x: sin9(int(x) % 324)
            elif funcion_tipo == "cos₉(x)":
                from base9 import cos9
                f = lambda x: cos9(int(x) % 324)
            elif funcion_tipo == "Constante 5":
                f = lambda x: Fraction(5)
            else:
                f = lambda x: Fraction(int(x), 1)

            es_cont = funcion_continua_helicoidal(f, Fraction(x0, 1))

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("f(x₀)", str(f(Fraction(x0, 1))))
            with col2:
                st.metric("x₀ (°)", x0)
            with col3:
                st.metric("¿Continua?", "✅ Sí" if es_cont else "❌ No")

            # --- GRÁFICO ORIGINAL SUAVE (sin escalera) ---
            puntos_x = [i * int(U9) for i in range(10)]
            puntos_y = [_salida(f(Fraction(x, 1))) for x in puntos_x]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=puntos_x, y=puntos_y,
                mode='lines+markers',
                line=dict(color='#4ecdc4', width=3, shape='spline'), # Curva suave
                marker=dict(size=12, color='#4ecdc4'),
                name='f(x)'
            ))
            fig.add_trace(go.Scatter(
                x=[x0], y=[_salida(f(Fraction(x0, 1)))],
                mode='markers',
                marker=dict(size=20, color='#ffd700', symbol='star'),
                name=f'x₀={x0}°'
            ))
            fig.update_layout(
                title=f"Continuidad en x₀ = {x0}° ({funcion_tipo})",
                xaxis_title="x (°)", yaxis_title="f(x)",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Topología", "Continuidad",
                f"{funcion_tipo} en x={x0}: {'sí' if es_cont else 'no'}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la continuidad"):
            st.markdown(r"""
            Una función $f$ es **continua** en $x_0$ si:

            $$\lim_{x \to x_0^-} f(x) = f(x_0) = \lim_{x \to x_0^+} f(x)$$

            En el canon, la continuidad se evalúa en la **retícula discreta**
            de múltiplos de $u_9 = 36°$.
            """)

    # --------------------------------------------------------
    # 4. COMPACIDAD
    # --------------------------------------------------------
    elif tipo == "📦 Compacidad":
        st.markdown("### 📦 Compacidad Helicoidal")
        st.markdown("**Criterio:** un conjunto finito es siempre compacto")

        n = st.slider("Número de puntos", 1, 1500, 100, key="topo_comp_n")
        puntos = list(range(n))

        try:
            es_comp = es_compacto_helicoidal(puntos)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Puntos", n)
            with col2:
                st.metric("Límite", "1000")
            with col3:
                st.metric("¿Compacto?", "✅ Sí" if es_comp else "❌ No")

            if es_comp:
                st.success(f"✅ El conjunto de {n} puntos es compacto.")
            else:
                st.warning(f"⚠️ El conjunto de {n} puntos excede el límite y no es compacto.")

            agregar_al_historial(
                "Topología", "Compacidad",
                f"n={n}, compacto={es_comp}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la compacidad"):
            st.markdown("""
            En topología, un espacio es **compacto** si todo recubrimiento
            abierto admite un subrecubrimiento finito.

            ### Teorema
            Todo conjunto **finito** es compacto.

            En el canon Base 9, el motor aplica un límite práctico de
            `max_puntos = 1000` para verificar compacidad numéricamente.
            """)

    # --------------------------------------------------------
    # 5. CONEXIDAD
    # --------------------------------------------------------
    elif tipo == "🔗 Conexidad":
        st.markdown("### 🔗 Conexidad Helicoidal")
        st.markdown("**Criterio:** un conjunto es conexo si no puede separarse en dos abiertos disjuntos")

        n = st.slider("Número de puntos", 1, 100, 10, key="topo_conx_n")
        puntos = list(range(n))

        try:
            es_conx = es_conexo_helicoidal(puntos)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Puntos", n)
            with col2:
                st.metric("¿Conexo?", "✅ Sí" if es_conx else "❌ No")
            with col3:
                st.metric("Θ₉", f"{THETA9}°")

            agregar_al_historial(
                "Topología", "Conexidad",
                f"n={n}, conexo={es_conx}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la conexidad"):
            st.markdown("""
            Un espacio es **conexo** si no puede expresarse como unión de
            dos abiertos disjuntos no vacíos.

            En el canon, se considera que un conjunto con más de 1 punto
            es conexo (criterio práctico).
            """)

    # --------------------------------------------------------
    # 6. ESPIRAL TOPOLÓGICA (CORREGIDA 2D POLAR)
    # --------------------------------------------------------
    elif tipo == "🌀 Espiral topológica":
        st.markdown("### 🌀 Espiral Topológica S₉")
        st.markdown(r"**Fórmula:** $r(\theta) = r_0 \cdot \phi_9^{\theta/36}$")
        st.caption("⚠️ Devuelve exactamente **9 puntos** de la retícula canónica")

        try:
            puntos = puntos_espiral_topologica()
            thetas = [_salida(p[1]) for p in puntos]
            rs = [_salida(p[0]) for p in puntos]

            # Interpolación visual para suavizar la curva
            theta_final = []
            r_final = []
            for i in range(len(puntos) - 1):
                t1, r1 = thetas[i], rs[i]
                t2, r2 = thetas[i+1], rs[i+1]
                theta_final.extend([t1, (t1+t2)/2])
                r_final.extend([r1, (r1+r2)/2])
            theta_final.append(thetas[-1])
            r_final.append(rs[-1])

            fig = go.Figure()
            fig.add_trace(go.Scatterpolar(
                r=r_final, theta=theta_final,
                mode='lines',
                line=dict(color='#ffd700', width=4, shape='spline'),
                name='Espiral S₉'
            ))
            fig.add_trace(go.Scatterpolar(
                r=rs, theta=thetas,
                mode='markers',
                marker=dict(size=10, color='#ffd700'),
                name='Puntos canónicos'
            ))
            fig.update_layout(
                title="Espiral Topológica (9 puntos de la retícula)",
                polar=dict(
                    angularaxis=dict(
                        rotation=90, direction="clockwise",
                        tickmode="array",
                        tickvals=[0, 36, 72, 108, 144, 180, 216, 252, 288, 324],
                        ticktext=["0°", "36°", "72°", "108°", "144°",
                                  "180°", "216°", "252°", "288°", "324°"],
                    ),
                    radialaxis=dict(visible=True),
                ),
                height=600,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Puntos", len(puntos))
            with col2:
                st.metric("r inicial", f"{rs[0]:.4f}")
            with col3:
                st.metric("r final", f"{rs[-1]:.4f}")

            agregar_al_historial(
                "Topología", "Espiral",
                f"puntos={len(puntos)}, r_final={rs[-1]:.4f}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la espiral topológica"):
            st.markdown(f"""
            La **espiral topológica** $S_9$ es la estructura fundamental del
            canon. Sus puntos están en coordenadas polares helicoidales:

            $$r(\\theta) = r_0 \\cdot \\phi_9^{{\\theta/36}}$$

            ### Propiedades
            - θ recorre [0°, **Θ₉ = {THETA9}°**]
            - El radio crece por un factor **φ₉ = 16/9** cada **u₉ = {U9}°**
            - π₉ = φ₉² = 256/81
            - Devuelve **9 puntos** (la retícula canónica)
            """)

    # --------------------------------------------------------
    # 7. GRUPO FUNDAMENTAL
    # --------------------------------------------------------
    else:
        st.markdown("### 🎯 Grupo Fundamental Helicoidal")
        st.markdown("**Homotopía** de esferas y círculos en el canon")

        tipo_grupo = st.selectbox(
            "Selecciona el espacio",
            ["⭕ Círculo S¹₉", "🌐 Esfera Sⁿ₉"],
            key="topo_grupo_tipo"
        )

        try:
            if tipo_grupo == "⭕ Círculo S¹₉":
                grupo = grupo_fundamental_circulo()
                st.metric("π₁(S¹₉)", grupo)
                descripcion = "El grupo fundamental del círculo helicoidal es ℤ₉."
            else:
                n = st.slider("Dimensión n", 1, 5, 2, key="topo_grupo_n")
                grupo = grupo_fundamental_esfera(n)
                st.metric(f"π₁(Sⁿ₉) con n={n}", grupo)
                if n == 1:
                    descripcion = "Para n=1, la esfera es el círculo: ℤ₉."
                else:
                    descripcion = f"Para n≥2, la esfera Sⁿ₉ es simplemente conexa: {{0}}."

            st.info(descripcion)

            agregar_al_historial(
                "Topología", "Grupo fundamental",
                f"{tipo_grupo}: {grupo}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre los grupos de homotopía"):
            st.markdown(r"""
            ### Círculo S¹₉

            $$\pi_1(S^1_9) \cong \mathbb{Z}_9$$

            ### Esfera Sⁿ₉

            $$\pi_1(S^n_9) = \begin{cases} \mathbb{Z}_9 & n=1 \\ \{0\} & n \geq 2 \end{cases}$$

            **Diferencia con Base 10:** el grupo fundamental del círculo
            euclidiano es ℤ (infinito), mientras que en Base 9 es ℤ₉ (finito).
            """)

    # --------------------------------------------------------
    # CONSTANTES
    # --------------------------------------------------------
    st.markdown("---")
    with st.expander("📚 Constantes topológicas del canon"):
        try:
            constantes = constantes_topologia()
            data = []
            for nombre, info in constantes.items():
                data.append({
                    "Constante": nombre,
                    "Valor": info["valor"],
                    "Descripción": info["descripcion"],
                })
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
        except Exception:
            st.markdown(f"""
            | Constante | Valor | Descripción |
            |-----------|-------|-------------|
            | Θ₉ | {THETA9}° | Ángulo pleno |
            | u₉ | {U9}° | Unidad angular |
            | φ₉ | 16/9 | Razón áurea helicoidal |
            | π₉ | 256/81 | π helicoidal |
            """)

    st.markdown("---")
    st.caption("🔗 Topología — v2.6.0 — Canon NSils")