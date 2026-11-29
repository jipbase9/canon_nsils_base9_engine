# -*- coding: utf-8 -*-
"""
Asistente IA de Dibujo y Creación 3D — Motor Base 9.

Catálogo:
    - 5 platónicos cartesianos (cubo, tetraedro, octaedro,
      dodecaedro, icosaedro)
    - Prismas, pirámides, cilindros, conos, curvas
    - 14 figuras planas 2D
    - 8 patrones procedurales

Capa de proyección final: canon (324°) → pantalla (360°) con factor 10/9.
"""
import re
import math
import json
import time
from pathlib import Path
from fractions import Fraction

import streamlit as st
import plotly.graph_objects as go

from base9.solidos_extra import (
    generar_vertices_extra,
    generar_aristas_extra,
    SOLIDOS_EXTRA,
    categorias_solidos_extra,
)
from base9.solidos_planos import (
    generar_vertices_plano,
    generar_aristas_plano,
    SOLIDOS_PLANOS,
    categorias_solidos_planos,
)
from base9.render_3d import Escena9, Objeto9
from base9.colores import COLORES_9
from base9.vectores import Vector3_9
from base9.constantes import PHI9, T9, THETA9, U9

try:
    from motor_base9_ia.conocimiento.integrador import (
        TEOREMAS_AVANZADOS,
        verificar_teorema_avanzado,
    )
    TIENE_MOTOR_IA = True
except ImportError:
    TIENE_MOTOR_IA = False
    TEOREMAS_AVANZADOS = {}

try:
    from motor_base9_ia.interfaz.voz import transcribir_audio, generar_audio
    TIENE_VOZ = True
except ImportError:
    TIENE_VOZ = False


# ============================================================
# ALIAS
# ============================================================

SOLIDOS_BASE = {
    # Platónicos cartesianos
    "cubo": "cubo", "hexaedro": "cubo",
    "tetraedro": "tetraedro", "tetra": "tetraedro",
    "octaedro": "octaedro", "octa": "octaedro",
    "dodecaedro": "dodecaedro", "dodeca": "dodecaedro",
    "icosaedro": "icosaedro", "ico": "icosaedro",
    # Prismas
    "prisma": "prisma_hexagonal",
    "prisma triangular": "prisma_triangular",
    "prisma hexagonal": "prisma_hexagonal",
    "prisma eneagonal": "prisma_eneagonal",
    # Pirámides
    "piramide": "piramide_cuadrada",
    "pirámide": "piramide_cuadrada",
    "piramide cuadrada": "piramide_cuadrada",
    "piramide hexagonal": "piramide_hexagonal",
    "piramide triangular": "piramide_triangular",
    # Cilindros y conos
    "cilindro": "cilindro_12_3",
    "cilindro grueso": "cilindro_12_9",
    "tubo": "cilindro_12_3",
    "cono": "cono_puntiagudo",
    "cono invertido": "cono_invertido",
    # Cromáticos
    "anillo": "anillo_cromatico",
    "aro": "anillo_cromatico",
    # Curvas
    "espiral": "espiral_log_3d",
    "espiral de arquimedes": "espiral_arquimedes_3d",
    "rosa": "rosa_polar_3d",
    "rosa polar": "rosa_polar_3d",
    "cardioide": "cardioide_3d",
    "torsion": "torsion_3d",
    "codo": "codo_real_3d",
    # Planos
    "cuadrado": "cuadrado_plano",
    "rectangulo": "rectangulo_plano",
    "rectángulo": "rectangulo_plano",
    "triangulo": "triangulo_plano",
    "triángulo": "triangulo_plano",
    "pentagono": "pentagono_plano",
    "hexagono": "hexagono_plano",
    "heptagono": "heptagono_plano",
    "octogono": "octogono_plano",
    "eneagono": "eneagono_plano",
    "decagono": "decagono_plano",
    "circulo": "circulo_plano",
    "círculo": "circulo_plano",
    "circunferencia": "circulo_plano",
    "disco": "disco_plano",
    "elipse": "elipse_plano",
    "estrella": "estrella_plano",
    "corazon": "corazon_plano",
    "corazón": "corazon_plano",
}

