# -*- coding: utf-8 -*-
"""
Suite Geometría 3D — Editor profesional de primitivas (v1.1.0).

Cambios v1.1.0:
    - Añadida pestaña 🤖 Asistente IA
    - Reutiliza asistente_ia_suite.py con auto-detección de modo

19 primitivas organizadas en 4 familias.
Vista 3D con Mesh3d + lighting profesional.
"""
import streamlit as st
import plotly.graph_objects as go
from fractions import Fraction
from pathlib import Path

from suite_nsils.core import (
    EscenaNSils, guardar_proyecto, cargar_proyecto,
)
from suite_nsils.editores import (
    editor_3d, editor_audio, editor_materiales, editor_vista,
)
from suite_nsils.exportadores import exportar_paquete

from base9.geometria_primitivas import (
    PRIMITIVAS, listar_primitivas, obtener_primitiva,
    categorias_primitivas,
)
from base9.colores import rgb9_a_hex


NOMBRES_CATEGORIA = {
    "platonicos": "🟦 Sólidos platónicos",
    "revolucion": "🟩 Sólidos de revolución",
    "prismas":    "🟨 Prismas y pirámides",
    "avanzadas":  "🟥 Superficies avanzadas",
}


def _init_estado():
    if "geo_escena" not in st.session_state:
        st.session_state.geo_escena = EscenaNSils("Escena Geometría 3D")
    if "geo_objeto_sel" not in st.session_state:
        st.session_state.geo_objeto_sel = None


def _dibujar_escena_geo(escena, tema_actual, key="plotly_geo_visor"):
    """Renderiza la escena con Mesh3d (primitivas) y Scatter3d (NSils)."""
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
            es_primitiva = getattr(obj, "_es_primitiva", False)

            if es_primitiva:
                _dibujar_primitiva_mesh(fig, obj)
            else:
                _dibujar_solido_nsils(fig, obj)

    fig.update_layout(
        scene=dict(
            xaxis=dict(title='X', backgroundcolor=bg_color, color=color_texto),
            yaxis=dict(title='Y', backgroundcolor=bg_color, color=color_texto),
            zaxis=dict(title='Z', backgroundcolor=bg_color, color=color_texto),
            aspectmode='data',
            bgcolor=bg_color,
            camera=dict(eye=dict(x=1.5, y=1.5, z=1.2)),
        ),
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color=color_texto),
        height=650,
        margin=dict(l=0, r=0, b=0, t=0),
        showlegend=False,
    )

    st.plotly_chart(fig, use_container_width=True, key=key)


def _dibujar_primitiva_mesh(fig, obj):
    """Dibuja una primitiva con Mesh3d + lighting profesional."""
    vertices = obj.vertices()
    caras = getattr(obj, "_caras_primitiva", [])

    escala_f = float(obj.escala)
    pos_x = float(obj.posicion.x)
    pos_y = float(obj.posicion.y)
    pos_z = float(obj.posicion.z)

    xs = [float(v.x) * escala_f + pos_x for v in vertices]
    ys = [float(v.y) * escala_f + pos_y for v in vertices]
    zs = [float(v.z) * escala_f + pos_z for v in vertices]

    color_hex = rgb9_a_hex(*obj.color_rgb9)

    i_list = [c[0] for c in caras]
    j_list = [c[1] for c in caras]
    k_list = [c[2] for c in caras]

    z_min, z_max = min(zs), max(zs)
    if z_max > z_min:
        intensidad = [(z - z_min) / (z_max - z_min) for z in zs]
    else:
        intensidad = [0.5] * len(zs)

    fig.add_trace(go.Mesh3d(
        x=xs, y=ys, z=zs,
        i=i_list, j=j_list, k=k_list,
        intensity=intensidad,
        intensitymode='vertex',
        colorscale=[
            [0.0, '#1a0a00'],
            [0.5, color_hex],
            [1.0, '#ffffff'],
        ],
        lighting=dict(ambient=0.4, diffuse=0.8,
                      specular=0.6, roughness=0.3, fresnel=0.2),
        lightposition=dict(x=100, y=200, z=200),
        opacity=0.95,
        flatshading=False,
        showscale=False,
        hoverinfo='skip',
        name=obj.id,
    ))


def _dibujar_solido_nsils(fig, obj):
    """Dibuja un sólido NSils (aristas)."""
    from base9.solidos_nsils import generar_aristas_nsils
    vertices = obj.vertices()
    try:
        aristas = generar_aristas_nsils(obj.solido_nombre)
    except Exception:
        from base9.solidos_extra import generar_aristas_extra
        aristas = generar_aristas_extra(obj.solido_nombre)

    FACTOR_VERTICE = 1 / 100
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
        if i1 < len(xs) and i2 < len(xs):
            edge_x.extend([xs[i1], xs[i2], None])
            edge_y.extend([ys[i1], ys[i2], None])
            edge_z.extend([zs[i1], zs[i2], None])

    fig.add_trace(go.Scatter3d(
        x=edge_x, y=edge_y, z=edge_z,
        mode='lines',
        line=dict(color=color_hex, width=2),
        showlegend=False,
        hoverinfo='skip',
    ))


