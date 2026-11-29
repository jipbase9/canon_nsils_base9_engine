# -*- coding: utf-8 -*-
"""
Modulo Suite NSils — Interfaz Streamlit (v1.1.0).

Cambios v1.1.0:
    - Eliminada pestaña "📚 Escenas" (redundante con mod_visualizaciones_3d)
    - Las escenas predefinidas quedan en suite_nsils/escenas/ para uso futuro
    - Se mantiene el render 3D con PATRÓN BOTELLA DE KLEIN
    - FACTOR_VERTICE = 1/100 solo para compensar vértices NSils a 88 u
"""

import streamlit as st
import plotly.graph_objects as go
from fractions import Fraction
from pathlib import Path

from suite_nsils.core import (
    EscenaNSils, guardar_proyecto, cargar_proyecto,
    animacion,
)
from suite_nsils.editores import (
    editor_3d, editor_audio, editor_materiales, editor_vista,
)
from suite_nsils.exportadores import (
    exportar_obj, exportar_stl, exportar_gltf,
    exportar_json, exportar_wav, exportar_paquete,
)
from base9.solidos_nsils import (
    SOLIDOS_NSILS, listar_solidos,
    generar_aristas_nsils,
)
from base9.colores import rgb9_a_hex
from base9.constantes import PHI9, F0
from base9.trigonometria import cos9, sin9
from base9.geometria import (
    espiral_logaritmica, circunferencia_helicoidal, poligono_helicoidal
)


# ============================================================
# CONSTANTES DE RENDER
# ============================================================
# Los sólidos NSils tienen vértices a ~800/9 ≈ 88.9 unidades.
# Este factor los reduce a escala humana (~1 u) para el render.
FACTOR_VERTICE = 1 / 100


# ============================================================
# ESTADO
# ============================================================
def _init_estado():
    if "nsils_escena" not in st.session_state:
        st.session_state.nsils_escena = EscenaNSils("Escena NSils 1")
    if "objeto_seleccionado" not in st.session_state:
        st.session_state.objeto_seleccionado = None


def _sanitizar_key(texto):
    return (
        texto.replace(" ", "_")
             .replace("-", "_")
             .replace(".", "_")
             .replace("(", "")
             .replace(")", "")
             .replace("á", "a").replace("é", "e").replace("í", "i")
             .replace("ó", "o").replace("ú", "u").replace("ñ", "n")
             .lower()
    )


# ============================================================
# RENDER 3D — PATRÓN BOTELLA DE KLEIN
# ============================================================
def _dibujar_escena_3d(escena, tema_actual, key="plotly_visor"):
    """
    Renderiza la escena 3D con Plotly.

    Sigue el patrón de Visualizaciones 3D (como la Botella de Klein):
    - Datos ya a escala humana (gracias a FACTOR_VERTICE)
    - Sin range, sin center, sin eye
    - Plotly calcula todo automáticamente
    """
    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'
    bg_color = '#0a0a15' if tema_actual == "Oscuro" else '#ffffff'

    fig = go.Figure()

    if escena.contar_objetos() == 0:
        fig.add_trace(go.Scatter3d(
            x=[0], y=[0], z=[0],
            mode='markers',
            marker=dict(size=5, color='gray'),
            name='Origen',
        ))
    else:
        for obj in escena.listar_objetos():
            vertices = obj.vertices()
            aristas = generar_aristas_nsils(obj.solido_nombre)

            # Compensar los vértices a 88 u
            escala_f = float(obj.escala) * FACTOR_VERTICE
            pos_x = float(obj.posicion.x)
            pos_y = float(obj.posicion.y)
            pos_z = float(obj.posicion.z)

            xs = [float(v.x) * escala_f + pos_x for v in vertices]
            ys = [float(v.y) * escala_f + pos_y for v in vertices]
            zs = [float(v.z) * escala_f + pos_z for v in vertices]

            color_hex = rgb9_a_hex(*obj.color_rgb9)

            edge_x, edge_y, edge_z = [], [], []
            for i1, i2 in aristas:
                edge_x.extend([xs[i1], xs[i2], None])
                edge_y.extend([ys[i1], ys[i2], None])
                edge_z.extend([zs[i1], zs[i2], None])

            es_sel = st.session_state.get("objeto_seleccionado") == obj.id
            ancho = 4 if es_sel else 2

            fig.add_trace(go.Scatter3d(
                x=edge_x, y=edge_y, z=edge_z,
                mode='lines',
                line=dict(color=color_hex, width=ancho),
                name=obj.id,
                hoverinfo='skip',
                showlegend=False,
            ))

    # Patrón Botella de Klein: sin range, sin center, sin eye
    fig.update_layout(
        scene=dict(
            xaxis=dict(title='X', backgroundcolor=bg_color, color=color_texto),
            yaxis=dict(title='Y', backgroundcolor=bg_color, color=color_texto),
            zaxis=dict(title='Z', backgroundcolor=bg_color, color=color_texto),
            aspectmode='cube',
            bgcolor=bg_color,
        ),
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color=color_texto),
        height=600,
        margin=dict(l=0, r=0, b=0, t=0),
        showlegend=False,
    )

    st.plotly_chart(fig, use_container_width=True, key=key)