VERBOS_CREAR = {"dibuja", "dibujar", "crea", "crear", "haz", "hacer",
                "genera", "generar", "muestra", "mostrar",
                "agrega", "agregar", "añade", "añadir",
                "construye", "construir", "forma", "formar"}
VERBOS_BORRAR = {"borra", "borrar", "elimina", "eliminar", "quita", "quitar"}
VERBOS_LIMPIAR = {"limpia", "limpiar", "reset", "resetea", "vacía", "vaciar"}
VERBOS_GUARDAR = {"guarda", "guardar", "salva", "salvar", "exporta", "exportar"}
VERBOS_CARGAR = {"carga", "cargar", "abre", "abrir", "restaura", "restaurar"}
VERBOS_ANIMAR = {"anima", "animar", "rota", "rotar", "oscila", "oscilar"}
VERBOS_PREGUNTAR = {"cuánto", "cuanto", "qué", "que", "cómo", "como",
                    "verifica", "demuestra", "prueba"}

PATRONES = {
    "espiral": "espiral",
    "hilera": "hilera",
    "linea": "hilera",
    "línea": "hilera",
    "torre": "torre",
    "piramide": "piramide",
    "pirámide": "piramide",
    "arbol": "arbol",
    "árbol": "arbol",
    "castillo": "castillo",
    "ciudad": "ciudad",
}

PALABRAS_PATRON_CIRCULO = ["en circulo", "en círculo", "circulo de", "círculo de",
                           "en anillo", "en aro"]

DIRECTORIO_ESCENAS = Path("escenas_guardadas")
DIRECTORIO_ESCENAS.mkdir(exist_ok=True)


# ============================================================
# PARSER
# ============================================================

def parsear_comando_avanzado(texto, contexto=None):
    texto_lower = texto.lower().strip()
    texto_normalizado = texto_lower.replace("_", " ")

    cmd = {
        "accion": "desconocido", "tipo": "grafico",
        "solido": None, "patron": None, "cantidad": 1,
        "color": None, "tamaño": None, "radio": None, "altura": None,
        "nombre_archivo": None, "pregunta": None,
        "texto_original": texto,
    }

    palabras = set(re.findall(r"\w+", texto_lower))

    if palabras & VERBOS_CREAR:
        cmd["accion"] = "crear"
    elif palabras & VERBOS_BORRAR:
        cmd["accion"] = "borrar"
    elif palabras & VERBOS_LIMPIAR:
        cmd["accion"] = "limpiar"
    elif palabras & VERBOS_GUARDAR:
        cmd["accion"] = "guardar"; cmd["tipo"] = "sistema"
    elif palabras & VERBOS_CARGAR:
        cmd["accion"] = "cargar"; cmd["tipo"] = "sistema"
    elif palabras & VERBOS_ANIMAR:
        cmd["accion"] = "animar"; cmd["tipo"] = "sistema"
    elif palabras & VERBOS_PREGUNTAR:
        cmd["accion"] = "preguntar"; cmd["tipo"] = "teorema"
        cmd["pregunta"] = texto.strip()

    # Sólido / figura
    for alias, canonico in sorted(SOLIDOS_BASE.items(), key=lambda x: -len(x[0])):
        alias_norm = alias.replace("_", " ")
        if alias_norm in texto_normalizado:
            cmd["solido"] = canonico
            break

    if not cmd["solido"] and contexto and contexto.get("ultimo_solido"):
        if cmd["accion"] == "crear":
            cmd["solido"] = contexto["ultimo_solido"]

    for alias, patron in sorted(PATRONES.items(), key=lambda x: -len(x[0])):
        if alias in texto_lower:
            cmd["patron"] = patron
            break

    if "circulo" in texto_lower or "círculo" in texto_lower:
        tiene_patron = any(p in texto_lower for p in PALABRAS_PATRON_CIRCULO)
        if tiene_patron and cmd["solido"] not in ("circulo_plano", None):
            cmd["patron"] = "circulo"
        elif cmd["solido"] == "circulo_plano" and not tiene_patron:
            cmd["patron"] = None

    match = re.search(r"(\d+)\s+(cubos?|objetos?|sólidos?|solido?s?|"
                      r"piezas?|tetraedros?|octaedros?|esferas?|"
                      r"cilindros?|conos?|niveles?)", texto_lower)
    if match:
        cmd["cantidad"] = int(match.group(1))

    if not match and cmd["patron"]:
        defaults = {"circulo": 9, "espiral": 12, "hilera": 5, "torre": 5,
                    "piramide": 5, "arbol": 6, "castillo": 1, "ciudad": 20}
        cmd["cantidad"] = defaults.get(cmd["patron"], 1)

    for nombre, rgb in COLORES_9.items():
        if nombre in texto_lower:
            cmd["color"] = rgb
            break

    if not cmd["color"] and contexto and contexto.get("ultimo_color"):
        if cmd["accion"] == "crear":
            cmd["color"] = contexto["ultimo_color"]

    match = re.search(r"radio\s+(\d+)", texto_lower)
    if match:
        cmd["radio"] = int(match.group(1))

    match = re.search(r"altura\s+(\d+)", texto_lower)
    if match:
        cmd["altura"] = int(match.group(1))

    match = re.search(r"[\"']([\w\-\.]+)[\"']", texto)
    if match:
        cmd["nombre_archivo"] = match.group(1)

    if cmd["accion"] == "desconocido" and (cmd["solido"] or cmd["patron"]):
        cmd["accion"] = "crear"

    return cmd


