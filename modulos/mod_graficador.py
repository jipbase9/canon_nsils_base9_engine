# -*- coding: utf-8 -*-
"""
Módulo Streamlit: Graficador 3D (Versión Unificada Definitiva - Cúpula Esférica Perfecta).

PESTAÑAS ACTIVAS:
    1. Explícita 3D    z = f(x, y)          [superficies]
    2. Paramétrica 3D  (Curvas con retícula y grosor de línea)
    3. Cilíndrica 3D   (r, θ, z)            [Con suavizado Spline y grosor]
    4. Esférica 3D     (r, θ, φ)            [Con Cúpula exacta y 5 visualizaciones]
    5. Euclídeo 3D     [NO canon]
"""
import math
from fractions import Fraction

import streamlit as st
import plotly.graph_objects as go
import numpy as np
import scipy.interpolate as interpolate

from base9.geometria_canonica import (
    canonico_a_euclidiano,
    euclidiano_a_canonico,
    punto_canonico,
    FACTOR_CANONICO_A_EUCLIDIANO,
)

from base9.graficador_3d import (
    generar_explicita_3d,
    generar_parametrica_3d,
    superficie_a_objeto9,
    ErrorGraficador3D,
    ErrorSintaxis3D,
    ErrorVariable3D,
    ErrorEvaluacion3D,
    ErrorCanon3D,
    PASO_9, PASO_12,
)


# ============================================================
# CSS PARA FULLSCREEN
# ============================================================
_CSS_FULLSCREEN = """
<style>
    div[data-testid="stPlotlyChart"] { height: 90vh !important; width: 100% !important; }
    div[data-testid="stPlotlyChart"] > div { height: 100% !important; width: 100% !important; }
    div[data-testid="stPlotlyChart"] iframe { height: 100% !important; width: 100% !important; border: none !important; }
    div[data-testid="stPlotlyChart"] .js-plotly-plot { height: 100% !important; width: 100% !important; }
    div[data-testid="stPlotlyChart"] .plot-container { height: 100% !important; width: 100% !important; }
</style>
"""


# ============================================================
# FRONTERA: Fraction → float
# ============================================================
def _extraer_xyz(v):
    if hasattr(v, "a_tupla"):
        x, y, z = v.a_tupla()
    else:
        x, y, z = v
    return float(x), float(y), float(z)

def puntos_a_float(puntos):
    xs, ys, zs = [], [], []
    for v in puntos:
        x, y, z = _extraer_xyz(v)
        xs.append(x)
        ys.append(y)
        zs.append(z)
    return xs, ys, zs


# ============================================================
# HELPERS (UI)
# ============================================================
def _plantilla(tema_actual):
    return "plotly_dark" if tema_actual == "Oscuro" else "plotly_white"

def _layout_fullscreen(titulo, tema_actual):
    return dict(
        title=dict(text=titulo, x=0.01, xanchor="left"),
        template=_plantilla(tema_actual),
        margin=dict(l=10, r=10, t=40, b=10),
        autosize=True,
    )

def _escena_fullscreen(xaxis_title, yaxis_title, zaxis_title, aspectmode="cube"):
    return dict(
        xaxis_title=xaxis_title, yaxis_title=yaxis_title, zaxis_title=zaxis_title,
        aspectmode=aspectmode,
        camera=dict(eye=dict(x=1.5, y=1.5, z=1.2), projection=dict(type="perspective")),
    )

def _error(e):
    if isinstance(e, ErrorSintaxis3D): st.error(f"❌ Sintaxis: {e}")
    elif isinstance(e, ErrorVariable3D): st.error(f"❌ Variable: {e}")
    elif isinstance(e, ErrorCanon3D): st.error(f"❌ Canon: {e}")
    elif isinstance(e, ErrorEvaluacion3D): st.error(f"❌ Evaluación: {e}")
    else: st.error(f"❌ Graficador 3D: {e}")

