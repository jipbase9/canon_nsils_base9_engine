"""
Tests de Algoritmos Helicoidal Base 9.

Verifica:
    - Ordenamiento: bubble, merge, quick, helicoidal
    - Búsqueda: lineal, binaria, binaria helicoidal
    - Programación dinámica: Fibonacci, mochila, LCS
    - Grafos: Dijkstra, Prim
    - Strings: Levenshtein, KMP
    - Canon puro: sin math, sin numpy, sin float
"""

import re
from fractions import Fraction
from pathlib import Path

import pytest

from base9.algoritmos import (
    bubble_sort, merge_sort, quick_sort, ordenamiento_helicoidal,
    busqueda_lineal, busqueda_binaria, busqueda_binaria_helicoidal,
    fibonacci_dp, mochila_01, subsecuencia_comun_mas_larga,
    dijkstra, prim_mst,
    distancia_levenshtein, kmp_busqueda,
)


# ============================================================
# 1. AUDITORÍA DE CÓDIGO FUENTE
# ============================================================

RUTA_ALGORITMOS = Path(__file__).parent.parent / "base9" / "algoritmos.py"


def _leer_sin_comentarios():
    """Lee el archivo sin comentarios ni docstrings."""
    contenido = RUTA_ALGORITMOS.read_text(encoding="utf-8")
    # Quitar docstrings
    contenido = re.sub(r'"""[\s\S]*?"""', "", contenido)
    contenido = re.sub(r"'''[\s\S]*?'''", "", contenido)
    # Quitar comentarios
    lineas = []
    for linea in contenido.split("\n"):
        if "#" in linea:
            idx = linea.index("#")
            antes = linea[:idx]
            if antes.count('"') % 2 == 0 and antes.count("'") % 2 == 0:
                linea = antes
        lineas.append(linea)
    return "\n".join(lineas)


def test_no_usa_math():
    codigo = _leer_sin_comentarios()
    assert "import math" not in codigo
    assert "math." not in codigo


def test_no_usa_numpy():
    codigo = _leer_sin_comentarios()
    assert "import numpy" not in codigo
    assert "import np" not in codigo
    assert "np." not in codigo


def test_no_usa_float():
    codigo = _leer_sin_comentarios()
    assert "float(" not in codigo


def test_no_usa_float_inf():
    codigo = _leer_sin_comentarios()
    assert "float('inf')" not in codigo
    assert 'float("inf")' not in codigo


def test_no_usa_literales_decimales():
    codigo = _leer_sin_comentarios()
    # Buscar literales como 0.5, 1.0, etc.
    patron = re.compile(r"(?<![\w.])\d+\.\d+(?![\w])")
    matches = patron.findall(codigo)
    assert not matches, f"Literales decimales encontrados: {matches}"


# ============================================================
# 2. ORDENAMIENTO
# ============================================================

def test_bubble_sort():
    assert bubble_sort([3, 1, 2]) == [1, 2, 3]
    assert bubble_sort([5, 2, 8, 1, 9]) == [1, 2, 5, 8, 9]
    assert bubble_sort([]) == []
    assert bubble_sort([1]) == [1]


def test_merge_sort():
    assert merge_sort([3, 1, 2]) == [1, 2, 3]
    assert merge_sort([5, 2, 8, 1, 9]) == [1, 2, 5, 8, 9]
    assert merge_sort([]) == []


def test_quick_sort():
    assert quick_sort([3, 1, 2]) == [1, 2, 3]
    assert quick_sort([5, 2, 8, 1, 9]) == [1, 2, 5, 8, 9]
    assert quick_sort([2, 2, 2]) == [2, 2, 2]


def test_ordenamiento_helicoidal():
    """El ordenamiento helicoidal usa quick_sort."""
    assert ordenamiento_helicoidal([3, 1, 2]) == [1, 2, 3]
    assert ordenamiento_helicoidal([5, 2, 8, 1, 9]) == [1, 2, 5, 8, 9]
    # Verificar que no devuelve Fraction (no hay factor irracional)
    resultado = ordenamiento_helicoidal([3, 1, 2])
    for x in resultado:
        assert isinstance(x, int)


def test_ordenamiento_helicoidal_no_usa_phi9():
    """
    El ordenamiento helicoidal NO usa el factor φ₉^(1/324)
    porque es irracional.
    """
    # El resultado debe ser idéntico a quick_sort
    lista = [5, 2, 8, 1, 9]
    assert ordenamiento_helicoidal(lista) == quick_sort(lista)


# ============================================================
# 3. BÚSQUEDA
# ============================================================

def test_busqueda_lineal():
    assert busqueda_lineal([1, 2, 3, 4, 5], 3) == 2
    assert busqueda_lineal([1, 2, 3], 99) == -1
    assert busqueda_lineal([], 1) == -1


