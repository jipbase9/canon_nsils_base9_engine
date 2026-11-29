# -*- coding: utf-8 -*-
"""
Tests del grafo de conocimiento del canon Base 9 (`base9.grafo`).

IMPORTANTE: este archivo testea `base9.grafo` (conocimiento del canon),
NO `base9.grafos` (teoría de grafos: BFS, Dijkstra, etc.). Para eso
está `tests/test_grafos.py`.

Verifica que el grafo:
    1. Carga el JSON sin refutar aristas (4550/4550).
    2. Usa solo la retícula de 36° (paso discreto).
    3. Sus valores trigonométricos coinciden con base9.trigonometria.
    4. El átomo estructural "sin₉²+cos₉²" vale 80/81.
    5. Todos los valores trigonométricos son Fraction (no float).
    6. No hay contradicciones reales.
    7. El nodo ¬₉(0) vale 8 (sección Lógica).
    8. La retícula angular es exactamente la canónica.
"""
from fractions import Fraction
from pathlib import Path

import pytest

from base9.grafo import GrafoCanon
from base9.grafo.consultas import contradicciones
from base9.trigonometria import (
    _TABLA_SIN9, _TABLA_COS9, _TABLA_TAN9,
)


# ============================================================
# RUTA AL JSON
# ============================================================

RAIZ = Path(__file__).parent.parent
RUTA_JSON = RAIZ / "conjeturas_base9.json"


# Retícula angular canónica (sistema de paso discreto)
RETICULA_ANGULAR = frozenset({0, 36, 72, 108, 144, 180, 216, 252, 288, 324})


# ============================================================
# FIXTURES
# ============================================================

@pytest.fixture(scope="module")
def grafo():
    """Grafo cargado con el JSON canónico."""
    if not RUTA_JSON.exists():
        pytest.skip(f"No existe {RUTA_JSON}")
    g = GrafoCanon()
    g.cargar_json(str(RUTA_JSON))
    return g


# ============================================================
# UTILIDADES
# ============================================================

def _angulo_de(nombre):
    if "(" not in nombre or ")" not in nombre:
        return None
    try:
        return int(nombre.split("(")[1].split(")")[0])
    except (ValueError, IndexError):
        return None


# ============================================================
# 1. CARGA DEL JSON
# ============================================================

def test_json_existe():
    """El archivo conjeturas_base9.json existe."""
    assert RUTA_JSON.exists(), f"No existe {RUTA_JSON}"


def test_json_carga_sin_errores(grafo):
    """El JSON se carga sin errores de parseo."""
    assert grafo._n_entradas_json > 0
    assert grafo.errores == [], f"Errores: {grafo.errores[:5]}"


def test_json_verificadas(grafo):
    """Todas las entradas del JSON son verificadas (o refutadas por paso discreto)."""
    total = grafo._n_verificadas + grafo._n_refutadas
    assert total == grafo._n_entradas_json


def test_json_sin_refutadas(grafo):
    """Ninguna arista del JSON viola la retícula de 36°."""
    assert grafo._n_refutadas == 0, (
        f"{grafo._n_refutadas} aristas refutadas por ángulos fuera de retícula"
    )


def test_aristas_no_vacias(grafo):
    """El grafo tiene aristas."""
    assert len(grafo.aristas) > 0


def test_nodos_no_vacios(grafo):
    """El grafo tiene nodos."""
    assert len(grafo.nodos) > 0


# ============================================================
# 2. RETÍCULA DE 36° (PASO DISCRETO)
# ============================================================

def test_angulos_en_reticula(grafo):
    """Todos los ángulos trigonométricos están en la retícula de 36°."""
    for nombre in grafo.nodos:
        if nombre.startswith(("sin₉", "cos₉", "tan₉")):
            ang = _angulo_de(nombre)
            if ang is not None:
                assert ang in RETICULA_ANGULAR, (
                    f"{nombre}: ángulo {ang}° fuera de la retícula "
                    f"{sorted(RETICULA_ANGULAR)}"
                )


