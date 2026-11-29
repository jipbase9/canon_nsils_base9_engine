# modulos/mod_visor_grafo.py
# -*- coding: utf-8 -*-
"""
Módulo Streamlit: Visor 3D del GrafoCanon Base 9.

Muestra:
    - Estadísticas del grafo (nodos, aristas, operaciones, categorías)
    - PNG estático (generado por visor_grafo_b9.py --png)
    - GIF animado de rotación 360°
    - Botón para abrir el visor interactivo nativo en ventana aparte

NO reimplementa el render. Solo lanza el visor autónomo y muestra resultados.
Cero float en el pipeline: el render lo hace siempre el visor autónomo.
"""
import streamlit as st
import subprocess
import sys
from pathlib import Path
from collections import Counter

# Rutas (este archivo vive en modulos/, la raíz está un nivel arriba)
RAIZ = Path(__file__).parent.parent
VISOR = RAIZ / "visor_grafo_b9.py"
PNG_OUT = RAIZ / "grafo_b9.png"
GIF_OUT = RAIZ / "grafo_b9.gif"
JSON_CONJ = RAIZ / "conjeturas_base9.json"


# ============================================================
# ESTADÍSTICAS DEL CANON (leídas del JSON)
# ============================================================
@st.cache_data(ttl=60, show_spinner="Leyendo grafo canónico…")
def _estadisticas():
    if str(RAIZ) not in sys.path:
        sys.path.insert(0, str(RAIZ))
    from base9.grafo import GrafoCanon
    g = GrafoCanon()
    g.cargar_json(str(JSON_CONJ))

    ops = Counter(a.operacion for a in g.aristas)
    cats = Counter(n.categoria for n in g.nodos.values() if n.tiene_valor)

    return {
        "nodos": sum(1 for n in g.nodos.values() if n.tiene_valor),
        "aristas": len(g.aristas),
        "ops": dict(ops),
        "cats": dict(cats),
    }