def _botones_ejemplos(ejemplos, key_prefix, aplicar_fn, cols_por_fila=4):
    st.caption("Ejemplos:")
    cols = st.columns(cols_por_fila)
    for i, ej in enumerate(ejemplos):
        with cols[i % cols_por_fila]:
            st.button(ej[0], key=f"{key_prefix}_{i}", use_container_width=True,
                      on_click=aplicar_fn, args=(i,))


# ============================================================
# EJEMPLOS EXPANDIDOS
# ============================================================
EJEMPLOS_EXPLICITA_3D = [
    ("Plano", "x + y", -10, 10, -10, 10, 20, 20),
    ("Paraboloide", "x ** 2 + y ** 2", -10, 10, -10, 10, 30, 30),
    ("Silla de montar", "x ** 2 - y ** 2", -10, 10, -10, 10, 30, 30),
    ("Onda canon", "sin9(x) * cos9(y)", -20, 20, -20, 20, 40, 40),
    ("Interferencia", "sin9(x) + sin9(y) + cos9(x * y)", -20, 20, -20, 20, 40, 40),
    ("Gaussiana", "1 / (1 + x ** 2 + y ** 2)", -10, 10, -10, 10, 40, 40),
    ("Cono", "(x ** 2 + y ** 2) ** Fraction(1, 2)", -10, 10, -10, 10, 30, 30),
    ("Hiperboloide", "x ** 2 - y ** 2 + 1", -10, 10, -10, 10, 30, 30),
]

def _aplicar_explicita_3d(i):
    _, expr, x0, x1, y0, y1, nx, ny = EJEMPLOS_EXPLICITA_3D[i]
    st.session_state.update({
        "e3d_z": expr, "e3d_xmin": float(x0), "e3d_xmax": float(x1),
        "e3d_ymin": float(y0), "e3d_ymax": float(y1), "e3d_nx": int(nx), "e3d_ny": int(ny)
    })

EJEMPLOS_PARAMETRICA_3D = [
    ("Círculo", "9 * cos9(t * 36)", "9 * sin9(t * 36)", "0", 1),
    ("Hélice", "5 * cos9(t * 36)", "5 * sin9(t * 36)", "t", 2),
    ("Doble Hélice", "5 * cos9(t * 36)", "5 * sin9(t * 36)", "t", 2),
    ("Nudo trébol", "20 * sin9(2*t*36) + 10 * sin9(4*t*36)", "20 * cos9(2*t*36) - 10 * cos9(4*t*36)", "-10 * sin9(6*t*36)", 2),
    ("Espiral", "t * cos9(t * 36)", "t * sin9(t * 36)", "t", 2),
    ("Onda 3D", "t", "sin9(t * 36)", "cos9(t * 36)", 1),
    ("Cinta Möbius", "(5 + Fraction(1,2) * cos9(t * 36 / 2)) * cos9(t * 36)", "(5 + Fraction(1,2) * cos9(t * 36 / 2)) * sin9(t * 36)", "Fraction(1,2) * sin9(t * 36 / 2)", 1),
    ("Toroide", "(9 + 3 * cos9(t * 36)) * cos9(2 * t * 36)", "(9 + 3 * cos9(t * 36)) * sin9(2 * t * 36)", "3 * sin9(t * 36)", 1),
    ("Nudo 8", "10 * (2 + cos9(2*t*36)) * cos9(3*t*36)", "10 * (2 + cos9(2*t*36)) * sin9(3*t*36)", "10 * sin9(4*t*36)", 2),
]

def _aplicar_paramtrica_3d(i):
    _, ex, ey, ez, vueltas = EJEMPLOS_PARAMETRICA_3D[i]
    st.session_state.update({
        "p3d_x": ex, "p3d_y": ey, "p3d_z": ez, "p3d_vueltas": int(vueltas)
    })

