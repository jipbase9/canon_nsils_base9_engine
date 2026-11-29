# -*- coding: utf-8 -*-
"""
Asistente IA de Dibujo — Integrado en Suite NSils y Suite Geometría 3D.
Versión 4.0 — Detección automática de modo (NSils / Geometría).

Características:
    - Comandos compuestos ("crea X y Y")
    - Referencias contextuales ("hazlo más grande")
    - Consultas al estado y al canon
    - Undo/Redo con comandos reversibles
    - Transformaciones
    - Filtros por color/tipo
    - Voz (STT + TTS) opcional
    - Razonamiento con teoremas (Fase 11)
    - VISTA 3D EN VIVO
    - AUTO-DETECCIÓN: si la escena tiene agregar_primitiva → modo geometría
"""
import re
import math
from fractions import Fraction

import streamlit as st
import plotly.graph_objects as go

from base9.colores import COLORES_9, rgb9_a_hex
from base9.constantes import PHI9, PI9, T9, THETA9, U9


# ============================================================
# VOZ (OPCIONAL)
# ============================================================
try:
    from motor_base9_ia.interfaz.voz import (
        transcribir_audio,
        generar_audio,
        limpiar_texto_para_tts,
        VOCES_DISPONIBLES,
    )
    TIENE_VOZ = True
except ImportError:
    TIENE_VOZ = False
    VOCES_DISPONIBLES = {}


# ============================================================
# RAZONAMIENTO CON TEOREMAS (OPCIONAL)
# ============================================================
try:
    from motor_base9_ia.interfaz.consultas import (
        responder_consulta,
        explicar_patron,
        sugerir_para_dibujo,
        estadisticas_motor,
        TIENE_MOTOR_IA,
    )
except ImportError:
    TIENE_MOTOR_IA = False

    def responder_consulta(p):
        return "⚠️ Motor IA no disponible."

    def explicar_patron(p):
        return "⚠️ Motor IA no disponible."

    def sugerir_para_dibujo(t):
        return []

    def estadisticas_motor():
        return {"disponible": False}


# ============================================================
# ALIAS DE SÓLIDOS NSILS (modo canon)
# ============================================================
SOLIDOS_ALIAS_NSILS = {
    "tetraedro": "eneatetraedro", "tetra": "eneatetraedro",
    "cubo": "eneatacubo", "hexaedro": "eneatacubo",
    "octaedro": "eneataoctaedro", "octa": "eneataoctaedro",
    "dodecaedro": "eneatadodecaedro", "dodeca": "eneatadodecaedro",
    "icosaedro": "eneataicosaedro", "ico": "eneataicosaedro",
}

# ============================================================
# ALIAS DE PRIMITIVAS (modo geometría 3D)
# ============================================================
SOLIDOS_ALIAS_GEO = {
    # Platónicos
    "tetraedro": "tetraedro", "tetra": "tetraedro",
    "cubo": "cubo", "hexaedro": "cubo", "caja": "cubo",
    "octaedro": "octaedro", "octa": "octaedro",
    "dodecaedro": "dodecaedro", "dodeca": "dodecaedro",
    "icosaedro": "icosaedro", "ico": "icosaedro",
    # Revolución
    "esfera": "esfera", "bola": "esfera", "globo": "esfera",
    "cilindro": "cilindro", "tubo": "cilindro",
    "cono": "cono",
    "toro": "toro", "donut": "toro", "dona": "toro", "anillo": "toro",
    "casquete": "casquete",
    # Prismas
    "prisma": "prisma", "poligono": "prisma",
    "piramide": "piramide", "pirámide": "piramide",
    "tronco_cono": "tronco_cono", "tronco_cono": "tronco_cono",
    "tronco_piramide": "tronco_piramide",
    "antiprisma": "antiprisma",
    # Avanzadas
    "toroide_nudo": "toroide_nudo", "nudo": "toroide_nudo",
    "helice": "helice", "hélice": "helice", "espiral": "helice",
    "moebius": "moebius", "möbius": "moebius", "cinta": "moebius",
    "klein": "klein", "botella": "klein",
}


# ============================================================
# CONSTANTES DE PARSEO
# ============================================================
VERBOS_CREAR = {"dibuja", "dibujar", "crea", "crear", "haz", "hacer",
                "genera", "generar", "muestra", "mostrar",
                "agrega", "agregar", "añade", "añadir",
                "construye", "construir", "forma", "formar"}
