"""
Modulo Suite NSils — Interfaz Streamlit (v0.4.1).

Fases integradas:
    - Fase 1: Nucleo (escena, proyecto)
    - Fase 2: Editores (3D, audio, materiales, vista)
    - Fase 3: Exportadores (OBJ, STL, glTF, JSON, WAV, ZIP)
    - Fase 4: Timeline + Animacion (keyframes)
    - Fase 5: UI de animacion en Streamlit

REGLA DEL CANON:
    - El nucleo (suite_nsils.core) es Fraction puro.
    - Aqui (UI) se usa float solo para Plotly y visualizacion.

FIX v0.4.1:
    - Anadido 'key' unico a cada st.plotly_chart() para evitar
      StreamlitDuplicateElementId cuando hay multiples graficos.
"""
import time
import streamlit as st
import plotly.graph_objects as go
from fractions import Fraction
from pathlib import Path

from suite_nsils.core import (
    EscenaNSils, guardar_proyecto, cargar_proyecto,
    animacion,
    INTERPOLACION_LINEAL, INTERPOLACION_SUAVE, INTERPOLACION_ESCALON,
    INTERPOLACION_PHI9,
)
from suite_nsils.editores import (
    editor_3d, editor_audio, editor_materiales, editor_vista,
)
from suite_nsils.exportadores import (
    exportar_obj, exportar_stl, exportar_gltf,
    exportar_json, exportar_wav, exportar_paquete, exportar_video,
)
from base9.solidos_nsils import (
    SOLIDOS_NSILS, listar_solidos, obtener_solido,
    generar_vertices_nsils, generar_aristas_nsils,
)
from base9.colores import rgb9_a_hex, COLORES_9
from base9.constantes import PHI9, F0


# ============================================================
# ESTADO DE SESION
# ============================================================

def _init_estado():
    """Inicializa el estado de la sesion."""
    if "nsils_escena" not in st.session_state:
        st.session_state.nsils_escena = EscenaNSils("Escena NSils 1")
    if "objeto_seleccionado" not in st.session_state:
        st.session_state.objeto_seleccionado = None
    if "reproduciendo" not in st.session_state:
        st.session_state.reproduciendo = False
    if "tiempo_actual" not in st.session_state:
        st.session_state.tiempo_actual = Fraction(0)


# ============================================================
# RENDER PRINCIPAL
# ============================================================

def render(tema_actual):
    """Renderiza el modulo de la Suite NSils."""
    _init_estado()

    escena = st.session_state.nsils_escena

    st.markdown("## 🎬 Suite NSils — Editor 3D + Audio + Animación")
    st.markdown(
        f"**v0.4.1** · Escena: `{escena.nombre}` · "
        f"**{escena.contar_objetos()}** objetos"
    )

    st.markdown("---")

    # Tabs principales
    tabs = st.tabs([
        "🎨 Editor",
        "🎬 Animación",
        "💾 Exportar",
        "📁 Proyecto",
        "ℹ️ Info",
    ])

    with tabs[0]:
        _tab_editor(escena, tema_actual)

    with tabs[1]:
        _tab_animacion(escena, tema_actual)

    with tabs[2]:
        _tab_exportar(escena)

    with tabs[3]:
        _tab_proyecto(escena)

    with tabs[4]:
        _tab_info(escena)


# ============================================================
# TAB: EDITOR (Fase 2)
# ============================================================

def _tab_editor(escena, tema_actual):
    """Tab principal del editor."""
    col_izq, col_centro, col_der = st.columns([1, 2, 1])

    with col_izq:
        _panel_objetos(escena)

    with col_centro:
        _panel_vista_3d(escena, tema_actual)

    with col_der:
        _panel_editor(escena)


