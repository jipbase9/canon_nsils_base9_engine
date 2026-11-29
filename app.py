"""
App Base 9 - Interfaz web con Streamlit.
Ejecutar con: streamlit run app.py

Versión 2.7.0 - Matemática Egipcia integrada.
Incluye Geofísica (Fase 15) + Visualización 3D binaural + Matemática Egipcia.
"""

import streamlit as st
import sys
import os
import importlib
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modulos.utils import (
    aplicar_css,
    contar_modulos,
    escanear_modulos,
)
from modulos.sidebar import render_sidebar


# ============================================================
# CONFIGURACIÓN
# ============================================================
st.set_page_config(
    page_title="Motor Base 9",
    page_icon="🔢",
    layout="wide",
    initial_sidebar_state="expanded",
)

import subprocess
import streamlit as st
import sys
import os
import importlib
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modulos.utils import (
    aplicar_css,
    contar_modulos,
    escanear_modulos,
)
from modulos.sidebar import render_sidebar


# ============================================================
# CONFIGURACIÓN
# ============================================================
st.set_page_config(
    page_title="Motor Base 9",
    page_icon="🔢",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# ARRANQUE: COHERENCIA + SUITE COMPLETA PYTEST CON BARRA DE ESTADO
# ============================================================
import re
import subprocess

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEST_COHERENCIA_REL = os.path.join("tests", "test_coherencia_canon.py")

def ejecutar_pytest_con_barra(args_pytest: list[str], etiqueta: str, barra, texto_estado):
    cmd = [sys.executable, "-m", "pytest"] + args_pytest
    proc = subprocess.Popen(
        cmd,
        cwd=BASE_DIR,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )

    lineas = []
    porcentaje_actual = 0
    for linea in proc.stdout:
        lineas.append(linea)
        # Captura el avance [  8%], [ 42%], [100%] que imprime pytest -q
        m_pct = re.search(r"\[\s*(\d+)%\]", linea)
        if m_pct:
            porcentaje_actual = min(int(m_pct.group(1)), 100)
            barra.progress(porcentaje_actual / 100.0)
            texto_estado.caption(f"{etiqueta} — Progreso: {porcentaje_actual}%")

    proc.wait()
    salida = "".join(lineas).strip()

    resumen = "Completado"
    for linea in reversed(salida.splitlines()):
        limpia = linea.strip()
        if re.search(r"\b\d+\s+(passed|failed|error|skipped)\b", limpia):
            resumen = limpia
            break

    return proc.returncode == 0, resumen, salida

# Guardamos en session_state para no re-ejecutar cada vez que cambias de módulo en el menú
if "resultados_arranque" not in st.session_state:
    st.markdown("### 🧪 Ejecutando verificaciones del sistema...")
    barra = st.progress(0.0)
    texto_estado = st.empty()

    # Paso 1: Test específico de coherencia del canon
    texto_estado.caption("Paso 1/2: Ejecutando test_coherencia_canon.py...")
    coh_ok, coh_resumen, coh_salida = ejecutar_pytest_con_barra(
        [TEST_COHERENCIA_REL, "-q"],
        "Paso 1/2 (Coherencia)",
        barra,
        texto_estado,
    )

    # Paso 2: Suite completa python -m pytest tests/ -q
    barra.progress(0.0)
    texto_estado.caption("Paso 2/2: Ejecutando python -m pytest tests/ -q...")
    all_ok, all_resumen, all_salida = ejecutar_pytest_con_barra(
        ["tests/", "-q"],
        "Paso 2/2 (Suite completa)",
        barra,
        texto_estado,
    )

    barra.progress(1.0)
    texto_estado.empty()
    barra.empty()

    st.session_state.resultados_arranque = {
        "coh_ok": coh_ok,
        "coh_resumen": coh_resumen,
        "coh_salida": coh_salida,
        "all_ok": all_ok,
        "all_resumen": all_resumen,
        "all_salida": all_salida,
    }

res = st.session_state.resultados_arranque

st.markdown("### 🧪 Verificación inicial del Motor Base 9")
col_coh, col_all = st.columns(2)

with col_coh:
    if res["coh_ok"]:
        st.success(f"**Coherencia (`test_coherencia_canon.py`):** {res['coh_resumen']}")
    else:
        st.error(f"**Coherencia (`test_coherencia_canon.py`):** {res['coh_resumen']}")

with col_all:
    if res["all_ok"]:
        st.success(f"**Suite completa (`pytest tests/ -q`):** {res['all_resumen']}")
    else:
        st.error(f"**Suite completa (`pytest tests/ -q`):** {res['all_resumen']}")

col_btn, col_exp = st.columns([1, 4])
with col_btn:
    if st.button("🔄 Re-ejecutar tests"):
        del st.session_state["resultados_arranque"]
        st.rerun()

with col_exp:
    with st.expander(
        "Ver salida detallada de ambos tests",
        expanded=not (res["coh_ok"] and res["all_ok"]),
    ):
        st.markdown("**1. `tests/test_coherencia_canon.py`:**")
        st.code(res["coh_salida"] or "(sin salida)", language="text")
        st.markdown("**2. `python -m pytest tests/ -q`:**")
        st.code(res["all_salida"] or "(sin salida)", language="text")

if not (res["coh_ok"] and res["all_ok"]):
    st.warning("La interfaz del Motor Base 9 queda detenida hasta corregir los fallos detectados.")
    st.stop()

st.markdown("---")


# ============================================================
# ESTADO DE SESIÓN
# ============================================================
if "historial" not in st.session_state:
    st.session_state.historial = []

if "favoritos" not in st.session_state:
    st.session_state.favoritos = []

if "recientes" not in st.session_state:
    st.session_state.recientes = []

# ============================================================
# MAPA DE MÓDULOS (nombre visible → archivo Python)
# ============================================================
MODULOS_MAP = {
    "🏠 Inicio": "mod_inicio",
    "🌐 Visualizaciones 3D": "mod_visualizaciones_3d",
    "🎵 Audio Helicoidal": "mod_audio", 
    "🎧 Audio Binaural 3D": "mod_audio_ui",
    "📜 Historial": "mod_historial",
    "📖 Documentación": "mod_documentacion",
    "🔢 Calculadora Base 9": "mod_calculadora",
    "🧮 Conversión Base 9 ↔ Base 10": "mod_conversion",
    "📐 Trigonometría Helicoidal": "mod_trigonometria",
    "🌀 Geometría Visual": "mod_geometria",
    "📊 Matriz Frecuencial": "mod_matriz",
    "∫ Cálculo": "mod_calculo",
    "∫ Ecuaciones Diferenciales": "mod_ecuaciones_diferenciales",
    "🧠 Lógica LH9": "mod_logica",
    "📈 Álgebra Lineal": "mod_algebra",
    "🌊 Física": "mod_fisica",
    "🌀 Oscilador Helicoidal": "mod_oscilador",
    "📚 Constantes del Canon": "mod_constantes",
    "📊 Estadística": "mod_estadistica",
    "🔗 Topología": "mod_topologia",
    "🎯 Optimización": "mod_optimizacion",
    "➗ Series": "mod_series",
    "🕸️ Grafos": "mod_grafos",
    "🎲 Probabilidad": "mod_probabilidad",
    "🔢 Teoría de Números": "mod_numeros",
    "🌌 Análisis Complejo": "mod_complejo",
    "📡 Teoría de la Información": "mod_informacion",
    "🤖 Machine Learning": "mod_ml",
    "🔐 Criptografía": "mod_criptografia",
    "⚛️ Física Cuántica": "mod_cuantica",
    "🌍 Relatividad": "mod_relatividad",
    "🌌 Cosmología": "mod_cosmologia",
    "🌍 Geofísica": "mod_geofisica",
    "💧 Termodinámica": "mod_termo",
    "🎛️ Control Automático": "mod_control",
    "🧪 Química": "mod_quimica",
    "💹 Economía y Finanzas": "mod_economia",
    "🏗️ Resistencia de Materiales": "mod_materiales",
    "⚡ Electrónica": "mod_electronica",
    "📶 Telecomunicaciones": "mod_telecom",
    "☀️ Energía": "mod_energia",
    "🤖 Robótica": "mod_robotica",
    "⚙️ Automatización": "mod_automatizacion",
    "🧠 Motor IA": "mod_motor_ia", 
    "🎓 Tutor Matemático IA": "mod_tutor",
    "📈 Graficador de Ecuaciones": "mod_graficador",
    "📜 Conjeturas y Teoremas": "mod_conjeturas",
    "🏆 Resolucion a los Problemas del Milenio": "mod_problemas_milenio",
    "⏳ Tiempo Helicoidal": "mod_tiempo_helicoidal",
    "💡 Velocidad de la Luz": "mod_velocidad_luz",
    "📐 Aritmética Base 9": "aritmetica_base9",  
    "🌐 Dualidad Geométrica": "mod_dualidad",
    "⚡ Electromagnetismo": "mod_electromagnetismo",
    
    # --- NUEVO MÓDULO ---
    "📜 Matemática Egipcia": "mod_egipto", 
    "⚖️ Verificación Lean 4": "mod_lean",
}

# ============================================================
# ENCABEZADO
# ============================================================
col1, col2, col3 = st.columns([1, 3, 1])
with col2:
    st.title("🔢 Motor Matemático Base 9")
    st.markdown("""
    <div style='text-align: center; font-size: 1.2em; color: #ffd700;'>
    <b>Sistema Helicoidal — Canon NSils</b>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# ============================================================
# ESCANEO DE MÓDULOS (una sola vez por sesión)
# ============================================================
if "estado_modulos" not in st.session_state:
    with st.spinner("🔍 Escaneando módulos..."):
        st.session_state.estado_modulos = escanear_modulos(MODULOS_MAP)

estado_modulos = st.session_state.estado_modulos

# ============================================================
# SIDEBAR + MENÚ
# ============================================================
tema_actual, menu = render_sidebar(estado_modulos, MODULOS_MAP)

# ============================================================
# ROUTER ROBUSTO
# ============================================================
if menu not in MODULOS_MAP:
    st.info(f"Módulo '{menu}' no encontrado en el mapa.")
else:
    nombre_modulo = MODULOS_MAP[menu]
    estado = estado_modulos.get(menu, {})

    # Registrar como reciente (sin duplicar)
    if menu in st.session_state.recientes:
        st.session_state.recientes.remove(menu)
    st.session_state.recientes.insert(0, menu)
    st.session_state.recientes = st.session_state.recientes[:5]

    if estado.get("estado") == "no_existe":
        st.warning(f"⚠️ El módulo **{menu}** aún no está implementado.")
        st.info(f"📁 Falta el archivo: `modulos/{nombre_modulo}.py`")
        st.caption("Este módulo aparecerá automáticamente cuando crees el archivo.")

    elif estado.get("estado") == "sin_render":
        st.warning(f"⚠️ El módulo **{menu}** existe pero no tiene función `render()`.")
        st.info(f"📁 Archivo: `modulos/{nombre_modulo}.py`")
        st.caption("Agrega una función `def render(tema_actual): ...` para que funcione.")

    elif estado.get("estado") == "error_import":
        st.error(f"❌ El módulo **{menu}** tiene un error de importación.")
        st.info(f"📁 Archivo: `modulos/{nombre_modulo}.py`")
        st.caption(f"**Tipo:** `{estado.get('tipo_error', 'Error')}`")
        with st.expander("🔍 Ver error completo"):
            st.code(estado.get("error", "Sin detalles"), language="python")

    elif estado.get("estado") == "ok":
        try:
            modulo = importlib.import_module(f"modulos.{nombre_modulo}")
            if hasattr(modulo, "render"):
                # 🔒 La UI NO interfiere: llama a render() tal como está.
                modulo.render(tema_actual)
            else:
                st.warning(f"El módulo '{menu}' no tiene función render()")
        except Exception:
            st.error(f"❌ Error al ejecutar **{menu}**:")
            with st.expander("🔍 Ver traceback completo"):
                st.code(traceback.format_exc(), language="python")

    else:
        st.info(f"Estado desconocido para el módulo '{menu}'.")

# ============================================================
# PIE (COPYRIGHT Y CONTACTO)
# ============================================================
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #aaa; padding: 20px; font-size: 0.9em; line-height: 1.6;'>
    <b style='font-size: 1.1em; color: #ddd;'>Juan Inostroza P.</b><br>
    <b>Motor Matemático Base 9 ©</b> — Todos los derechos reservados.<br>
    <span style='font-size: 0.85em; color: #ff6b6b;'>Prohibida su comercialización y modificación.</span><br><br>
    📧 Contacto: <a href='mailto:contacto@base9.cl' style='color: #4da6ff; text-decoration: none;'>contacto@base9.cl</a><br>
    🌐 Sitio Web: <a href='https://www.base9.cl' target='_blank' style='color: #4da6ff; text-decoration: none;'>www.base9.cl</a><br>
    <i style='font-size: 0.85em; color: #777;'>Canon NSils — Sistema Helicoidal</i>
</div>
""", unsafe_allow_html=True)