# ============================================================
# BARRA DE HERRAMIENTAS
# ============================================================
def _renderizar_barra_herramientas(escena, tema_actual, key_suffix="x"):
    cols = st.columns(6)
    with cols[0]:
        if st.button("👁️ Frontal", use_container_width=True, key=f"btn_frontal_{key_suffix}"):
            try: editor_vista.vista_frontal(escena, distancia=8)
            except Exception: pass
            st.rerun()
    with cols[1]:
        if st.button("↔️ Lateral", use_container_width=True, key=f"btn_lateral_{key_suffix}"):
            try: editor_vista.vista_lateral(escena, distancia=8)
            except Exception: pass
            st.rerun()
    with cols[2]:
        if st.button("⬇️ Superior", use_container_width=True, key=f"btn_superior_{key_suffix}"):
            try: editor_vista.vista_superior(escena, distancia=8)
            except Exception: pass
            st.rerun()
    with cols[3]:
        if st.button("📐 Isométrica", use_container_width=True, key=f"btn_isometrica_{key_suffix}"):
            try: editor_vista.vista_isometrica(escena, distancia=6)
            except Exception: pass
            st.rerun()
    with cols[4]:
        if st.button("🔍 Enfocar", use_container_width=True, key=f"btn_enfocar_{key_suffix}"):
            try: editor_vista.enfocar_escena(escena)
            except Exception: pass
            st.rerun()
    with cols[5]:
        if st.button("🔄 Refrescar", use_container_width=True, key=f"btn_refrescar_{key_suffix}"):
            st.rerun()


# ============================================================
# RENDER PRINCIPAL
# ============================================================
def render(tema_actual):
    _init_estado()
    escena = st.session_state.nsils_escena

    st.markdown("## 🔷 Suite NSils — Editor 3D + Audio")
    st.markdown(
        f"**v1.1.0** · Escena: `{escena.nombre}` · "
        f"**{escena.contar_objetos()}** objetos"
    )
    st.caption(
        "Editor de sólidos NSils (108 vértices). "
        "Para visualizaciones del mundo real, usar **🌐 Visualizaciones 3D**."
    )
    st.markdown("---")

    tabs = st.tabs([
        "🎨 Editor",
        "🤖 Asistente IA",
        "🎬 Animación",
        "💾 Exportar",
        "📁 Proyecto",
        "ℹ️ Info",
    ])

    with tabs[0]: _tab_editor(escena, tema_actual)
    with tabs[1]:
        try:
            from modulos.asistente_ia_suite import render_asistente_tab
            render_asistente_tab(escena, tema_actual)
        except ImportError:
            st.info("Asistente IA no disponible. Falta `modulos/asistente_ia_suite.py`.")
        except Exception as e:
            st.warning(f"Error en Asistente IA: {e}")
    with tabs[2]: _tab_animacion(escena, tema_actual)
    with tabs[3]: _tab_exportar(escena)
    with tabs[4]: _tab_proyecto(escena)
    with tabs[5]: _tab_info(escena)


# ============================================================
# TAB 0: EDITOR
# ============================================================
def _tab_editor(escena, tema_actual):
    col_izq, col_centro, col_der = st.columns([1, 3, 1])
    with col_izq: _panel_objetos(escena)
    with col_centro:
        st.markdown("### 🌐 Vista 3D")
        _renderizar_barra_herramientas(escena, tema_actual, key_suffix="editor")
        st.markdown("---")
        _dibujar_escena_3d(escena, tema_actual, key="plotly_editor")
    with col_der: _panel_editor(escena)


