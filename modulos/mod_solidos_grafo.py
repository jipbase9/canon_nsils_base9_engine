# -*- coding: utf-8 -*-
"""
Módulo Streamlit: sólidos 3D construidos desde el GrafoCanon,
visualizados en 6 representaciones distintas (las del graficador).

Estructura:
    Selector común de familia del grafo (arriba).
    Fila 1 de pestañas (representaciones del sólido):
        1. Explícita 3D
        2. Paramétrica 3D
        3. Cilíndrica 3D
    Fila 2 de pestañas:
        4. Esférica 3D
        5. Euclídeo 3D     [NO canon]
        6. Euclídeo 2D     [NO canon]
        7. Un sólido
        8. Escena múltiple
        9. Info del grafo

Regla de capas:
    - Núcleo: grafo_solidos construye Objeto9 con Fraction.
    - Frontera: puntos_a_float() — única conversión Fraction → float.
    - Interfaz: este módulo — puede usar math/float, solo en render.
"""
import math

import streamlit as st
import plotly.graph_objects as go

from base9.grafo import GrafoCanon
from base9.grafo_solidos import FAMILIAS, construir, escena_con_solidos


# ============================================================
# CARGA DEL GRAFO (una sola vez por proceso)
# ============================================================

@st.cache_resource
def _cargar_grafo():
    """Carga conjeturas_base9.json en un GrafoCanon (cacheado)."""
    g = GrafoCanon()
    try:
        g.cargar_json("conjeturas_base9.json")
    except FileNotFoundError:
        st.warning(
            "No encontré conjeturas_base9.json. "
            "El grafo funcionará solo con los átomos canónicos precargados."
        )
    return g


# ============================================================
# FRONTERA: Fraction → float (ÚNICO punto de conversión)
# ============================================================

def puntos_a_float(puntos):
    """Convierte Vector3_9 (o tuplas Fraction) a listas de float."""
    xs, ys, zs = [], [], []
    for v in puntos:
        if hasattr(v, "a_tupla"):
            x, y, z = v.a_tupla()
        else:
            x, y, z = v
        xs.append(float(x))
        ys.append(float(y))
        zs.append(float(z))
    return xs, ys, zs


def objeto9_a_xyz(obj):
    """Extrae listas de float (xs, ys, zs) desde un Objeto9."""
    xs = [float(v.x) for v in obj.vertices]
    ys = [float(v.y) for v in obj.vertices]
    zs = [float(v.z) for v in obj.vertices]
    return xs, ys, zs


def objeto9_a_aristas(obj):
    """Devuelve los segmentos (edge_x, edge_y, edge_z) listos para Plotly."""
    xs, ys, zs = objeto9_a_xyz(obj)
    ex, ey, ez = [], [], []
    for (i, j) in obj.aristas:
        ex += [xs[i], xs[j], None]
        ey += [ys[i], ys[j], None]
        ez += [zs[i], zs[j], None]
    return ex, ey, ez


# ============================================================
# HELPERS
# ============================================================

def _plantilla(tema_actual):
    return "plotly_dark" if tema_actual == "Oscuro" else "plotly_white"


def _hex_color(rgb9):
    """Convierte una tupla RGB-9 (0-8) a hex. Frontera: solo render."""
    r, g, b = rgb9
    return f"#{int(r*255/8):02x}{int(g*255/8):02x}{int(b*255/8):02x}"


def _escena_fullscreen(xaxis_title, yaxis_title, zaxis_title):
    """
    Configuración de escena para que el gráfico ocupe todo el contenedor
    incluso en pantalla completa.
    """
    return dict(
        xaxis_title=xaxis_title,
        yaxis_title=yaxis_title,
        zaxis_title=zaxis_title,
        aspectmode="manual",
        aspectratio=dict(x=1, y=1, z=1),
        camera=dict(eye=dict(x=1.5, y=1.5, z=1.2)),
    )


