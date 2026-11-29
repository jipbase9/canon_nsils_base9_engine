"""
Tests del módulo de Grafos Helicoidal Base 9.

Verifica las funciones de `base9.grafos` contra el
canon del Sistema Base 9.

REGLA FUNDAMENTAL:
    - PESO_DEFECTO = 1
    - N_COLORES_9 = 9
    - FACTOR_H9 = φ₉^(1/324)
    - Grafo espiral usa pesos helicoidales
"""

import math
import pytest
from fractions import Fraction

from base9.grafos import (
    # Constantes
    PESO_DEFECTO, N_COLORES_9, FACTOR_H9,
    # Grafos
    GrafoHelicoidal,
    # Recorridos
    bfs_helicoidal, dfs_helicoidal, camino_mas_corto,
    # Árboles
    es_arbol, es_conexo_helicoidal, componentes_conexas,
    # Coloración
    colorear_helicoidal, numero_cromatico_aproximado,
    # Caminos mínimos
    dijkstra_helicoidal, floyd_warshall_helicoidal,
    # MST
    prim_mst_helicoidal,
    # Grafos específicos
    grafo_ciclo_helicoidal, grafo_completo_helicoidal,
    grafo_espiral_helicoidal,
    # Constantes
    constantes_grafos,
)
from base9.constantes import PHI9


# ============================================================
# CONSTANTES
# ============================================================

def test_peso_defecto():
    """PESO_DEFECTO = 1."""
    assert PESO_DEFECTO == Fraction(1)


def test_n_colores_9():
    """N_COLORES_9 = 9."""
    assert N_COLORES_9 == Fraction(9)


def test_factor_h9():
    """FACTOR_H9 = φ₉^(1/324)."""
    esperado = PHI9 ** Fraction(1, 324)
    assert FACTOR_H9 == esperado


# ============================================================
# GRAFO BÁSICO
# ============================================================

def test_grafo_creacion():
    """Crear grafo vacío."""
    g = GrafoHelicoidal()
    assert len(g.nodos) == 0
    assert g.dirigido == False


def test_agregar_nodo():
    """Agregar nodo."""
    g = GrafoHelicoidal()
    g.agregar_nodo(1)
    g.agregar_nodo(2)
    assert len(g.nodos) == 2


def test_agregar_arista():
    """Agregar arista añade nodos."""
    g = GrafoHelicoidal()
    g.agregar_arista(1, 2)
    assert 1 in g.nodos
    assert 2 in g.nodos
    assert 2 in g.vecinos(1)
    assert 1 in g.vecinos(2)


def test_arista_dirigida():
    """Arista dirigida solo en una dirección."""
    g = GrafoHelicoidal(dirigido=True)
    g.agregar_arista(1, 2)
    assert 2 in g.vecinos(1)
    assert 1 not in g.vecinos(2)


def test_grado():
    """Grado de un nodo."""
    g = GrafoHelicoidal()
    g.agregar_arista(0, 1)
    g.agregar_arista(0, 2)
    g.agregar_arista(0, 3)
    assert g.grado(0) == 3
    assert g.grado(1) == 1


def test_peso_arista():
    """Peso de una arista."""
    g = GrafoHelicoidal()
    g.agregar_arista(0, 1, peso=2.5)
    assert g.peso_arista(0, 1) == 2.5


# ============================================================
# BFS Y DFS
# ============================================================

def test_bfs():
    """BFS de un grafo simple."""
    g = GrafoHelicoidal()
    g.agregar_arista(0, 1)
    g.agregar_arista(1, 2)
    g.agregar_arista(2, 3)
    orden = bfs_helicoidal(g, 0)
    assert orden[0] == 0
    assert len(orden) == 4


def test_bfs_grafo_aislado():
    """BFS solo visita conexos."""
    g = GrafoHelicoidal()
    g.agregar_arista(0, 1)
    g.agregar_nodo(5)
    orden = bfs_helicoidal(g, 0)
    assert 5 not in orden