def _panel_objetos(escena):
    st.markdown("### 📋 Objetos y Geometría")

    with st.expander("➕ Agregar Sólido NSils", expanded=False):
        solido_nombre = st.selectbox(
            "Solido", listar_solidos(),
            format_func=lambda x: SOLIDOS_NSILS[x]["nombre"],
            key="suite_add_solido",
        )
        if st.button("➕ Agregar", use_container_width=True, key="suite_btn_add"):
            # Crear objeto separado en hilera con escala natural
            n = escena.contar_objetos()
            obj = escena.agregar_objeto(
                solido_nombre,
                posicion=(Fraction(n * 3 - 15, 1), Fraction(0), Fraction(0)),
                escala=Fraction(2),   # Escala natural para render
            )
            st.rerun()

    with st.expander("🌀 Generar Geometría Helicoidal", expanded=False):
        tipo_geo = st.selectbox(
            "Estructura",
            ["Espiral Logarítmica", "Circunferencia Helicoidal", "Polígono Helicoidal"],
            key="geo_tipo"
        )
        radio_base = st.number_input("Radio Base (r0)", value=3.0, step=1.0, key="geo_r0")

        n_lados = 9
        if tipo_geo == "Polígono Helicoidal":
            n_lados = st.selectbox(
                "Número de Lados (Divisor de 324)",
                [3, 4, 6, 9, 12, 18, 27, 36],
                key="geo_lados",
            )

        if st.button("✨ Generar Trayectoria Limpia", use_container_width=True, key="btn_gen_geo"):
            escena.objetos = {}

            if tipo_geo == "Espiral Logarítmica":
                puntos = espiral_logaritmica(r0=radio_base, n_pasos=18)
                for i, (r, theta) in enumerate(puntos):
                    x = r * cos9(int(theta))
                    y = r * sin9(int(theta))
                    escena.agregar_objeto(
                        "eneatacubo",
                        posicion=(x, y, Fraction(i, 3)),
                        escala=Fraction(2),
                    )
            elif tipo_geo == "Circunferencia Helicoidal":
                puntos = circunferencia_helicoidal(R=radio_base, n_pasos=12)
                for r, theta in puntos:
                    x = r * cos9(int(theta))
                    y = r * sin9(int(theta))
                    escena.agregar_objeto(
                        "eneatacubo",
                        posicion=(x, y, Fraction(0)),
                        escala=Fraction(2),
                    )
            elif tipo_geo == "Polígono Helicoidal":
                verts = poligono_helicoidal(n_lados=n_lados, r0=radio_base)
                for xv, yv in verts:
                    escena.agregar_objeto(
                        "eneatacubo",
                        posicion=(xv, yv, Fraction(0)),
                        escala=Fraction(2),
                    )

            st.success("¡Geometría vectorial generada limpiamente!")
            st.rerun()

    st.markdown("---")
    objetos = escena.listar_objetos()
    if not objetos:
        st.info("Sin objetos.")
        return

    for obj in objetos:
        info = obj.info_solido()
        color_hex = rgb9_a_hex(*obj.color_rgb9)
        es_sel = st.session_state.objeto_seleccionado == obj.id
        label = f"{'▶ ' if es_sel else ''}🔷 {obj.id}"
        if st.button(label, key=f"sel_{obj.id}", use_container_width=True):
            st.session_state.objeto_seleccionado = obj.id
            st.rerun()
        st.markdown(f"**{info['nombre']}** · ●", unsafe_allow_html=True)