# ============================================================
# GENERADORES
# ============================================================

def _escala_vertices(vertices, escala):
    escala = Fraction(escala)
    return [Vector3_9(v.x * escala, v.y * escala, v.z * escala) for v in vertices]


def _trasladar_vertices(vertices, dx, dy, dz):
    return [
        Vector3_9(v.x + Fraction(int(dx)), v.y + Fraction(int(dy)),
                  v.z + Fraction(int(dz)))
        for v in vertices
    ]


def _generar_vertices(solido):
    if solido in SOLIDOS_EXTRA:
        return generar_vertices_extra(solido)
    if solido in SOLIDOS_PLANOS:
        return generar_vertices_plano(solido)
    raise ValueError(f"Sólido desconocido: '{solido}'.")


def _generar_aristas(solido):
    if solido in SOLIDOS_EXTRA:
        return generar_aristas_extra(solido)
    if solido in SOLIDOS_PLANOS:
        return generar_aristas_plano(solido)
    raise ValueError(f"Sólido desconocido: '{solido}'.")


def _generar_caras(solido, vertices=None):
    return []


def _crear_objeto(solido, color, vertices=None, nombre=None):
    if vertices is None:
        vertices = _generar_vertices(solido)
    aristas = _generar_aristas(solido)
    return Objeto9(
        nombre=nombre or solido,
        vertices=vertices,
        aristas=aristas,
        caras=_generar_caras(solido),
        color=color,
    )


def generar_circulo(escena, solido, cantidad, radio, color):
    radio = Fraction(radio)
    escala_objeto = Fraction(radio) / (cantidad * 3) if cantidad > 0 else Fraction(1)
    for i in range(cantidad):
        ang = (i * 324) // cantidad
        ang_rad = 2 * math.pi * ang / 324
        dx = radio * math.cos(ang_rad)
        dy = radio * math.sin(ang_rad)
        vertices = _escala_vertices(_generar_vertices(solido), escala_objeto)
        vertices = _trasladar_vertices(vertices, dx, dy, 0)
        escena.agregar(_crear_objeto(solido, color, vertices,
                                     nombre=f"{solido}_circ_{i}"))
    return f"Generé un círculo de {cantidad} {solido} con radio {radio}."