# ============================================================
# LANZAR VISOR AUTÓNOMO
# ============================================================
def _lanzar_visor(args, timeout=180):
    """Ejecuta visor_grafo_b9.py con argumentos. Devuelve (ok, salida)."""
    try:
        r = subprocess.run(
            [sys.executable, str(VISOR)] + args,
            cwd=str(RAIZ),
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        salida = (r.stdout or "") + (r.stderr or "")
        return r.returncode == 0, salida
    except subprocess.TimeoutExpired:
        return False, f"Timeout tras {timeout}s"
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"


# ============================================================
# RENDER
# ============================================================
def render(tema_actual="Oscuro"):
    st.title("🌌 Visor 3D — GrafoCanon Base 9")
    st.caption(
        "Layout esférico Θ₉ · cero float · render propio · "
        "sin numpy, sin plotly"
    )

    # -------- Advertencia de arquitectura --------
    st.info(
        "⚠️ **Streamlit es web, el visor es nativo.** El visor interactivo "
        "usa tkinter (ventana de escritorio) y no puede incrustarse en el "
        "navegador. Esta página muestra los **resultados** (PNG/GIF) y "
        "lanza el visor nativo en una ventana aparte cuando lo pides."
    )

    # -------- Estadísticas --------
    st.markdown("### 📊 Estadísticas del canon")
    est = _estadisticas()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Nodos con valor", est["nodos"])
    c2.metric("Aristas verificadas", est["aristas"])
    c3.metric("Operaciones", len(est["ops"]))
    c4.metric("Categorías", len(est["cats"]))

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("**Aristas por operación**")
        for op, n in sorted(est["ops"].items(), key=lambda x: -x[1]):
            pct = (n * 100) // est["aristas"]
            st.markdown(f"- `{op}` → **{n}** ({pct}%)")
    with col_b:
        st.markdown("**Nodos por categoría**")
        for cat, n in sorted(est["cats"].items(), key=lambda x: -x[1]):
            st.markdown(f"- {cat} → **{n}**")

    st.markdown("---")

    # -------- Botones de generación --------
    st.markdown("### 🎨 Generar renders")

    col_png, col_gif, col_abrir = st.columns(3)

    with col_png:
        if st.button("🖼️ Generar PNG", use_container_width=True):
            with st.spinner("Generando PNG (2000×2000)…"):
                ok, log = _lanzar_visor(["--png"])
                if ok:
                    st.success("PNG regenerado")
                    st.code(log.strip())
                else:
                    st.error("Error al generar PNG")
                    st.code(log)

    with col_gif:
        n_frames = st.number_input("Frames GIF", 12, 180, 36, 12,
                                    key="gif_frames")
        if st.button("🎬 Generar GIF", use_container_width=True):
            with st.spinner(f"Generando GIF ({n_frames} frames)…"):
                ok, log = _lanzar_visor(["--gif", "--frames", str(n_frames)])
                if ok:
                    st.success("GIF regenerado")
                    st.code(log.strip())
                else:
                    st.error("Error al generar GIF")
                    st.code(log)

    with col_abrir:
        st.markdown("**Visor interactivo**")
        st.caption("Abre ventana tkinter nativa")
        if st.button("🚀 Abrir visor", type="primary",
                     use_container_width=True):
            try:
                flags = 0
                if sys.platform == "win32":
                    flags = subprocess.CREATE_NEW_CONSOLE
                subprocess.Popen(
                    [sys.executable, str(VISOR)],
                    cwd=str(RAIZ),
                    creationflags=flags,
                )
                st.success("Visor abierto en ventana aparte.")
                st.caption(
                    "Controles: Arrastrar=rotar · Rueda=zoom · "
                    "L=etiquetas · A=aristas · H=hover · "
                    "1-5=filtros (/, *, **, +, -) · 0=todas · R=reset"
                )
            except Exception as e:
                st.error(f"Error: {e}")

    st.markdown("---")

    # -------- PNG --------
    st.markdown("### 🖼️ Render PNG")
    if PNG_OUT.exists():
        mtime = PNG_OUT.stat().st_mtime
        from datetime import datetime
        fecha = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M:%S")
        peso_kb = PNG_OUT.stat().st_size // 1024
        st.caption(f"Última generación: {fecha} · {peso_kb} KB")
        st.image(str(PNG_OUT), use_container_width=True)
        with open(PNG_OUT, "rb") as f:
            st.download_button(
                "📥 Descargar PNG",
                data=f.read(),
                file_name="grafo_b9.png",
                mime="image/png",
            )
    else:
        st.info("Pulsa 'Generar PNG' para crear la primera imagen.")

    # -------- GIF --------
    st.markdown("### 🎬 GIF de rotación 360°")
    if GIF_OUT.exists():
        mtime = GIF_OUT.stat().st_mtime
        from datetime import datetime
        fecha = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M:%S")
        peso_kb = GIF_OUT.stat().st_size // 1024
        st.caption(f"Última generación: {fecha} · {peso_kb} KB")
        st.image(str(GIF_OUT), use_container_width=True)
        with open(GIF_OUT, "rb") as f:
            st.download_button(
                "📥 Descargar GIF",
                data=f.read(),
                file_name="grafo_b9.gif",
                mime="image/gif",
            )
    else:
        st.info("Pulsa 'Generar GIF' para crear la animación.")

    # -------- Ayuda --------
    with st.expander("ℹ️ Sobre el visor y el layout esférico"):
        st.markdown("""
        **Layout esférico Θ₉ (r, θ, φ):**

        - **r** = magnitud logarítmica del valor del nodo
        - **θ** = azimut (franja por categoría, disperso)
        - **φ** = elevación (capa por categoría, disperso)

        **Categorías y su capa esférica:**

        | Categoría | φ central | Zona |
        |-----------|-----------|------|
        | Álgebra | 81 | hemisferio norte bajo |
        | Trigonométrica | 0 | ecuador |
        | Física | 243 | hemisferio sur alto |
        | Geométrica | 162 | polo norte |
        | Lógica | 324 | polo sur |

        **Operaciones reales del canon** (4550 aristas):

        | Op | Aristas | % | Tecla |
        |----|---------|---|-------|
        | `/` | 1789 | 39% | 1 |
        | `*` | 1719 | 38% | 2 |
        | `**` | 406 | 9% | 3 |
        | `+` | 354 | 8% | 4 |
        | `-` | 282 | 6% | 5 |

        **Pipeline sin float:**

        - `base9/trigonometria_b9.py` → tabla Θ₉ (325 posiciones)
        - `visor_grafo_b9.py` → render 3D con enteros
        - Backend PNG propio (zlib)
        - Backend GIF propio (LZW)
        - **Cero numpy, cero plotly, cero float**
        """)