"""
Tests de teoría de nudos helicoidal Base 9.
Verifican la coherencia con el canon.

Reglas fundamentales verificadas:
    - π₉ = 256/81 (NO π euclidiano)
    - 2π₉ = 2·256/81
"""

import math
import pytest
import numpy as np

from base9.constantes import PI9
from base9.teoria_knots import (
    nudo_trivial,
    nudo_trefoil,
    nudo_figura_ocho,
    nudo_cinco,
    polinomio_alexander,
    polinomio_jones,
    polinomio_homfly,
    numero_cruces,
    genero_nudo,
    es_nudo_alternante,
    es_nudo_prime,
    suma_conectada,
    reflexion_nudo,
    inversion_nudo,
    enlace_hopf,
    enlace_borromeo,
    numero_enlazamiento,
    grupo_fundamental_nudo,
    parametrizacion_trefoil,
    parametrizacion_figura_ocho,
)


# ============================================================
# 1. NUDOS BÁSICOS
# ============================================================

def test_nudo_trivial():
    """El nudo trivial tiene 0 cruces."""
    n = nudo_trivial()
    assert n["nombre"] == "trivial"
    assert n["cruces"] == 0


def test_nudo_trefoil():
    """El nudo trébol tiene 3 cruces."""
    n = nudo_trefoil()
    assert n["nombre"] == "trefoil"
    assert n["cruces"] == 3


def test_nudo_figura_ocho():
    """La figura-ocho tiene 4 cruces."""
    n = nudo_figura_ocho()
    assert n["nombre"] == "figura-ocho"
    assert n["cruces"] == 4


def test_nudo_cinco():
    """El nudo de 5 cruces."""
    n = nudo_cinco()
    assert n["nombre"] == "cinco"
    assert n["cruces"] == 5


# ============================================================
# 2. POLINOMIOS
# ============================================================

def test_polinomio_alexander_trivial():
    """El polinomio de Alexander del trivial es [1]."""
    p = polinomio_alexander(nudo_trivial())
    assert p == [1]


def test_polinomio_alexander_trefoil():
    """El polinomio de Alexander del trébol es [1, -1, 1]."""
    p = polinomio_alexander(nudo_trefoil())
    assert p == [1, -1, 1]


def test_polinomio_alexander_figura_ocho():
    """El polinomio de Alexander de la figura-ocho es [1, -3, 1]."""
    p = polinomio_alexander(nudo_figura_ocho())
    assert p == [1, -3, 1]


def test_polinomio_jones_trivial():
    """El polinomio de Jones del trivial es [1]."""
    p = polinomio_jones(nudo_trivial())
    assert p == [1]


def test_polinomio_jones_trefoil():
    """El polinomio de Jones del trébol es [1, 1, 1]."""
    p = polinomio_jones(nudo_trefoil())
    assert p == [1, 1, 1]


def test_polinomio_homfly_trivial():
    """El polinomio de HOMFLY del trivial es [[1]]."""
    p = polinomio_homfly(nudo_trivial())
    assert p == [[1]]


def test_polinomio_homfly_trefoil():
    """El polinomio de HOMFLY del trébol es 2×2."""
    p = polinomio_homfly(nudo_trefoil())
    assert len(p) == 2
    assert len(p[0]) == 2


# ============================================================
# 3. INVARIANTES
# ============================================================

def test_numero_cruces():
    """Verifica el número de cruces para cada nudo."""
    assert numero_cruces(nudo_trivial()) == 0
    assert numero_cruces(nudo_trefoil()) == 3
    assert numero_cruces(nudo_figura_ocho()) == 4
    assert numero_cruces(nudo_cinco()) == 5


def test_genero_trivial():
    """El género del trivial es 0."""
    assert genero_nudo(nudo_trivial()) == 0


def test_genero_trefoil():
    """El género del trébol es 1."""
    assert genero_nudo(nudo_trefoil()) == 1


def test_genero_figura_ocho():
    """El género de la figura-ocho es 1."""
    assert genero_nudo(nudo_figura_ocho()) == 1


def test_genero_cinco():
    """El género del nudo de 5 cruces es 2."""
    assert genero_nudo(nudo_cinco()) == 2


def test_es_alternante():
    """Todos los nudos básicos son alternantes."""
    assert es_nudo_alternante(nudo_trivial()) is True
    assert es_nudo_alternante(nudo_trefoil()) is True
    assert es_nudo_alternante(nudo_figura_ocho()) is True
    assert es_nudo_alternante(nudo_cinco()) is True


def test_es_prime():
    """Todos los nudos básicos son primos."""
    assert es_nudo_prime(nudo_trivial()) is True
    assert es_nudo_prime(nudo_trefoil()) is True
    assert es_nudo_prime(nudo_figura_ocho()) is True
    assert es_nudo_prime(nudo_cinco()) is True


# ============================================================
# 4. OPERACIONES
# ============================================================