EJEMPLOS_CILINDRICA_3D = [
    ("Circunferencia", "100", "9", "9 pasos de 36° (Trigonometría)", 1),
    ("Espiral Áurea", "100 * phi9_pot(t)", "10 * t", "9 pasos de 36° (Trigonometría)", 1),
    ("Hélice Clásica", "100", "15 * t", "12 pasos de 27° (Matriz cromática)", 2),
    ("Cono Helicoidal", "100 - 8 * t", "12 * t", "9 pasos de 36° (Trigonometría)", 1),
    ("Toroide Armónico", "100 + 20 * cos9(t * 36)", "20 * sin9(t * 36)", "12 pasos de 27° (Matriz cromática)", 2),
]

def _aplicar_cilindrica_3d(i):
    _, er, ez, rejilla, ciclos = EJEMPLOS_CILINDRICA_3D[i]
    st.session_state["c3d_r"] = er
    st.session_state["c3d_z"] = ez
    st.session_state["c3d_rejilla"] = rejilla
    st.session_state["c3d_ciclos"] = int(ciclos)

EJEMPLOS_ESFERICA_3D = [
    ("Esfera Perfecta", "100", 24, 24, False),
    ("Globo Ondulado", "100 + 15 * cos9(theta * 2)", 30, 30, False),
    ("Cardioide Esférico", "80 * (1 + cos9(theta))", 24, 24, False),
    ("Elipsoide Armónico", "100 + 25 * sin9(phi * 2)", 24, 24, False),
    ("Cúpula Esférica", "100", 24, 12, True),
]

def _aplicar_esferica_3d(i):
    _, er, nt, np_, es_cupula = EJEMPLOS_ESFERICA_3D[i]
    st.session_state["s3d_r"] = er
    st.session_state["s3d_ntheta"] = int(nt)
    st.session_state["s3d_nphi"] = int(np_)
    st.session_state["s3d_es_cupula"] = bool(es_cupula)

EJEMPLOS_EUCLIDEO_3D = [
    "Esfera", "Toro", "Klein bottle (aprox)", 
    "Hélice toroidal", "Cinta Möbius (Euclídea)"
]


# ============================================================
# PESTAÑA 1 — EXPLÍCITA 3D
# ============================================================
def _tab_explicita_3d(tema_actual):
    st.caption("Superficie `z = f(x, y)`.")
    st.session_state.setdefault("e3d_z", "sin9(x) * cos9(y)")
    st.session_state.setdefault("e3d_xmin", -20.0)
    st.session_state.setdefault("e3d_xmax", 20.0)
    st.session_state.setdefault("e3d_ymin", -20.0)
    st.session_state.setdefault("e3d_ymax", 20.0)
    st.session_state.setdefault("e3d_nx", 40)
    st.session_state.setdefault("e3d_ny", 40)

    st.text_input("z = f(x, y)", key="e3d_z")
    c1, c2, c3, c4 = st.columns(4)
    with c1: st.number_input("x mín", key="e3d_xmin")
    with c2: st.number_input("x máx", key="e3d_xmax")
    with c3: st.number_input("y mín", key="e3d_ymin")
    with c4: st.number_input("y máx", key="e3d_ymax")
    c5, c6 = st.columns(2)
    with c5: st.slider("Res x", 4, 100, key="e3d_nx")
    with c6: st.slider("Res y", 4, 100, key="e3d_ny")

    _botones_ejemplos(EJEMPLOS_EXPLICITA_3D, "ej_e3d", _aplicar_explicita_3d)

    if not st.button("🎨 Dibujar superficie 3D", type="primary", key="e3d_btn"): return

    try:
        malla = generar_explicita_3d(st.session_state["e3d_z"], int(st.session_state["e3d_xmin"]),
                                     int(st.session_state["e3d_xmax"]), int(st.session_state["e3d_ymin"]),
                                     int(st.session_state["e3d_ymax"]), int(st.session_state["e3d_nx"]),
                                     int(st.session_state["e3d_ny"]))
    except ErrorGraficador3D as e:
        _error(e); return

    obj = superficie_a_objeto9(malla["x_vals"], malla["y_vals"], malla["z_vals"],
                               nombre=st.session_state["e3d_z"], color_nombre="cian")
    xs, ys, zs = puntos_a_float(obj.vertices)

    fig = go.Figure(data=[go.Scatter3d(x=xs, y=ys, z=zs, mode="markers",
                                       marker=dict(size=3, color=zs, colorscale="Viridis"))])
    fig.update_layout(**_layout_fullscreen(f"z = {st.session_state['e3d_z']}", tema_actual),
                      scene=_escena_fullscreen("x", "y", "z"))
    st.plotly_chart(fig, use_container_width=True, theme=None)
    st.metric("Vértices", len(obj.vertices))


