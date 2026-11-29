# modulos/aritmetica_base9.py
"""
Módulo de Aritmética Base 9.

Este módulo es una interfaz educativa que presenta los axiomas,
operaciones y tablas del Tratado de Aritmética del Canon NSils.

Cumple con la política CANÓNICA: usa solo Fraction y las constantes
de base9.constantes. No usa math, numpy, float ni constantes euclidianas
(excepto en el render de visualización final, que está permitido).
"""

import streamlit as st
from fractions import Fraction
from base9.constantes import PHI9, PI9, T9, E9, THETA9
from base9.conversion import a_base9, a_base10
from base9.numero import H9

# ============================================================
# FUNCIONES AUXILIARES
# ============================================================

def _sumar_base9(a_str: str, b_str: str) -> str:
    """Realiza la suma paso a paso en base 9 y devuelve el resultado."""
    n1 = a_base10(a_str)
    n2 = a_base10(b_str)
    return a_base9(n1 + n2)

def _restar_base9(a_str: str, b_str: str) -> str:
    """Realiza la resta paso a paso en base 9 y devuelve el resultado."""
    n1 = a_base10(a_str)
    n2 = a_base10(b_str)
    if n1 < n2:
        return f"-{a_base9(n2 - n1)}"
    return a_base9(n1 - n2)

def _multiplicar_base9(a_str: str, b_str: str) -> str:
    """Realiza la multiplicación en base 9 y devuelve el resultado."""
    n1 = a_base10(a_str)
    n2 = a_base10(b_str)
    return a_base9(n1 * n2)

