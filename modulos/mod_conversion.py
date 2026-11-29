"""
Módulo Conversión Base 9 ↔ Base 10.
"""
import streamlit as st
from base9 import a_base9, a_base10
from .utils import agregar_al_historial


def render(tema_actual):
    st.markdown("## 🧮 Conversión Base 9 ↔ Base 10")
    st.markdown("Convierte números entre el sistema euclidiano y el helicoidal.")

    col1, col2 = st.columns(2)

    # --------------------------------------------------------
    # BASE 10 → BASE 9
    # --------------------------------------------------------
    with col1:
        st.markdown("### ➡️ Base 10 → Base 9")
        n10 = st.number_input(
            "Número en base 10",
            value=342,
            step=1,
            key="conv_n10"
        )

        try:
            resultado = a_base9(n10)
            st.caption("En base 9")
            st.latex(f"{resultado}_9")

            # Verificación
            verif = a_base10(str(resultado))
            st.latex(f"\checkmark\; {resultado}_9 = {verif}_{{10}}")

            agregar_al_historial("Conversión", f"{n10}₁₀ → {resultado}₉", f"{resultado}_9")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # BASE 9 → BASE 10
    # --------------------------------------------------------
    with col2:
        st.markdown("### ⬅️ Base 9 → Base 10")
        n9 = st.text_input(
            "Número en base 9",
            value="420",
            key="conv_n9",
            help="Solo dígitos 0-8"
        )

        try:
            resultado = a_base10(n9)
            st.caption("En base 10")
            st.latex(f"{resultado}_{{10}}")

            # Verificación
            verif = a_base9(int(resultado))
            st.latex(f"\checkmark\; {resultado}_{{10}} = {verif}_9")

            agregar_al_historial("Conversión", f"{n9}₉ → {resultado}₁₀", f"{resultado}_10")
        except ValueError as e:
            st.error(f"❌ Error: {e}")
        except Exception as e:
            st.error(f"❌ Error inesperado: {e}")

    # --------------------------------------------------------
    # INFORMACIÓN ÚTIL
    # --------------------------------------------------------
    st.markdown("---")

    st.info("""
    💡 **Equivalencia clave:**
    342 m/s = 420₉ m/s = velocidad del sonido a 18°C
    """)

    # Tabla de equivalencias
    with st.expander("📊 Tabla de equivalencias Base 9 ↔ Base 10"):
        filas_md = [
            "| Base 10 | Base 9 (fórmula) |",
            "| :---: | :---: |",
        ]
        for n in [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 18, 27, 81, 342, 420]:
            try:
                n9_str = a_base9(n)
                filas_md.append(f"| ${n}_{{10}}$ | ${n9_str}_9$ |")
            except Exception:
                pass

        st.markdown("\n".join(filas_md))

    # Explicación
    with st.expander("ℹ️ ¿Cómo funciona la conversión?"):
        st.markdown("""
        ### Base 10 → Base 9

        Se divide sucesivamente por 9 y se toman los restos:

        **Ejemplo: 342₁₀**

        | División | Cociente | Resto |
        |----------|----------|-------|
        | 342 ÷ 9 | 38 | **0** |
        | 38 ÷ 9 | 4 | **2** |
        | 4 ÷ 9 | 0 | **4** |

        Leyendo los restos de abajo hacia arriba: **420₉**

        ### Base 9 → Base 10

        Se expande polinómicamente:

        $$420_9 = 4 \\times 9^2 + 2 \\times 9^1 + 0 \\times 9^0 = 324 + 18 + 0 = 342_{10}$$

        ### Reglas

        - **Dígitos válidos:** 0, 1, 2, 3, 4, 5, 6, 7, 8
        - **NO existe el dígito 9** en Base 9
        - El 9 se escribe como **10₉**
        """)
