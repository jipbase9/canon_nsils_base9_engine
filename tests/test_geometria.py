"""
Tests de Geometría Helicoidal Base 9.

Verifica que:
    - Todos los valores son Fraction
    - No usa math.sqrt, math.cos, math.sin, math.radians, float(PHI9), float(PI9)
    - Las distancias se reformulan como cuadrados
"""

from fractions import Fraction
import importlib
import inspect
import pytest

from base9.geometria import (
    espiral_logaritmica,
    circunferencia_helicoidal,
    recta_helicoidal,
    poligono_helicoidal,
    distancia_helicoidal_cuadrado,
    cuadratura_circulo,
    triseccion_angulo,
    duplicacion_cubo,
    pitagoras_helicoidal_cuadrado,
    suma_angulos_triangulo,
    area_circulo_helicoidal,
    ecuacion_maestra,
)
from base9.constantes import PHI9, PI9, THETA9, T9, U9


NOMBRE_MODULO = "base9.geometria"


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
# TESTS DE ESPIRAL LOGARÍTMICA
# ============================================================

def test_espiral_logaritmica():
    """La espiral devuelve 9 puntos por defecto."""
    puntos = espiral_logaritmica()
    assert len(puntos) == 9


def test_espiral_logaritmica_fraction():
    """Todos los valores son Fraction."""
    for r, theta in espiral_logaritmica():
        assert isinstance(r, Fraction)
        assert isinstance(theta, Fraction)


def test_espiral_logaritmica_punto_inicial():
    """En k=0: r=r0, theta=0."""
    puntos = espiral_logaritmica(r0=1)
    r, theta = puntos[0]
    assert r == Fraction(1)
    assert theta == Fraction(0)


def test_espiral_logaritmica_crece():
    """El radio crece con θ."""
    puntos = espiral_logaritmica()
    r_0 = puntos[0][0]
    r_1 = puntos[1][0]
    assert r_1 > r_0


# ============================================================
# TESTS DE CIRCUNFERENCIA
# ============================================================

def test_circunferencia():
    """Devuelve 9 puntos."""
    puntos = circunferencia_helicoidal()
    assert len(puntos) == 9


def test_circunferencia_fraction():
    """Todos los valores son Fraction."""
    for r, theta in circunferencia_helicoidal():
        assert isinstance(r, Fraction)
        assert isinstance(theta, Fraction)


# ============================================================
# TESTS DE RECTA HELICOIDAL
# ============================================================

def test_recta_helicoidal():
    """La recta devuelve puntos."""
    puntos = recta_helicoidal(1, 0, 2, 36)
    assert len(puntos) > 0


def test_recta_helicoidal_fraction():
    """Todos los valores son Fraction."""
    for r, theta in recta_helicoidal(1, 0, 2, 36):
        assert isinstance(r, Fraction)
        assert isinstance(theta, Fraction)


def test_recta_helicoidal_error():
    """Con ángulos no múltiplos de 36, falla."""
    with pytest.raises(ValueError):
        recta_helicoidal(1, 10, 2, 36)


# ============================================================
# TESTS DE POLÍGONO
# ============================================================

def test_poligono_helicoidal():
    """Polígono de 4 lados."""
    vertices = poligono_helicoidal(4)
    # 4 vértices + 1 para cerrar
    assert len(vertices) == 5


def test_poligono_helicoidal_fraction():
    """Todos los valores son Fraction."""
    for x, y in poligono_helicoidal(4):
        assert isinstance(x, Fraction)
        assert isinstance(y, Fraction)


def test_poligono_helicoidal_error():
    """Con n_lados que no divide a 324, falla."""
    with pytest.raises(ValueError):
        poligono_helicoidal(5)


# ============================================================
# TESTS DE DISTANCIA (reformulada)
# ============================================================

def test_distancia_cuadrado():
    """d₉² es Fraction."""
    d2 = distancia_helicoidal_cuadrado((1, 0), (2, 36))
    assert isinstance(d2, Fraction)


def test_distancia_cuadrado_mismo_punto():
    """d₉² = 0 si P1 = P2."""
    d2 = distancia_helicoidal_cuadrado((1, 0), (1, 0))
    assert d2 == Fraction(0)


def test_distancia_cuadrado_con_z():
    """d₉² con coordenada z."""
    d2 = distancia_helicoidal_cuadrado((1, 0, 1), (2, 36, 2))
    assert isinstance(d2, Fraction)


# ============================================================
# TESTS DE TEOREMAS
# ============================================================

def test_cuadratura_circulo():
    """L = d · 8/9."""
    L = cuadratura_circulo(9)
    assert L == Fraction(8)


def test_triseccion_angulo():
    """L₂ = L₁/3."""
    L2 = triseccion_angulo(9)
    assert L2 == Fraction(3)


def test_duplicacion_cubo():
    """L₂ = L₁·16/9."""
    L2 = duplicacion_cubo(9)
    assert L2 == Fraction(16)


def test_pitagoras_cuadrado():
    """c₉² es Fraction."""
    c2 = pitagoras_helicoidal_cuadrado(3, 4, k=1)
    assert isinstance(c2, Fraction)


def test_suma_angulos_triangulo():
    """Suma de ángulos."""
    suma = suma_angulos_triangulo(1, cerrado=True, k=0)
    assert suma == Fraction(THETA9)


def test_suma_angulos_triangulo_media():
    """Media espiral."""
    suma = suma_angulos_triangulo(1, cerrado=False, k=0)
    assert suma == Fraction(THETA9, 2)


# ============================================================
# TESTS DE ÁREA Y ECUACIÓN MAESTRA
# ============================================================

def test_area_circulo():
    """A₉ = π₉·(d/2)²."""
    A = area_circulo_helicoidal(9)
    assert A == PI9 * (Fraction(9, 2) ** 2)


def test_ecuacion_maestra():
    """La ecuación maestra devuelve valores."""
    valores = ecuacion_maestra(r0=1, n_max=1, k_max=0, m_max=0, a_max=0)
    assert len(valores) == 3  # n ∈ {-1, 0, 1}
    for v in valores:
        assert isinstance(v, Fraction)


# ============================================================
# TESTS DE COHERENCIA CON EL CANON
# ============================================================

def test_no_usa_math_sqrt():
    codigo = _codigo_sin_comentarios()
    assert "math.sqrt(" not in codigo


def test_no_usa_math_cos_sin():
    codigo = _codigo_sin_comentarios()
    assert "math.cos(" not in codigo
    assert "math.sin(" not in codigo


def test_no_usa_math_radians():
    codigo = _codigo_sin_comentarios()
    assert "math.radians(" not in codigo


def test_no_usa_float_phi9():
    codigo = _codigo_sin_comentarios()
    assert "float(PHI9)" not in codigo


def test_no_usa_float_pi9():
    codigo = _codigo_sin_comentarios()
    assert "float(PI9)" not in codigo


def test_no_usa_float_t9():
    codigo = _codigo_sin_comentarios()
    assert "float(T9)" not in codigo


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
    for r, theta in espiral_logaritmica():
        assert isinstance(r, Fraction)
        assert isinstance(theta, Fraction)
    assert isinstance(cuadratura_circulo(9), Fraction)
    assert isinstance(triseccion_angulo(9), Fraction)
    assert isinstance(duplicacion_cubo(9), Fraction)
    assert isinstance(area_circulo_helicoidal(9), Fraction)