def test_reticula_completa(grafo):
    """La retícula trigonométrica está completa (10 ángulos)."""
    angulos_en_grafo = set()
    for nombre in grafo.nodos:
        if nombre.startswith(("sin₉", "cos₉", "tan₉")):
            ang = _angulo_de(nombre)
            if ang is not None:
                angulos_en_grafo.add(ang)

    faltantes = RETICULA_ANGULAR - angulos_en_grafo
    assert not faltantes, (
        f"Faltan ángulos de la retícula: {sorted(faltantes)}"
    )


def test_no_hay_angulos_prohibidos(grafo):
    """No existen sin₉(162), sin₉(243), cos₉(162), cos₉(243)."""
    prohibidos = [
        "sin₉(162)", "sin₉(243)",
        "cos₉(162)", "cos₉(243)",
        "tan₉(162)", "tan₉(243)",
    ]
    for nombre in prohibidos:
        assert nombre not in grafo.nodos, (
            f"{nombre} no debería existir (fuera de retícula)"
        )


# ============================================================
# 3. VALORES CONTRA EL MOTOR (TRIGONOMETRÍA)
# ============================================================

@pytest.mark.parametrize("ang", sorted(RETICULA_ANGULAR))
def test_sin9_coincide_con_motor(grafo, ang):
    """sin₉(θ) del grafo coincide con base9.trigonometria."""
    esperado = _TABLA_SIN9[ang]
    real = grafo.valor_de(f"sin₉({ang})")
    assert real == esperado, (
        f"sin₉({ang}): esperado {esperado}, hallado {real}"
    )


@pytest.mark.parametrize("ang", sorted(RETICULA_ANGULAR))
def test_cos9_coincide_con_motor(grafo, ang):
    """cos₉(θ) del grafo coincide con base9.trigonometria."""
    esperado = _TABLA_COS9[ang]
    real = grafo.valor_de(f"cos₉({ang})")
    assert real == esperado, (
        f"cos₉({ang}): esperado {esperado}, hallado {real}"
    )


@pytest.mark.parametrize("ang", sorted(RETICULA_ANGULAR))
def test_tan9_coincide_con_motor(grafo, ang):
    """tan₉(θ) del grafo coincide con base9.trigonometria."""
    esperado = _TABLA_TAN9[ang]
    real = grafo.valor_de(f"tan₉({ang})")
    assert real == esperado, (
        f"tan₉({ang}): esperado {esperado}, hallado {real}"
    )


# ============================================================
# 4. IDENTIDAD ÁLGEBRA
# ============================================================

def test_sin2_cos2_es_80_81(grafo):
    """El átomo estructural sin₉²+cos₉² vale 80/81 (sección Álgebra)."""
    real = grafo.valor_de("sin₉²+cos₉²")
    assert real == Fraction(80, 81), (
        f"sin₉²+cos₉²: esperado 80/81, hallado {real}"
    )


# ============================================================
# 5. TODOS SON FRACTION
# ============================================================

def test_valores_trigonometricos_son_fraction(grafo):
    """Todos los valores trigonométricos son Fraction (no float)."""
    for nombre in grafo.nodos:
        if nombre.startswith(("sin₉", "cos₉", "tan₉")):
            v = grafo.valor_de(nombre)
            if v is not None:
                assert isinstance(v, Fraction), (
                    f"{nombre} = {v} no es Fraction "
                    f"(tipo: {type(v).__name__})"
                )


def test_valores_canonicos_son_fraction(grafo):
    """Todos los valores canónicos son Fraction (no float)."""
    for nombre, nodo in grafo.nodos.items():
        if nodo.valor is not None:
            assert isinstance(nodo.valor, Fraction), (
                f"{nombre} = {nodo.valor} no es Fraction "
                f"(tipo: {type(nodo.valor).__name__})"
            )