VERBOS_BORRAR = {"borra", "borrar", "elimina", "eliminar", "quita", "quitar"}
VERBOS_LIMPIAR = {"limpia", "limpiar", "reset", "resetea", "vacía", "vaciar"}
VERBOS_TRANSFORMAR = {"rota", "rotar", "escala", "escalar", "mueve", "mover",
                      "sube", "subir", "baja", "bajar", "centra", "centrar",
                      "agranda", "agrandar", "reduce", "reducir"}
VERBOS_UNDO = {"deshaz", "deshacer", "undo", "atrás", "atras"}
VERBOS_REDO = {"rehaz", "rehacer", "redo", "adelante"}
VERBOS_CONSULTA = {"cuántos", "cuanto", "cuántas", "cuantas",
                   "qué", "que", "lista", "listar", "muestra",
                   "posición", "posicion"}

PATRONES = {
    "circulo": "circulo", "círculo": "circulo",
    "espiral": "espiral",
    "hilera": "hilera", "linea": "hilera", "línea": "hilera",
    "torre": "torre",
    "piramide": "piramide", "pirámide": "piramide",
    "arbol": "arbol", "árbol": "arbol",
    "castillo": "castillo",
    "ciudad": "ciudad",
}


# ============================================================
# DETECCIÓN DE MODO
# ============================================================

def _es_modo_geometria(escena) -> bool:
    """Detecta si la escena acepta primitivas profesionales."""
    return hasattr(escena, "agregar_primitiva") and callable(escena.agregar_primitiva)


def _obtener_alias(escena) -> dict:
    """Devuelve el diccionario de alias según el modo."""
    if _es_modo_geometria(escena):
        return SOLIDOS_ALIAS_GEO
    return SOLIDOS_ALIAS_NSILS


# ============================================================
# COMANDOS REVERSIBLES
# ============================================================
class ComandoBase:
    def aplicar(self, escena):
        raise NotImplementedError

    def deshacer(self, escena):
        raise NotImplementedError

    def descripcion(self):
        return "Comando"


class ComandoCrearObjeto(ComandoBase):
    def __init__(self, solido, color, x=0, y=0, z=0, modo="nsils"):
        self.solido = solido
        self.color = color
        self.x = x
        self.y = y
        self.z = z
        self.modo = modo
        self.objeto_id = None

    def aplicar(self, escena):
        pos = (
            Fraction(int(self.x * 100), 100),
            Fraction(int(self.y * 100), 100),
            Fraction(int(self.z * 100), 100),
        )

        if self.modo == "geometria":
            obj = escena.agregar_primitiva(
                self.solido,
                posicion=pos,
                escala=Fraction(1),
                color_rgb9=self.color,
            )
        else:
            obj = escena.agregar_objeto(
                self.solido,
                posicion=pos,
                escala=Fraction(1, 100),
                color_rgb9=self.color,
            )
        self.objeto_id = obj.id
        return obj

    def deshacer(self, escena):
        if self.objeto_id:
            escena.eliminar_objeto(self.objeto_id)

    def descripcion(self):
        return f"Crear {self.solido}"


class ComandoEliminarObjeto(ComandoBase):
    def __init__(self, obj_id):
        self.obj_id = obj_id
        self.snapshot = None

    def aplicar(self, escena):
        obj = escena.obtener_objeto(self.obj_id)
        if obj is None:
            return None
        self.snapshot = {
            "id": obj.id,
            "solido_nombre": obj.solido_nombre,
            "posicion": (obj.posicion.x, obj.posicion.y, obj.posicion.z),
            "escala": obj.escala,
            "color_rgb9": obj.color_rgb9,
            "es_primitiva": getattr(obj, "_es_primitiva", False),
            "vertices_primitiva": getattr(obj, "_vertices_primitiva", None),
            "caras_primitiva": getattr(obj, "_caras_primitiva", None),
            "nombre_primitiva": getattr(obj, "_nombre_primitiva", None),
            "params_primitiva": getattr(obj, "_params_primitiva", None),
        }
        escena.eliminar_objeto(self.obj_id)
        return obj

    def deshacer(self, escena):
        if self.snapshot is None:
            return
        s = self.snapshot
        if s["es_primitiva"] and hasattr(escena, "agregar_primitiva"):
            obj = escena.agregar_primitiva(
                s["nombre_primitiva"],
                posicion=s["posicion"],
                escala=s["escala"],
                color_rgb9=s["color_rgb9"],
                **(s["params_primitiva"] or {}),
            )
        else:
            obj = escena.agregar_objeto(s["solido_nombre"])
            obj.posicion = type(obj.posicion)(
                s["posicion"][0], s["posicion"][1], s["posicion"][2]
            )
            obj.escala = s["escala"]
            obj.color_rgb9 = s["color_rgb9"]
        obj.id = s["id"]

    def descripcion(self):
        return f"Eliminar {self.obj_id}"