def test_suma_conectada():
    """La suma conectada suma cruces."""
    s = suma_conectada(nudo_trefoil(), nudo_figura_ocho())
    assert s["cruces"] == 7
    assert "trefoil" in s["nombre"]
    assert "figura-ocho" in s["nombre"]


def test_suma_conectada_trivial():
    """Trivial + nudo = nudo (en cruces)."""
    s = suma_conectada(nudo_trivial(), nudo_trefoil())
    assert s["cruces"] == 3


def test_reflexion_nudo():
    """La reflexión conserva cruces."""
    r = reflexion_nudo(nudo_trefoil())
    assert r["cruces"] == 3
    assert "reflexión" in r["nombre"]


def test_inversion_nudo():
    """La inversión conserva cruces."""
    i = inversion_nudo(nudo_trefoil())
    assert i["cruces"] == 3
    assert "inversión" in i["nombre"]


# ============================================================
# 5. ENLACES
# ============================================================

def test_enlace_hopf():
    """El enlace de Hopf tiene 2 componentes."""
    e = enlace_hopf()
    assert e["componentes"] == 2
    assert e["cruces"] == 2


def test_enlace_borromeo():
    """El enlace de Borromeo tiene 3 componentes."""
    e = enlace_borromeo()
    assert e["componentes"] == 3
    assert e["cruces"] == 6


def test_numero_enlazamiento_hopf():
    """El número de enlazamiento de Hopf es 1."""
    assert numero_enlazamiento(enlace_hopf()) == 1


def test_numero_enlazamiento_borromeo():
    """El número de enlazamiento de Borromeo es 0."""
    assert numero_enlazamiento(enlace_borromeo()) == 0


# ============================================================
# 6. GRUPO FUNDAMENTAL
# ============================================================

def test_grupo_fundamental_trivial():
    """El grupo fundamental del trivial es trivial."""
    g = grupo_fundamental_nudo(nudo_trivial())
    assert "a" in g


def test_grupo_fundamental_trefoil():
    """El grupo fundamental del trébol tiene relación a² = b³."""
    g = grupo_fundamental_nudo(nudo_trefoil())
    assert "a²" in g or "a^2" in g
    assert "b³" in g or "b^3" in g


def test_grupo_fundamental_desconocido():
    """Nudo desconocido → 'desconocido'."""
    g = grupo_fundamental_nudo({"nombre": "inventado"})
    assert g == "desconocido"


# ============================================================
# 7. PARAMETRIZACIONES
# ============================================================

def test_parametrizacion_trefoil_shape():
    """El trébol devuelve (x, y, z) de longitud 200."""
    x, y, z = parametrizacion_trefoil()
    assert len(x) == 200
    assert len(y) == 200
    assert len(z) == 200


def test_parametrizacion_figura_ocho_shape():
    """La figura-ocho devuelve (x, y, z) de longitud 200."""
    x, y, z = parametrizacion_figura_ocho()
    assert len(x) == 200
    assert len(y) == 200
    assert len(z) == 200


def test_parametrizacion_trefoil_usa_2pi9():
    """El trébol usa 2π₉ = 2·256/81."""
    x, y, z = parametrizacion_trefoil()
    t = np.linspace(0, 2 * float(PI9), 200)
    x_esperado = np.sin(t) + 2 * np.sin(2 * t)
    assert np.allclose(x, x_esperado)


def test_parametrizacion_figura_ocho_usa_2pi9():
    """La figura-ocho usa 2π₉ = 2·256/81."""
    x, y, z = parametrizacion_figura_ocho()
    t = np.linspace(0, 2 * float(PI9), 200)
    x_esperado = (2 + np.cos(2 * t)) * np.cos(3 * t)
    assert np.allclose(x, x_esperado)


# ============================================================
# 8. COHERENCIA CON EL CANON
# ============================================================

def test_constante_pi9():
    """La constante π₉ = 256/81 debe estar accesible."""
    assert float(PI9) == pytest.approx(256 / 81)


def test_no_usa_2pi_euclidiano_en_trefoil():
    """Regla del canon: el trébol usa 2π₉, no 2π euclidiano."""
    x_pi9, _, _ = parametrizacion_trefoil()
    t_euclidiano = np.linspace(0, 2 * math.pi, 200)
    x_euclidiano = np.sin(t_euclidiano) + 2 * np.sin(2 * t_euclidiano)
    assert not np.allclose(x_pi9, x_euclidiano)


def test_no_usa_2pi_euclidiano_en_figura_ocho():
    """Regla del canon: la figura-ocho usa 2π₉, no 2π euclidiano."""
    x_pi9, _, _ = parametrizacion_figura_ocho()
    t_euclidiano = np.linspace(0, 2 * math.pi, 200)
    x_euclidiano = (2 + np.cos(2 * t_euclidiano)) * np.cos(3 * t_euclidiano)
    assert not np.allclose(x_pi9, x_euclidiano)