def _dividir_base9(a_str: str, b_str: str) -> str:
    """Realiza la división en base 9 y devuelve el resultado (entero)."""
    n1 = a_base10(a_str)
    n2 = a_base10(b_str)
    if n2 == 0:
        return "Error: División por cero"
    return a_base9(n1 // n2)

def _raiz_digital_base9(n_str: str) -> int:
    """Calcula la raíz digital en base 9 (módulo 8)."""
    n = a_base10(n_str)
    return n % 8

# ============================================================
# RENDER PRINCIPAL
# ============================================================

def render(tema_actual="Oscuro"):
    """
    Renderiza el módulo de Aritmética Base 9.
    """
    st.title("📐 Aritmética Base 9")
    st.markdown("""
    Bienvenido al **Tratado de Aritmética del Canon NSils**.
    Este módulo presenta los fundamentos del sistema numérico helicoidal,
    sus operaciones y sus propiedades.
    """)

    # --- Sección 1: Sistema de Numeración ---
    with st.expander("1. Sistema de Numeración Base 9", expanded=True):
        
        st.subheader("Axioma 1: Conjunto de números naturales helicoidales")
        st.markdown("El conjunto de dígitos válidos en Base 9 es:")
        st.latex(r"N_9 = \{0, 1, 2, 3, 4, 5, 6, 7, 8\}")
        st.markdown("**Nota:** El dígito 9 no existe en Base 9. El número 9 en Base 9 se escribe como **10₉**.")

        st.subheader("Axioma 2: Representación posicional")
        st.markdown("Todo número entero positivo en Base 9 se representa como una suma de potencias de 9:")
        st.latex(r"N = \sum_{i=0}^{n} a_i \cdot 9^i \quad \text{donde } a_i \in \{0, 1, 2, 3, 4, 5, 6, 7, 8\}")
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Ejemplo de conversión:**")
            st.latex(r"123_9 = 1 \cdot 9^2 + 2 \cdot 9^1 + 3 \cdot 9^0 = 81 + 18 + 3 = 102_{10}")
        with col2:
            st.markdown("**Herramienta de conversión:**")
            num_dec = st.number_input("Introduce un número decimal:", value=102, step=1, key="conv_dec")
            st.info(f"Decimal: **{num_dec}** → Base 9: **{a_base9(num_dec)}**")
            st.info(f"Base 9: **{a_base9(num_dec)}** → Decimal: **{a_base10(a_base9(num_dec))}**")

    # --- Sección 2: Operaciones Fundamentales ---
    with st.expander("2. Operaciones Fundamentales (⊕, ⊖, ⊗, ⊙)", expanded=True):
        st.markdown("Las operaciones en Base 9 siguen las mismas reglas que en Base 10, pero con acarreo cuando la suma supera 8.")
        
        # Selector de operación
        operacion = st.selectbox(
            "Selecciona una operación:",
            ["Suma (⊕)", "Resta (⊖)", "Multiplicación (⊗)", "División (⊙)"],
            key="op_select"
        )

        col1, col2 = st.columns(2)
        with col1:
            a_str = st.text_input("Primer número (Base 9):", value="123", key="op_a")
        with col2:
            b_str = st.text_input("Segundo número (Base 9):", value="456", key="op_b")

        # Validación de entrada
        try:
            # Validar que los strings contengan solo dígitos 0-8
            for s in [a_str, b_str]:
                if any(c not in '012345678' for c in s):
                    st.error(f"Error: El número '{s}' contiene dígitos inválidos. Solo se permiten 0-8.")
                    return
            
            if operacion == "Suma (⊕)":
                resultado = _sumar_base9(a_str, b_str)
                st.success(f"**{a_str}₉ + {b_str}₉ = {resultado}₉**")
                st.markdown(f"En decimal: {a_base10(a_str)} + {a_base10(b_str)} = {a_base10(resultado)}")
            
            elif operacion == "Resta (⊖)":
                resultado = _restar_base9(a_str, b_str)
                st.success(f"**{a_str}₉ - {b_str}₉ = {resultado}₉**")
                st.markdown(f"En decimal: {a_base10(a_str)} - {a_base10(b_str)} = {a_base10(resultado)}")
            
            elif operacion == "Multiplicación (⊗)":
                resultado = _multiplicar_base9(a_str, b_str)
                st.success(f"**{a_str}₉ × {b_str}₉ = {resultado}₉**")
                st.markdown(f"En decimal: {a_base10(a_str)} × {a_base10(b_str)} = {a_base10(resultado)}")
            
            elif operacion == "División (⊙)":
                resultado = _dividir_base9(a_str, b_str)
                if "Error" in resultado:
                    st.error(resultado)
                else:
                    st.success(f"**{a_str}₉ ÷ {b_str}₉ = {resultado}₉**")
                    st.markdown(f"En decimal: {a_base10(a_str)} ÷ {a_base10(b_str)} = {a_base10(resultado)}")
        
        except Exception as e:
            st.error(f"Error en la operación: {e}")

        # Tablas de operaciones (mismo estilo visual .tabla-canon en las 4)
        st.markdown("---")
        st.markdown("### Tablas de Operaciones (Base 9)")

        estilo_tablas_canon = """
        <style>
        .tabla-canon { border-collapse: collapse; margin: 0 auto; text-align: center; font-family: monospace; }
        .tabla-canon th, .tabla-canon td { border: 1px solid #555; padding: 8px 12px; font-size: 16px; }
        .tabla-canon th { background-color: #333; color: #fff; font-weight: bold; }
        .tabla-canon td { background-color: #2a2a2a; color: #eee; }
        .tabla-canon .acarreo { color: #ff6b6b; font-size: 12px; font-weight: bold; }
        .tabla-canon .resto-b9 { color: #ffd700; font-size: 12px; font-weight: bold; }
        </style>
        """

        tab1, tab2, tab3, tab4 = st.tabs([
            "Tabla de Sumar",
            "Tabla de Multiplicar",
            "Tabla de Restar",
            "Tabla de Dividir",
        ])

        # --- TABLA DE SUMAR ---
        with tab1:
            html_suma = estilo_tablas_canon + '<table class="tabla-canon"><tr><th>+</th>'
            for j in range(9):
                html_suma += f"<th>{j}</th>"
            html_suma += "</tr>"

            for i in range(9):
                html_suma += f"<tr><th>{i}</th>"
                for j in range(9):
                    suma = i + j
                    if suma >= 9:
                        val = suma - 9
                        html_suma += f"<td>{val} <span class='acarreo'>(+1)</span></td>"
                    else:
                        html_suma += f"<td>{suma}</td>"
                html_suma += "</tr>"
            html_suma += "</table>"

            st.markdown(html_suma, unsafe_allow_html=True)
            st.caption("Tabla de sumar en Base 9. El indicador (+1) significa que se lleva 1 a la siguiente columna (acarreo).")

        # --- TABLA DE MULTIPLICAR ---
        with tab2:
            html_mult = estilo_tablas_canon + '<table class="tabla-canon"><tr><th>×</th>'
            for j in range(9):
                html_mult += f"<th>{j}</th>"
            html_mult += "</tr>"

            for i in range(9):
                html_mult += f"<tr><th>{i}</th>"
                for j in range(9):
                    prod = i * j
                    prod_base9 = a_base9(prod)
                    html_mult += f"<td>{prod_base9}</td>"
                html_mult += "</tr>"
            html_mult += "</table>"

            st.markdown(html_mult, unsafe_allow_html=True)
            st.caption("Tabla de multiplicar en Base 9. Los resultados ya están expresados en notación Base 9.")

        # --- TABLA DE RESTAR ---
        with tab3:
            html_resta = estilo_tablas_canon + '<table class="tabla-canon"><tr><th>−</th>'
            for j in range(9):
                html_resta += f"<th>{j}</th>"
            html_resta += "</tr>"

            for i in range(9):
                html_resta += f"<tr><th>{i}</th>"
                for j in range(9):
                    if i >= j:
                        html_resta += f"<td>{i - j}</td>"
                    else:
                        val_prest = i + 9 - j
                        html_resta += f"<td>{val_prest} <span class='acarreo'>(-1)</span></td>"
                html_resta += "</tr>"
            html_resta += "</table>"

            st.markdown(html_resta, unsafe_allow_html=True)
            st.caption("Tabla de restar en Base 9 (fila − columna). El indicador (-1) significa que se toma prestado 1 de la siguiente columna.")

        # --- TABLA DE DIVIDIR ---
        with tab4:
            html_div = estilo_tablas_canon + '<table class="tabla-canon"><tr><th>÷</th>'
            for j in range(1, 9):
                html_div += f"<th>{j}</th>"
            html_div += "</tr>"

            for i in range(9):
                html_div += f"<tr><th>{i}</th>"
                for j in range(1, 9):
                    coc_b9 = a_base9(i // j)
                    res_b9 = a_base9(i % j)
                    if i % j == 0:
                        html_div += f"<td>{coc_b9}</td>"
                    else:
                        html_div += f"<td>{coc_b9} <span class='resto-b9'>(r={res_b9})</span></td>"
                html_div += "</tr>"
            html_div += "</table>"

            st.markdown(html_div, unsafe_allow_html=True)
            st.caption("Tabla de dividir en Base 9 (fila ÷ columna, divisor no nulo). Cuando hay residuo, se muestra (r=...) en Base 9.")

    # --- Sección 3: Raíz Digital en Base 9 ---
    with st.expander("3. Raíz Digital en Base 9"):
        st.subheader("Postulado 3: Raíz digital en base 9")
        st.markdown("La raíz digital de un número en Base 9 se define como:")
        st.latex(r"rd_9(a) = a \mod 8")
        st.markdown(r"Esto es válido para \(a \in \mathbb{Z}_9\).")
        
        num_rd = st.text_input("Introduce un número en Base 9:", value="123", key="rd_input")
        try:
            if any(c not in '012345678' for c in num_rd):
                st.error("Error: Solo se permiten dígitos 0-8.")
            else:
                rd = _raiz_digital_base9(num_rd)
                st.success(f"**La raíz digital de {num_rd}₉ es: {rd}**")
                st.markdown(f"En decimal: {a_base10(num_rd)} mod 8 = {rd}")
        except Exception as e:
            st.error(f"Error: {e}")

    # --- Sección 4: Conjuntos Numéricos Helicoidales ---
    with st.expander("4. Conjuntos Numéricos Helicoidales"):
        st.subheader("Axioma 3: Cerradura")
        st.markdown("Los conjuntos numéricos en el sistema helicoidal se definen como:")
        st.latex(r"\mathbb{N}_9 \subset \mathbb{Z}_9 \subset \mathbb{Q}_9 \subset \mathbb{H}_9")
        
        st.markdown("""
        Donde:
        - **N₉:** Números naturales helicoidales (enteros no negativos en Base 9).
        - **Z₉:** Números enteros helicoidales (enteros positivos y negativos).
        - **Q₉:** Números racionales helicoidales (fracciones exactas).
        - **H₉:** Números helicoidales (expresiones con constantes del canon).
        """)

        st.markdown("**Ejemplo de un número H₉:**")
        st.latex(r"x = 9^a \cdot \phi_9^b \cdot \pi_9^c \cdot T_9^d \cdot e_9^e")
        
        st.markdown("**Calculadora de números H₉:**")
        col1, col2, col3 = st.columns(3)
        with col1:
            a = st.number_input("a (exponente de 9):", value=0, step=1, key="h9_a")
            b = st.number_input("b (exponente de φ₉):", value=0, step=1, key="h9_b")
        with col2:
            c = st.number_input("c (exponente de π₉):", value=0, step=1, key="h9_c")
            d = st.number_input("d (exponente de T₉):", value=0, step=1, key="h9_d")
        with col3:
            e = st.number_input("e (exponente de e₉):", value=0, step=1, key="h9_e")
        
        if st.button("Calcular H₉", key="calc_h9"):
            try:
                h = H9(a=a, b=b, c=c, d=d, e=e)
                st.success(f"Número H₉: **{h}**")
                st.markdown(f"Valor exacto (fracción): `{h.a_fraccion()}`")
                # La conversión a float es solo para visualización, no operativa
                st.markdown(f"Valor aproximado (decimal): `{float(h.a_fraccion()):.6f}`")
            except Exception as e:
                st.error(f"Error al calcular H₉: {e}")

    # --- Pie ---
    st.markdown("---")
    st.caption("Módulo de Aritmética Base 9 · Canon NSils · J. Inostroza P.")