class ComandoCambiarEscala(ComandoBase):
    def __init__(self, obj_id, escala_nueva):
        self.obj_id = obj_id
        self.escala_nueva = escala_nueva
        self.escala_anterior = None

    def aplicar(self, escena):
        obj = escena.obtener_objeto(self.obj_id)
        if obj is None:
            return
        self.escala_anterior = obj.escala
        obj.escala = self.escala_nueva

    def deshacer(self, escena):
        obj = escena.obtener_objeto(self.obj_id)
        if obj is not None and self.escala_anterior is not None:
            obj.escala = self.escala_anterior

    def descripcion(self):
        return f"Cambiar escala"


class ComandoMoverObjeto(ComandoBase):
    def __init__(self, obj_id, dx, dy, dz):
        self.obj_id = obj_id
        self.dx = dx
        self.dy = dy
        self.dz = dz

    def aplicar(self, escena):
        obj = escena.obtener_objeto(self.obj_id)
        if obj is None:
            return
        V = type(obj.posicion)
        obj.posicion = V(
            obj.posicion.x + Fraction(int(self.dx * 100), 100),
            obj.posicion.y + Fraction(int(self.dy * 100), 100),
            obj.posicion.z + Fraction(int(self.dz * 100), 100),
        )

    def deshacer(self, escena):
        obj = escena.obtener_objeto(self.obj_id)
        if obj is None:
            return
        V = type(obj.posicion)
        obj.posicion = V(
            obj.posicion.x - Fraction(int(self.dx * 100), 100),
            obj.posicion.y - Fraction(int(self.dy * 100), 100),
            obj.posicion.z - Fraction(int(self.dz * 100), 100),
        )

    def descripcion(self):
        return f"Mover"


class ComandoLimpiarEscena(ComandoBase):
    def __init__(self):
        self.snapshots = []

    def aplicar(self, escena):
        self.snapshots = []
        for obj in escena.listar_objetos():
            self.snapshots.append({
                "id": obj.id,
                "solido_nombre": obj.solido_nombre,
                "posicion": (obj.posicion.x, obj.posicion.y, obj.posicion.z),
                "escala": obj.escala,
                "color_rgb9": obj.color_rgb9,
                "es_primitiva": getattr(obj, "_es_primitiva", False),
                "nombre_primitiva": getattr(obj, "_nombre_primitiva", None),
                "params_primitiva": getattr(obj, "_params_primitiva", None),
            })
        for obj in list(escena.listar_objetos()):
            escena.eliminar_objeto(obj.id)

    def deshacer(self, escena):
        for s in self.snapshots:
            if s["es_primitiva"] and hasattr(escena, "agregar_primitiva"):
                obj = escena.agregar_primitiva(
                    s["nombre_primitiva"],
                    posicion=s["posicion"],
                    escala=s["escala"],
                    color_rgb9=s["color_rgb9"],
                    **(s["params_primitiva"] or {}),
                )
            else:
                obj = escena.agregar_objeto(s["solido_nombre"])
                V = type(obj.posicion)
                obj.posicion = V(*s["posicion"])
                obj.escala = s["escala"]
                obj.color_rgb9 = s["color_rgb9"]
            obj.id = s["id"]

    def descripcion(self):
        return "Limpiar escena"


class HistorialComandos:
    def __init__(self):
        self.comandos = []
        self.posicion = -1

    def ejecutar(self, comando, escena):
        self.comandos = self.comandos[:self.posicion + 1]
        comando.aplicar(escena)
        self.comandos.append(comando)
        self.posicion = len(self.comandos) - 1
        return comando

    def undo(self, escena):
        if self.posicion < 0:
            return None
        cmd = self.comandos[self.posicion]
        cmd.deshacer(escena)
        self.posicion -= 1
        return cmd

    def redo(self, escena):
        if self.posicion >= len(self.comandos) - 1:
            return None
        self.posicion += 1
        cmd = self.comandos[self.posicion]
        cmd.aplicar(escena)
        return cmd