# ============================================================
# PESTAÑA 2 — PARAMÉTRICA 3D (CON GROSOR DE LÍNEA)
# ============================================================
def _tab_parametrica_3d(tema_actual):
    st.caption("Curva paramétrica canónica (Render Euclidiano en UI).")
    
    st.session_state.setdefault("p3d_x", "9 * cos9(t * 36)")
    st.session_state.setdefault("p3d_y", "9 * sin9(t * 36)")
    st.session_state.setdefault("p3d_z", "0")
    st.session_state.setdefault("p3d_vueltas", 1)
    st.session_state.setdefault("p3d_reticula", "36°")
    st.session_state.setdefault("p3d_grosor", 4)

    st.text_input("x(t) [usa 'cos9', 'sin9']", key="p3d_x")
    st.text_input("y(t)", key="p3d_y")
    st.text_input("z(t)", key="p3d_z")
    
    c1, c2, c3 = st.columns(3)
    with c1:
        st.radio("Retícula", ["36°", "27°"], horizontal=True, key="p3d_reticula")
    with c2:
        st.number_input("Vueltas", min_value=1, max_value=10, key="p3d_vueltas")
    with c3:
        st.slider("Grosor de línea", 1, 15, key="p3d_grosor")

    _botones_ejemplos(EJEMPLOS_PARAMETRICA_3D, "ej_p3d", _aplicar_paramtrica_3d)

    if not st.button("🎨 Dibujar paramétrica 3D", type="primary", key="p3d_btn"): return

    factor = 360.0 / 324.0
    paso = 36 if st.session_state["p3d_reticula"] == "36°" else 27
    vueltas = int(st.session_state["p3d_vueltas"])
    t_max = vueltas * (9 if paso == 36 else 12)
    grosor = int(st.session_state["p3d_grosor"])
    
    n_pasos_internos = int(t_max * 20) 
    
    try:
        resultado = generar_parametrica_3d(
            st.session_state["p3d_x"], 
            st.session_state["p3d_y"], 
            st.session_state["p3d_z"],
            Fraction(0), Fraction(t_max), n_pasos_internos
        )
    except ErrorGraficador3D as e:
        _error(e); return

    xs_vis, ys_vis, zs_vis = [], [], []
    t_vals = resultado["t_vals"]
    
    def math_sin(x): return math.sin(math.radians(x * factor))
    def math_cos(x): return math.cos(math.radians(x * factor))
    
    entorno_base = {"math": math, "sin9": math_sin, "cos9": math_cos}
    
    expr_x = st.session_state["p3d_x"].replace("Fraction(1,2)", "0.5")
    expr_y = st.session_state["p3d_y"].replace("Fraction(1,2)", "0.5")
    expr_z = st.session_state["p3d_z"].replace("Fraction(1,2)", "0.5")

    for p, t_frac in zip(resultado["puntos"], t_vals):
        t_eval = float(t_frac)
        entorno = dict(entorno_base)
        entorno["t"] = t_eval
        
        try:
            rx = eval(expr_x, entorno)
            ry = eval(expr_y, entorno)
            rz = eval(expr_z, entorno)
            xs_vis.append(float(rx) * factor)
            ys_vis.append(float(ry) * factor)
            zs_vis.append(float(rz) * factor)
        except Exception:
            xc, yc, zc = p.a_tupla()
            xs_vis.append(float(xc) * factor)
            ys_vis.append(float(yc) * factor)
            zs_vis.append(float(zc) * factor)

    fig = go.Figure()

    es_circulo_plano = (len(zs_vis) > 0 and all(abs(z - zs_vis[0]) < 1e-5 for z in zs_vis) 
                        and all(abs(math.hypot(x, y) - math.hypot(xs_vis[0], ys_vis[0])) < 1e-4 for x, y in zip(xs_vis, ys_vis)))

    if es_circulo_plano:
        r_guia = np.sqrt(xs_vis[0]**2 + ys_vis[0]**2)
        t_guia = np.linspace(0, 2 * np.pi, 200)
        fig.add_trace(go.Scatter3d(
            x=r_guia * np.cos(t_guia), y=r_guia * np.sin(t_guia),
            z=np.full_like(t_guia, zs_vis[0]),
            mode="lines", line=dict(color="#4ecdc4", width=grosor), name="Guía"
        ))
        for x, y, z in zip(xs_vis, ys_vis, zs_vis):
            fig.add_trace(go.Scatter3d(
                x=[0, x], y=[0, y], z=[z, z],
                mode="lines", line=dict(color="#ffd700", width=1.5), showlegend=False, hoverinfo="skip"
            ))
    else:
        fig.add_trace(go.Scatter3d(
            x=xs_vis, y=ys_vis, z=zs_vis, mode="lines",
            line=dict(color="#4ecdc4", width=grosor), name="Trayectoria"
        ))

    text_nodos = [f"{int(float(t)*paso)}°" if i % 20 == 0 else "" for i, t in enumerate(t_vals)]
    fig.add_trace(go.Scatter3d(
        x=xs_vis, y=ys_vis, z=zs_vis, mode="markers+text",
        marker=dict(size=5, color="#ffd700"), text=text_nodos,
        textposition="top center", textfont=dict(color="white", size=12),
        name=f"Nodos ({paso}°)"
    ))

    fig.update_layout(**_layout_fullscreen("Paramétrica", tema_actual),
                      scene=_escena_fullscreen("x", "y", "z"))
    st.plotly_chart(fig, use_container_width=True, theme=None)