def _panel_objetos(escena):
    """Panel de gestion de objetos."""
    st.markdown("### 📋 Objetos")

    with st.expander("➕ Agregar objeto", expanded=False):
        solido_nombre = st.selectbox(
            "Solido",
            listar_solidos(),
            format_func=lambda x: SOLIDOS_NSILS[x]["nombre"],
            key="suite_add_solido",
        )

        if st.button("➕ Agregar", use_container_width=True, key="suite_btn_add"):
            escena.agregar_objeto(solido_nombre)
            st.rerun()

    objetos = escena.listar_objetos()

    if not objetos:
        st.info("Sin objetos. Agrega uno arriba.")
        return

    for obj in objetos:
        info = obj.info_solido()
        color_hex = rgb9_a_hex(*obj.color_rgb9)
        es_sel = st.session_state.objeto_seleccionado == obj.id

        label = f"{'▶ ' if es_sel else ''}🔷 {obj.id}"
        if st.button(label, key=f"sel_{obj.id}", use_container_width=True):
            st.session_state.objeto_seleccionado = obj.id
            st.rerun()

        st.markdown(
            f"<small>**{info['nombre']}** · {info['nota_base']} "
            f"· <span style='color:{color_hex}'>●</span></small>",
            unsafe_allow_html=True,
        )


def _panel_vista_3d(escena, tema_actual):
    """Panel de vista 3D."""
    st.markdown("### 🌐 Vista 3D")

    cols = st.columns(5)
    with cols[0]:
        if st.button("👁️ Frontal", use_container_width=True, key="v_front"):
            editor_vista.vista_frontal(escena, distancia=8)
            st.rerun()
    with cols[1]:
        if st.button("↔️ Lateral", use_container_width=True, key="v_lat"):
            editor_vista.vista_lateral(escena, distancia=8)
            st.rerun()
    with cols[2]:
        if st.button("⬇️ Superior", use_container_width=True, key="v_sup"):
            editor_vista.vista_superior(escena, distancia=8)
            st.rerun()
    with cols[3]:
        if st.button("📐 Isométrica", use_container_width=True, key="v_iso"):
            editor_vista.vista_isometrica(escena, distancia=6)
            st.rerun()
    with cols[4]:
        if st.button("🔍 Enfocar", use_container_width=True, key="v_enf"):
            editor_vista.enfocar_escena(escena)
            st.rerun()

    _dibujar_escena_3d(escena, tema_actual, key="plotly_editor")