# ============================================================
# PARSER
# ============================================================
def parsear_comando(texto, contexto=None, modo="nsils"):
    texto_lower = texto.lower().strip()
    cmd = {
        "accion": "desconocido",
        "compuestos": [],
        "solido": None,
        "patron": None,
        "cantidad": 1,
        "color": None,
        "radio": None,
        "altura": None,
        "transformacion": None,
        "delta": None,
        "consulta_texto": None,
        "referencia": "ultimo",
        "filtro_color": None,
        "filtro_tipo": None,
        "texto_original": texto,
    }

    alias = SOLIDOS_ALIAS_GEO if modo == "geometria" else SOLIDOS_ALIAS_NSILS
    palabras = set(re.findall(r"\w+", texto_lower))

    # UNDO / REDO
    if palabras & VERBOS_UNDO:
        cmd["accion"] = "undo"
        return cmd
    if palabras & VERBOS_REDO:
        cmd["accion"] = "redo"
        return cmd

    # CONSULTAS AL CANON
    if texto.strip().startswith("¿") or any(
        p in texto_lower for p in [
            "cuánto es", "cuanto es", "qué es", "que es",
            "verifica", "demuestra", "prueba",
            "explícame", "explicame", "explica",
            "por qué", "por que",
        ]
    ):
        cmd["accion"] = "consultar_canon"
        cmd["consulta_texto"] = texto.strip()
        return cmd

    # CONSULTAS AL ESTADO
    if texto.strip().startswith("¿") or palabras & VERBOS_CONSULTA:
        if any(p in texto_lower for p in ["cuántos", "cuanto", "cuantas", "cuántas"]):
            cmd["accion"] = "consultar_cantidad"
            return cmd
        if any(p in texto_lower for p in ["colores", "qué colores"]):
            cmd["accion"] = "consultar_colores"
            return cmd
        if any(p in texto_lower for p in ["lista", "listar"]):
            cmd["accion"] = "consultar_lista"
            return cmd
        if any(p in texto_lower for p in ["posición", "posicion"]):
            cmd["accion"] = "consultar_posicion"
            return cmd

    # FILTROS
    if "todos los" in texto_lower or "todas las" in texto_lower:
        cmd["referencia"] = "todos"
        for nombre, rgb in COLORES_9.items():
            if nombre in texto_lower:
                cmd["filtro_color"] = rgb
                break
        for alias_n, canonico in alias.items():
            if alias_n in texto_lower:
                cmd["filtro_tipo"] = canonico
                break

    # REFERENCIAS
    if any(p in texto_lower for p in ["lo", "la", "eso", "él", "ella",
                                       "último", "ultimo"]):
        cmd["referencia"] = "ultimo"

    # TRANSFORMACIONES
    if palabras & VERBOS_TRANSFORMAR:
        cmd["accion"] = "transformar"

        if any(p in texto_lower for p in ["arriba", "sube", "subir"]):
            cmd["transformacion"] = "mover"
            cmd["delta"] = (0, 0, 5 if modo == "geometria" else 50)
        elif any(p in texto_lower for p in ["abajo", "baja", "bajar"]):
            cmd["transformacion"] = "mover"
            cmd["delta"] = (0, 0, -5 if modo == "geometria" else -50)
        elif "derecha" in texto_lower:
            cmd["transformacion"] = "mover"
            cmd["delta"] = (5 if modo == "geometria" else 50, 0, 0)
        elif "izquierda" in texto_lower:
            cmd["transformacion"] = "mover"
            cmd["delta"] = (-5 if modo == "geometria" else -50, 0, 0)
        elif any(p in texto_lower for p in ["más grande", "mas grande",
                                             "agranda", "agrandar"]):
            cmd["transformacion"] = "escala"
            cmd["delta"] = 2.0
        elif any(p in texto_lower for p in ["más chico", "mas chico",
                                             "reduce", "reducir"]):
            cmd["transformacion"] = "escala"
            cmd["delta"] = 0.5
        elif any(p in texto_lower for p in ["centra", "centrar"]):
            cmd["transformacion"] = "centrar"

        return cmd

    # COMPUESTOS
    if " y " in texto_lower or "," in texto_lower:
        partes = re.split(r"\s+y\s+|,\s*", texto_lower)
        partes = [p.strip() for p in partes if p.strip()]
        if len(partes) > 1:
            for parte in partes:
                subcmd = parsear_comando(parte, contexto, modo)
                if subcmd["accion"] != "desconocido":
                    cmd["compuestos"].append(subcmd)
            if cmd["compuestos"]:
                cmd["accion"] = "compuesto"
                return cmd

    # ACCIÓN SIMPLE
    if palabras & VERBOS_CREAR:
        cmd["accion"] = "crear"
    elif palabras & VERBOS_BORRAR:
        cmd["accion"] = "borrar"
    elif palabras & VERBOS_LIMPIAR:
        cmd["accion"] = "limpiar"

    # Detectar sólido
    for alias_n, canonico in alias.items():
        if alias_n in texto_lower:
            cmd["solido"] = canonico
            break

    if not cmd["solido"] and contexto and contexto.get("ultimo_solido"):
        if cmd["accion"] == "crear":
            cmd["solido"] = contexto["ultimo_solido"]

    for alias_p, patron in PATRONES.items():
        if alias_p in texto_lower:
            cmd["patron"] = patron
            break

    # Cantidad
    match = re.search(
        r"(\d+)\s+(cubos?|objetos?|sólidos?|solido?s?|piezas?|"
        r"tetraedros?|octaedros?|esferas?|bolas?|cilindros?|conos?|"
        r"toros?|donuts?|dodecaedros?|icosaedros?|niveles?|edificios?)",
        texto_lower,
    )
    if match:
        cmd["cantidad"] = int(match.group(1))

    # Color
    for nombre, rgb in COLORES_9.items():
        if nombre in texto_lower:
            cmd["color"] = rgb
            break

    if not cmd["color"] and contexto and contexto.get("ultimo_color"):
        if cmd["accion"] == "crear":
            cmd["color"] = contexto["ultimo_color"]

    # Radio
    match = re.search(r"radio\s+(\d+)", texto_lower)
    if match:
        cmd["radio"] = int(match.group(1))

    # Altura
    match = re.search(r"altura\s+(\d+)", texto_lower)
    if match:
        cmd["altura"] = int(match.group(1))

    if cmd["accion"] == "desconocido" and (cmd["solido"] or cmd["patron"]):
        cmd["accion"] = "crear"

    return cmd