def _layout_fullscreen(titulo, tema_actual):
    """Layout que estira la figura al 100% del contenedor."""
    return dict(
        title=titulo,
        template=_plantilla(tema_actual),
        margin=dict(l=0, r=0, t=40, b=0),
        autosize=True,
    )


def _objeto_a_figura(obj, tema_actual):
    """Convierte un Objeto9 en una figura Plotly 3D. Frontera: float."""
    xs, ys, zs = objeto9_a_xyz(obj)
    ex, ey, ez = objeto9_a_aristas(obj)

    fig = go.Figure()
    fig.add_trace(go.Scatter3d(
        x=ex, y=ey, z=ez,
        mode="lines",
        line=dict(width=4, color=_hex_color(obj.color)),
        name=obj.nombre,
        hoverinfo="skip",
    ))
    fig.add_trace(go.Scatter3d(
        x=xs, y=ys, z=zs,
        mode="markers",
        marker=dict(size=4, color=_hex_color(obj.color)),
        name="vértices",
        hovertemplate="v%{pointNumber}<br>x=%{x}<br>y=%{y}<br>z=%{z}",
    ))

    fig.update_layout(
        **_layout_fullscreen(obj.nombre, tema_actual),
        scene=_escena_fullscreen("x", "y", "z"),
        showlegend=False,
    )
    return fig


def _mostrar_vertices(obj, n=10):
    with st.expander(f"🔬 Ver primeros {n} vértices (Fraction exacto)"):
        for i, v in enumerate(obj.vertices[:n]):
            st.code(f"v{i:02d}:  x = {v.x}    y = {v.y}    z = {v.z}")


def _selector_familia(g, key="gs_familia_rep"):
    """Selector común de familia del grafo + parámetros opcionales."""
    familia = st.selectbox(
        "Familia de sólido del grafo",
        list(FAMILIAS.keys()),
        format_func=lambda k: FAMILIAS[k]["nombre"],
        key=key,
    )
    info = FAMILIAS[familia]
    st.caption(info["descripcion"])

    with st.expander("Ajustes opcionales"):
        if familia == "espiral_canon":
            n_pasos = st.slider("n_pasos", 3, 36, 9, key=f"{key}_np")
            r0 = st.number_input("r₀", value=1.0, step=1.0, key=f"{key}_r0")
            kwargs = {"n_pasos": n_pasos, "r0": r0}
        elif familia in ("prisma_9", "piramide_9", "cono_canon"):
            n_lados = st.slider("n_lados", 3, 36, 9, key=f"{key}_nl")
            n_capas = st.slider("n_capas", 2, 36, 9, key=f"{key}_nc")
            kwargs = {"n_lados": n_lados, "n_capas": n_capas}
        elif familia == "reticula_cromatica":
            n_capas = st.slider("n_capas", 2, 18, 9, key=f"{key}_ncr")
            kwargs = {"n_capas": n_capas}
        elif familia == "espiral_cromatica":
            n_vueltas = st.slider("n_vueltas", 1, 5, 1, key=f"{key}_nv")
            kwargs = {"n_vueltas": n_vueltas}
        elif familia == "helice_phi9":
            n_pasos = st.slider("n_pasos", 3, 36, 9, key=f"{key}_hn")
            kwargs = {"n_pasos": n_pasos}
        elif familia == "cubo_phi9":
            lado = st.number_input("lado", value=1.0, step=0.1, key=f"{key}_l")
            kwargs = {"lado": lado}
        else:
            kwargs = {}

    try:
        obj = construir(g, familia, **kwargs)
    except Exception as e:
        st.error(f"❌ {type(e).__name__}: {e}")
        return None

    st.success(
        f"✅ {obj.nombre}: {len(obj.vertices)} vértices, {len(obj.aristas)} aristas"
    )
    return obj


# ============================================================
# PESTAÑA 1 — EXPLÍCITA 3D
# ============================================================