def generar_espiral(escena, solido, cantidad, color):
    for i in range(cantidad):
        factor = float(PHI9) ** i
        radio = 50 * factor
        ang_rad = 2 * math.pi * (i * 36) / 324
        dx = radio * math.cos(ang_rad)
        dy = radio * math.sin(ang_rad)
        dz = i * 20
        vertices = _trasladar_vertices(_generar_vertices(solido), dx, dy, dz)
        escena.agregar(_crear_objeto(solido, color, vertices,
                                     nombre=f"{solido}_spiral_{i}"))
    return f"Generé una espiral φ₉ de {cantidad} {solido}."


def generar_hilera(escena, solido, cantidad, color):
    for i in range(cantidad):
        vertices = _trasladar_vertices(_generar_vertices(solido), i * 30, 0, 0)
        escena.agregar(_crear_objeto(solido, color, vertices,
                                     nombre=f"{solido}_line_{i}"))
    return f"Generé una hilera de {cantidad} {solido}."


def generar_torre(escena, solido, cantidad, color):
    for i in range(cantidad):
        vertices = _trasladar_vertices(_generar_vertices(solido), 0, 0, i * 30)
        escena.agregar(_crear_objeto(solido, color, vertices,
                                     nombre=f"{solido}_tower_{i}"))
    return f"Generé una torre de {cantidad} {solido}."


def generar_piramide(escena, solido, base, color):
    for nivel in range(base):
        cant_nivel = base - nivel
        radio = 50 * (nivel + 1)
        z = nivel * 30
        for i in range(cant_nivel):
            ang_rad = 2 * math.pi * i / max(cant_nivel, 1)
            dx = radio * math.cos(ang_rad)
            dy = radio * math.sin(ang_rad)
            vertices = _trasladar_vertices(_generar_vertices(solido), dx, dy, z)
            escena.agregar(_crear_objeto(solido, color, vertices,
                                         nombre=f"{solido}_pyr_{nivel}_{i}"))
    return f"Generé una pirámide de {base} niveles."