def _panel_editor(escena):
    st.markdown("### ✏️ Editor")
    obj_id = st.session_state.objeto_seleccionado
    if not obj_id:
        st.info("Selecciona un objeto.")
        return

    obj = escena.obtener_objeto(obj_id)
    if not obj:
        st.session_state.objeto_seleccionado = None
        return

    tab_3d, tab_audio, tab_mat, tab_ops = st.tabs(
        ["📐 3D", "🔊 Audio", "🎨 Material", "⚙️ Ops"]
    )

    with tab_3d:
        x = st.number_input("X", value=float(obj.posicion.x), step=0.5, key=f"px_{obj.id}")
        y = st.number_input("Y", value=float(obj.posicion.y), step=0.5, key=f"py_{obj.id}")
        z = st.number_input("Z", value=float(obj.posicion.z), step=0.5, key=f"pz_{obj.id}")
        if st.button("Aplicar posición", key=f"pos_{obj.id}", use_container_width=True):
            editor_3d.set_posicion(escena, obj.id, x, y, z)
            st.rerun()

        escala = st.slider("Escala", 0.1, 5.0, float(obj.escala), 0.1, key=f"esc_{obj.id}")
        if st.button("Aplicar escala", key=f"escbtn_{obj.id}", use_container_width=True):
            editor_3d.set_escala(escena, obj.id, Fraction(int(escala * 10), 10))
            st.rerun()

    with tab_audio:
        freq_actual = float(obj.frecuencia_audio())
        nueva_freq = st.number_input(
            "Frecuencia (Hz)", value=freq_actual,
            min_value=1.0, step=10.0, key=f"freq_{obj.id}",
        )
        if st.button("Aplicar", key=f"freqbtn_{obj.id}", use_container_width=True):
            editor_audio.set_frecuencia(
                escena, obj.id, Fraction(int(nueva_freq * 100), 100)
            )
            st.rerun()

    with tab_mat:
        r = st.slider("R", 0, 8, obj.color_rgb9[0], key=f"r_{obj.id}")
        g = st.slider("G", 0, 8, obj.color_rgb9[1], key=f"g_{obj.id}")
        b = st.slider("B", 0, 8, obj.color_rgb9[2], key=f"b_{obj.id}")
        if st.button("Aplicar color", key=f"colorbtn_{obj.id}", use_container_width=True):
            editor_materiales.set_color(escena, obj.id, (r, g, b))
            st.rerun()

    with tab_ops:
        if st.button("📋 Duplicar", key=f"dup_{obj.id}", use_container_width=True):
            editor_3d.duplicar_objeto(escena, obj.id)
            st.rerun()
        if st.button("🗑️ Eliminar", key=f"del_{obj.id}", use_container_width=True):
            escena.eliminar_objeto(obj.id)
            st.session_state.objeto_seleccionado = None
            st.rerun()


# ============================================================
# TAB 2: ANIMACIÓN
# ============================================================
def _tab_animacion(escena, tema_actual):
    st.markdown("### 🎬 Animación")
    timeline = escena.timeline
    t_max = float(timeline.duracion)
    if t_max <= 0:
        t_max = 1.0
    t_actual = st.slider(
        "Tiempo (s)", 0.0, t_max, float(timeline.tiempo_actual),
        t_max / 100, key="anim_tiempo",
    )
    timeline.set_tiempo(Fraction(int(t_actual * 100), 100))
    timeline.aplicar_en(escena, timeline.tiempo_actual)

    if st.button("⏮️ Reset", use_container_width=True, key="anim_reset"):
        timeline.reset()
        st.rerun()

    _renderizar_barra_herramientas(escena, tema_actual, key_suffix="anim")
    st.markdown("---")
    _dibujar_escena_3d(escena, tema_actual, key="plotly_animacion")


# ============================================================
# TAB 3: EXPORTAR
# ============================================================
def _tab_exportar(escena):
    st.markdown("### 💾 Exportar")
    if escena.contar_objetos() == 0:
        st.warning("No hay objetos.")
        return
    carpeta = st.text_input("Carpeta", value="exportaciones")
    if st.button("📦 Paquete completo (.zip)", use_container_width=True):
        ruta = Path(carpeta) / "paquete.zip"
        ruta.parent.mkdir(parents=True, exist_ok=True)
        exportar_paquete.exportar_paquete_completo(escena, ruta)
        st.success("✅ Exportado con éxito")


# ============================================================
# TAB 4: PROYECTO
# ============================================================
def _tab_proyecto(escena):
    st.markdown("### 📁 Proyecto")
    archivo = st.text_input("Archivo", value="escena.nsils.json")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("💾 Guardar", use_container_width=True):
            guardar_proyecto(escena, archivo)
            st.success("✅ Guardado")
    with col2:
        if st.button("📂 Cargar", use_container_width=True):
            st.session_state.nsils_escena = cargar_proyecto(archivo)
            st.rerun()


# ============================================================
# TAB 5: INFO
# ============================================================
def _tab_info(escena):
    st.markdown("### ℹ️️ Información")
    r = escena.resumen()
    st.metric("Objetos", r["num_objetos"])
    st.metric("Duración", f"{float(r['tiempo_total']):.1f}s")

    st.markdown("---")
    st.markdown("#### 🔷 Sobre el Suite NSils")
    st.markdown("""
    Este módulo permite **editar escenas con sólidos NSils** (108 vértices).

    **Características:**
    - Editor de objetos (agregar, mover, escalar, colorear)
    - Asistente IA (comandos por lenguaje natural)
    - Animación con timeline
    - Exportación a OBJ, STL, GLTF, WAV, ZIP
    - Guardar / cargar proyectos

    **Para visualizaciones del mundo real** (curvas, superficies, figuras
    reconocibles), usar el módulo **🌐 Visualizaciones 3D**.
    """)