# ============================================================
# 6. SIN CONTRADICCIONES REALES
# ============================================================

def test_sin_contradicciones_de_valor(grafo):
    """No hay contradicciones de valor canónico."""
    probs = contradicciones(grafo)
    assert probs["valores_inconsistentes"] == [], (
        f"Contradicciones: {probs['valores_inconsistentes']}"
    )


def test_sin_contradicciones_de_arista(grafo):
    """No hay contradicciones de arista (misma operación + lhs + rhs)."""
    probs = contradicciones(grafo)
    assert probs["aristas_inconsistentes"] == [], (
        f"Contradicciones de arista: {probs['aristas_inconsistentes'][:5]}"
    )


# ============================================================
# 7. NODO ¬₉(0) = 8 (SECCIÓN LÓGICA)
# ============================================================

def test_negacion_cero_es_8(grafo):
    """¬₉(0) = 8 (sección Lógica: ¬₉(a) = 8 ⊖ a)."""
    real = grafo.valor_de("¬₉(0)")
    assert real == Fraction(8), (
        f"¬₉(0): esperado 8, hallado {real}"
    )


# ============================================================
# 8. CONSTANTES CANÓNICAS
# ============================================================

@pytest.mark.parametrize("nombre,esperado", [
    ("φ₉", Fraction(16, 9)),
    ("ψ₉", Fraction(3, 16)),
    ("δ₉", Fraction(229, 144)),
    ("π₉", Fraction(256, 81)),
    ("T₉", Fraction(1, 3)),
    ("e₉", Fraction(9)),
    ("N₀₉", Fraction(9, 10)),
    ("u₉", Fraction(36)),
    ("Θ₉", Fraction(324)),
    ("c_s,9", Fraction(342)),
    ("V₉", Fraction(9)),
    ("ℏ₉", Fraction(81, 16)),
    ("H₀,₉", Fraction(1, 9)),
    ("T_CMB,₉", Fraction(81, 4)),
])
def test_constantes_canonicas(grafo, nombre, esperado):
    """Las constantes canónicas tienen el valor correcto."""
    real = grafo.valor_de(nombre)
    assert real == esperado, (
        f"{nombre}: esperado {esperado}, hallado {real}"
    )


# ============================================================
# 9. ESTRUCTURA DEL GRAFO
# ============================================================

def test_todos_los_nodos_tienen_valor(grafo):
    """Todos los nodos del grafo tienen valor canónico."""
    sin_valor = [
        nombre for nombre, nodo in grafo.nodos.items()
        if nodo.valor is None
    ]
    assert sin_valor == [], (
        f"{len(sin_valor)} nodos sin valor: {sin_valor[:10]}"
    )


def test_que_vale(grafo):
    """que_vale(8/9) devuelve los nodos con ese valor."""
    nodos = grafo.que_vale(Fraction(8, 9))
    # Los nodos con valor 8/9 son:
    # sin₉(72), sin₉(288), cos₉(0), cos₉(36), cos₉(324)
    esperados = {"sin₉(72)", "sin₉(288)", "cos₉(0)", "cos₉(36)", "cos₉(324)"}
    assert esperados.issubset(nodos), (
        f"Faltan nodos con valor 8/9: {esperados - nodos}"
    )


def test_aristas_de(grafo):
    """aristas_de('φ₉') devuelve las aristas que tocan φ₉."""
    aristas = grafo.aristas_de("φ₉")
    assert len(aristas) > 0
    for a in aristas:
        assert a.toca("φ₉")


def test_reporte(grafo):
    """El reporte no lanza excepción y contiene las claves esperadas."""
    texto = grafo.reporte(verbose=False)
    assert "GRAFO CANON BASE 9" in texto
    assert "Entradas JSON" in texto
    assert "Nodos" in texto
    assert "Aristas" in texto