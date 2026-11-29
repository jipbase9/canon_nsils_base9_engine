# -*- coding: utf-8 -*-
"""
Módulo Streamlit del Motor IA Base 9.

Interfaz completa con:
- Verificador
- Demostrador
- Explorador (con carga de JSON rápida y optimizada)
- Descubridor
- Curador
- Promotor
"""
import json
from fractions import Fraction
from pathlib import Path

import streamlit as st

# Importar motor IA
try:
    from motor_base9_ia import (
        verificar,
        demostrar,
        filtrar_interesantes,
        promover,
        INTERES_ALTO,
        INTERES_MEDIO,
        INTERES_BAJO,
        INTERES_TRIVIAL,
    )
    from motor_base9_ia.nucleo.descubridor import DescubridorCanonico
    from motor_base9_ia.nucleo.curador import CuradorCanonico
    from motor_base9_ia.nucleo.conjetura import Conjetura, LibroConjeturas
    MOTOR_DISPONIBLE = True
except ImportError as e:
    MOTOR_DISPONIBLE = False
    ERROR_MOTOR = str(e)


# ============================================================
# RUTAS DEL JSON
# ============================================================

RUTAS_JSON = [
    Path("conjeturas_base9.json"),
    Path("base9/conjeturas_base9.json"),
    Path("data/conjeturas_base9.json"),
    Path("motor_base9_ia/conjeturas_base9.json"),
    Path("motor_base9_ia/conocimiento/conjeturas_base9.json"),
]


def _encontrar_json():
    """Devuelve la primera ruta existente del JSON de conjeturas."""
    for r in RUTAS_JSON:
        if r.exists():
            return r
    return None


def _cargar_conjeturas_desde_json():
    """
    Carga conjeturas_base9.json en un LibroConjeturas.
    OPTIMIZADO: Usa set() para búsqueda de duplicados O(1) y evita llamar a .verificar().
    """
    ruta = _encontrar_json()
    if ruta is None:
        return None, None, 0

    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except Exception as e:
        raise ValueError(f"Error al leer JSON: {e}")

    libro = LibroConjeturas()
    n_cargadas = 0
    vistos = set() # <--- Búsqueda instantánea de duplicados

    if not isinstance(datos, list):
        raise ValueError(
            f"Formato inesperado en {ruta}: se esperaba lista, "
            f"llegó {type(datos).__name__}"
        )

    for item in datos:
        try:
            # Soportar tanto "Enunciado" como "enunciado"
            enunciado = item.get("Enunciado") or item.get("enunciado", "")
            if not enunciado or enunciado in vistos:
                continue

            val_izq_str = item.get("Fracción izq") or item.get("valor_izq", "0")
            val_der_str = item.get("Fracción der") or item.get("valor_der", "0")

            c = Conjetura(
                enunciado=enunciado,
                valor_izq=Fraction(val_izq_str),
                valor_der=Fraction(val_der_str),
                estrategia=item.get("Estrategia") or item.get("estrategia", "cargada"),
                categoria=item.get("Categoría") or item.get("categoria"),
            )
            
            # Verificación rápida sin usar el método pesado .agregar()
            if c.valor_izq == c.valor_der:
                c.estado = "verificada"
                libro.verificadas.append(c)
            else:
                c.estado = "refutada"
                libro.refutadas.append(c)
                
            libro.conjeturas.append(c)
            vistos.add(enunciado)
            n_cargadas += 1
            
        except Exception:
            continue

    return libro, ruta, n_cargadas


# ============================================================
# RENDER
# ============================================================