def _dibujar_escena_3d(escena, tema_actual, mostrar_ejes=True, key="plotly_default"):
    """
    Dibuja la escena 3D con Plotly.

    Args:
        escena: La escena a dibujar
        tema_actual: "Oscuro" o "Claro"
        mostrar_ejes: bool
        key: ID unico para Streamlit (evita StreamlitDuplicateElementId)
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

            escala_f = float(obj.escala)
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

            es_sel = st.session_state.objeto_seleccionado == obj.id
            ancho = 4 if es_sel else 2

            fig.add_trace(go.Scatter3d(
                x=edge_x, y=edge_y, z=edge_z,
                mode='lines',
                line=dict(color=color_hex, width=ancho),
                name=obj.id,
                hoverinfo='skip',
            ))

    cam = escena.camara
    cam_pos = cam["posicion"]
    cam_target = cam["target"]

    fig.update_layout(
        scene=dict(
            xaxis=dict(title='X', backgroundcolor=bg_color, color=color_texto),
            yaxis=dict(title='Y', backgroundcolor=bg_color, color=color_texto),
            zaxis=dict(title='Z', backgroundcolor=bg_color, color=color_texto),
            bgcolor=bg_color,
            aspectmode='data',
            camera=dict(
                eye=dict(x=float(cam_pos.x), y=float(cam_pos.y), z=float(cam_pos.z)),
                center=dict(x=float(cam_target.x), y=float(cam_target.y), z=float(cam_target.z)),
            ),
        ),
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color=color_texto),
        height=550,
        margin=dict(l=0, r=0, b=0, t=0),
        showlegend=True,
        legend=dict(
            x=0.02, y=0.98,
            bgcolor='rgba(0,0,0,0.3)' if tema_actual == "Oscuro" else 'rgba(255,255,255,0.3)',
            font=dict(color=color_texto, size=9),
        ),
    )

    st.plotly_chart(fig, use_container_width=True, key=key)


def _panel_editor(escena):
    """Panel de edicion del objeto seleccionado."""
    st.markdown("### ✏️ Editor")

    obj_id = st.session_state.objeto_seleccionado
    if not obj_id:
        st.info("Selecciona un objeto para editarlo.")
        return

    obj = escena.obtener_objeto(obj_id)
    if obj is None:
        st.warning("Objeto no encontrado.")
        st.session_state.objeto_seleccionado = None
        return

    st.markdown(f"**Editando: `{obj.id}`**")

    tab_3d, tab_audio, tab_mat, tab_ops = st.tabs([
        "📐 3D", "🔊 Audio", "🎨 Material", "⚙️ Ops"
    ])

    with tab_3d:
        st.markdown("**Posición**")
        x = st.number_input("X", value=float(obj.posicion.x), step=0.5, key=f"px_{obj.id}")
        y = st.number_input("Y", value=float(obj.posicion.y), step=0.5, key=f"py_{obj.id}")
        z = st.number_input("Z", value=float(obj.posicion.z), step=0.5, key=f"pz_{obj.id}")

        if st.button("Aplicar posición", key=f"pos_{obj.id}", use_container_width=True):
            editor_3d.set_posicion(escena, obj.id, x, y, z)
            st.rerun()

        st.markdown("**Escala**")
        escala = st.slider("Escala", 0.1, 5.0, float(obj.escala), 0.1, key=f"esc_{obj.id}")
        if st.button("Aplicar escala", key=f"escbtn_{obj.id}", use_container_width=True):
            editor_3d.set_escala(escena, obj.id, Fraction(int(escala * 10), 10))
            st.rerun()

        st.markdown("**Rotar (múltiplos de 27°)**")
        dtheta = st.slider("Theta", -324, 324, 27, 27, key=f"dth_{obj.id}")
        if st.button("Rotar", key=f"rot_{obj.id}", use_container_width=True):
            editor_3d.rotar_objeto(escena, obj.id, dtheta=dtheta)
            st.rerun()

    with tab_audio:
        freq_actual = float(obj.frecuencia_audio())
        st.markdown(f"**Frecuencia actual:** {freq_actual:.2f} Hz")

        nueva_freq = st.number_input(
            "Frecuencia (Hz)", value=freq_actual, min_value=1.0,
            step=10.0, key=f"freq_{obj.id}",
        )
        if st.button("Aplicar frecuencia", key=f"freqbtn_{obj.id}", use_container_width=True):
            editor_audio.set_frecuencia(escena, obj.id, Fraction(int(nueva_freq * 100), 100))
            st.rerun()

        if st.button("Reset frecuencia", key=f"freqreset_{obj.id}", use_container_width=True):
            editor_audio.reset_frecuencia(escena, obj.id)
            st.rerun()

        duracion = st.slider("Duración (s)", 0.1, 5.0, float(obj.audio.get("duracion", 1)), 0.1, key=f"dur_{obj.id}")
        amplitud = st.slider("Amplitud", 0.0, 1.0, float(obj.audio.get("amplitud", 0.5)), 0.05, key=f"amp_{obj.id}")

        if st.button("Aplicar audio", key=f"audiobtn_{obj.id}", use_container_width=True):
            editor_audio.set_duracion(escena, obj.id, Fraction(int(duracion * 100), 100))
            editor_audio.set_amplitud(escena, obj.id, Fraction(int(amplitud * 100), 100))
            st.rerun()

    with tab_mat:
        st.markdown("**Color RGB-9**")
        r = st.slider("R", 0, 8, obj.color_rgb9[0], key=f"r_{obj.id}")
        g = st.slider("G", 0, 8, obj.color_rgb9[1], key=f"g_{obj.id}")
        b = st.slider("B", 0, 8, obj.color_rgb9[2], key=f"b_{obj.id}")

        color_preview = rgb9_a_hex(r, g, b)
        st.markdown(
            f"<div style='background:{color_preview}; width:100%; height:40px; "
            f"border-radius:5px; border:1px solid white;'></div>",
            unsafe_allow_html=True,
        )

        if st.button("Aplicar color", key=f"colorbtn_{obj.id}", use_container_width=True):
            editor_materiales.set_color(escena, obj.id, (r, g, b))
            st.rerun()

    with tab_ops:
        if st.button("📋 Duplicar", key=f"dup_{obj.id}", use_container_width=True):
            editor_3d.duplicar_objeto(escena, obj.id)
            st.rerun()

        if st.button("🎯 Centrar", key=f"ctr_{obj.id}", use_container_width=True):
            editor_3d.centrar_objeto(escena, obj.id)
            st.rerun()

        if st.button("🗑️ Eliminar", key=f"del_{obj.id}", use_container_width=True):
            escena.eliminar_objeto(obj.id)
            st.session_state.objeto_seleccionado = None
            st.rerun()


# ============================================================
# TAB: ANIMACION (Fase 4 + 5)
# ============================================================

def _tab_animacion(escena, tema_actual):
    """Tab de animacion con timeline."""
    st.markdown("### 🎬 Animación")

    timeline = escena.timeline

    # ---- CONTROLES DE TIEMPO ----
    st.markdown("#### ⏱️ Timeline")

    col1, col2, col3, col4 = st.columns([1, 3, 1, 1])

    with col1:
        st.markdown(f"**FPS:** {timeline.fps}")

    with col2:
        t_max = float(timeline.duracion)
        t_actual = st.slider(
            "Tiempo (s)",
            0.0, t_max,
            float(timeline.tiempo_actual),
            t_max / 100,
            key="anim_tiempo",
        )
        timeline.set_tiempo(Fraction(int(t_actual * 100), 100))
        escena.tiempo_actual = timeline.tiempo_actual

        timeline.aplicar_en(escena, timeline.tiempo_actual)

    with col3:
        if st.button("⏮️ Reset", use_container_width=True, key="anim_reset"):
            timeline.reset()
            st.rerun()

    with col4:
        if st.button("▶️ Aplicar", use_container_width=True, key="anim_apply"):
            timeline.aplicar_en(escena, timeline.tiempo_actual)
            st.rerun()

    # ---- ANIMACIONES PREDEFINIDAS ----
    st.markdown("---")
    st.markdown("#### ✨ Animaciones predefinidas")

    col_a, col_b, col_c = st.columns(3)

    with col_a:
        st.markdown("**Rotación**")
        vueltas = st.slider("Vueltas", 1, 5, 2, key="anim_rot_v")
        if st.button("🌀 Aplicar a todos", use_container_width=True, key="btn_anim_rot"):
            for obj in escena.listar_objetos():
                animacion.animar_rotacion(timeline, obj.id, vueltas=vueltas)
            st.success(f"✅ Rotación aplicada a {escena.contar_objetos()} objetos")
            st.rerun()

    with col_b:
        st.markdown("**Órbita**")
        radio = st.slider("Radio", 1.0, 8.0, 3.0, 0.5, key="anim_orb_r")
        if st.button("🌍 Aplicar a todos", use_container_width=True, key="btn_anim_orb"):
            for obj in escena.listar_objetos():
                animacion.animar_orbita(timeline, obj.id, radio=Fraction(int(radio * 10), 10))
            st.success(f"✅ Órbita aplicada a {escena.contar_objetos()} objetos")
            st.rerun()

    with col_c:
        st.markdown("**Pulsación**")
        ciclos = st.slider("Ciclos", 1, 10, 3, key="anim_pul_c")
        if st.button("💓 Aplicar a todos", use_container_width=True, key="btn_anim_pul"):
            for obj in escena.listar_objetos():
                animacion.animar_pulsacion(timeline, obj.id, ciclos=ciclos)
            st.success(f"✅ Pulsación aplicada a {escena.contar_objetos()} objetos")
            st.rerun()

    # ---- ANIMACIONES COMPLEJAS ----
    st.markdown("**Animaciones complejas**")

    col_d, col_e, col_f = st.columns(3)

    with col_d:
        if st.button("🎼 Sinfonía visual", use_container_width=True, key="btn_sinfonia"):
            animacion.limpiar_animaciones(timeline)
            animacion.animar_sinfonia(timeline, escena)
            st.success("✅ Sinfonía aplicada")
            st.rerun()

    with col_e:
        if st.button("🌀 Espiral creciente", use_container_width=True, key="btn_espiral"):
            animacion.limpiar_animaciones(timeline)
            animacion.animar_espiral_creciente(timeline, escena)
            st.success("✅ Espiral aplicada")
            st.rerun()

    with col_f:
        if st.button("🎨 Gradiente color", use_container_width=True, key="btn_gradiente"):
            for obj in escena.listar_objetos():
                animacion.animar_gradiente_color(timeline, obj.id)
            st.success("✅ Gradiente aplicado")
            st.rerun()

    # ---- LIMPIAR ----
    if st.button("🗑️ Limpiar todas las animaciones", use_container_width=True, key="btn_clean_anim"):
        animacion.limpiar_animaciones(timeline)
        st.success("✅ Timeline limpiado")
        st.rerun()

    # ---- VISTA 3D CON TIMELINE APLICADO ----
    st.markdown("---")
    st.markdown("#### 🌐 Vista 3D (en el tiempo actual)")

    timeline.aplicar_en(escena, timeline.tiempo_actual)
    _dibujar_escena_3d(escena, tema_actual, key="plotly_animacion")

    # ---- INFORMACION DEL TIMELINE ----
    st.markdown("---")
    st.markdown("#### 📊 Información del timeline")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Duración", f"{float(timeline.duracion):.1f}s")
    with col2:
        st.metric("FPS", timeline.fps)
    with col3:
        total_frames = timeline.total_frames()
        st.metric("Frames", total_frames)

    if timeline.canalas:
        with st.expander("🎞️ Canales de animación", expanded=False):
            for id_obj, canal in timeline.canalas.items():
                props = canal.propiedades_animadas()
                if props:
                    st.markdown(f"**{id_obj}:** {', '.join(props)}")


# ============================================================
# TAB: EXPORTAR (Fase 3 + 4)
# ============================================================

def _tab_exportar(escena):
    """Tab de exportacion."""
    st.markdown("### 💾 Exportar")

    if escena.contar_objetos() == 0:
        st.warning("No hay objetos para exportar.")
        return

    st.info(f"**{escena.contar_objetos()}** objetos serán exportados.")

    nombre_base = escena.nombre.replace(" ", "_").replace("/", "_")
    carpeta_salida = st.text_input("Carpeta de salida", value="exportaciones", key="suite_carpeta")

    st.markdown("---")

    # PAQUETE COMPLETO
    st.markdown("### 📦 Paquete completo")
    st.caption("Incluye OBJ + STL + glTF + JSON + WAV + README")

    if st.button("📦 Exportar paquete (.zip)", use_container_width=True, key="exp_paquete"):
        try:
            ruta = Path(carpeta_salida) / f"{nombre_base}_paquete.zip"
            ruta.parent.mkdir(parents=True, exist_ok=True)
            with st.spinner("Generando paquete..."):
                resultado = exportar_paquete.exportar_paquete_completo(escena, ruta)
            st.success(f"✅ `{resultado}`")
        except Exception as e:
            st.error(f"❌ {e}")

    st.markdown("---")
    st.markdown("### 📄 Formatos individuales")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**📄 OBJ**")
        if st.button("⬇️ .obj", key="exp_obj", use_container_width=True):
            try:
                ruta = Path(carpeta_salida) / f"{nombre_base}.obj"
                ruta.parent.mkdir(parents=True, exist_ok=True)
                resultado = exportar_obj.exportar_escena_obj(escena, ruta)
                st.success(f"✅ `{resultado.name}`")
            except Exception as e:
                st.error(f"❌ {e}")

    with col2:
        st.markdown("**🖨️ STL (Binario)**")
        if st.button("⬇️ .stl", key="exp_stl", use_container_width=True):
            try:
                ruta = Path(carpeta_salida) / f"{nombre_base}.stl"
                ruta.parent.mkdir(parents=True, exist_ok=True)
                resultado = exportar_stl.exportar_escena_stl(escena, ruta, binario=True)
                st.success(f"✅ `{resultado.name}`")
            except Exception as e:
                st.error(f"❌ {e}")

    col3, col4 = st.columns(2)

    with col3:
        st.markdown("**🌐 glTF**")
        if st.button("⬇️ .gltf", key="exp_gltf", use_container_width=True):
            try:
                ruta = Path(carpeta_salida) / f"{nombre_base}.gltf"
                ruta.parent.mkdir(parents=True, exist_ok=True)
                resultado = exportar_gltf.exportar_escena_gltf(escena, ruta)
                st.success(f"✅ `{resultado.name}`")
            except Exception as e:
                st.error(f"❌ {e}")

    with col4:
        st.markdown("**📋 JSON**")
        if st.button("⬇️ .json", key="exp_json", use_container_width=True):
            try:
                ruta = Path(carpeta_salida) / f"{nombre_base}.nsils.json"
                ruta.parent.mkdir(parents=True, exist_ok=True)
                resultado = exportar_json.exportar_escena_json(escena, ruta)
                st.success(f"✅ `{resultado.name}`")
            except Exception as e:
                st.error(f"❌ {e}")

    st.markdown("**🔊 WAV (Audio estéreo)**")
    if st.button("⬇️ .wav", key="exp_wav", use_container_width=True):
        try:
            ruta = Path(carpeta_salida) / f"{nombre_base}.wav"
            ruta.parent.mkdir(parents=True, exist_ok=True)
            with st.spinner("Generando audio..."):
                resultado = exportar_wav.exportar_escena_wav(escena, ruta)
            st.success(f"✅ `{resultado.name}`")
        except Exception as e:
            st.error(f"❌ {e}")

    st.markdown("---")
    st.markdown("### 🎬 Exportar animación")

    tiene_animacion = any(
        canal.propiedades_animadas()
        for canal in escena.timeline.canalas.values()
    )

    if not tiene_animacion:
        st.info("Sin animaciones. Añade keyframes en la pestaña 'Animación'.")
    else:
        col_gif, col_html, col_mp4 = st.columns(3)

        with col_gif:
            st.markdown("**🎞️ GIF**")
            fps_gif = st.slider("FPS", 5, 30, 15, key="gif_fps")
            if st.button("⬇️ .gif", key="exp_gif", use_container_width=True):
                try:
                    ruta = Path(carpeta_salida) / f"{nombre_base}.gif"
                    ruta.parent.mkdir(parents=True, exist_ok=True)
                    with st.spinner("Generando GIF (puede tardar)..."):
                        resultado = exportar_video.exportar_animacion_gif(
                            escena, ruta, fps=fps_gif
                        )
                    st.success(f"✅ `{resultado.name}`")
                except Exception as e:
                    st.error(f"❌ {e}")

        with col_html:
            st.markdown("**🌐 HTML (interactivo)**")
            if st.button("⬇️ .html", key="exp_html", use_container_width=True):
                try:
                    ruta = Path(carpeta_salida) / f"{nombre_base}.html"
                    ruta.parent.mkdir(parents=True, exist_ok=True)
                    with st.spinner("Generando HTML..."):
                        resultado = exportar_video.exportar_animacion_html(escena, ruta)
                    st.success(f"✅ `{resultado.name}`")
                except Exception as e:
                    st.error(f"❌ {e}")

        with col_mp4:
            st.markdown("**📹 MP4**")
            fps_mp4 = st.slider("FPS ", 10, 60, 30, key="mp4_fps")
            if st.button("⬇️ .mp4", key="exp_mp4", use_container_width=True):
                try:
                    ruta = Path(carpeta_salida) / f"{nombre_base}.mp4"
                    ruta.parent.mkdir(parents=True, exist_ok=True)
                    with st.spinner("Generando MP4 (puede tardar)..."):
                        resultado = exportar_video.exportar_animacion_mp4(
                            escena, ruta, fps=fps_mp4
                        )
                    st.success(f"✅ `{resultado.name}`")
                except Exception as e:
                    st.error(f"❌ {e}")


# ============================================================
# TAB: PROYECTO
# ============================================================

def _tab_proyecto(escena):
    """Tab de guardar/cargar."""
    st.markdown("### 📁 Proyecto")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 💾 Guardar")
        nombre_archivo = st.text_input(
            "Nombre del archivo",
            value=f"{escena.nombre}.nsils.json",
            key="suite_save_name",
        )
        if st.button("💾 Guardar", use_container_width=True, key="suite_save"):
            try:
                ruta = guardar_proyecto(escena, nombre_archivo)
                st.success(f"✅ `{ruta}`")
            except Exception as e:
                st.error(f"❌ {e}")

    with col2:
        st.markdown("#### 📂 Cargar")
        archivo = st.text_input("Ruta del archivo", value="", key="suite_load_path")
        if st.button("📂 Cargar", use_container_width=True, key="suite_load"):
            try:
                nueva = cargar_proyecto(archivo)
                st.session_state.nsils_escena = nueva
                st.session_state.objeto_seleccionado = None
                st.success(f"✅ {nueva.nombre}")
                st.rerun()
            except FileNotFoundError:
                st.error(f"❌ No existe: {archivo}")
            except Exception as e:
                st.error(f"❌ {e}")


# ============================================================
# TAB: INFO
# ============================================================

def _tab_info(escena):
    """Tab de informacion."""
    st.markdown("### ℹ️ Información")

    r = escena.resumen()

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Objetos", r["num_objetos"])
    with col2:
        st.metric("Duración", f"{float(r['tiempo_total']):.1f}s")
    with col3:
        st.metric("FPS", escena.timeline.fps)
    with col4:
        st.metric("Keyframes", r["num_keyframes"])

    st.markdown("---")
    st.markdown("### 📋 Detalle de objetos")

    if r["objetos"]:
        for o in r["objetos"]:
            with st.expander(f"🔷 {o['id']} — {o['solido']}"):
                st.markdown(f"""
                - **Posición:** ({float(o['posicion'][0]):.2f}, {float(o['posicion'][1]):.2f}, {float(o['posicion'][2]):.2f})
                - **Escala:** {float(o['escala']):.2f}
                - **Color RGB-9:** {o['color_rgb9']}
                - **Frecuencia:** {float(o['audio_frecuencia']):.2f} Hz
                """)
    else:
        st.info("Sin objetos.")

    st.markdown("---")
    st.markdown("### 📊 Canon Base 9")

    st.markdown("""
    | Constante | Valor |
    |-----------|-------|
    | φ₉ | 16/9 ≈ 1.7778 |
    | π₉ | 256/81 ≈ 3.1605 |
    | Θ₉ | 324° |
    | f₀ | 40.5 Hz |
    | c_s,9 | 342 m/s |
    """)