def _tab_explicita_3d(g, tema_actual):
    st.caption(
        "Proyección del sólido como superficie `z = f(x, y)`. "
        "Se dibujan los vértices del sólido en su posición (x, y, z)."
    )

    obj = _selector_familia(g, key="e3d_fam")
    if obj is None:
        return

    if not st.button("🎨 Dibujar proyección explícita", type="primary",
                     key="e3d_btn"):
        return

    xs, ys, zs = objeto9_a_xyz(obj)

    fig = go.Figure(data=[go.Scatter3d(
        x=xs, y=ys, z=zs, mode="markers",
        marker=dict(size=4, color=zs, colorscale="Viridis"),
        name=obj.nombre,
    )])
    fig.update_layout(
        **_layout_fullscreen(f"Explícita 3D — {obj.nombre}", tema_actual),
        scene=_escena_fullscreen("x", "y", "z"),
    )
    st.plotly_chart(fig, use_container_width=True, theme=None)

    st.metric("Vértices", len(obj.vertices))
    _mostrar_vertices(obj)


# ============================================================
# PESTAÑA 2 — PARAMÉTRICA 3D
# ============================================================

def _tab_parametrica_3d(g, tema_actual):
    st.caption(
        "Recorrido paramétrico del sólido: los vértices en orden, "
        "unidos por líneas. Es la curva (x, y, z) que traza el sólido."
    )

    obj = _selector_familia(g, key="p3d_fam")
    if obj is None:
        return

    if not st.button("🎨 Dibujar recorrido paramétrico", type="primary",
                     key="p3d_btn"):
        return

    xs, ys, zs = objeto9_a_xyz(obj)

    fig = go.Figure(data=[go.Scatter3d(
        x=xs, y=ys, z=zs,
        mode="lines+markers",
        line=dict(width=4, color="#ffaa00"),
        marker=dict(size=4),
        name=obj.nombre,
    )])
    fig.update_layout(
        **_layout_fullscreen(f"Paramétrica 3D — {obj.nombre}", tema_actual),
        scene=_escena_fullscreen("x", "y", "z"),
    )
    st.plotly_chart(fig, use_container_width=True, theme=None)

    st.metric("Vértices", len(obj.vertices))
    _mostrar_vertices(obj)


# ============================================================
# PESTAÑA 3 — CILÍNDRICA 3D
# ============================================================

def _tab_cilindrica_3d(g, tema_actual):
    st.caption(
        "Proyección cilíndrica: (r, θ, z) con r = √(x² + y²), "
        "θ = atan2(y, x). Se dibuja en un plano (θ, r) con altura z."
    )

    obj = _selector_familia(g, key="c3d_fam")
    if obj is None:
        return

    if not st.button("🎨 Dibujar cilíndrica 3D", type="primary",
                     key="c3d_btn"):
        return

    xs, ys, zs = objeto9_a_xyz(obj)

    rs = [math.sqrt(x * x + y * y) for x, y in zip(xs, ys)]
    thetas = [math.atan2(y, x) for x, y in zip(xs, ys)]

    fig = go.Figure(data=[go.Scatter3d(
        x=thetas, y=rs, z=zs,
        mode="lines+markers",
        line=dict(width=4, color="#8855ff"),
        marker=dict(size=5, color=zs, colorscale="Plasma"),
        name=obj.nombre,
        hovertemplate="θ=%{x:.3f}<br>r=%{y:.3f}<br>z=%{z:.3f}",
    )])
    fig.update_layout(
        **_layout_fullscreen(f"Cilíndrica 3D — {obj.nombre}", tema_actual),
        scene=_escena_fullscreen("θ (rad)", "r", "z"),
    )
    st.plotly_chart(fig, use_container_width=True, theme=None)

    st.metric("Vértices", len(obj.vertices))
    _mostrar_vertices(obj)


# ============================================================
# PESTAÑA 4 — ESFÉRICA 3D
# ============================================================

