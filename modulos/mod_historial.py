"""
Módulo Historial de Cálculos.
Muestra el historial de operaciones realizadas en la sesión.
"""
import streamlit as st
from datetime import datetime
import json


def render(tema_actual):
    st.markdown("## 📜 Historial de Cálculos")

    if "historial" not in st.session_state:
        st.session_state.historial = []

    if not st.session_state.historial:
        st.info("📭 No hay cálculos en el historial todavía.")
        st.markdown("""
        **¿Cómo funciona el historial?**

        Cada vez que realices un cálculo en cualquier módulo, se registrará aquí
        automáticamente. Podrás:

        - 📖 **Revisar** los últimos 50 cálculos
        - 📥 **Exportar** el historial completo a JSON
        - 🗑️ **Limpiar** el historial cuando quieras
        - 🔍 **Buscar** en el historial por módulo o descripción
        """)
        return

    # Info general
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("📊 Total", len(st.session_state.historial))
    with col2:
        modulos_unicos = set(e["modulo"] for e in st.session_state.historial)
        st.metric("📦 Módulos usados", len(modulos_unicos))
    with col3:
        st.metric("🕐 Último", st.session_state.historial[0]["timestamp"])

    st.markdown("---")

    # Barra de acciones
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        busqueda = st.text_input(
            "🔍 Buscar en historial",
            "",
            placeholder="Ej: trigonometría, calculadora...",
            key="hist_busqueda"
        )
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("📥 Exportar JSON", key="hist_export"):
            export_data = json.dumps(
                st.session_state.historial,
                indent=2,
                ensure_ascii=False
            )
            st.download_button(
                label="📥 Descargar historial",
                data=export_data,
                file_name=f"historial_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json",
                key="hist_download"
            )
    with col3:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🗑️ Limpiar", key="hist_clear"):
            st.session_state.historial = []
            st.rerun()

    st.markdown("---")

    # Filtrar historial
    if busqueda:
        historial_filtrado = [
            e for e in st.session_state.historial
            if busqueda.lower() in e["modulo"].lower()
            or busqueda.lower() in e["descripcion"].lower()
        ]
        if not historial_filtrado:
            st.warning(f"No se encontraron resultados para '{busqueda}'")
            historial_filtrado = st.session_state.historial
        else:
            st.success(f"✅ {len(historial_filtrado)} resultados encontrados")
    else:
        historial_filtrado = st.session_state.historial

    # Mostrar historial
    for i, entry in enumerate(historial_filtrado):
        with st.expander(
            f"⏰ {entry['timestamp']} — **{entry['modulo']}** — {entry['descripcion']}",
            expanded=(i == 0)
        ):
            col1, col2 = st.columns([1, 3])
            with col1:
                st.markdown(f"**⏰ Hora:** `{entry['timestamp']}`")
                st.markdown(f"**📦 Módulo:** {entry['modulo']}")
            with col2:
                st.markdown(f"**📝 Descripción:** {entry['descripcion']}")
                st.markdown("**📊 Resultado:**")
                st.code(entry['resultado'], language="text")

    # Footer
    st.markdown("---")
    st.caption(
        f"📌 Mostrando {len(historial_filtrado)} de "
        f"{len(st.session_state.historial)} entradas. "
        f"Máximo: 50 entradas."
    )