# ============================================================
# PESTAÑA 3 — CILÍNDRICA 3D (CON SUAVIZADO SPLINE Y GROSOR)
# ============================================================
def construir_figura_cilindrica(expr_r, expr_z, n_pasos, paso, grosor=4, tema_actual="Oscuro"):
    factor = FACTOR_CANONICO_A_EUCLIDIANO
    por_ciclo = 9 if paso == 36 else 12

    def math_sin(x): return math.sin(math.radians(x * factor))
    def math_cos(x): return math.cos(math.radians(x * factor))
    
    entorno_base = {
        "math": math, "sin9": math_sin, "cos9": math_cos,
        "phi9_pot": lambda n: (16/9)**n
    }

    nodos_xs, nodos_ys, nodos_zs = [], [], []
    theta_can_vals = []

    expr_r_clean = expr_r.replace("Fraction(1,2)", "0.5")
    expr_z_clean = expr_z.replace("Fraction(1,2)", "0.5")

    for k in range(n_pasos + 1):
        theta_can = (k * paso) % 324
        t_val = Fraction(k, por_ciclo)

        entorno = dict(entorno_base)
        entorno["t"] = float(t_val)
        entorno["theta"] = float(theta_can)

        try:
            r_val = float(eval(expr_r_clean, {"__builtins__": {"abs": abs, "int": int, "Fraction": Fraction}}, entorno))
            z_val = float(eval(expr_z_clean, {"__builtins__": {"abs": abs, "int": int, "Fraction": Fraction}}, entorno))
        except Exception:
            r_val, z_val = 100.0, 0.0

        rad_euc = math.radians(theta_can * factor)
        x = r_val * math.cos(rad_euc) * factor
        y = r_val * math.sin(rad_euc) * factor
        z = z_val * factor

        nodos_xs.append(x)
        nodos_ys.append(y)
        nodos_zs.append(z)
        theta_can_vals.append(theta_can)

    # Suavizado con Spline Cúbico
    if len(nodos_xs) > 3:
        t_nodos = np.arange(len(nodos_xs))
        t_suave = np.linspace(0, len(nodos_xs) - 1, 300)
        xs = interpolate.make_interp_spline(t_nodos, nodos_xs, k=3)(t_suave)
        ys = interpolate.make_interp_spline(t_nodos, nodos_ys, k=3)(t_suave)
        zs = interpolate.make_interp_spline(t_nodos, nodos_zs, k=3)(t_suave)
    else:
        xs, ys, zs = nodos_xs, nodos_ys, nodos_zs

    theta_euc = [t * factor for t in theta_can_vals]

    fig = go.Figure()
    fig.add_trace(go.Scatter3d(x=xs, y=ys, z=zs, mode="lines", line=dict(color="#4ecdc4", width=grosor), name="Trayectoria Suave"))
    fig.add_trace(go.Scatter3d(x=nodos_xs, y=nodos_ys, z=nodos_zs, mode="markers+text", marker=dict(size=6, color="#ffd700"),
                               text=[f"{int(t)}°" for t in theta_can_vals], textposition="top center",
                               textfont=dict(color="#e0e0e0", size=11), name=f"Nodos ({paso}°)"))

    fig.update_layout(
        title=dict(text=f"Cilíndrica ({n_pasos} × {paso}°)", x=0.01, xanchor="left"),
        template=_plantilla(tema_actual),
        margin=dict(l=10, r=10, t=40, b=10),
        autosize=True,
        scene=_escena_fullscreen("x", "y", "z")
    )
    
    meta = {
        "xs": nodos_xs, "ys": nodos_ys, "zs": nodos_zs,
        "theta_euc": theta_euc,
        "theta_can": theta_can_vals,
        "n_pasos": n_pasos,
        "paso": paso,
    }
    
    return fig, meta