# ============================================================
# APLICADORES
# ============================================================
def _nombre_color(rgb):
    for nombre, valor in COLORES_9.items():
        if valor == rgb:
            return nombre
    return str(rgb)


def _aplicar_crear_simple(escena, historial, cmd, contexto, modo):
    solido = cmd["solido"] or ("esfera" if modo == "geometria" else "eneatacubo")
    color = cmd["color"] or (8, 8, 8)
    contexto["ultimo_solido"] = solido
    contexto["ultimo_color"] = color

    comando = ComandoCrearObjeto(solido, color, 0, 0, 0, modo=modo)
    historial.ejecutar(comando, escena)
    return f"✅ Creé **{solido}** ({_nombre_color(color)})."


def _aplicar_borrar(escena, historial, cmd):
    objetos = escena.listar_objetos()
    if not objetos:
        return "⚠️ No hay objetos que borrar."

    a_borrar = objetos
    if cmd["referencia"] == "todos" and cmd["filtro_color"]:
        a_borrar = [o for o in objetos if o.color_rgb9 == cmd["filtro_color"]]

    if not a_borrar:
        return "⚠️ No hay objetos que coincidan."

    for obj in a_borrar:
        historial.ejecutar(ComandoEliminarObjeto(obj.id), escena)
    return f"🗑️ Eliminé **{len(a_borrar)}** objeto(s)."


def _aplicar_limpiar(escena, historial):
    if not escena.listar_objetos():
        return "⚠️ La escena ya está vacía."
    historial.ejecutar(ComandoLimpiarEscena(), escena)
    return "🧹 Escena limpiada."


def _aplicar_transformacion(escena, historial, cmd, contexto, modo):
    objetos = escena.listar_objetos()
    if not objetos:
        return "⚠️ No hay objetos."

    obj = objetos[-1]

    if cmd["transformacion"] == "mover":
        dx, dy, dz = cmd["delta"]
        historial.ejecutar(ComandoMoverObjeto(obj.id, dx, dy, dz), escena)
        return f"➡️ Moví **{obj.id}**."

    if cmd["transformacion"] == "escala":
        escala_actual = float(obj.escala)
        escala_nueva = Fraction(int(escala_actual * cmd["delta"] * 100), 100)
        historial.ejecutar(ComandoCambiarEscala(obj.id, escala_nueva), escena)
        return f"📏 Escala de **{obj.id}** → {float(escala_nueva):.2f}."

    if cmd["transformacion"] == "centrar":
        V = type(obj.posicion)
        historial.ejecutar(ComandoMoverObjeto(
            obj.id,
            -float(obj.posicion.x),
            -float(obj.posicion.y),
            -float(obj.posicion.z),
        ), escena)
        return f"🎯 Centré **{obj.id}**."

    return "⚠️ Transformación no reconocida."


def _aplicar_consulta(escena, cmd):
    if cmd["accion"] == "consultar_cantidad":
        return f"📊 Hay **{escena.contar_objetos()}** objeto(s)."
    if cmd["accion"] == "consultar_colores":
        objetos = escena.listar_objetos()
        if not objetos:
            return "📊 No hay objetos."
        colores = set(_nombre_color(o.color_rgb9) for o in objetos)
        return f"🎨 Colores: {', '.join(sorted(colores))}."
    if cmd["accion"] == "consultar_lista":
        objetos = escena.listar_objetos()
        if not objetos:
            return "📊 No hay objetos."
        lineas = [f"- `{o.id}` ({o.solido_nombre})" for o in objetos[:20]]
        return "📋 **Objetos:**\n" + "\n".join(lineas)
    if cmd["accion"] == "consultar_posicion":
        objetos = escena.listar_objetos()
        if not objetos:
            return "📊 No hay objetos."
        obj = objetos[-1]
        return (f"📍 **{obj.id}**: "
                f"({float(obj.posicion.x):.1f}, "
                f"{float(obj.posicion.y):.1f}, "
                f"{float(obj.posicion.z):.1f})")
    return "🤔 No entendí."


