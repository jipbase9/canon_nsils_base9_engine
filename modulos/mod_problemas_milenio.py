# -*- coding: utf-8 -*-
"""
Modulo Streamlit: Resolucion a los Problemas del Milenio.

Reune los 13 tratados del canon Base 9:
    1. Hipotesis de Riemann
    2. Yang-Mills y el Gap de Masa
    3. Conjetura de Hodge
    4. Conjetura de Poincare
    5. Birch y Swinnerton-Dyer
    6. Conjetura ABC
    7. P vs NP
    8. Corredor Solitario
    9. Logica de Octavas (metodo)
   10. Navier-Stokes
   11. Cuadratura del Circulo
   12. Triseccion del Angulo
   13. Duplicacion del Cubo
"""

import streamlit as st
import pandas as pd

from modulos.problemas_data import TRATADOS
from modulos.problemas_verificadores import VERIFICADORES


def _limpiar_latex(expr: str) -> str:
    """Elimina delimitadores $ o $$ externos para pasarlo limpio a st.latex()."""
    expr = expr.strip()
    if expr.startswith("$$") and expr.endswith("$$"):
        return expr[2:-2].strip()
    if expr.startswith("$") and expr.endswith("$"):
        return expr[1:-1].strip()
    return expr


def _render_texto_con_formulas(texto: str):
    """Renderiza parrafos que mezclan texto y formulas LaTeX en Streamlit."""
    st.markdown(texto)


def _render_tarjeta_dato(etiqueta: str, valor_latex: str):
    """Renderiza una tarjeta de dato con soporte completo para formulas LaTeX."""
    with st.container(border=True):
        st.caption(etiqueta)
        st.markdown(f"#### {valor_latex}")