def _tab_esferica_3d(g, tema_actual):
    st.caption(
        "Proyección esférica: (r, θ, φ) con r = √(x²+y²+z²), "
        "θ = atan2(y, x), φ = acos(z / r)."
    )

    obj = _selector_familia(g, key="s3d_fam")
    if obj is None:
        return

    if not st.button("🎨 Dibujar esférica 3D", type="primary",
                     key="s3d_btn"):
        return

    xs, ys, zs = objeto9_a_xyz(obj)

    rs = [math.sqrt(x * x + y * y + z * z) for x, y, z in zip(xs, ys, zs)]
    thetas = [math.atan2(y, x) for x, y in zip(xs, ys)]
    phis = [math.acos(z / r) if r > 0 else 0.0 for r, z in zip(rs, zs)]

    fig = go.Figure(data=[go.Scatter3d(
        x=thetas, y=phis, z=rs,
        mode="markers",
        marker=dict(size=5, color=rs, colorscale="Plasma", opacity=0.85),
        name=obj.nombre,
        hovertemplate="θ=%{x:.3f}<br>φ=%{y:.3f}<br>r=%{z:.3f}",
    )])
    fig.update_layout(
        **_layout_fullscreen(f"Esférica 3D — {obj.nombre}", tema_actual),
        scene=_escena_fullscreen("θ (rad)", "φ (rad)", "r"),
    )
    st.plotly_chart(fig, use_container_width=True, theme=None)

    st.metric("Vértices", len(obj.vertices))
    _mostrar_vertices(obj)


# ============================================================
# PESTAÑA 5 — EUCLÍDEO 3D
# ============================================================

def _tab_euclideo_3d(g, tema_actual):
    st.warning(
        "⚠️ Vista euclídea 3D cruda del sólido del grafo. "
        "Los vértices son los mismos del canon, pero la vista es ℝ³."
    )

    obj = _selector_familia(g, key="eu3d_fam")
    if obj is None:
        return

    if not st.button("🎨 Dibujar euclídeo 3D", type="primary",
                     key="eu3d_btn"):
        return

    fig = _objeto_a_figura(obj, tema_actual)
    st.plotly_chart(fig, use_container_width=True, theme=None)

    st.metric("Vértices", len(obj.vertices))
    st.metric("Aristas", len(obj.aristas))
    _mostrar_vertices(obj)


# ============================================================
# PESTAÑA 6 — EUCLÍDEO 2D
# ============================================================

def _tab_euclideo_2d(g, tema_actual):
    st.warning(
        "⚠️ Proyección euclídea 2D del sólido del grafo sobre el plano XY. "
        "Se descarta la componente z."
    )

    obj = _selector_familia(g, key="eu2d_fam")
    if obj is None:
        return

    if not st.button("🎨 Dibujar euclídeo 2D", type="primary",
                     key="eu2d_btn"):
        return

    xs, ys, zs = objeto9_a_xyz(obj)
    color = _hex_color(obj.color)

    ex, ey = [], []
    for (i, j) in obj.aristas:
        ex += [xs[i], xs[j], None]
        ey += [ys[i], ys[j], None]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=ex, y=ey, mode="lines",
        line=dict(width=2, color=color),
        name=obj.nombre,
        hoverinfo="skip",
    ))
    fig.add_trace(go.Scatter(
        x=xs, y=ys, mode="markers",
        marker=dict(size=6, color=color),
        name="vértices",
        hovertemplate="v%{pointNumber}<br>x=%{x}<br>y=%{y}",
    ))

    fig.update_layout(
        title=f"Euclídeo 2D — {obj.nombre}",
        xaxis_title="x", yaxis_title="y",
        template=_plantilla(tema_actual),
        margin=dict(l=0, r=0, t=40, b=0),
        autosize=True,
        yaxis=dict(scaleanchor="x", scaleratio=1),
    )
    st.plotly_chart(fig, use_container_width=True, theme=None)

    st.metric("Vértices", len(obj.vertices))
    _mostrar_vertices(obj)


# ============================================================
# PESTAÑA 7 — UN SÓLIDO
# ============================================================

def _vista_un_solido(g, tema_actual):
    st.caption("Vista clásica del sólido con aristas y vértices.")

    obj = _selector_familia(g, key="gs_fam_clasica")
    if obj is None:
        return

    if not st.button("🎨 Construir y dibujar", type="primary", key="gs_btn"):
        return

    fig = _objeto_a_figura(obj, tema_actual)
    st.plotly_chart(fig, use_container_width=True, theme=None)

    _mostrar_vertices(obj)