def _aplicar_crear_patron(escena, historial, cmd, contexto, modo):
    solido = cmd["solido"] or ("esfera" if modo == "geometria" else "eneatacubo")
    color = cmd["color"] or (8, 8, 8)
    patron = cmd["patron"]
    cantidad = cmd["cantidad"]

    # Escalas según modo
    if modo == "geometria":
        radio_base = cmd["radio"] or 5
        escala_paso = 3
        altura_paso = 3
    else:
        radio_base = cmd["radio"] or 100
        escala_paso = 30
        altura_paso = 30

    contexto["ultimo_solido"] = solido
    contexto["ultimo_color"] = color

    posiciones = []

    if patron == "circulo":
        for i in range(cantidad):
            ang = (i * 324) / cantidad
            rad = 2 * math.pi * ang / 324
            posiciones.append((radio_base * math.cos(rad),
                                radio_base * math.sin(rad), 0))
        msg = f"✅ Círculo de **{cantidad}** {solido}."

    elif patron == "espiral":
        for i in range(cantidad):
            r = (3 + i * 0.4) if modo == "geometria" else (50 * (1.77 ** i))
            ang = i * 36
            rad = 2 * math.pi * ang / 324
            posiciones.append((r * math.cos(rad), r * math.sin(rad), i * altura_paso / 10))
        msg = f"✅ Espiral de **{cantidad}** {solido}."

    elif patron == "hilera":
        for i in range(cantidad):
            posiciones.append((i * escala_paso, 0, 0))
        msg = f"✅ Hilera de **{cantidad}** {solido}."

    elif patron == "torre":
        for i in range(cantidad):
            posiciones.append((0, 0, i * altura_paso))
        msg = f"✅ Torre de **{cantidad}** {solido}."

    elif patron == "piramide":
        for nivel in range(cantidad):
            cant_nivel = cantidad - nivel
            r = (3 * (nivel + 1)) if modo == "geometria" else (50 * (nivel + 1))
            z = nivel * altura_paso
            for i in range(cant_nivel):
                rad = 2 * math.pi * i / max(cant_nivel, 1)
                posiciones.append((r * math.cos(rad), r * math.sin(rad), z))
        msg = f"✅ Pirámide de **{cantidad}** niveles."

    else:
        return f"⚠️ Patrón '{patron}' no implementado en este modo."

    for (x, y, z) in posiciones:
        historial.ejecutar(
            ComandoCrearObjeto(solido, color, x, y, z, modo=modo),
            escena,
        )

    return msg


def _aplicar_comando(escena, historial, cmd, contexto, modo):
    accion = cmd["accion"]

    if accion == "consultar_canon":
        texto = cmd.get("consulta_texto", "")
        for patron in ["espiral", "circulo", "círculo", "piramide",
                       "pirámide", "arbol", "árbol", "castillo",
                       "torre", "hilera"]:
            if patron in texto.lower():
                if "por qué" in texto.lower() or "por que" in texto.lower():
                    patron_norm = patron.replace("í", "i").replace("á", "a")
                    return explicar_patron(patron_norm)
        return responder_consulta(texto)

    if accion == "crear":
        if cmd["patron"]:
            return _aplicar_crear_patron(escena, historial, cmd, contexto, modo)
        return _aplicar_crear_simple(escena, historial, cmd, contexto, modo)

    if accion == "borrar":
        return _aplicar_borrar(escena, historial, cmd)

    if accion == "limpiar":
        return _aplicar_limpiar(escena, historial)

    if accion == "transformar":
        return _aplicar_transformacion(escena, historial, cmd, contexto, modo)

    if accion == "compuesto":
        resultados = []
        for subcmd in cmd["compuestos"]:
            r = _aplicar_comando(escena, historial, subcmd, contexto, modo)
            resultados.append(r)
        return " | ".join(resultados)

    if accion == "undo":
        cmd_undo = historial.undo(escena)
        if cmd_undo:
            return f"↶ Deshecho: {cmd_undo.descripcion()}."
        return "⚠️ Nada que deshacer."

    if accion == "redo":
        cmd_redo = historial.redo(escena)
        if cmd_redo:
            return f"↷ Rehecho: {cmd_redo.descripcion()}."
        return "⚠️ Nada que rehacer."

    if accion.startswith("consultar"):
        return _aplicar_consulta(escena, cmd)

    return "No entendí. Prueba: 'dibuja un cubo rojo', 'genera 9 esferas en círculo', 'deshaz'."