def _tab_cilindrica_3d(tema_actual):
    st.caption("Coordenadas cilíndricas (r, θ, z) con suavizado spline y control de grosor.")
    st.session_state.setdefault("c3d_r", "100")
    st.session_state.setdefault("c3d_z", "9")
    st.session_state.setdefault("c3d_rejilla", "9 pasos de 36° (Trigonometría)")
    st.session_state.setdefault("c3d_ciclos", 1)
    st.session_state.setdefault("c3d_grosor", 4)

    c1, c2 = st.columns(2)
    with c1: st.text_input("r(t)", key="c3d_r")
    with c2: st.text_input("z(t)", key="c3d_z")

    st.radio("Retícula", ["9 pasos de 36° (Trigonometría)", "12 pasos de 27° (Matriz cromática)"],
             horizontal=True, key="c3d_rejilla")
    
    c3, c4 = st.columns(2)
    with c3: st.slider("Ciclos", 1, 12, key="c3d_ciclos")
    with c4: st.slider("Grosor de línea", 1, 15, key="c3d_grosor")

    _botones_ejemplos(EJEMPLOS_CILINDRICA_3D, "ej_c3d", _aplicar_cilindrica_3d)

    if not st.button("🎨 Dibujar cilíndrica 3D", type="primary", key="c3d_btn"): return

    paso = PASO_9 if st.session_state["c3d_rejilla"].startswith("9") else PASO_12
    por_ciclo = 9 if paso == PASO_9 else 12
    n_pasos = int(st.session_state["c3d_ciclos"]) * por_ciclo
    grosor = int(st.session_state["c3d_grosor"])

    try:
        fig, _ = construir_figura_cilindrica(
            st.session_state["c3d_r"], st.session_state["c3d_z"], n_pasos, paso, grosor=grosor, tema_actual=tema_actual
        )
    except ErrorGraficador3D as e:
        _error(e); return

    st.plotly_chart(fig, use_container_width=True, theme=None)