def generar_arbol(escena, solido, altura, color):
    for nivel in range(altura):
        vertices = _trasladar_vertices(_generar_vertices(solido), 0, 0, nivel * 30)
        escena.agregar(_crear_objeto(solido, color, vertices,
                                     nombre=f"{solido}_trunk_{nivel}"))
    for nivel in range(altura // 2, altura):
        for ang in [0, 90, 180, 270]:
            ang_rad = 2 * math.pi * ang / 324
            dx = 30 * math.cos(ang_rad)
            dy = 30 * math.sin(ang_rad)
            vertices = _trasladar_vertices(_generar_vertices(solido), dx, dy, nivel * 30)
            escena.agregar(_crear_objeto(solido, color, vertices,
                                         nombre=f"{solido}_branch_{nivel}_{ang}"))
    return f"Generé un árbol de altura {altura}."


def generar_castillo(escena, solido, tamano, color):
    for i in range(-2, 3):
        for j in range(-2, 3):
            if abs(i) == 2 or abs(j) == 2:
                vertices = _trasladar_vertices(_generar_vertices(solido), i * 60, j * 60, 0)
                escena.agregar(_crear_objeto(solido, color, vertices,
                                             nombre=f"{solido}_mur_{i}_{j}"))
    for i, j in [(-2, -2), (-2, 2), (2, -2), (2, 2)]:
        for k in range(3):
            vertices = _trasladar_vertices(_generar_vertices(solido), i * 60, j * 60, k * 40)
            escena.agregar(_crear_objeto(solido, color, vertices,
                                         nombre=f"{solido}_torre_{i}_{j}_{k}"))
    return "Generé un castillo."


def generar_ciudad(escena, solido, cantidad, color):
    import random
    random.seed(42)
    for i in range(cantidad):
        x = random.randint(-300, 300)
        y = random.randint(-300, 300)
        altura = random.randint(1, 5)
        for k in range(altura):
            vertices = _trasladar_vertices(_generar_vertices(solido), x, y, k * 30)
            escena.agregar(_crear_objeto(solido, color, vertices,
                                         nombre=f"{solido}_edif_{i}_{k}"))
    return f"Generé una ciudad de {cantidad} edificios."


# ============================================================
# EJECUTOR
# ============================================================

def ejecutar_comando_avanzado(cmd, escena, contexto):
    accion = cmd["accion"]

    if accion == "limpiar":
        escena.objetos.clear()
        return "Escena limpiada."

    if accion == "borrar":
        if not escena.objetos:
            return "No hay objetos."
        eliminado = escena.objetos.pop()
        return f"Eliminé **{eliminado.nombre}**."

    if accion == "guardar":
        nombre = cmd["nombre_archivo"] or f"escena_{int(time.time())}"
        if not nombre.endswith(".json"):
            nombre += ".json"
        ruta = DIRECTORIO_ESCENAS / nombre
        try:
            datos = []
            for obj in escena.objetos:
                datos.append({
                    "nombre": obj.nombre, "color": list(obj.color),
                    "vertices": [[str(v.x), str(v.y), str(v.z)] for v in obj.vertices],
                    "aristas": list(obj.aristas), "caras": list(obj.caras),
                })
            ruta.write_text(json.dumps(datos, indent=2, ensure_ascii=False),
                            encoding="utf-8")
            return f"Guardé en `{nombre}`."
        except Exception as e:
            return f"Error: {e}"

    if accion == "cargar":
        nombre = cmd["nombre_archivo"]
        if not nombre:
            return "Especifica archivo."
        if not nombre.endswith(".json"):
            nombre += ".json"
        ruta = DIRECTORIO_ESCENAS / nombre
        if not ruta.exists():
            return f"No encontré `{nombre}`."
        try:
            datos = json.loads(ruta.read_text(encoding="utf-8"))
            escena.objetos.clear()
            for d in datos:
                vertices = [Vector3_9(Fraction(v[0]), Fraction(v[1]), Fraction(v[2]))
                            for v in d["vertices"]]
                obj = Objeto9(nombre=d["nombre"], vertices=vertices,
                              aristas=[tuple(a) for a in d["aristas"]],
                              caras=[tuple(c) for c in d["caras"]],
                              color=tuple(d["color"]))
                escena.agregar(obj)
            return f"Cargué `{nombre}`."
        except Exception as e:
            return f"Error: {e}"

    if accion == "animar":
        st.session_state.asistente_animar = True
        return "Animación activada."

    if accion == "preguntar":
        return _responder_pregunta(cmd["pregunta"])

    if accion == "crear":
        solido = cmd["solido"] or "cubo"
        color = cmd["color"] or (8, 8, 8)
        patron = cmd["patron"]
        cantidad = cmd["cantidad"]
        radio = cmd["radio"] or 30
        altura = cmd["altura"] or cantidad

        contexto["ultimo_solido"] = solido
        contexto["ultimo_color"] = color

        if patron == "circulo":
            return generar_circulo(escena, solido, cantidad, radio, color)
        if patron == "espiral":
            return generar_espiral(escena, solido, cantidad, color)
        if patron == "hilera":
            return generar_hilera(escena, solido, cantidad, color)
        if patron == "torre":
            return generar_torre(escena, solido, cantidad, color)
        if patron == "piramide":
            return generar_piramide(escena, solido, cantidad, color)
        if patron == "arbol":
            return generar_arbol(escena, solido, altura, color)
        if patron == "castillo":
            return generar_castillo(escena, solido, cantidad, color)
        if patron == "ciudad":
            return generar_ciudad(escena, solido, cantidad, color)

        try:
            obj = _crear_objeto(solido, color, nombre=f"{solido}_single")
            escena.agregar(obj)
            return f"Creé un **{solido}** de color **{_nombre_color(color)}**."
        except Exception as e:
            return f"Error al crear {solido}: {e}"

    return "No entendí. Prueba: 'dibuja un cubo rojo'."


def _nombre_color(rgb):
    for nombre, valor in COLORES_9.items():
        if valor == rgb:
            return nombre
    return str(rgb)


def _responder_pregunta(pregunta):
    if not TIENE_MOTOR_IA:
        return "Motor IA no disponible."
    pregunta_lower = pregunta.lower()
    mejor_match = None
    mejor_score = 0
    for nombre, info in TEOREMAS_AVANZADOS.items():
        texto = (info.get("nombre", "") + " " + info.get("categoria", "")).lower()
        score = len(set(re.findall(r"\w+", texto)) & set(re.findall(r"\w+", pregunta_lower)))
        if score > mejor_score:
            mejor_score = score
            mejor_match = (nombre, info)
    if mejor_match and mejor_score > 0:
        nombre, info = mejor_match
        ok, lhs, rhs, pasos = verificar_teorema_avanzado(nombre)
        resp = f"**{info['nombre']}**\n\n- LHS: `{lhs}`\n- RHS: `{rhs}`\n"
        resp += f"- Verificado: {'✅' if ok else '❌'}\n"
        if pasos:
            resp += "\n**Pasos:**\n"
            for p in pasos:
                resp += f"- {p}\n"
        return resp
    return "No encontré un teorema relacionado."


# ============================================================
# CAPA DE PROYECCIÓN canon (324°) → pantalla (360°)
# ============================================================
# Factor 10/9. Unidireccional. NO toca el canon. Solo proyecta al
# espacio de Plotly.
# ============================================================

FACTOR_PANTALLA = 10 / 9


def canon_a_pantalla(vertice_canonico):
    """Proyecta un vértice del canon al espacio de pantalla (factor 10/9)."""
    if hasattr(vertice_canonico, "x"):
        x_c = float(vertice_canonico.x)
        y_c = float(vertice_canonico.y)
        z_c = float(vertice_canonico.z)
    else:
        x_c = float(vertice_canonico[0])
        y_c = float(vertice_canonico[1])
        z_c = float(vertice_canonico[2])
    return (x_c * FACTOR_PANTALLA, y_c * FACTOR_PANTALLA, z_c * FACTOR_PANTALLA)


# ============================================================
# RENDER
# ============================================================

def render(tema_actual):
    st.header("🎨 Asistente IA de Dibujo y Creación 3D")
    st.caption("Sólidos 3D + figuras planas 2D. Proyección canon → pantalla: ×10/9.")

    if "asistente_escena" not in st.session_state:
        st.session_state.asistente_escena = Escena9()
    if "asistente_historial" not in st.session_state:
        st.session_state.asistente_historial = []
    if "asistente_contexto" not in st.session_state:
        st.session_state.asistente_contexto = {"ultimo_solido": None, "ultimo_color": None}
    if "asistente_animar" not in st.session_state:
        st.session_state.asistente_animar = False

    escena = st.session_state.asistente_escena
    contexto = st.session_state.asistente_contexto

    col_izq, col_der = st.columns([1, 2])

    with col_izq:
        st.subheader("💬 Pídele al asistente")
        tab_chat, tab_rapido, tab_sistema = st.tabs(["💬 Chat", "⚡ Rápido", "⚙️ Sistema"])

        with tab_chat:
            texto = st.text_area("¿Qué quieres dibujar?",
                                 placeholder="Ej: dibuja un cubo rojo",
                                 height=100, key="asistente_texto")
            col_a, col_b = st.columns(2)
            with col_a:
                enviar = st.button("🚀 Enviar", use_container_width=True, key="a_enviar")
            with col_b:
                limpiar = st.button("🧹 Limpiar escena", use_container_width=True, key="a_limpiar")

            if TIENE_VOZ and hasattr(st, "audio_input"):
                st.markdown("---")
                st.caption("🎙️ Voz")
                audio = st.audio_input("Presiona para hablar", key="a_audio")
                if audio is not None:
                    try:
                        texto = transcribir_audio(audio.read())
                        st.success(f"Escuché: _{texto}_")
                        enviar = True
                    except Exception as e:
                        st.error(f"Error: {e}")

            if limpiar:
                escena.objetos.clear()
                st.session_state.asistente_historial.append(("usuario", "Limpiar"))
                st.session_state.asistente_historial.append(("ia", "Escena limpiada."))
                st.rerun()

            if enviar and texto and texto.strip():
                cmd = parsear_comando_avanzado(texto.strip(), contexto)
                resp = ejecutar_comando_avanzado(cmd, escena, contexto)
                st.session_state.asistente_historial.append(("usuario", texto.strip()))
                st.session_state.asistente_historial.append(("ia", resp))
                st.rerun()

        with tab_rapido:
            st.markdown("**🔷 Sólidos 3D**")
            cols = st.columns(3)
            solidos_3d = ["cubo", "tetraedro", "octaedro", "dodecaedro", "icosaedro",
                          "prisma hexagonal", "piramide", "cilindro", "cono"]
            colores = ["rojo", "azul", "verde", "amarillo", "violeta", "cian"]
            for i, s in enumerate(solidos_3d):
                with cols[i % 3]:
                    if st.button(f"🔷 {s}", key=f"q3d_{s}", use_container_width=True):
                        texto = f"dibuja un {s} {colores[i % len(colores)]}"
                        cmd = parsear_comando_avanzado(texto, contexto)
                        resp = ejecutar_comando_avanzado(cmd, escena, contexto)
                        st.session_state.asistente_historial.append(("usuario", texto))
                        st.session_state.asistente_historial.append(("ia", resp))
                        st.rerun()

            st.markdown("---")
            st.markdown("**⚪ Figuras planas 2D**")
            cols_2d = st.columns(3)
            figuras_2d = ["cuadrado", "rectangulo", "triangulo",
                          "pentagono", "hexagono", "octogono",
                          "circulo", "elipse", "estrella"]
            for i, f in enumerate(figuras_2d):
                with cols_2d[i % 3]:
                    if st.button(f"⚪ {f}", key=f"q2d_{f}", use_container_width=True):
                        texto = f"dibuja un {f} {colores[i % len(colores)]}"
                        cmd = parsear_comando_avanzado(texto, contexto)
                        resp = ejecutar_comando_avanzado(cmd, escena, contexto)
                        st.session_state.asistente_historial.append(("usuario", texto))
                        st.session_state.asistente_historial.append(("ia", resp))
                        st.rerun()

            st.markdown("---")
            st.markdown("**🌀 Patrones**")
            cols2 = st.columns(3)
            patrones = [
                ("🔵 Círculo 9", "genera 9 cubos en circulo"),
                ("🌀 Espiral 12", "crea una espiral de 12 tetraedros"),
                ("🔺 Pirámide 5", "haz una piramide de 5 niveles"),
                ("🗼 Torre 8", "construye una torre de 8 octaedros"),
                ("🌳 Árbol 6", "genera un arbol de altura 6"),
                ("🏰 Castillo", "crea un castillo"),
            ]
            for i, (label, cmd_texto) in enumerate(patrones):
                with cols2[i % 3]:
                    if st.button(label, key=f"qp_{i}", use_container_width=True):
                        cmd = parsear_comando_avanzado(cmd_texto, contexto)
                        resp = ejecutar_comando_avanzado(cmd, escena, contexto)
                        st.session_state.asistente_historial.append(("usuario", cmd_texto))
                        st.session_state.asistente_historial.append(("ia", resp))
                        st.rerun()

        with tab_sistema:
            st.markdown("**💾 Guardar/Cargar**")
            nombre_archivo = st.text_input("Nombre:", value="mi_escena", key="a_nombre")
            col1, col2 = st.columns(2)
            with col1:
                if st.button("💾 Guardar", use_container_width=True, key="a_guardar"):
                    resp = ejecutar_comando_avanzado(
                        {"accion": "guardar", "tipo": "sistema",
                         "nombre_archivo": nombre_archivo, "texto_original": ""},
                        escena, contexto)
                    st.success(resp)
            with col2:
                if st.button("📂 Cargar", use_container_width=True, key="a_cargar"):
                    resp = ejecutar_comando_avanzado(
                        {"accion": "cargar", "tipo": "sistema",
                         "nombre_archivo": nombre_archivo, "texto_original": ""},
                        escena, contexto)
                    st.success(resp)
                    st.rerun()

            st.markdown("---")
            st.markdown("**🗑️ Historial**")
            if st.button("🗑️ Limpiar historial", use_container_width=True, key="a_hist"):
                st.session_state.asistente_historial = []
                st.success("Historial limpiado.")
                st.rerun()

        st.markdown("---")
        col_h1, col_h2 = st.columns([3, 1])
        with col_h1:
            st.subheader("📜 Historial")
        with col_h2:
            if st.button("🗑️ Vaciar", key="a_vaciar", use_container_width=True):
                st.session_state.asistente_historial = []
                st.rerun()

        if not st.session_state.asistente_historial:
            st.caption("Sin mensajes.")
        else:
            for autor, msg in st.session_state.asistente_historial[-15:]:
                if autor == "usuario":
                    st.markdown(f"**🧑 Tú:** {msg}")
                else:
                    st.markdown(f"**🎨 Asistente:** {msg}")

    with col_der:
        st.subheader("🎨 Vista 3D (canon → pantalla ×10/9)")
        if not escena.objetos:
            st.info("📭 Sin objetos.")
        else:
            try:
                renderizado = escena.renderizar()
                fig = _crear_figura_plotly(renderizado)
                st.plotly_chart(fig, use_container_width=True,
                                key=f"a_plotly_{len(escena.objetos)}")
            except Exception as e:
                st.error(f"Error: {e}")
            st.caption(f"**Escena:** {len(escena.objetos)} objeto(s) · factor ×10/9")


# ============================================================
# PLOTLY
# ============================================================

def _crear_figura_plotly(objetos_renderizados):
    fig = go.Figure()
    if not objetos_renderizados:
        fig.update_layout(height=600)
        return fig

    for obj in objetos_renderizados:
        vertices_canon = obj["vertices"]
        aristas = obj["aristas"]
        color_hex = obj["color"]

        # ─── Capa de proyección canon → pantalla ───
        vertices_pantalla = [canon_a_pantalla(v) for v in vertices_canon]
        xs = [x for x, y, z in vertices_pantalla]
        ys = [y for x, y, z in vertices_pantalla]
        zs = [z for x, y, z in vertices_pantalla]

        fig.add_trace(go.Scatter3d(
            x=xs, y=ys, z=zs, mode="markers",
            marker=dict(size=4, color=color_hex),
            showlegend=False, hoverinfo="skip",
        ))

        for arista in aristas:
            i, j = arista[0], arista[1]
            if i < len(xs) and j < len(xs):
                fig.add_trace(go.Scatter3d(
                    x=[xs[i], xs[j]], y=[ys[i], ys[j]], z=[zs[i], zs[j]],
                    mode="lines", line=dict(color=color_hex, width=3),
                    showlegend=False, hoverinfo="skip",
                ))

    fig.update_layout(
        scene=dict(
            xaxis_title="X (canon → pantalla)",
            yaxis_title="Y (canon → pantalla)",
            zaxis_title="Z (canon → pantalla)",
            aspectmode="cube",
            bgcolor="#0a0a15",
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e0e0e0"),
        height=600,
        margin=dict(l=0, r=0, b=0, t=0),
        showlegend=False,
    )
    return fig


__all__ = [
    "render", "parsear_comando_avanzado",
    "ejecutar_comando_avanzado", "canon_a_pantalla", "FACTOR_PANTALLA",
]