def _tts_respuesta(respuesta):
    if not TIENE_VOZ:
        return
    if not st.session_state.get("asistente_tts_activo", False):
        return
    try:
        texto_limpio = limpiar_texto_para_tts(respuesta)
        audio = generar_audio(
            texto_limpio,
            voz=st.session_state.get(
                "asistente_voz_seleccionada", "es-ES-AlvaroNeural"
            ),
        )
        st.audio(audio, format="audio/mp3", autoplay=True)
    except Exception:
        pass


# ============================================================
# VISTA 3D EN VIVO
# ============================================================
def _renderizar_vista_3d_auto(escena, tema_actual, key, modo):
    """Renderiza la escena según el modo (primitivas con Mesh3d, NSils con Scatter3d)."""
    from base9.colores import rgb9_a_hex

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
            color_hex = rgb9_a_hex(*obj.color_rgb9)

            if es_primitiva and modo == "geometria":
                vertices = obj.vertices()
                caras = getattr(obj, "_caras_primitiva", [])

                escala_f = float(obj.escala)
                pos_x = float(obj.posicion.x)
                pos_y = float(obj.posicion.y)
                pos_z = float(obj.posicion.z)

                xs = [float(v.x) * escala_f + pos_x for v in vertices]
                ys = [float(v.y) * escala_f + pos_y for v in vertices]
                zs = [float(v.z) * escala_f + pos_z for v in vertices]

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
            else:
                # Sólidos NSils
                from base9.solidos_nsils import generar_aristas_nsils
                try:
                    aristas = generar_aristas_nsils(obj.solido_nombre)
                except Exception:
                    from base9.solidos_extra import generar_aristas_extra
                    aristas = generar_aristas_extra(obj.solido_nombre)

                vertices = obj.vertices()
                FACTOR_VERTICE = 1 / 100
                escala_f = float(obj.escala) * FACTOR_VERTICE
                pos_x = float(obj.posicion.x)
                pos_y = float(obj.posicion.y)
                pos_z = float(obj.posicion.z)

                xs = [float(v.x) * escala_f + pos_x for v in vertices]
                ys = [float(v.y) * escala_f + pos_y for v in vertices]
                zs = [float(v.z) * escala_f + pos_z for v in vertices]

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

    fig.update_layout(
        scene=dict(
            xaxis=dict(title='X', backgroundcolor=bg_color, color=color_texto),
            yaxis=dict(title='Y', backgroundcolor=bg_color, color=color_texto),
            zaxis=dict(title='Z', backgroundcolor=bg_color, color=color_texto),
            aspectmode='data' if modo == "geometria" else 'cube',
            bgcolor=bg_color,
            camera=dict(eye=dict(x=1.5, y=1.5, z=1.2)),
        ),
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color=color_texto),
        height=450,
        margin=dict(l=0, r=0, b=0, t=0),
        showlegend=False,
    )

    st.plotly_chart(fig, use_container_width=True, key=key)


