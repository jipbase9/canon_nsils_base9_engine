"""
Tests de Topología Helicoidal Base 9.

Verifica que:
    - Todos los valores son Fraction
    - No usa math.radians, math.sqrt, float(PHI9), 1e-4, 1e-6
    - Distancia al cuadrado en lugar de distancia
"""

from fractions import Fraction
import importlib
import inspect
import pytest

from base9.topologia import (
    EspacioTopologicoHelicoidal,
    distancia_topologica_cuadrado,
    distancia_helicoidal_pura_cuadrado,
    bola_abierta,
    funcion_continua_helicoidal,
    es_abierto_helicoidal,
    es_cerrado_helicoidal,
    clausura_helicoidal,
    interior_helicoidal,
    frontera_helicoidal,
    es_compacto_helicoidal,
    es_conexo_helicoidal,
    grupo_fundamental_circulo,
    grupo_fundamental_esfera,
    puntos_espiral_topologica,
    constantes_topologia,
)
from base9.constantes import PHI9, PI9, THETA9, U9


NOMBRE_MODULO = "base9.topologia"


def _modulo():
    return importlib.import_module(NOMBRE_MODULO)


def _source():
    return inspect.getsource(_modulo())


def _codigo_sin_comentarios():
    source = _source()
    lineas = []
    en_docstring = False
    for linea in source.split("\n"):
        stripped = linea.strip()
        if stripped.startswith('"""') or stripped.startswith("'''"):
            if stripped.count('"""') >= 2 or stripped.count("'''") >= 2:
                continue
            en_docstring = not en_docstring
            continue
        if en_docstring:
            continue
        if stripped.startswith("#"):
            continue
        if not stripped:
            continue
        lineas.append(linea)
    return "\n".join(lineas)


# ============================================================
# TESTS DE ESPACIOS
# ============================================================

def test_espacio_topologico():
    """Crea un espacio topológico."""
    e = EspacioTopologicoHelicoidal("Test", [1, 2, 3])
    assert e.nombre == "Test"
    assert len(e.puntos) == 3


def test_espacio_agregar_abierto():
    """Añade un abierto."""
    e = EspacioTopologicoHelicoidal("Test", [1, 2, 3])
    e.agregar_abierto([1, 2])
    assert e.es_abierto([1, 2])


def test_espacio_es_cerrado():
    """Verifica cerrado."""
    e = EspacioTopologicoHelicoidal("Test", [1, 2, 3])
    e.agregar_abierto([1, 2])
    # El complemento {3} debería ser cerrado
    assert e.es_cerrado([3])


# ============================================================
# TESTS DE DISTANCIA
# ============================================================

def test_distancia_topologica_cuadrado():
    """d₉² con ángulos múltiplos de 36."""
    p1 = (Fraction(1), Fraction(0))
    p2 = (Fraction(2), Fraction(36))
    d2 = distancia_topologica_cuadrado(p1, p2)
    assert isinstance(d2, Fraction)


def test_distancia_topologica_cuadrado_error():
    """Con ángulos no múltiplos de 36, falla."""
    p1 = (Fraction(1), Fraction(10))
    p2 = (Fraction(2), Fraction(36))
    with pytest.raises(ValueError):
        distancia_topologica_cuadrado(p1, p2)


def test_distancia_pura_cuadrado():
    """d₉² sin factor adicional."""
    p1 = (Fraction(1), Fraction(0))
    p2 = (Fraction(2), Fraction(36))
    d2 = distancia_helicoidal_pura_cuadrado(p1, p2)
    # dr = 1, dt = 2·36 - 1·0 = 72
    # d² = 1 + 5184 = 5185
    assert d2 == Fraction(5185)


def test_bola_abierta():
    """La bola devuelve 9 puntos."""
    b = bola_abierta((1, 0), Fraction(1))
    assert len(b) == 9


def test_bola_abierta_fraction():
    """Todos los valores son Fraction."""
    b = bola_abierta((1, 0), Fraction(1))
    for r, theta in b:
        assert isinstance(r, Fraction)
        assert isinstance(theta, Fraction)


# ============================================================
# TESTS DE CONTINUIDAD
# ============================================================

def test_funcion_continua():
    """La función constante es continua."""
    f = lambda x: Fraction(5)
    assert funcion_continua_helicoidal(f, 36) is True


def test_funcion_continua_identidad():
    """La identidad f(x) = x no es continua en el sentido discreto."""
    f = lambda x: x
    # f(0) = 0, f(36) = 36, f(-36) = -36
    # No son iguales
    assert funcion_continua_helicoidal(f, 36) is False


def test_funcion_continua_error():
    """Con x no múltiplo de 36, falla."""
    f = lambda x: Fraction(5)
    with pytest.raises(ValueError):
        funcion_continua_helicoidal(f, 10)