# ============================================================
# PESTAÑA 4 — ESFÉRICA 3D (CORREGIDA EXACTAMENTE PARA CÚPULAS)
# ============================================================
def _tab_esferica_3d(tema_actual):
    st.caption("Coordenadas esféricas (r(θ, φ), θ, φ) con mallas y soporte exacto para Cúpulas.")
    st.session_state.setdefault("s3d_r", "100")
    st.session_state.setdefault("s3d_ntheta", 24)
    st.session_state.setdefault("s3d_nphi", 24)
    st.session_state.setdefault("s3d_es_cupula", False)

    st.text_input("r(θ, φ)", key="s3d_r")
    c1, c2, c3 = st.columns(3)
    with c1: st.slider("Muestras θ", 6, 40, key="s3d_ntheta")
    with c2: st.slider("Muestras φ", 6, 40, key="s3d_nphi")
    with c3: st.checkbox("¿Es Cúpula (Hemisferio Superior)?", key="s3d_es_cupula")

    _botones_ejemplos(EJEMPLOS_ESFERICA_3D, "ej_s3d", _aplicar_esferica_3d, cols_por_fila=3)

    if not st.button("🎨 Dibujar esférica 3D", type="primary", key="s3d_btn"): return

    factor = FACTOR_CANONICO_A_EUCLIDIANO
    n_theta = int(st.session_state["s3d_ntheta"])
    n_phi = int(st.session_state["s3d_nphi"])
    es_cupula = bool(st.session_state["s3d_es_cupula"])
    expr_r = st.session_state["s3d_r"].replace("Fraction(1,2)", "0.5")

    def math_sin(x): return math.sin(math.radians(x * factor))
    def math_cos(x): return math.cos(math.radians(x * factor))
    
    entorno_base = {
        "math": math, "sin9": math_sin, "cos9": math_cos,
        "phi9_pot": lambda n: (16/9)**n
    }

    theta_vals = [k * 324.0 / n_theta for k in range(n_theta + 1)]
    
    # Cúpula: phi barre de 0 a 162° (hemisferio norte canónico); Esfera completa: 0 a 324°
    phi_max = 162.0 if es_cupula else 324.0
    phi_vals = [k * phi_max / n_phi for k in range(n_phi + 1)]

    X, Y, Z = [], [], []
    for phi in phi_vals:
        fila_x, fila_y, fila_z = [], [], []
        for theta in theta_vals:
            entorno = dict(entorno_base)
            entorno["theta"] = theta
            entorno["phi"] = phi
            try:
                r_val = float(eval(expr_r, {"__builtins__": {"abs": abs, "int": int, "Fraction": Fraction}}, entorno))
            except Exception:
                r_val = 100.0

            rad_theta = math.radians(theta * factor)
            rad_phi = math.radians(phi * factor)

            x = r_val * math.cos(rad_phi) * math.cos(rad_theta) * factor
            y = r_val * math.cos(rad_phi) * math.sin(rad_theta) * factor
            z = r_val * math.sin(rad_phi) * factor

            fila_x.append(x); fila_y.append(y); fila_z.append(z)
        X.append(fila_x); Y.append(fila_y); Z.append(fila_z)

    titulo_graf = "Cúpula Esférica 3D" if es_cupula else f"Esférica 3D (r={expr_r})"
    fig = go.Figure(data=[go.Surface(x=np.array(X), y=np.array(Y), z=np.array(Z), colorscale="Viridis")])
    fig.update_layout(title=dict(text=titulo_graf, x=0.01, xanchor="left"),
                      template=_plantilla(tema_actual), margin=dict(l=10, r=10, t=40, b=10),
                      autosize=True, scene=_escena_fullscreen("x", "y", "z"))
    st.plotly_chart(fig, use_container_width=True, theme=None)