def test_dfs():
    """DFS de un grafo simple."""
    g = GrafoHelicoidal()
    g.agregar_arista(0, 1)
    g.agregar_arista(1, 2)
    g.agregar_arista(2, 3)
    orden = dfs_helicoidal(g, 0)
    assert orden[0] == 0
    assert len(orden) == 4


def test_camino_mas_corto():
    """Camino más corto en grafo lineal."""
    g = GrafoHelicoidal()
    g.agregar_arista(0, 1)
    g.agregar_arista(1, 2)
    g.agregar_arista(2, 3)
    camino = camino_mas_corto(g, 0, 3)
    assert camino == [0, 1, 2, 3]


def test_camino_mas_corto_directo():
    """Camino directo."""
    g = GrafoHelicoidal()
    g.agregar_arista(0, 1)
    camino = camino_mas_corto(g, 0, 1)
    assert camino == [0, 1]


def test_camino_no_existe():
    """Camino inexistente devuelve None."""
    g = GrafoHelicoidal()
    g.agregar_arista(0, 1)
    g.agregar_nodo(5)
    camino = camino_mas_corto(g, 0, 5)
    assert camino is None


# ============================================================
# ÁRBOLES Y CONEXIDAD
# ============================================================

def test_es_arbol_verdadero():
    """Un árbol: n-1 aristas, conexo."""
    g = GrafoHelicoidal()
    g.agregar_arista(0, 1)
    g.agregar_arista(1, 2)
    assert es_arbol(g)


def test_es_arbol_falso_ciclo():
    """Con ciclo, no es árbol."""
    g = GrafoHelicoidal()
    g.agregar_arista(0, 1)
    g.agregar_arista(1, 2)
    g.agregar_arista(2, 0)
    assert not es_arbol(g)


def test_es_conexo_verdadero():
    """Grafo conexo."""
    g = GrafoHelicoidal()
    g.agregar_arista(0, 1)
    g.agregar_arista(1, 2)
    assert es_conexo_helicoidal(g)


def test_es_conexo_falso():
    """Grafo disconexo."""
    g = GrafoHelicoidal()
    g.agregar_arista(0, 1)
    g.agregar_nodo(5)
    assert not es_conexo_helicoidal(g)


def test_componentes_conexas():
    """Componentes conexas."""
    g = GrafoHelicoidal()
    g.agregar_arista(0, 1)
    g.agregar_arista(2, 3)
    g.agregar_nodo(5)
    comps = componentes_conexas(g)
    assert len(comps) == 3


# ============================================================
# COLORACIÓN
# ============================================================

def test_colorear_ciclo():
    """Ciclo par se colorea con 2 colores."""
    g = grafo_ciclo_helicoidal(4)  # C₄
    colores = colorear_helicoidal(g)
    assert len(set(colores.values())) == 2


def test_colorear_triangulo():
    """K₃ requiere 3 colores."""
    g = grafo_completo_helicoidal(3)
    n = numero_cromatico_aproximado(g)
    assert n == 3


def test_numero_cromatico_K4():
    """K₄ requiere 4 colores."""
    g = grafo_completo_helicoidal(4)
    n = numero_cromatico_aproximado(g)
    assert n == 4


# ============================================================
# CAMINOS MÍNIMOS
# ============================================================

def test_dijkstra_simple():
    """Dijkstra en grafo lineal."""
    g = GrafoHelicoidal()
    g.agregar_arista(0, 1, peso=1)
    g.agregar_arista(1, 2, peso=2)
    dist = dijkstra_helicoidal(g, 0)
    assert dist[0] == 0
    assert dist[1] == 1
    assert dist[2] == 3


def test_dijkstra_camino_alternativo():
    """Dijkstra elige el camino más corto."""
    g = GrafoHelicoidal()
    g.agregar_arista(0, 1, peso=10)
    g.agregar_arista(0, 2, peso=1)
    g.agregar_arista(2, 1, peso=1)
    dist = dijkstra_helicoidal(g, 0)
    # 0→2→1 cuesta 2, mejor que 0→1 directo (10)
    assert dist[1] == 2


