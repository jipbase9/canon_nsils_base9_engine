"""
Módulo Estadística Helicoidal.

Interfaz UI para el canon Base 9.

NOTA: Este módulo USA floats porque base9.estadistica tiene una
EXCEPCIÓN CANON DOCUMENTADA: la estadística numérica usa numpy/math.
"""
import streamlit as st
from base9.estadistica import (
    resumen_estadistico,
    constantes_estadisticas,
)
from .utils import agregar_al_historial, exportar_resultado
from .estadistica_utils import (
    mostrar_metricas,
    mostrar_dispersion,
    mostrar_cuartiles,
    mostrar_histograma,
    mostrar_tabla_completa,
)


def render(tema_actual):
    st.markdown("## 📊 Estadística Helicoidal")
    st.markdown("Medidas estadísticas del canon Base 9.")
    st.caption("**Excepción canon documentada:** este módulo usa numpy para estadística numérica.")

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    # INPUT
    st.markdown("### 📝 Ingresa tus datos")
    datos_str = st.text_area(
        "Datos (separados por comas)",
        "1, 2, 3, 4, 5, 6, 7, 8, 9",
        height=100,
        key="est_datos",
    )

    col1, col2 = st.columns([1, 3])
    with col1:
        boton = st.button("📊 Calcular", key="est_calc")
    with col2:
        st.caption("💡 Separa los valores con comas (ej: `1, 2, 3, 4`)")

    if boton:
        try:
            datos = [float(x.strip()) for x in datos_str.split(",") if x.strip()]
            if not datos:
                st.warning("⚠️ Ingresa al menos un dato")
                return

            resumen = resumen_estadistico(datos)

            st.markdown("---")
            st.markdown("### 📊 Resultados")

            mostrar_metricas(resumen)
            mostrar_dispersion(resumen)
            mostrar_cuartiles(resumen)

            st.markdown("---")
            st.markdown("### 📈 Distribución")
            mostrar_histograma(datos, color_texto)

            st.markdown("---")
            mostrar_tabla_completa(resumen)

            st.markdown("---")
            exportar_resultado(resumen, "estadistica")
            agregar_al_historial(
                "Estadística", f"n={len(datos)}",
                f"media={resumen['media']:.4f}"
            )

        except ValueError as e:
            st.error(f"❌ Formato inválido: {e}")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # CONSTANTES
    st.markdown("---")
    with st.expander("📚 Constantes estadísticas del canon"):
        try:
            constantes = constantes_estadisticas()
            import pandas as pd
            data = [{"Constante": k, "Valor": v["valor"],
                     "Descripción": v["descripcion"]}
                    for k, v in constantes.items()]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
        except Exception:
            st.markdown("No se pudieron cargar las constantes.")

    # INFO
    st.markdown("---")
    with st.expander("ℹ️ Sobre la estadística helicoidal"):
        st.markdown(r"""
        ### Medidas del canon

        | Medida | Fórmula |
        |--------|---------|
        | Media | $\mu_9 = \frac{\sum x_i}{n} \cdot \phi_9^{1/324}$ |
        | Varianza | $\sigma^2_9 = \frac{\sum (x_i - \mu_9)^2}{n} \cdot \phi_9^{2/324}$ |

        ### Excepción canon documentada

        Este módulo usa **numpy** y **math** porque la estadística numérica
        requiere:
        - Operaciones sobre arrays
        - Distribuciones aleatorias (`random.normal`, `binomial`, `poisson`)
        - Raíces cuadradas

        Las **constantes del canon** ($\mu_9$, $\sigma_9$, $\phi_9$) siguen
        siendo del sistema Base 9.
        """)

    with st.expander("📊 Datos de ejemplo"):
        st.markdown("""
        - `1, 2, 3, 4, 5, 6, 7, 8, 9`
        - `1, 2, 3, 4, 5, 100`
        - `1, 1, 2, 2, 2, 3, 3, 4`
        """)

    st.markdown("---")
    st.caption("📊 Estadística — v2.4.0 — Canon NSils")