# ============================================================
# PESTAÑA 5 — EUCLÍDEO 3D
# ============================================================
def _generar_euclideo_3d(forma, n_u, n_v):
    xs, ys, zs = [], [], []
    if forma == "Esfera":
        R = 100.0
        for i in range(n_u):
            u = 2.0 * math.pi * i / n_u
            for j in range(n_v):
                v = math.pi * j / n_v
                xs.append(R * math.sin(v) * math.cos(u)); ys.append(R * math.sin(v) * math.sin(u)); zs.append(R * math.cos(v))
    elif forma == "Toro":
        R_mayor, r_menor = 100.0, 40.0
        for i in range(n_u):
            u = 2.0 * math.pi * i / n_u
            for j in range(n_v):
                v = 2.0 * math.pi * j / n_v
                xs.append((R_mayor + r_menor * math.cos(v)) * math.cos(u)); ys.append((R_mayor + r_menor * math.cos(v)) * math.sin(u)); zs.append(r_menor * math.sin(v))
    elif forma == "Klein bottle (aprox)":
        R = 80.0
        for i in range(n_u):
            u = 2.0 * math.pi * i / n_u
            for j in range(n_v):
                v = 2.0 * math.pi * j / n_v
                x = (R + 20 * math.cos(v)) * math.cos(u)
                y = (R + 20 * math.cos(v)) * math.sin(u)
                z = 20 * math.sin(v) * math.cos(u/2)
                xs.append(x); ys.append(y); zs.append(z)
    elif forma == "Hélice toroidal":
        R_mayor, r_menor = 100.0, 40.0
        for i in range(n_u):
            u = 2.0 * math.pi * i / n_u
            for j in range(n_v):
                v = 2.0 * math.pi * j / n_v
                xs.append((R_mayor + r_menor * math.cos(u + v)) * math.cos(v)); 
                ys.append((R_mayor + r_menor * math.cos(u + v)) * math.sin(v)); 
                zs.append(r_menor * math.sin(u + v))
    elif forma == "Cinta Möbius (Euclídea)":
        R = 80.0
        for i in range(n_u):
            u = 2.0 * math.pi * i / n_u
            for j in range(n_v):
                v = 2.0 * math.pi * j / n_v
                x = (R + 20 * math.cos(v/2)) * math.cos(v)
                y = (R + 20 * math.cos(v/2)) * math.sin(v)
                z = 20 * math.sin(v/2)
                xs.append(x); ys.append(y); zs.append(z)
    return xs, ys, zs

def _tab_euclideo_3d(tema_actual):
    st.warning("⚠️ NO canon. Usa math.* y float.")
    forma = st.selectbox("Forma", EJEMPLOS_EUCLIDEO_3D, key="eu3d_forma")
    c1, c2 = st.columns(2)
    with c1: n_u = st.slider("Muestras u", 8, 120, 60)
    with c2: n_v = st.slider("Muestras v", 8, 120, 60)

    if not st.button("🎨 Dibujar euclídeo 3D", type="primary", key="eu3d_btn"): return

    xs, ys, zs = _generar_euclideo_3d(forma, n_u, n_v)
    fig = go.Figure(data=[go.Scatter3d(x=xs, y=ys, z=zs, mode="markers",
                                       marker=dict(size=2.5, color=zs, colorscale="Turbo"))])
    fig.update_layout(**_layout_fullscreen(f"{forma} euclídea [NO canon]", tema_actual),
                      scene=_escena_fullscreen("x", "y", "z", aspectmode="data"))
    st.plotly_chart(fig, use_container_width=True, theme=None)


# ============================================================
# RENDER PRINCIPAL
# ============================================================
def render(tema_actual="Oscuro"):
    st.markdown(_CSS_FULLSCREEN, unsafe_allow_html=True)
    st.header("📈 Graficador 3D — Canon Base 9")

    fila = st.tabs([
        "📐 Explícita 3D  z=f(x,y)",
        "🌀 Paramétrica 3D (Retículas)",
        "🧭 Cilíndrica 3D  (r,θ,z)",
        "🌐 Esférica 3D    (r,θ,φ)",
        "🟠 Euclídeo 3D  [NO canon]",
    ])

    with fila[0]: _tab_explicita_3d(tema_actual)
    with fila[1]: _tab_parametrica_3d(tema_actual)
    with fila[2]: _tab_cilindrica_3d(tema_actual)
    with fila[3]: _tab_esferica_3d(tema_actual)
    with fila[4]: _tab_euclideo_3d(tema_actual)

__all__ = ["render", "construir_figura_cilindrica"]