def test_busqueda_binaria():
    assert busqueda_binaria([1, 2, 3, 4, 5], 3) == 2
    assert busqueda_binaria([1, 2, 3, 4, 5], 1) == 0
    assert busqueda_binaria([1, 2, 3, 4, 5], 5) == 4
    assert busqueda_binaria([1, 2, 3], 99) == -1


def test_busqueda_binaria_helicoidal():
    """Debe ser equivalente a busqueda_binaria."""
    assert busqueda_binaria_helicoidal([1, 2, 3, 4, 5], 3) == 2
    assert busqueda_binaria_helicoidal([1, 2, 3, 4, 5], 5) == 4
    assert busqueda_binaria_helicoidal([1, 2, 3], 99) == -1


def test_busqueda_binaria_helicoidal_equivalente():
    """Verifica que es idéntica a busqueda_binaria."""
    lista = [1, 3, 5, 7, 9, 11, 13]
    for objetivo in lista + [0, 99]:
        assert busqueda_binaria_helicoidal(lista, objetivo) == \
               busqueda_binaria(lista, objetivo)


# ============================================================
# 4. PROGRAMACIÓN DINÁMICA
# ============================================================

def test_fibonacci_dp():
    assert fibonacci_dp(0) == 0
    assert fibonacci_dp(1) == 1
    assert fibonacci_dp(5) == 5
    assert fibonacci_dp(10) == 55
    assert fibonacci_dp(15) == 610


def test_mochila_01():
    pesos = [1, 2, 3]
    valores = [6, 10, 12]
    capacidad = 5
    # Mejor: 2 + 3 = 10 + 12 = 22
    assert mochila_01(pesos, valores, capacidad) == 22


def test_mochila_01_vacia():
    assert mochila_01([], [], 10) == 0


def test_mochila_01_capacidad_cero():
    assert mochila_01([1, 2], [3, 4], 0) == 0


def test_subsecuencia_comun_mas_larga():
    assert subsecuencia_comun_mas_larga("ABCDGH", "AEDFHR") == 3
    assert subsecuencia_comun_mas_larga("AGGTAB", "GXTXAYB") == 4
    assert subsecuencia_comun_mas_larga("", "ABC") == 0
    assert subsecuencia_comun_mas_larga("ABC", "ABC") == 3


# ============================================================
# 5. GRAFOS
# ============================================================

def test_dijkstra_simple():
    grafo = {
        0: [(1, 1), (2, 4)],
        1: [(2, 2)],
        2: [],
    }
    dist = dijkstra(grafo, 0)
    assert dist[0] == 0
    assert dist[1] == 1
    assert dist[2] == 3  # 0 -> 1 -> 2 = 1 + 2


def test_dijkstra_sin_float_inf():
    """Verifica que no use float('inf')."""
    grafo = {0: [(1, 1)], 1: []}
    dist = dijkstra(grafo, 0)
    # Si v no está en dist, no aparece (no es inf)
    assert 0 in dist
    assert 1 in dist


def test_prim_mst_simple():
    grafo = {
        0: [(1, 1), (2, 4)],
        1: [(0, 1), (2, 2)],
        2: [(0, 4), (1, 2)],
    }
    mst = prim_mst(grafo)
    # MST: aristas (0,1,1) y (1,2,2) -> suma 3
    total = sum(w for _, _, w in mst)
    assert total == 3


def test_prim_mst_vacio():
    assert prim_mst({}) == []


# ============================================================
# 6. STRINGS
# ============================================================

def test_distancia_levenshtein():
    assert distancia_levenshtein("kitten", "sitting") == 3
    assert distancia_levenshtein("", "") == 0
    assert distancia_levenshtein("abc", "abc") == 0
    assert distancia_levenshtein("abc", "") == 3


def test_kmp_busqueda():
    assert kmp_busqueda("ABABDABACDABABCABAB", "ABABCABAB") == [10]
    assert kmp_busqueda("AAAAA", "AA") == [0, 1, 2, 3]
    assert kmp_busqueda("abc", "xyz") == []
    assert kmp_busqueda("abc", "") == []


# ============================================================
# 7. COHERENCIA CON EL CANON
# ============================================================

def test_todos_los_retornos_son_exactos():
    """Verifica que los algoritmos devuelven int/Fraction, no float."""
    assert isinstance(bubble_sort([3, 1, 2])[0], int)
    assert isinstance(busqueda_lineal([1, 2, 3], 2), int)
    assert isinstance(fibonacci_dp(5), int)
    assert isinstance(mochila_01([1], [1], 1), int)


def test_no_usa_phi9_en_algoritmos():
    """El factor φ₉^(1/324) es irracional, no debe usarse."""
    codigo = _leer_sin_comentarios()
    # Si usa PHI9, debe ser con exponente entero (k)
    if "PHI9" in codigo:
        # No debe haber PHI9 ** (algo / algo)
        patron = re.compile(r"PHI9\s*\*\*\s*\([^)]*/[^)]*\)")
        matches = patron.findall(codigo)
        assert not matches, \
            f"PHI9 ** (fracción) encontrado: {matches}"