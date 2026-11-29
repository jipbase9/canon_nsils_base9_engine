"""
Módulo Teoría de Números Helicoidal.
Primos, factorización, congruencias y ecuaciones diofánticas.
"""
import streamlit as st
import numpy as np
import plotly.graph_objects as go
import pandas as pd

from base9 import (
    es_primo,
    criba_eratostenes,
    primos_gemelos,
    factorizar,
    mcd,
    mcm,
    phi_euler,
    tau_divisores,
    sigma_divisores,
    mod_inverso,
    teorema_chino_restos,
    diofantina_lineal,
    PHI9, PI9, THETA9,
)
from base9.teoria_numeros import (
    es_primo_helicoidal,
    primos_canon,
    factorizar_helicoidal,
    mcd_helicoidal,
    raiz_digital_9,
    es_divisible_por_3,
    es_divisible_por_9,
    constantes_teoria_numeros,
    BASE_9, RAIZ_MAX_9, DIVISORES_9,
)
from .utils import agregar_al_historial


def render(tema_actual):
    st.markdown("## 🔢 Teoría de Números Helicoidal")
    st.markdown("Primos, factorización y congruencias en el canon Base 9.")

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    tipo = st.selectbox(
        "Selecciona una operación",
        [
            "🔍 ¿Es primo?",
            "📜 Criba de Eratóstenes",
            "👯 Primos gemelos",
            "⭐ Primos del canon",
            "🧩 Factorizar",
            "🔗 MCD / MCM",
            "🎯 φ de Euler",
            "📊 τ y σ divisores",
            "🔄 Inverso modular",
            "🏮 Teorema chino de restos",
            "⚖️ Diofántica lineal",
            "🌱 Raíz digital",
        ],
        key="num_tipo"
    )

    st.markdown("---")

    # --------------------------------------------------------
    # 1. ¿ES PRIMO?
    # --------------------------------------------------------
    if tipo == "🔍 ¿Es primo?":
        st.markdown("### 🔍 Verificar si un número es primo")

        n = st.number_input("Número n", value=17, min_value=0, step=1, key="num_p_n")

        try:
            es_p = es_primo(int(n))
            es_p_h = es_primo_helicoidal(int(n))
            div3 = es_divisible_por_3(int(n))
            div9 = es_divisible_por_9(int(n))
            rd = raiz_digital_9(int(n))

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("¿Es primo?", "✅ Sí" if es_p else "❌ No")
            with col2:
                st.metric("¿Primo canon?", "✅ Sí" if es_p_h else "❌ No")
            with col3:
                st.metric("Raíz digital rd₉", rd)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Divisible por 3", "Sí" if div3 else "No")
            with col2:
                st.metric("Divisible por 9", "Sí" if div9 else "No")

            agregar_al_historial(
                "Números", "¿Es primo?",
                f"n={int(n)}, primo={es_p}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre los primos del canon"):
            st.markdown(f"""
            ### Primo estándar
            Un número es **primo** si solo es divisible por 1 y por sí mismo.

            ### Primo canon Base 9
            En el canon, además se excluyen los **múltiplos de 3**
            (excepto el 3 mismo):

            $$n \\text{{ es primo canon}} \\iff n \\text{{ primo}} \\land (n = 3 \\lor n \\bmod 3 \\neq 0)$$

            ### Raíz digital
            $$rd_9(n) = n \\bmod 8 \\quad \\in [0, {RAIZ_MAX_9}]$$

            **Diferencia con Base 10:** en Base 10 la raíz digital va de 1 a 9
            (mod 9). En Base 9 va de 0 a 8 (mod 8).
            """)

    # --------------------------------------------------------
    # 2. CRIBA DE ERATÓSTENES
    # --------------------------------------------------------
    elif tipo == "📜 Criba de Eratóstenes":
        st.markdown("### 📜 Criba de Eratóstenes")
        st.markdown("**Método:** todos los primos hasta n")

        col1, col2 = st.columns(2)
        with col1:
            n = st.number_input("Límite n", value=100, min_value=2,
                                step=10, key="num_criba_n")
        with col2:
            modo = st.selectbox(
                "Modo", ["Estándar", "Canon Base 9"], key="num_criba_modo"
            )

        try:
            if modo == "Estándar":
                primos = criba_eratostenes(int(n))
            else:
                primos = primos_canon(int(n))

            st.metric("Total de primos", len(primos))

            # Tabla de primos
            data = [{"#": i + 1, "Primo": p}
                    for i, p in enumerate(primos[:200])]
            with st.expander(f"📋 Primos (primeros {min(200, len(primos))})"):
                st.dataframe(pd.DataFrame(data), use_container_width=True,
                             hide_index=True)

            # Gráfico de distribución
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=list(range(len(primos))), y=primos,
                mode='lines+markers',
                line=dict(color='#ffd700', width=2),
                marker=dict(size=4),
                name='pₙ'
            ))
            fig.update_layout(
                title=f"Distribución de {len(primos)} primos hasta {n}",
                xaxis_title="Índice n", yaxis_title="pₙ",
                height=400,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Números", "Criba",
                f"n={int(n)}, {len(primos)} primos ({modo})"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la criba"):
            st.markdown("""
            La **criba de Eratóstenes** marca iterativamente los múltiplos
            de cada primo, dejando solo los primos.

            ### Complejidad
            $$O(n \\log \\log n)$$

            ### Modo canon
            En modo **canon Base 9**, se excluyen además los múltiplos de 3
            (excepto el 3).
            """)

    # --------------------------------------------------------
    # 3. PRIMOS GEMELOS
    # --------------------------------------------------------
    elif tipo == "👯 Primos gemelos":
        st.markdown("### 👯 Primos Gemelos")
        st.markdown("**Definición:** pares $(p, p+2)$ ambos primos")

        n = st.number_input("Límite n", value=200, min_value=10,
                            step=50, key="num_gem_n")

        try:
            gemelos = primos_gemelos(int(n))

            st.metric("Pares encontrados", len(gemelos))

            data = [{"#": i + 1, "p": p, "p+2": q, "Diferencia": q - p}
                    for i, (p, q) in enumerate(gemelos)]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            agregar_al_historial(
                "Números", "Gemelos",
                f"n={int(n)}, {len(gemelos)} pares"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre los primos gemelos"):
            st.markdown("""
            Dos primos $p$ y $q$ son **gemelos** si $q = p + 2$.

            ### Ejemplos
            - (3, 5), (5, 7), (11, 13), (17, 19), (29, 31)

            ### Conjetura (abierta)
            ¿Existen infinitos pares de primos gemelos?
            """)

    # --------------------------------------------------------
    # 4. PRIMOS DEL CANON
    # --------------------------------------------------------
    elif tipo == "⭐ Primos del canon":
        st.markdown("### ⭐ Primos del Canon Base 9")
        st.markdown("**Filtro:** excluye múltiplos de 3 (excepto 3)")

        n = st.number_input("Límite n", value=150, min_value=10,
                            step=10, key="num_pc_n")

        try:
            primos_std = criba_eratostenes(int(n))
            primos_c = primos_canon(int(n))

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Primos estándar", len(primos_std))
            with col2:
                st.metric("Primos canon", len(primos_c))
            with col3:
                st.metric("Diferencia", len(primos_std) - len(primos_c))

            data = [{"#": i + 1, "p": p, "p mod 3": p % 3, "p mod 8": p % 8}
                    for i, p in enumerate(primos_c)]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            agregar_al_historial(
                "Números", "Primos canon",
                f"n={int(n)}, {len(primos_c)} primos"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre los primos del canon"):
            st.markdown("""
            En el canon Base 9, se **excluyen** los múltiplos de 3
            (excepto el 3), porque 3 divide a 9.

            ### Propiedad
            Todo primo $p > 3$ cumple:
            $$p \\bmod 3 \\in \\{1, 2\\}$$

            Esto reduce los candidatos a primo en ~33%.
            """)

    # --------------------------------------------------------
    # 5. FACTORIZAR
    # --------------------------------------------------------
    elif tipo == "🧩 Factorizar":
        st.markdown("### 🧩 Factorización en Primos")

        n = st.number_input("Número n", value=360, min_value=1,
                            step=1, key="num_fact_n")

        try:
            factores = factorizar(int(n))
            factores_h = factorizar_helicoidal(int(n))

            # Expresión
            expr = " × ".join(
                f"{p}^{e}" if e > 1 else str(p)
                for p, e in sorted(factores.items())
            )
            expr_h = " × ".join(
                f"{p}^{e}" if e > 1 else str(p)
                for p, e in sorted(factores_h.items())
            )

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Factorización estándar", expr)
            with col2:
                st.metric("Factorización canon", expr_h)

            # Tabla
            data = [{"Primo": p, "Exponente": e, "p^e": p ** e}
                    for p, e in sorted(factores.items())]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            # Verificación
            producto = 1
            for p, e in factores.items():
                producto *= p ** e
            st.success(f"✅ Verificación: producto = {producto} = n")

            agregar_al_historial(
                "Números", "Factorizar",
                f"n={int(n)} → {expr}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la factorización"):
            st.markdown("""
            Todo entero $n > 1$ se descompone **únicamente** como:

            $$n = p_1^{e_1} \\cdot p_2^{e_2} \\cdots p_k^{e_k}$$

            ### Factorización canon
            Extrae primero los factores de 3 (porque 3 divide a 9),
            luego el resto.
            """)

    # --------------------------------------------------------
    # 6. MCD / MCM
    # --------------------------------------------------------
    elif tipo == "🔗 MCD / MCM":
        st.markdown("### 🔗 Máximo Común Divisor y Mínimo Común Múltiplo")

        col1, col2 = st.columns(2)
        with col1:
            a = st.number_input("a", value=48, min_value=1, step=1, key="num_mcd_a")
        with col2:
            b = st.number_input("b", value=60, min_value=1, step=1, key="num_mcd_b")

        try:
            d = mcd(int(a), int(b))
            m = mcm(int(a), int(b))
            d_h = mcd_helicoidal(int(a), int(b))

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("MCD(a, b)", d)
            with col2:
                st.metric("MCM(a, b)", m)
            with col3:
                st.metric("MCD canon", d_h)

            st.metric("Verificación MCD·MCM", f"{d * m} = {int(a) * int(b)}")

            agregar_al_historial(
                "Números", "MCD/MCM",
                f"a={int(a)}, b={int(b)}, MCD={d}, MCM={m}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre MCD y MCM"):
            st.markdown("""
            ### MCD
            $$\\gcd(a, b) = \\max\\{d : d | a \\land d | b\\}$$

            ### MCM
            $$\\text{lcm}(a, b) = \\frac{|a \\cdot b|}{\\gcd(a, b)}$$

            ### Identidad
            $$\\gcd(a, b) \\cdot \\text{lcm}(a, b) = a \\cdot b$$
            """)

    # --------------------------------------------------------
    # 7. φ DE EULER
    # --------------------------------------------------------
    elif tipo == "🎯 φ de Euler":
        st.markdown("### 🎯 Función φ de Euler")
        st.markdown("**φ(n):** cantidad de enteros ≤ n coprimos con n")

        n = st.number_input("n", value=36, min_value=1, step=1, key="num_phi_n")

        try:
            phi = phi_euler(int(n))
            factores = factorizar(int(n))

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("φ(n)", phi)
            with col2:
                st.metric("n", int(n))
            with col3:
                st.metric("φ(n)/n", f"{phi / int(n):.6f}")

            # Fórmula
            formula = " × ".join(
                f"(1 − 1/{p})" for p in factores
            )
            st.markdown(f"**Fórmula:** $\\phi({int(n)}) = {int(n)} \\cdot {formula} = {phi}$")

            # Gráfico de coprimos
            xs = list(range(1, int(n) + 1))
            colores = ['#ffd700' if mcd(k, int(n)) == 1 else '#444' for k in xs]

            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=xs, y=[1] * len(xs),
                marker_color=colores,
                hovertext=[f"{k}: {'coprimo' if mcd(k, int(n)) == 1 else 'no coprimo'}"
                           for k in xs],
            ))
            fig.update_layout(
                title=f"Coprimos con {int(n)} (dorados) — φ = {phi}",
                xaxis_title="k", yaxis=dict(showticklabels=False),
                height=250,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
                showlegend=False,
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Números", "φ Euler",
                f"φ({int(n)})={phi}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la función φ de Euler"):
            st.markdown("""
            La **función φ de Euler** cuenta cuántos enteros en $[1, n]$
            son coprimos con $n$:

            $$\\phi(n) = n \\prod_{p | n} \\left(1 - \\frac{1}{p}\\right)$$

            ### Propiedades
            - Si $p$ es primo: $\\phi(p) = p - 1$
            - Si $\\gcd(a, b) = 1$: $\\phi(ab) = \\phi(a) \\phi(b)$
            """)

    # --------------------------------------------------------
    # 8. τ Y σ DIVISORES
    # --------------------------------------------------------
    elif tipo == "📊 τ y σ divisores":
        st.markdown("### 📊 Funciones τ y σ")
        st.markdown("**τ(n):** número de divisores | **σ(n):** suma de divisores")

        n = st.number_input("n", value=36, min_value=1, step=1, key="num_ts_n")

        try:
            tau = tau_divisores(int(n))
            sigma = sigma_divisores(int(n))
            factores = factorizar(int(n))

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("τ(n)", tau)
            with col2:
                st.metric("σ(n)", sigma)
            with col3:
                st.metric("σ(n)/n", f"{sigma / int(n):.4f}")

            # Divisores
            divisores = [d for d in range(1, int(n) + 1) if int(n) % d == 0]
            data = [{"#": i + 1, "Divisor": d, "n/d": int(n) // d}
                    for i, d in enumerate(divisores)]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            st.markdown(f"**Factores:** {factores}")

            agregar_al_historial(
                "Números", "τ/σ",
                f"n={int(n)}, τ={tau}, σ={sigma}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre τ y σ"):
            st.markdown("""
            ### Número de divisores τ(n)
            Si $n = p_1^{e_1} \\cdots p_k^{e_k}$:
            $$\\tau(n) = (e_1 + 1)(e_2 + 1) \\cdots (e_k + 1)$$

            ### Suma de divisores σ(n)
            $$\\sigma(n) = \\prod_{i=1}^{k} \\frac{p_i^{e_i + 1} - 1}{p_i - 1}$$

            ### Número perfecto
            $n$ es **perfecto** si $\\sigma(n) = 2n$ (ej. 6, 28, 496).
            """)

    # --------------------------------------------------------
    # 9. INVERSO MODULAR
    # --------------------------------------------------------
    elif tipo == "🔄 Inverso modular":
        st.markdown("### 🔄 Inverso Modular")
        st.markdown("**Busca:** $a \\cdot x \\equiv 1 \\pmod m$")

        col1, col2 = st.columns(2)
        with col1:
            a = st.number_input("a", value=3, step=1, key="num_inv_a")
        with col2:
            m = st.number_input("m", value=11, min_value=2, step=1, key="num_inv_m")

        try:
            inv = mod_inverso(int(a), int(m))

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("a⁻¹ mod m", inv)
            with col2:
                st.metric("Verificación", f"{int(a)}·{inv} mod {int(m)}")
            with col3:
                st.metric("Resultado", (int(a) * inv) % int(m))

            st.success(f"✅ {int(a)} · {inv} ≡ 1 (mod {int(m)})")

            agregar_al_historial(
                "Números", "Inverso",
                f"{int(a)}⁻¹ mod {int(m)} = {inv}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre el inverso modular"):
            st.markdown("""
            El **inverso modular** de $a$ módulo $m$ existe **si y solo si**
            $\\gcd(a, m) = 1$.

            $$a \\cdot a^{-1} \\equiv 1 \\pmod m$$

            ### Aplicación
            Es la base del cifrado **RSA**.
            """)

    # --------------------------------------------------------
    # 10. TEOREMA CHINO DE RESTOS
    # --------------------------------------------------------
    elif tipo == "🏮 Teorema chino de restos":
        st.markdown("### 🏮 Teorema Chino de los Restos")
        st.markdown("**Problema:** resolver $x \\equiv a_i \\pmod{m_i}$")

        st.markdown("**Formato:** `a1:m1, a2:m2, ...`")
        texto = st.text_input(
            "Congruencias", "2:3, 3:5, 2:7", key="num_tcr_input"
        )

        try:
            congruencias = []
            for par in texto.split(","):
                par = par.strip()
                if not par:
                    continue
                a_str, m_str = par.split(":")
                congruencias.append((int(a_str), int(m_str)))

            x = teorema_chino_restos(congruencias)
            M = 1
            for _, m in congruencias:
                M *= m

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Solución x", x)
            with col2:
                st.metric("Módulo M", M)

            # Verificación
            data = [{"aᵢ": a, "mᵢ": m, "x mod mᵢ": x % m}
                    for a, m in congruencias]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            st.success(f"✅ x = {x} satisface todas las congruencias (mod {M})")

            agregar_al_historial(
                "Números", "TCR",
                f"x={x} mod {M}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre el TCR"):
            st.markdown("""
            Dado un sistema:

            $$\\begin{cases} x \\equiv a_1 \\pmod{m_1} \\\\ \\vdots \\\\ x \\equiv a_k \\pmod{m_k} \\end{cases}$$

            Si los $m_i$ son **coprimos dos a dos**, existe solución única
            módulo $M = m_1 m_2 \\cdots m_k$.
            """)

    # --------------------------------------------------------
    # 11. DIOFÁNTICA LINEAL
    # --------------------------------------------------------
    elif tipo == "⚖️ Diofántica lineal":
        st.markdown("### ⚖️ Ecuación Diofántica Lineal")
        st.markdown("**Ecuación:** $a x + b y = c$")

        col1, col2, col3 = st.columns(3)
        with col1:
            a = st.number_input("a", value=6, step=1, key="num_dio_a")
        with col2:
            b = st.number_input("b", value=9, step=1, key="num_dio_b")
        with col3:
            c = st.number_input("c", value=15, step=1, key="num_dio_c")

        try:
            sol = diofantina_lineal(int(a), int(b), int(c))
            d = mcd(int(a), int(b))

            col1, col2 = st.columns(2)
            with col1:
                st.metric("MCD(a, b)", d)
            with col2:
                st.metric("c mod MCD", int(c) % d)

            if sol:
                x0, y0 = sol
                st.success(f"✅ Solución particular: x = {x0}, y = {y0}")
                st.markdown(f"**Verificación:** ${a}\\cdot{x0} + {b}\\cdot{y0} = {int(a)*x0 + int(b)*y0} = {c}$")

                # Familia de soluciones
                st.markdown(f"""
                **Solución general:**
                $$x = {x0} + \\frac{{{b}}}{{{d}}} t, \\quad y = {y0} - \\frac{{{a}}}{{{d}}} t$$
                """)
            else:
                st.warning(f"⚠️ No hay solución: MCD({a}, {b}) = {d} no divide a {c}")

            agregar_al_historial(
                "Números", "Diofántica",
                f"{a}x+{b}y={c}: {'sí' if sol else 'no'}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre las ecuaciones diofánticas"):
            st.markdown("""
            La ecuación $ax + by = c$ tiene solución **si y solo si**
            $\\gcd(a, b) | c$.

            ### Solución particular
            Se obtiene con el **algoritmo extendido de Euclides**:

            $$\\gcd(a, b) = a \\cdot u + b \\cdot v$$

            ### Solución general
            Si $(x_0, y_0)$ es una solución particular:
            $$x = x_0 + \\frac{b}{d} t, \\quad y = y_0 - \\frac{a}{d} t$$
            """)

    # --------------------------------------------------------
    # 12. RAÍZ DIGITAL
    # --------------------------------------------------------
    else:
        st.markdown("### 🌱 Raíz Digital Canon Base 9")
        st.markdown("**Fórmula:** $rd_9(n) = n \\bmod 8$")

        n = st.number_input("n", value=42, min_value=0, step=1, key="num_rd_n")

        try:
            rd = raiz_digital_9(int(n))
            div3 = es_divisible_por_3(int(n))
            div9 = es_divisible_por_9(int(n))

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("rd₉(n)", rd)
            with col2:
                st.metric("¿Divisible por 3?", "✅ Sí" if div3 else "❌ No")
            with col3:
                st.metric("¿Divisible por 9?", "✅ Sí" if div9 else "❌ No")

            # Tabla
            data = [{"n": k, "n mod 8": k % 8, "n mod 3": k % 3, "n mod 9": k % 9}
                    for k in range(0, 30)]
            with st.expander("📋 Raíces digitales de 0 a 29"):
                st.dataframe(pd.DataFrame(data), use_container_width=True,
                             hide_index=True)

            agregar_al_historial(
                "Números", "Raíz digital",
                f"rd₉({int(n)})={rd}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la raíz digital"):
            st.markdown(f"""
            La **raíz digital** del canon Base 9 es:

            $$rd_9(n) = n \\bmod 8 \\quad \\in [0, {RAIZ_MAX_9}]$$

            **Diferencia con Base 10:** en Base 10 se usa $n \\bmod 9$,
            que da valores de 1 a 9. En Base 9 se usa $n \\bmod 8$,
            que da valores de 0 a 8.

            ### Divisores de 9
            Los divisores de 9 en el canon son:
            $$\\{{1, 3, 9, 27, 81, \\dots\\}}$$
            (potencias de 3)
            """)

    # --------------------------------------------------------
    # CONSTANTES DEL CANON
    # --------------------------------------------------------
    st.markdown("---")
    with st.expander("📚 Constantes de teoría de números del canon"):
        try:
            constantes = constantes_teoria_numeros()
            data = [{"Constante": k, "Valor": v["valor"],
                     "Descripción": v["descripcion"]}
                    for k, v in constantes.items()]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
        except Exception:
            st.markdown(f"""
            | Constante | Valor | Descripción |
            |-----------|-------|-------------|
            | BASE₉ | {BASE_9} | Base numérica |
            | RAIZ_MAX₉ | {RAIZ_MAX_9} | Raíz digital máxima |
            | Divisores de 9 | {DIVISORES_9} | Niveles permitidos |
            | φ₉ | 16/9 | Razón áurea helicoidal |
            | π₉ | 256/81 | π helicoidal |
            """)

    st.markdown("---")
    st.caption("🔢 Teoría de Números — v2.3.0 — Canon NSils")