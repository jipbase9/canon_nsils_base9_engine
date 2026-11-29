"""
Módulo Lógica Helicoidal LH9 (v3.0).
Operaciones lógicas con valores 1-8 (sin cero absoluto).
"""
import streamlit as st
import pandas as pd
from base9 import neg9, and9, or9, imp9, iff9, es_verdadero
from .utils import agregar_al_historial


def render(tema_actual):
    st.markdown("## 🧠 Lógica Helicoidal LH9")
    st.markdown("Sistema de valores lógicos de 1 a 8 (no booleano, sin cero absoluto).")
    st.caption("⚠️ El canon Base 9 no tiene cero absoluto. El valor 1 es el vacío (no pertenencia).")

    # --------------------------------------------------------
    # INTRODUCCIÓN
    # --------------------------------------------------------
    with st.expander("ℹ️ ¿Qué es la Lógica LH9?"):
        st.markdown(r"""
        La **Lógica Helicoidal LH9** es un sistema de valores de verdad
        con **9 valores operativos** (0 a 8), a diferencia del sistema euclidiano
        que tiene 2 valores (falso/verdadero).

        ### Valores de verdad

        $$V_9 = \{0, 1, 2, 3, 4, 5, 6, 7, 8\}$$

        **Nota canónica:** El valor `0` es un "vacío operativo" (no existe en el canon físico), 
        pero se incluye para mantener la compatibilidad con los operadores.

        ### Negación helicoidal

        $$\neg_9(a) = 8 - a$$

        ### Interpretación

        | Valor | Significado |
        |-------|-------------|
        | 0 | Vacío operativo (no canon) |
        | 1-3 | No pertenencia |
        | **4** | **Umbral (pertenencia)** |
        | 5-7 | Pertenencia |
        | 8 | Verdad total |

        **Pertenencia:** \(x \in_9 A \iff P(x) \geq 4\)
        """)

    st.markdown("---")

    # --------------------------------------------------------
    # CALCULADORA (sliders corregidos)
    # --------------------------------------------------------
    st.markdown("### 🧮 Calculadora lógica")

    col1, col2 = st.columns(2)
    with col1:
        a = st.slider("a", 1, 8, 4, key="log_a")  # 1 a 8 (sin 0)
    with col2:
        b = st.slider("b", 1, 8, 6, key="log_b")

    st.markdown("---")

    # Resultados (CORREGIDO: usar strings para evitar el bug de Streamlit)
    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.metric("¬₉(a)", str(neg9(a)), help="Negación")
    with col2:
        st.metric("a ∧₉ b", str(and9(a, b)), help="Conjunción (mínimo)")
    with col3:
        st.metric("a ∨₉ b", str(or9(a, b)), help="Disyunción (máximo)")
    with col4:
        st.metric("a →₉ b", str(imp9(a, b)), help="Implicación")
    with col5:
        st.metric("a ↔₉ b", str(iff9(a, b)), help="Bicondicional")

    st.markdown("---")

    # --------------------------------------------------------
    # INTERPRETACIÓN
    # --------------------------------------------------------
    st.markdown("### 📊 Interpretación")

    col1, col2 = st.columns(2)
    with col1:
        st.metric("¿a es verdadero?", "✅ Sí" if es_verdadero(a) else "❌ No")
        st.caption(f"a = {a} {'≥' if a >= 4 else '<'} 4")
    with col2:
        st.metric("¿b es verdadero?", "✅ Sí" if es_verdadero(b) else "❌ No")
        st.caption(f"b = {b} {'≥' if b >= 4 else '<'} 4")

    # --------------------------------------------------------
    # TABLA DE VERDAD
    # --------------------------------------------------------
    st.markdown("---")
    st.markdown("### 📋 Tabla de verdad (para a, b ∈ 1..8)")

    with st.expander("Ver tabla completa (64 combinaciones)"):
        datos = []
        for i in range(1, 9):
            for j in range(1, 9):
                datos.append({
                    "a": i,
                    "b": j,
                    "¬₉a": neg9(i),
                    "a ∧₉ b": and9(i, j),
                    "a ∨₉ b": or9(i, j),
                    "a →₉ b": imp9(i, j),
                    "a ↔₉ b": iff9(i, j),
                })

        df = pd.DataFrame(datos)
        st.dataframe(df, use_container_width=True, height=400, hide_index=True)

    # --------------------------------------------------------
    # PROPIEDADES (CORREGIDO: eliminada la distributiva falsa)
    # --------------------------------------------------------
    st.markdown("---")
    with st.expander("🎯 Propiedades de la Lógica LH9"):
        st.markdown("""
        ### Leyes fundamentales (válidas en el canon)

        | Ley | Fórmula |
        |-----|---------|
        | **Doble negación** | ¬₉(¬₉(a)) = a |
        | **Conmutativa (∧)** | a ∧₉ b = b ∧₉ a |
        | **Conmutativa (∨)** | a ∨₉ b = b ∨₉ a |
        | **De Morgan** | ¬₉(a ∧₉ b) = ¬₉a ∨₉ ¬₉b |
        | **De Morgan** | ¬₉(a ∨₉ b) = ¬₉a ∧₉ ¬₉b |
        | **No contradicción** | ¬₉(a ∧₉ ¬₉a) ≥ 4 |
        | **Tercero excluido** | a ∨₉ ¬₉a ≥ 4 |

        ### Comparación con lógica booleana

        | Aspecto | Booleana | LH9 |
        |---------|----------|-----|
        | Valores | 2 (0, 1) | 9 (0-8) |
        | Negación | ¬a = 1-a | ¬₉a = 8-a |
        | Umbral | 0.5 | 4 |
        | Conjunción | min | min |
        | Disyunción | max | max |
        | Distributiva | Sí | No (en AH9) |
        """)

    # --------------------------------------------------------
    # EJEMPLOS
    # --------------------------------------------------------
    with st.expander("📝 Ejemplos prácticos"):
        st.markdown(f"""
        ### Ejemplo 1: Negación

        Si a = {a}, entonces:
        $$\\neg_9({a}) = 8 - {a} = {neg9(a)}$$

        ### Ejemplo 2: Conjunción

        a = {a}, b = {b}:
        $$a \\wedge_9 b = \\min({a}, {b}) = {and9(a, b)}$$

        ### Ejemplo 3: Disyunción

        $$a \\vee_9 b = \\max({a}, {b}) = {or9(a, b)}$$

        ### Ejemplo 4: Implicación

        $$a \\rightarrow_9 b = \\max(8-a, b) = {imp9(a, b)}$$
        """)

    agregar_al_historial("Lógica", f"a={a}, b={b}",
                         f"∧={and9(a,b)}, ∨={or9(a,b)}")