# ============================================================
# TESTS DE ABIERTOS Y CERRADOS
# ============================================================

def test_es_abierto_helicoidal():
    """Verifica abierto."""
    e = EspacioTopologicoHelicoidal("Test", [1, 2, 3])
    e.agregar_abierto([1, 2])
    assert es_abierto_helicoidal(e, [1, 2]) is True
    assert es_abierto_helicoidal(e, [1]) is False


def test_clausura_interior_frontera():
    """Clausura, interior y frontera."""
    e = EspacioTopologicoHelicoidal("Test", [1, 2, 3])
    e.agregar_abierto([1, 2])
    cl = clausura_helicoidal(e, [1, 2])
    inte = interior_helicoidal(e, [1, 2])
    fr = frontera_helicoidal(e, [1, 2])
    assert cl == {1, 2}
    assert inte == {1, 2}
    assert fr == set()


# ============================================================
# TESTS DE COMPACIDAD Y CONEXIDAD
# ============================================================

def test_es_compacto():
    """Un conjunto finito es compacto."""
    assert es_compacto_helicoidal([1, 2, 3]) is True


def test_es_conexo():
    """Un conjunto con más de 1 punto es conexo."""
    assert es_conexo_helicoidal([1, 2, 3]) is True
    assert es_conexo_helicoidal([1]) is False


# ============================================================
# TESTS DE HOMOTOPÍA
# ============================================================

def test_grupo_fundamental_circulo():
    """π₁(S¹₉) ≅ ℤ₉."""
    assert grupo_fundamental_circulo() == "Z9"


def test_grupo_fundamental_esfera():
    """π₁(Sⁿ₉)."""
    assert grupo_fundamental_esfera(1) == "Z9"
    assert grupo_fundamental_esfera(2) == "{0}"
    assert grupo_fundamental_esfera(3) == "{0}"


# ============================================================
# TESTS DE ESPIRAL
# ============================================================

def test_puntos_espiral_topologica():
    """La espiral devuelve 9 puntos."""
    puntos = puntos_espiral_topologica()
    assert len(puntos) == 9


def test_puntos_espiral_fraction():
    """Todos los valores son Fraction."""
    puntos = puntos_espiral_topologica()
    for r, theta in puntos:
        assert isinstance(r, Fraction)
        assert isinstance(theta, Fraction)


def test_puntos_espiral_crece():
    """El radio crece con θ."""
    puntos = puntos_espiral_topologica()
    r_0 = puntos[0][0]
    r_1 = puntos[1][0]
    assert r_1 > r_0


# ============================================================
# TESTS DE CONSTANTES
# ============================================================

def test_constantes_topologia():
    c = constantes_topologia()
    assert c["THETA9"]["valor"] == "324°"
    assert c["U9"]["valor"] == "36°"


# ============================================================
# TESTS DE COHERENCIA CON EL CANON
# ============================================================

def test_no_usa_math_radians():
    codigo = _codigo_sin_comentarios()
    assert "math.radians(" not in codigo


def test_no_usa_math_sqrt():
    codigo = _codigo_sin_comentarios()
    assert "math.sqrt(" not in codigo


def test_no_usa_math_log():
    codigo = _codigo_sin_comentarios()
    assert "math.log(" not in codigo


def test_no_usa_float():
    codigo = _codigo_sin_comentarios()
    lineas = codigo.split("\n")
    for linea in lineas:
        if "float(" in linea:
            assert False, f"Encontrado float( en: {linea}"


def test_no_usa_1e_4():
    codigo = _codigo_sin_comentarios()
    assert "1e-4" not in codigo


def test_no_usa_1e_6():
    codigo = _codigo_sin_comentarios()
    assert "1e-6" not in codigo


def test_no_usa_360():
    codigo = _codigo_sin_comentarios()
    assert "360" not in codigo


def test_no_usa_pi_euclidiano():
    codigo = _codigo_sin_comentarios()
    assert "3.14" not in codigo


def test_usa_fraction():
    source = _source()
    assert "Fraction" in source


def test_usa_sin9_cos9():
    source = _source()
    assert "sin9" in source
    assert "cos9" in source


def test_todos_los_valores_son_fraction():
    """Verifica que varias funciones devuelven Fraction."""
    p1 = (Fraction(1), Fraction(0))
    p2 = (Fraction(2), Fraction(36))
    assert isinstance(distancia_topologica_cuadrado(p1, p2), Fraction)
    assert isinstance(distancia_helicoidal_pura_cuadrado(p1, p2), Fraction)
    for r, theta in puntos_espiral_topologica():
        assert isinstance(r, Fraction)
        assert isinstance(theta, Fraction)