# ============================================================
# PESTAÑA 8 — ESCENA MÚLTIPLE
# ============================================================

def _vista_escena(g, tema_actual):
    st.caption("Selecciona varias familias. Se renderizan superpuestas.")

    seleccion = st.multiselect(
        "Familias",
        list(FAMILIAS.keys()),
        default=["cubo_phi9", "espiral_canon"],
        format_func=lambda k: FAMILIAS[k]["nombre"],
        key="gs_multi",
    )

    if not st.button("🎨 Construir escena", type="primary",
                     key="gs_escena_btn"):
        return

    if not seleccion:
        st.warning("Selecciona al menos una familia.")
        return

    fig = go.Figure()
    for familia in seleccion:
        try:
            obj = construir(g, familia)
        except Exception as e:
            st.warning(f"Saltando {familia}: {e}")
            continue

        ex, ey, ez = objeto9_a_aristas(obj)

        fig.add_trace(go.Scatter3d(
            x=ex, y=ey, z=ez,
            mode="lines",
            line=dict(width=4, color=_hex_color(obj.color)),
            name=obj.nombre,
        ))

    fig.update_layout(
        **_layout_fullscreen("Escena del canon", tema_actual),
        scene=_escena_fullscreen("x", "y", "z"),
    )
    st.plotly_chart(fig, use_container_width=True, theme=None)


# ============================================================
# PESTAÑA 9 — INFO DEL GRAFO
# ============================================================

def _vista_info_grafo(g):
    st.subheader("Estadísticas del grafo")
    st.code(g.reporte(verbose=False))

    st.subheader("Valores que el grafo conoce")
    atomos = [
        "φ₉", "ψ₉", "δ₉", "π₉", "T₉", "e₉", "N₀₉",
        "u₉", "Θ₉", "f₀", "ℏ₉", "H₀,₉", "T_CMB,₉",
        "sin₉(36)", "cos₉(36)", "sin₉(72)", "cos₉(72)",
        "sin₉²+cos₉²",
    ]
    cols = st.columns(3)
    for i, nombre in enumerate(atomos):
        v = g.valor_de(nombre)
        with cols[i % 3]:
            st.metric(nombre, str(v) if v is not None else "—")


# ============================================================
# RENDER PRINCIPAL — PESTAÑAS EN 2 FILAS
# ============================================================

def render(tema_actual="Oscuro"):
    st.header("🧱 Sólidos del canon — 6 representaciones")
    st.caption(
        "El grafo aporta los valores canónicos (Fraction). "
        "El constructor aporta la topología. "
        "Cada pestaña muestra el MISMO sólido del grafo en una "
        "representación distinta. El float vive solo en el render."
    )

    g = _cargar_grafo()

    fila1 = st.tabs([
        "📐 Explícita 3D",
        "🌀 Paramétrica 3D",
        "🧭 Cilíndrica 3D",
    ])

    fila2 = st.tabs([
        "🌐 Esférica 3D",
        "🟠 Euclídeo 3D  [NO canon]",
        "🟠 Euclídeo 2D  [NO canon]",
        "🧱 Un sólido",
        "🌐 Escena múltiple",
        "📊 Info del grafo",
    ])

    with fila1[0]: _tab_explicita_3d(g, tema_actual)
    with fila1[1]: _tab_parametrica_3d(g, tema_actual)
    with fila1[2]: _tab_cilindrica_3d(g, tema_actual)

    with fila2[0]: _tab_esferica_3d(g, tema_actual)
    with fila2[1]: _tab_euclideo_3d(g, tema_actual)
    with fila2[2]: _tab_euclideo_2d(g, tema_actual)
    with fila2[3]: _vista_un_solido(g, tema_actual)
    with fila2[4]: _vista_escena(g, tema_actual)
    with fila2[5]: _vista_info_grafo(g)


__all__ = ["render"]