def render(tema_actual="Oscuro"):
    """Renderiza el módulo del Motor IA."""

    st.header("🧠 Motor IA Base 9")
    st.caption("Sistema de razonamiento simbólico · Fraction puro · Canon NSils")

    if not MOTOR_DISPONIBLE:
        st.error("❌ No se pudo importar el motor IA.")
        with st.expander("🔍 Ver error"):
            st.code(ERROR_MOTOR, language="python")
        return

    # ------------------------------------------------------------
    # Auto-carga
    # ------------------------------------------------------------
    if "libro_conjeturas" not in st.session_state:
        ruta = _encontrar_json()
        if ruta is not None:
            try:
                libro, ruta_usada, n = _cargar_conjeturas_desde_json()
                if libro is not None and n > 0:
                    st.session_state["libro_conjeturas"] = libro
                    st.session_state["descubridor"] = None
                    st.session_state["_json_cargado_auto"] = True
                    st.session_state["_json_ruta"] = str(ruta_usada)
                    st.session_state["_json_n"] = n
            except Exception as e:
                st.warning(f"No se pudo auto-cargar JSON: {e}")

    if st.session_state.get("_json_cargado_auto"):
        st.success(
            f"📂 Cargadas automáticamente "
            f"{st.session_state['_json_n']} conjeturas desde "
            f"`{st.session_state['_json_ruta']}`."
        )

    # ------------------------------------------------------------
    # PESTAÑAS
    # ------------------------------------------------------------
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "✅ Verificar",
        "📖 Demostrar",
        "🔍 Explorar",
        "🌟 Descubrir",
        "📊 Curar",
        "📚 Promover",
    ])

    # ----------------------------------------------------------
    # TAB 1: VERIFICAR
    # ----------------------------------------------------------
    with tab1:
        st.subheader("✅ Verificador de proposiciones")
        st.caption("Comprueba si una proposición del canon es verdadera.")

        proposicion = st.text_input(
            "Proposición:",
            value="π₉ = φ₉ ** 2",
            key="verif_prop",
        )

        if st.button("🔍 Verificar", key="btn_verificar"):
            try:
                resultado = verificar(proposicion)

                col1, col2 = st.columns(2)

                with col1:
                    if resultado.resultado:
                        st.success("✅ VERDADERO")
                    elif resultado.resultado is False:
                        st.error("❌ FALSO")
                    else:
                        st.warning("⚠️ No se pudo verificar")

                with col2:
                    st.info(f"**Estrategia:** {resultado.estrategia}")

                if resultado.valor_izq is not None:
                    st.markdown("### 📐 Valores (dual)")
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Fraction izq", str(resultado.valor_izq))
                        st.metric("Fraction der", str(resultado.valor_der))
                    with col2:
                        st.metric("String izq", str(resultado.valor_izq))
                        st.metric("String der", str(resultado.valor_der))

                with st.expander("📄 Explicación completa"):
                    st.code(resultado.explicar(), language="text")

            except Exception as e:
                st.error(f"Error: {e}")

    # ----------------------------------------------------------
    # TAB 2: DEMOSTRAR
    # ----------------------------------------------------------
    with tab2:
        st.subheader("📖 Demostrador paso a paso")
        st.caption("Genera una demostración formal con justificación.")

        proposicion = st.text_input(
            "Proposición a demostrar:",
            value="φ₉ * ψ₉ = T₉",
            key="dem_prop",
        )

        if st.button("📖 Demostrar", key="btn_demostrar"):
            try:
                dem = demostrar(proposicion)

                if dem.resultado:
                    st.success(f"✅ Q.E.D. — Método: {dem.metodo}")
                else:
                    st.error("❌ No demostrado")

                st.markdown("### 📋 Pasos")
                for paso in dem.pasos:
                    st.markdown(
                        f"**{paso.numero}.** {paso.enunciado}  \n"
                        f"&nbsp;&nbsp;&nbsp;&nbsp;*[{paso.justificacion}]*"
                    )

                with st.expander("📄 Texto completo"):
                    st.code(dem.imprimir(), language="text")

            except Exception as e:
                st.error(f"Error: {e}")

    # ----------------------------------------------------------
    # TAB 3: EXPLORAR
    # ----------------------------------------------------------
    with tab3:
        st.subheader("🔍 Explorador combinatorio")
        st.caption(
            "Carga conjeturas desde JSON (rápido) o re-explora el canon "
            "desde cero (lento)."
        )

        col_b1, col_b2 = st.columns(2)

        with col_b1:
            cargar_json = st.button(
                "📂 Cargar desde JSON (rápido)",
                key="btn_cargar_json",
                use_container_width=True,
            )

        with col_b2:
            re_explorar = st.button(
                "🔍 Re-explorar canon (lento)",
                key="btn_re_explorar",
                use_container_width=True,
            )

        if cargar_json:
            with st.spinner("Cargando conjeturas_base9.json..."):
                try:
                    libro, ruta, n = _cargar_conjeturas_desde_json()

                    if libro is None:
                        st.error(
                            "❌ No encontré `conjeturas_base9.json`. "
                            "Ejecuta 'Re-explorar canon' al menos una vez "
                            "para generarlo."
                        )
                    else:
                        st.session_state["libro_conjeturas"] = libro
                        st.session_state["descubridor"] = None
                        st.session_state["_json_cargado_auto"] = False
                        st.session_state["_json_ruta"] = str(ruta)
                        st.session_state["_json_n"] = n

                        conteo = libro.contar()
                        col1, col2, col3 = st.columns(3)
                        col1.metric("Cargadas", n)
                        col2.metric("Verificadas", conteo["verificadas"])
                        col3.metric("Refutadas", conteo["refutadas"])

                        st.success(
                            f"✅ {n} conjeturas cargadas desde `{ruta}`."
                        )
                except Exception as e:
                    import traceback
                    st.error(f"❌ Error al cargar: {e}")
                    with st.expander("🔍 Ver traceback"):
                        st.code(traceback.format_exc())

        if re_explorar:
            with st.spinner("Explorando combinaciones (~30s)..."):
                try:
                    d = DescubridorCanonico()
                    libro = d.descubrir(verbose=False)

                    conteo = libro.contar()

                    col1, col2, col3 = st.columns(3)
                    col1.metric("Total", conteo["total"])
                    col2.metric("Verificadas", conteo["verificadas"])
                    col3.metric("Refutadas", conteo["refutadas"])

                    st.session_state["libro_conjeturas"] = libro
                    st.session_state["descubridor"] = d
                    st.session_state["_json_cargado_auto"] = False

                    st.success("✅ Exploración completada")

                    tabla = libro.exportar_tabla()
                    st.download_button(
                        "💾 Guardar conjeturas_base9.json",
                        data=json.dumps(tabla, indent=2, ensure_ascii=False),
                        file_name="conjeturas_base9.json",
                        mime="application/json",
                        key="guardar_json_explorar",
                    )

                except Exception as e:
                    st.error(f"Error: {e}")

    # ----------------------------------------------------------
    # TAB 4: DESCUBRIR
    # ----------------------------------------------------------
    with tab4:
        st.subheader("🌟 Patrones descubiertos")
        st.caption("Clasificación por estructura matemática.")

        libro = st.session_state.get("libro_conjeturas")

        if libro is None:
            st.info("Primero carga el JSON o ejecuta 'Re-explorar canon'.")
        else:
            d = st.session_state.get("descubridor")

            if d is None:
                st.caption(
                    "Conjeturas cargadas desde JSON. "
                    "Los patrones se calculan al vuelo."
                )
                patrones = {
                    "potencia":      [],
                    "phi9 (φ₉)":     [],
                    "pi9 (π₉)":      [],
                    "T9 (T₉)":       [],
                    "múltiplo de 9": [],
                    "fracción de 9": [],
                    "inverso":       [],
                }
                for c in libro.obtener_verificadas():
                    e = c.enunciado
                    if "**" in e:
                        patrones["potencia"].append(c)
                    if "φ₉" in e or "PHI9" in e:
                        patrones["phi9 (φ₉)"].append(c)
                    if "π₉" in e or "PI9" in e:
                        patrones["pi9 (π₉)"].append(c)
                    if "T₉" in e or "T9" in e:
                        patrones["T9 (T₉)"].append(c)
                    if c.valor_izq.denominator == 1 and c.valor_izq.numerator % 9 == 0:
                        patrones["múltiplo de 9"].append(c)
                    if c.valor_izq.denominator > 1 and c.valor_izq.denominator % 9 == 0:
                        patrones["fracción de 9"].append(c)
                    if "/" in e:
                        patrones["inverso"].append(c)

                for patron, lista in patrones.items():
                    if lista:
                        with st.expander(f"▸ {patron.upper()} ({len(lista)})"):
                            for c in lista[:20]:
                                st.markdown(
                                    f"**{c.enunciado}**  \n"
                                    f"&nbsp;&nbsp;Fraction: "
                                    f"`{c.valor_izq}` == `{c.valor_der}`"
                                )
            else:
                for patron, conjeturas in d.patrones.items():
                    if conjeturas:
                        with st.expander(f"▸ {patron.upper()} ({len(conjeturas)})"):
                            for c in conjeturas[:20]:
                                st.markdown(
                                    f"**{c.enunciado}**  \n"
                                    f"&nbsp;&nbsp;Fraction: "
                                    f"`{c.valor_izq}` == `{c.valor_der}`"
                                )

    # ----------------------------------------------------------
    # TAB 5: CURAR
    # ----------------------------------------------------------
    with tab5:
        st.subheader("📊 Curador de interés")
        st.caption("Filtra conjeturas por nivel de interés matemático.")

        libro = st.session_state.get("libro_conjeturas")
        if libro is None:
            st.info("Primero carga el JSON o ejecuta 'Re-explorar canon'.")
        else:
            curador = CuradorCanonico()
            resultado = curador.curar(libro.obtener_verificadas())

            col1, col2, col3, col4 = st.columns(4)
            col1.metric("🔴 Alto",     len(resultado[INTERES_ALTO]))
            col2.metric("🟡 Medio",    len(resultado[INTERES_MEDIO]))
            col3.metric("🟢 Bajo",     len(resultado[INTERES_BAJO]))
            col4.metric("⚪ Trivial",  len(resultado[INTERES_TRIVIAL]))

            nivel = st.selectbox(
                "Ver conjeturas de nivel:",
                [INTERES_ALTO, INTERES_MEDIO, INTERES_BAJO, INTERES_TRIVIAL],
                key="curador_nivel",
            )

            lista = resultado[nivel]
            st.caption(f"Mostrando hasta 30 de {len(lista)}")

            for c in lista[:30]:
                st.markdown(
                    f"**{c.enunciado}**  \n"
                    f"&nbsp;&nbsp;Fraction: "
                    f"`{c.valor_izq}` == `{c.valor_der}`  \n"
                    f"&nbsp;&nbsp;Estrategia: *{c.estrategia}*"
                )
                st.markdown("---")

            # ✅ BOTÓN DE DESCARGA ESPECÍFICO PARA CURAR
            st.markdown("---")
            st.subheader("📥 Exportar resultados de Curaduría")
            # Exportar solo los que se están mostrando (o todos los del nivel)
            tabla_curada = [c.como_string() for c in lista]
            st.download_button(
                label=f"📥 Descargar {len(lista)} conjeturas de interés {nivel}",
                data=json.dumps(tabla_curada, indent=2, ensure_ascii=False),
                file_name=f"curaduria_{nivel}.json",
                mime="application/json",
                key="export_curar",
            )

    # ----------------------------------------------------------
    # TAB 6: PROMOVER
    # ----------------------------------------------------------
    with tab6:
        st.subheader("📚 Promotor de teoremas")
        st.caption("Convierte conjeturas interesantes en teoremas persistentes.")

        libro = st.session_state.get("libro_conjeturas")
        if libro is None:
            st.info("Primero carga el JSON o ejecuta 'Re-explorar canon'.")
        else:
            min_interes = st.selectbox(
                "Interés mínimo:",
                [INTERES_ALTO, INTERES_MEDIO, INTERES_BAJO],
                index=1,
                key="promotor_nivel",
            )

            if st.button("📚 Promover a teoremas", key="btn_promover"):
                with st.spinner("Promoviendo..."):
                    try:
                        interesantes = filtrar_interesantes(
                            libro.obtener_verificadas(),
                            min_nivel=min_interes,
                        )
                        nuevos = promover(interesantes, min_interes=min_interes)

                        st.success(f"✅ {len(nuevos)} teoremas promovidos")

                        for t in nuevos[:30]:
                            st.markdown(
                                f"**{t.nombre}**  \n"
                                f"&nbsp;&nbsp;{t.enunciado}"
                            )

                        # ✅ BOTÓN DE DESCARGA ESPECÍFICO PARA PROMOVER
                        st.markdown("---")
                        st.subheader("📥 Exportar teoremas promovidos")
                        tabla_promovidos = [t.como_dict() for t in nuevos]
                        st.download_button(
                            label=f"📥 Descargar {len(nuevos)} teoremas promovidos",
                            data=json.dumps(tabla_promovidos, indent=2, ensure_ascii=False),
                            file_name=f"teoremas_promovidos_{min_interes}.json",
                            mime="application/json",
                            key="export_promover",
                        )

                    except Exception as e:
                        st.error(f"Error: {e}")


__all__ = ["render"]