def _barra_vistas(escena, tema_actual, key_suffix="geo"):
    cols = st.columns(6)
    acciones = [
        ("👁️ Frontal", "vista_frontal"),
        ("↔️ Lateral", "vista_lateral"),
        ("⬇️ Superior", "vista_superior"),
        ("📐 Isométrica", "vista_isometrica"),
        ("🔍 Enfocar", "enfocar_escena"),
        ("🔄 Refrescar", None),
    ]
    for col, (label, accion) in zip(cols, acciones):
        with col:
            if st.button(label, use_container_width=True,
                        key=f"{key_suffix}_{accion}"):
                if accion is None:
                    st.rerun()
                else:
                    try:
                        fn = getattr(editor_vista, accion)
                        if accion == "enfocar_escena":
                            fn(escena)
                        else:
                            fn(escena, distancia=8)
                    except Exception:
                        pass
                    st.rerun()


def render(tema_actual):
    _init_estado()
    escena = st.session_state.geo_escena

    st.markdown("## 🎨 Suite Geometría 3D")
    st.markdown(
        f"**v1.1.0** · Escena: `{escena.nombre}` · "
        f"**{escena.contar_objetos()}** objetos"
    )
    st.caption(
        "Editor de primitivas profesionales (19 formas). "
        "Vista 3D con Mesh3d + lighting."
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
            st.error("Asistente IA no disponible.")
        except Exception as e:
            st.error(f"Error en Asistente IA: {e}")
    with tabs[2]: _tab_animacion(escena, tema_actual)
    with tabs[3]: _tab_exportar(escena)
    with tabs[4]: _tab_proyecto(escena)
    with tabs[5]: _tab_info(escena)


def _tab_editor(escena, tema_actual):
    col_izq, col_centro, col_der = st.columns([1, 3, 1])
    with col_izq: _panel_objetos(escena)
    with col_centro:
        st.markdown("### 🌐 Vista 3D")
        _barra_vistas(escena, tema_actual, key_suffix="geo_editor")
        st.markdown("---")
        _dibujar_escena_geo(escena, tema_actual, key="plotly_geo_editor")
    with col_der: _panel_editor(escena)


def _panel_objetos(escena):
    st.markdown("### 📋 Primitivas")

    with st.expander("➕ Agregar primitiva", expanded=True):
        cats = categorias_primitivas()
        cat_sel = st.selectbox(
            "Categoría",
            list(cats.keys()),
            format_func=lambda c: NOMBRES_CATEGORIA.get(c, c),
            key="geo_cat",
        )

        opciones = cats[cat_sel]
        prim_sel = st.selectbox(
            "Primitiva",
            opciones,
            format_func=lambda p: PRIMITIVAS[p]["nombre"],
            key="geo_prim",
        )

        params = PRIMITIVAS[prim_sel]["params"]
        valores = {}
        if params:
            st.markdown("**Parámetros:**")
            for nombre, default in params.items():
                if isinstance(default, int):
                    valores[nombre] = st.slider(
                        nombre, 3, 128, default,
                        key=f"geo_p_{prim_sel}_{nombre}",
                    )
                elif isinstance(default, float):
                    rango = (0.05, 5.0) if default <= 1.0 else (0.1, 10.0)
                    valores[nombre] = st.slider(
                        nombre, rango[0], rango[1], float(default),
                        step=0.05,
                        key=f"geo_p_{prim_sel}_{nombre}",
                    )

        color_hex = st.color_picker("Color", "#e8a05c",
                                     key=f"geo_color_{prim_sel}")
        color_rgb9 = (
            int(color_hex[1:3], 16) * 8 // 255,
            int(color_hex[3:5], 16) * 8 // 255,
            int(color_hex[5:7], 16) * 8 // 255,
        )

        if st.button("➕ Agregar", use_container_width=True, key="geo_btn_add"):
            n = escena.contar_objetos()
            escena.agregar_primitiva(
                prim_sel,
                posicion=(Fraction(n * 3 - 15), Fraction(0), Fraction(0)),
                escala=Fraction(2),
                color_rgb9=color_rgb9,
                **valores,
            )
            st.rerun()

    st.markdown("---")
    objetos = escena.listar_objetos()
    if not objetos:
        st.info("Sin objetos.")
        return

    for obj in objetos:
        color_hex = rgb9_a_hex(*obj.color_rgb9)
        es_sel = st.session_state.geo_objeto_sel == obj.id
        label = f"{'▶ ' if es_sel else ''}🔷 {obj.id}"
        if st.button(label, key=f"geo_sel_{obj.id}", use_container_width=True):
            st.session_state.geo_objeto_sel = obj.id
            st.rerun()
        nombre = getattr(obj, "_nombre_primitiva", obj.solido_nombre)
        st.caption(f"**{nombre}** · ●")


def _panel_editor(escena):
    st.markdown("### ✏️ Editor")
    obj_id = st.session_state.geo_objeto_sel
    if not obj_id:
        st.info("Selecciona un objeto.")
        return

    obj = escena.obtener_objeto(obj_id)
    if not obj:
        st.session_state.geo_objeto_sel = None
        return

    tab_3d, tab_audio, tab_mat, tab_ops = st.tabs(
        ["📐 3D", "🔊 Audio", "🎨 Material", "⚙️ Ops"]
    )

    with tab_3d:
        x = st.number_input("X", value=float(obj.posicion.x), step=0.5,
                            key=f"geo_px_{obj.id}")
        y = st.number_input("Y", value=float(obj.posicion.y), step=0.5,
                            key=f"geo_py_{obj.id}")
        z = st.number_input("Z", value=float(obj.posicion.z), step=0.5,
                            key=f"geo_pz_{obj.id}")
        if st.button("Aplicar posición", key=f"geo_pos_{obj.id}",
                    use_container_width=True):
            editor_3d.set_posicion(escena, obj.id, x, y, z)
            st.rerun()

        escala = st.slider("Escala", 0.1, 5.0, float(obj.escala), 0.1,
                            key=f"geo_esc_{obj.id}")
        if st.button("Aplicar escala", key=f"geo_escbtn_{obj.id}",
                    use_container_width=True):
            editor_3d.set_escala(escena, obj.id,
                                Fraction(int(escala * 10), 10))
            st.rerun()

    with tab_audio:
        freq_actual = float(obj.frecuencia_audio())
        nueva_freq = st.number_input(
            "Frecuencia (Hz)", value=freq_actual,
            min_value=1.0, step=10.0, key=f"geo_freq_{obj.id}",
        )
        if st.button("Aplicar", key=f"geo_freqbtn_{obj.id}",
                    use_container_width=True):
            editor_audio.set_frecuencia(
                escena, obj.id, Fraction(int(nueva_freq * 100), 100)
            )
            st.rerun()

    with tab_mat:
        r = st.slider("R", 0, 8, obj.color_rgb9[0], key=f"geo_r_{obj.id}")
        g = st.slider("G", 0, 8, obj.color_rgb9[1], key=f"geo_g_{obj.id}")
        b = st.slider("B", 0, 8, obj.color_rgb9[2], key=f"geo_b_{obj.id}")
        if st.button("Aplicar color", key=f"geo_color_{obj.id}",
                    use_container_width=True):
            editor_materiales.set_color(escena, obj.id, (r, g, b))
            st.rerun()

    with tab_ops:
        if st.button("📋 Duplicar", key=f"geo_dup_{obj.id}",
                    use_container_width=True):
            editor_3d.duplicar_objeto(escena, obj.id)
            st.rerun()
        if st.button("🗑️ Eliminar", key=f"geo_del_{obj.id}",
                    use_container_width=True):
            escena.eliminar_objeto(obj.id)
            st.session_state.geo_objeto_sel = None
            st.rerun()


def _tab_animacion(escena, tema_actual):
    st.markdown("### 🎬 Animación")
    timeline = escena.timeline
    t_max = float(timeline.duracion) if timeline.duracion > 0 else 1.0
    t_actual = st.slider(
        "Tiempo (s)", 0.0, t_max, float(timeline.tiempo_actual),
        t_max / 100, key="geo_anim_tiempo",
    )
    timeline.set_tiempo(Fraction(int(t_actual * 100), 100))
    timeline.aplicar_en(escena, timeline.tiempo_actual)

    if st.button("⏮️ Reset", use_container_width=True, key="geo_anim_reset"):
        timeline.reset()
        st.rerun()

    _barra_vistas(escena, tema_actual, key_suffix="geo_anim")
    st.markdown("---")
    _dibujar_escena_geo(escena, tema_actual, key="plotly_geo_anim")


def _tab_exportar(escena):
    st.markdown("### 💾 Exportar")
    if escena.contar_objetos() == 0:
        st.warning("No hay objetos.")
        return
    carpeta = st.text_input("Carpeta", value="exportaciones_geo")
    if st.button("📦 Paquete completo (.zip)", use_container_width=True):
        ruta = Path(carpeta) / "paquete_geo.zip"
        ruta.parent.mkdir(parents=True, exist_ok=True)
        exportar_paquete.exportar_paquete_completo(escena, ruta)
        st.success("✅ Exportado con éxito")


def _tab_proyecto(escena):
    st.markdown("### 📁 Proyecto")
    archivo = st.text_input("Archivo", value="escena_geo.json")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("💾 Guardar", use_container_width=True):
            guardar_proyecto(escena, archivo)
            st.success("✅ Guardado")
    with col2:
        if st.button("📂 Cargar", use_container_width=True):
            st.session_state.geo_escena = cargar_proyecto(archivo)
            st.rerun()


def _tab_info(escena):
    st.markdown("### ℹ️️ Información")
    r = escena.resumen()
    st.metric("Objetos", r["num_objetos"])
    st.metric("Duración", f"{float(r['tiempo_total']):.1f}s")

    st.markdown("---")
    st.markdown("#### 🎨 19 primitivas profesionales")
    for cat, nombres in categorias_primitivas().items():
        st.markdown(f"**{NOMBRES_CATEGORIA.get(cat, cat)}**")
        for n in nombres:
            info = PRIMITIVAS[n]
            st.markdown(f"- `{n}` — {info['nombre']}")