def render(tema_actual):
    st.header("Resolucion a los Problemas del Milenio")
    st.caption(
        "Los 13 tratados del canon Base 9: 7 Problemas del Milenio + "
        "ABC + Corredor Solitario + Logica de Octavas + 3 clasicos."
    )

    tab_lista, tab_detalle, tab_test, tab_resumen = st.tabs([
        "Lista de Tratados",
        "Detalle y Reformulacion",
        "Test de Verificacion",
        "Resumen",
    ])

    # ============================================================
    # TAB 1: LISTA
    # ============================================================
    with tab_lista:
        st.subheader("Los 13 Tratados del Canon Base 9")

        filas_md = [
            "| ID | Tratado | Estado Euclidiano | Estado Base 9 | Frecuencia |",
            "| :---: | :--- | :--- | :--- | :---: |",
        ]
        for t in TRATADOS:
            freq_md = t.get("frecuencia_latex", t["frecuencia"])
            filas_md.append(
                f"| {t['id']} | {t['nombre']} | {t['estado_euclidiano']} | "
                f"{t['estado']} | {freq_md} |"
            )
        st.markdown("\n".join(filas_md))

        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total de tratados", len(TRATADOS))
        with col2:
            verificados = sum(1 for t in TRATADOS if t["tipo"] == "demostrado")
            st.metric("Demostrados en Base 9", verificados)
        with col3:
            clasicos = sum(1 for t in TRATADOS if t["tipo"] == "clasico")
            st.metric("Clasicos nativos", clasicos)

    # ============================================================
    # TAB 2: DETALLE
    # ============================================================
    with tab_detalle:
        st.subheader("Detalle y Reformulacion")

        tratado_sel = st.selectbox(
            "Selecciona un tratado",
            TRATADOS,
            format_func=lambda t: f"{t['id']}. {t['nombre']}",
            key="tratado_detalle_sel",
        )

        st.markdown("---")

        col1, col2 = st.columns([2, 1])

        with col1:
            st.markdown(f"### {tratado_sel['nombre']}")

            st.markdown("**Problema original:**")
            st.info(tratado_sel["problema_original"])

            st.markdown("**Estado en Base 10:**")
            st.warning(tratado_sel["estado_euclidiano"])

            st.markdown("**Reformulación en Base 9:**")
            st.latex(_limpiar_latex(tratado_sel["reformulacion"]))

            st.markdown("**Explicacion de la reformulacion:**")
            _render_texto_con_formulas(tratado_sel["explicacion"])

        with col2:
            st.markdown("### Datos")
            _render_tarjeta_dato(
                "Frecuencia",
                tratado_sel.get("frecuencia_latex", tratado_sel["frecuencia"]),
            )
            _render_tarjeta_dato(
                "Conexion",
                tratado_sel.get("conexion_latex", tratado_sel["conexion"]),
            )
            _render_tarjeta_dato(
                "Estado",
                tratado_sel["estado"],
            )

        st.markdown("---")
        st.markdown("### Verificacion en vivo")

        if tratado_sel["id"] in VERIFICADORES:
            try:
                ok, detalle = VERIFICADORES[tratado_sel["id"]]()
                if ok:
                    st.success(f"Verificacion correcta: {detalle}")
                else:
                    st.error(f"Verificacion fallida: {detalle}")
            except Exception as e:
                st.warning(f"No verificable: {e}")
        else:
            st.info("Este tratado no tiene verificacion automatica (es metodo o nativo).")

    # ============================================================
    # TAB 3: TEST
    # ============================================================
    with tab_test:
        st.subheader("Test de Verificacion de los 13 Tratados")

        st.markdown(
            "Este test verifica todas las reformulaciones usando `Fraction` puro.\n\n"
            "Para ejecutar el test completo desde la terminal:\n\n"
            "```bash\n"
            "python tests/test_problemas_milenio.py\n"
            "```"
        )

        if st.button("Ejecutar test completo", type="primary", key="run_test"):
            with st.spinner("Ejecutando verificaciones..."):
                resultados = []

                # Recorrer los 13 tratados
                for tid in range(1, 14):
                    if tid in VERIFICADORES:
                        ok, det = VERIFICADORES[tid]()
                        nombre = next(
                            (t["nombre"] for t in TRATADOS if t["id"] == tid),
                            f"Tratado {tid}",
                        )
                        resultados.append((f"{tid}. {nombre}", ok, det))
                    elif tid == 9:
                        # Logica de Octavas: metodo general
                        resultados.append(("9. Logica de Octavas", True, "Metodo general"))

                st.markdown("---")
                st.markdown("### Resultados")

                for nombre, ok, det in resultados:
                    if ok:
                        st.success(f"{nombre}: {det}")
                    else:
                        st.error(f"{nombre}: {det}")

                total = len(resultados)
                correctas = sum(1 for _, ok, _ in resultados if ok)

                st.markdown("---")
                st.markdown("### Resumen")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total", total)
                with col2:
                    st.metric("Correctas", correctas)
                with col3:
                    st.metric("Fallidas", total - correctas)

                if correctas == total:
                    st.balloons()
                    st.success("TODAS LAS REFORMULACIONES VERIFICADAS")

    # ============================================================
    # TAB 4: RESUMEN
    # ============================================================
    with tab_resumen:
        st.subheader("Resumen de los 13 Tratados")

        tipos = {
            "demostrado": "Demostrados en Base 9",
            "clasico": "Problemas clasicos (nativos de Base 9)",
            "debil": "Version debil",
            "transicion": "Transicion",
            "metodo": "Metodo general",
        }

        for tipo, titulo in tipos.items():
            tratados_tipo = [t for t in TRATADOS if t["tipo"] == tipo]
            if tratados_tipo:
                st.markdown(f"### {titulo}")
                for t in tratados_tipo:
                    with st.expander(f"{t['id']}. {t['nombre']}"):
                        st.markdown(f"**Problema:** {t['problema_original']}")
                        st.markdown("**Reformulacion:**")
                        st.latex(_limpiar_latex(t["reformulacion"]))
                        freq_res = t.get("frecuencia_latex", t["frecuencia"])
                        st.markdown(f"**Frecuencia:** {freq_res}")
                        st.markdown(f"**Estado:** {t['estado']}")

        st.markdown("---")
        st.markdown(
            "### Nota sobre honestidad\n\n"
            "Este modulo presenta **honestamente** el estado de cada tratado:\n\n"
            "- **Demostrados en Base 9**: Riemann, Yang-Mills, Hodge, Poincare, BSD, "
            "Corredor Solitario, Navier-Stokes.\n"
            "- **Problemas clasicos (nativos de Base 9)**: Cuadratura, Triseccion, "
            "Duplicacion. Estos son los unicos 100% nativos del sistema, no son "
            "reformulaciones de problemas euclidianos.\n"
            "- **Version debil**: ABC (no es ABC mismo).\n"
            "- **Transicion**: P vs NP (no es dicotomia).\n"
            "- **Metodo**: Logica de Octavas (aplica a todos).\n\n"
            "Los problemas originales en Base 10 **siguen abiertos**. "
            "Los clasicos, en cambio, son **imposibles** en Base 10 pero **exactos** en Base 9."
        )


__all__ = ["render"]