# ============================================================
# RENDER PRINCIPAL DE LA TAB
# ============================================================
def render_asistente_tab(escena, tema_actual):
    """Renderiza la tab del Asistente IA (auto-detecta modo)."""

    modo = "geometria" if _es_modo_geometria(escena) else "nsils"

    st.markdown("### 🤖 Asistente IA de Dibujo")
    st.caption(f"Modo: **{modo.upper()}** · Pide al asistente que dibuje.")

    # Estado
    if "asistente_historial_chat" not in st.session_state:
        st.session_state.asistente_historial_chat = []
    if "asistente_contexto" not in st.session_state:
        st.session_state.asistente_contexto = {
            "ultimo_solido": None,
            "ultimo_color": None,
        }
    if f"asistente_historial_cmd_{modo}" not in st.session_state:
        st.session_state[f"asistente_historial_cmd_{modo}"] = HistorialComandos()

    contexto = st.session_state.asistente_contexto
    historial_cmd = st.session_state[f"asistente_historial_cmd_{modo}"]

    # Layout 2 columnas
    col_izq, col_der = st.columns([1, 1])

    with col_izq:
        st.markdown("#### 💬 Comando")

        texto = st.text_area(
            "O escribe tu comando:",
            placeholder="Ej: dibuja un cubo rojo" if modo == "nsils" else "Ej: dibuja una esfera dorada",
            height=100,
            key=f"asistente_texto_{modo}",
        )

        col_a, col_b, col_c = st.columns(3)
        with col_a:
            enviar = st.button("🚀 Enviar", use_container_width=True,
                                key=f"asistente_enviar_{modo}")
        with col_b:
            undo = st.button("↶ Undo", use_container_width=True,
                              key=f"asistente_undo_{modo}")
        with col_c:
            redo = st.button("↷ Redo", use_container_width=True,
                              key=f"asistente_redo_{modo}")

        st.markdown("---")
        st.caption("**💡 Sugerencias rápidas:**")

        if modo == "geometria":
            sugerencias = [
                "dibuja una esfera",
                "crea un cubo rojo",
                "genera 9 esferas en círculo",
                "crea un toro",
                "dibuja una botella de klein",
                "crea una cinta de moebius",
                "haz una torre de 5 cubos",
                "crea una hélice",
                "hazlo más grande",
                "¿cuántos objetos hay?",
                "lista los objetos",
                "deshaz",
            ]
        else:
            sugerencias = [
                "dibuja un cubo rojo",
                "crea un tetraedro azul",
                "genera 9 cubos en círculo",
                "haz una pirámide de 5 niveles",
                "construye una torre de 8 octaedros",
                "hazlo más grande",
                "¿cuántos objetos hay?",
                "deshaz",
            ]

        cols_sug = st.columns(2)
        for i, sug in enumerate(sugerencias):
            with cols_sug[i % 2]:
                if st.button(f"→ {sug[:28]}",
                              key=f"asistente_sug_{modo}_{i}",
                              use_container_width=True):
                    cmd = parsear_comando(sug, contexto, modo)
                    respuesta = _aplicar_comando(escena, historial_cmd, cmd,
                                                  contexto, modo)
                    st.session_state.asistente_historial_chat.append(("usuario", sug))
                    st.session_state.asistente_historial_chat.append(("ia", respuesta))
                    st.rerun()

        if undo:
            cmd_undo = historial_cmd.undo(escena)
            resp = (f"↶ Deshecho: {cmd_undo.descripcion()}." if cmd_undo
                    else "⚠️ Nada que deshacer.")
            st.session_state.asistente_historial_chat.append(("usuario", "↶ Undo"))
            st.session_state.asistente_historial_chat.append(("ia", resp))
            st.rerun()

        if redo:
            cmd_redo = historial_cmd.redo(escena)
            resp = (f"↷ Rehecho: {cmd_redo.descripcion()}." if cmd_redo
                    else "⚠️ Nada que rehacer.")
            st.session_state.asistente_historial_chat.append(("usuario", "↷ Redo"))
            st.session_state.asistente_historial_chat.append(("ia", resp))
            st.rerun()

        if enviar and texto and texto.strip():
            cmd = parsear_comando(texto.strip(), contexto, modo)
            respuesta = _aplicar_comando(escena, historial_cmd, cmd, contexto, modo)
            st.session_state.asistente_historial_chat.append(
                ("usuario", texto.strip())
            )
            st.session_state.asistente_historial_chat.append(("ia", respuesta))
            _tts_respuesta(respuesta)
            st.rerun()

        st.markdown("---")
        st.markdown("#### 📜 Historial")
        if not st.session_state.asistente_historial_chat:
            st.caption("Sin mensajes todavía.")
        else:
            for autor, msg in st.session_state.asistente_historial_chat[-8:]:
                if autor == "usuario":
                    st.markdown(f"**🧑 Tú:** {msg}")
                else:
                    st.markdown(f"**🤖 IA:** {msg}")

    with col_der:
        st.markdown("#### 🎨 Vista 3D en vivo")

        n_objetos = escena.contar_objetos()
        key_vista = f"plotly_asistente_{modo}_v4_{n_objetos}"

        try:
            _renderizar_vista_3d_auto(escena, tema_actual, key_vista, modo)
            st.caption(f"**Escena:** {n_objetos} objeto(s) · Modo: {modo}")
        except Exception as e:
            st.error(f"❌ Error al renderizar: {e}")
            import traceback
            st.code(traceback.format_exc())

        st.markdown("---")
        st.markdown("#### 📊 Estado")
        col_s1, col_s2 = st.columns(2)
        with col_s1:
            st.metric("Objetos", n_objetos)
        with col_s2:
            st.metric("Comandos", len(historial_cmd.comandos))


__all__ = [
    "render_asistente_tab",
    "parsear_comando",
    "HistorialComandos",
    "ComandoBase",
    "TIENE_VOZ",
    "TIENE_MOTOR_IA",
]