def test_floyd_warshall():
    """Floyd-Warshall calcula todos los pares."""
    g = GrafoHelicoidal()
    g.agregar_arista(0, 1, peso=1)
    g.agregar_arista(1, 2, peso=2)
    dist = floyd_warshall_helicoidal(g)
    assert dist[(0, 0)] == 0
    assert dist[(0, 2)] == 3


# ============================================================
# MST
# ============================================================

def test_prim_mst():
    """MST de un grafo pequeño."""
    g = GrafoHelicoidal()
    g.agregar_arista(0, 1, peso=1)
    g.agregar_arista(1, 2, peso=2)
    g.agregar_arista(0, 2, peso=10)
    mst = prim_mst_helicoidal(g)
    # Debe elegir (0,1) y (1,2), NO (0,2)
    assert len(mst) == 2
    pesos = [arista[2] for arista in mst]
    assert 1 in pesos
    assert 2 in pesos
    assert 10 not in pesos


def test_prim_mst_grafo_vacio():
    """MST de grafo vacío es vacío."""
    g = GrafoHelicoidal()
    mst = prim_mst_helicoidal(g)
    assert mst == []


# ============================================================
# GRAFOS ESPECÍFICOS
# ============================================================

def test_grafo_ciclo():
    """Grafo ciclo C_n."""
    g = grafo_ciclo_helicoidal(5)
    assert len(g.nodos) == 5
    # Cada nodo tiene grado 2
    for nodo in g.nodos:
        assert g.grado(nodo) == 2


def test_grafo_completo():
    """Grafo completo K_n."""
    g = grafo_completo_helicoidal(5)
    assert len(g.nodos) == 5
    # Cada nodo conectado a los otros 4
    for nodo in g.nodos:
        assert g.grado(nodo) == 4


def test_grafo_espiral():
    """Grafo espiral."""
    g = grafo_espiral_helicoidal(5)
    assert len(g.nodos) == 5
    # Cada nodo (excepto los últimos) tiene conexiones
    assert g.grado(0) >= 2


def test_grafo_espiral_usa_phi9():
    """Los pesos del grafo espiral usan φ₉."""
    g = grafo_espiral_helicoidal(5)
    # El peso de la arista (0, 1) debe ser φ₉^(0/324) = 1
    peso = g.peso_arista(0, 1)
    assert peso is not None
    esperado = float(PHI9) ** (0/324)
    assert abs(peso - esperado) < 1e-9


# ============================================================
# CONSTANTES
# ============================================================

def test_constantes_grafos():
    """Diccionario con constantes del canon."""
    c = constantes_grafos()
    assert isinstance(c, dict)
    assert "PESO_DEFECTO" in c
    assert "N_COLORES_9" in c
    assert "FACTOR_H9" in c
    assert "PHI9" in c


def test_constantes_estructura():
    """Cada constante tiene valor y descripción."""
    for nombre, info in constantes_grafos().items():
        assert "valor" in info
        assert "descripcion" in info


# ============================================================
# AISLAMIENTO DE BASE 10
# ============================================================

def test_peso_defecto_no_es_cero():
    """PESO_DEFECTO = 1 ≠ 0."""
    assert PESO_DEFECTO == 1
    assert PESO_DEFECTO != 0


def test_n_colores_9():
    """N_COLORES_9 = 9 ≠ 4 (teorema de los 4 colores euclidiano)."""
    assert N_COLORES_9 == 9
    assert N_COLORES_9 != 4


def test_espiral_usa_phi9():
    """El grafo espiral usa φ₉ para pesos."""
    g = grafo_espiral_helicoidal(10)
    # Verificar que los pesos son diferentes (no constantes)
    pesos = []
    for i in range(5):
        for j in range(i+1, min(i+3, 10)):
            p = g.peso_arista(i, j)
            if p is not None:
                pesos.append(p)
    # Al menos un peso > 1 (porque φ₉ > 1)
    assert any(p > 1.0 for p in pesos)