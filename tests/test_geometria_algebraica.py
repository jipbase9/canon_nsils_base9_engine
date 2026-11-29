"""
Tests de Geometría Algebraica Helicoidal Base 9.

Verifica que:
    - Todos los valores son Fraction
    - No usa np.linspace, np.cos, np.sin, np.sqrt, np.cross
    - No usa float(PI9), float(PHI9)
    - Las funciones con raíz devuelven el cuadrado
"""

from fractions import Fraction
import importlib
import inspect
import pytest

from base9.geometria_algebraica import (
    polinomio_homogeneo,
    evaluar_polinomio,
    variedad_afin,
    anillo_polinomios,
    curva_eliptica_cuadrado,
    curva_fermat,
    parabola_helicoidal,
    hiperbola_helicoidal_cuadrado,
    ideal_generado,
    base_grobner_simple,
    division_polinomios,
    punto_proyectivo,
    recta_proyectiva,
    interseccion_rectas,
    plano_proyectivo,
    superficie_cuadrica,
    superficie_helicoidal_algebraica,
    dimension_variedad,
    grado_curva,
)
from base9.constantes import PHI9, PI9, T9, U9, THETA9


# ============================================================
# UTILIDADES
# ============================================================

NOMBRE_MODULO = "base9.geometria_algebraica"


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
# TESTS DE POLINOMIOS
# ============================================================

def test_polinomio_homogeneo():
    """Devuelve lista de Fraction."""
    p = polinomio_homogeneo([1, 2, 3])
    assert all(isinstance(c, Fraction) for c in p)
    assert p == [Fraction(1), Fraction(2), Fraction(3)]


def test_evaluar_polinomio():
    """Evalúa p(x) = x² + 2x + 3 en x=2."""
    p = [1, 2, 3]  # x² + 2x + 3
    resultado = evaluar_polinomio(p, 2)
    assert resultado == Fraction(4 + 4 + 3)


def test_evaluar_polinomio_fraction():
    """El resultado es Fraction."""
    resultado = evaluar_polinomio([1, 0, 0], 3)
    assert isinstance(resultado, Fraction)
    assert resultado == Fraction(9)


def test_evaluar_polinomio_constante():
    """p(x) = 5, evalúa en cualquier x → 5."""
    resultado = evaluar_polinomio([5], 10)
    assert resultado == Fraction(5)


# ============================================================
# TESTS DE VARIEDADES Y ANILLOS
# ============================================================

def test_variedad_afin():
    """Estructura de datos de variedad afín."""
    v = variedad_afin({"generadores": []}, 2)
    assert v["n_variables"] == 2
    assert "ideal" in v


def test_anillo_polinomios():
    """Estructura de datos del anillo."""
    a = anillo_polinomios(3)
    assert a["n_variables"] == 3
    assert "K[x1..x3]" in a["nombre"]


# ============================================================
# TESTS DE CURVAS
# ============================================================

def test_curva_eliptica_cuadrado():
    """y² = x³ + ax + b."""
    y2 = curva_eliptica_cuadrado(2, 1, 1)
    # 8 + 2 + 1 = 11
    assert y2 == Fraction(11)


def test_curva_eliptica_cuadrado_fraction():
    """El resultado es Fraction."""
    y2 = curva_eliptica_cuadrado(Fraction(3, 2), Fraction(1, 2), Fraction(1))
    assert isinstance(y2, Fraction)


def test_curva_fermat():
    """La curva de Fermat devuelve puntos (x, y)."""
    puntos = curva_fermat(2)
    assert len(puntos) == 9
    for x, y in puntos:
        assert isinstance(x, Fraction)
        assert isinstance(y, Fraction)


def test_curva_fermat_punto_inicial():
    """En t=0: x=cos9(0)=8/9, y=sin9(0)=0."""
    puntos = curva_fermat(2)
    x, y = puntos[0]
    assert x == Fraction(8, 9)
    assert y == Fraction(0)


def test_parabola_helicoidal():
    """y = a·x²."""
    y = parabola_helicoidal(2, 3)
    assert y == Fraction(18)
    assert isinstance(y, Fraction)


def test_hiperbola_helicoidal_cuadrado():
    """y² = b²(x²/a² - 1)."""
    y2 = hiperbola_helicoidal_cuadrado(2, 3, 4)
    # b²(x²/a² - 1) = 9(16/4 - 1) = 9(4-1) = 27
    assert y2 == Fraction(27)


# ============================================================
# TESTS DE IDEALES
# ============================================================

def test_ideal_generado():
    """Estructura de datos del ideal."""
    i = ideal_generado([[1, 0], [1, 1]])
    assert "generadores" in i


def test_base_grobner_simple():
    """Devuelve los generadores."""
    i = ideal_generado([[1, 0], [1, 1]])
    b = base_grobner_simple(i)
    assert b == [[1, 0], [1, 1]]


def test_division_polinomios():
    """División de polinomios: (x²-1)/(x-1) = x+1."""
    dividendo = [1, 0, -1]  # x² - 1
    divisor = [1, -1]        # x - 1
    cociente, resto = division_polinomios(dividendo, divisor)
    # (x²-1)/(x-1) = x+1, resto = 0
    assert cociente == [Fraction(1), Fraction(1)]
    assert all(r == Fraction(0) for r in resto)


def test_division_polinomios_fraction():
    """Todos los valores son Fraction."""
    cociente, resto = division_polinomios([1, 1], [1])
    for c in cociente:
        assert isinstance(c, Fraction)
    for r in resto:
        assert isinstance(r, Fraction)


# ============================================================
# TESTS DE PROYECTIVA
# ============================================================

def test_punto_proyectivo():
    """Devuelve (x, y, z) como Fraction."""
    p = punto_proyectivo(1, 2, 3)
    assert p == (Fraction(1), Fraction(2), Fraction(3))


def test_recta_proyectiva():
    """Devuelve (a, b, c) como Fraction."""
    r = recta_proyectiva(1, 2, 3)
    assert r == (Fraction(1), Fraction(2), Fraction(3))


def test_interseccion_rectas():
    """Intersección de dos rectas: producto vectorial."""
    r1 = (Fraction(1), Fraction(0), Fraction(0))
    r2 = (Fraction(0), Fraction(1), Fraction(0))
    p = interseccion_rectas(r1, r2)
    # (0·0 - 0·1, 0·0 - 1·0, 1·1 - 0·0) = (0, 0, 1)
    assert p == (Fraction(0), Fraction(0), Fraction(1))


def test_interseccion_rectas_fraction():
    """Todos los valores son Fraction."""
    r1 = (Fraction(1), Fraction(2), Fraction(3))
    r2 = (Fraction(4), Fraction(5), Fraction(6))
    p = interseccion_rectas(r1, r2)
    for c in p:
        assert isinstance(c, Fraction)


def test_plano_proyectivo():
    """Devuelve (a, b, c, d) como Fraction."""
    p = plano_proyectivo(1, 2, 3, 4)
    assert p == (Fraction(1), Fraction(2), Fraction(3), Fraction(4))


# ============================================================
# TESTS DE SUPERFICIES
# ============================================================

def test_superficie_cuadrica():
    """Estructura de datos de la cuádrica."""
    s = superficie_cuadrica(1, 2, 3)
    assert s["a"] == Fraction(1)
    assert s["b"] == Fraction(2)
    assert s["c"] == Fraction(3)


def test_superficie_helicoidal_algebraica():
    """La superficie devuelve puntos con 5 componentes."""
    puntos = superficie_helicoidal_algebraica()
    assert len(puntos) == 81  # 9 × 9
    for punto in puntos:
        assert len(punto) == 5


def test_superficie_helicoidal_algebraica_fraction():
    """Todos los valores son Fraction."""
    puntos = superficie_helicoidal_algebraica()
    for u, v, x, y, z in puntos:
        assert isinstance(u, Fraction)
        assert isinstance(v, Fraction)
        assert isinstance(x, Fraction)
        assert isinstance(y, Fraction)
        assert isinstance(z, Fraction)


# ============================================================
# TESTS DE DIMENSIÓN Y GRADO
# ============================================================

def test_dimension_variedad_pocos_puntos():
    """Con menos puntos que variables, dimensión = 0."""
    puntos = [(Fraction(0), Fraction(0))]
    d = dimension_variedad(puntos, n_variables=2)
    assert d == 0


def test_dimension_variedad_puntos_colineales():
    """Puntos en una recta → dimensión 1."""
    puntos = [
        (Fraction(0), Fraction(0)),
        (Fraction(1), Fraction(1)),
        (Fraction(2), Fraction(2)),
    ]
    d = dimension_variedad(puntos, n_variables=2)
    assert d == 1


def test_dimension_variedad_plano():
    """Puntos en un plano 2D → dimensión 2."""
    puntos = [
        (Fraction(0), Fraction(0)),
        (Fraction(1), Fraction(0)),
        (Fraction(0), Fraction(1)),
    ]
    d = dimension_variedad(puntos, n_variables=2)
    assert d == 2


def test_grado_curva():
    """El grado es el número de coeficientes menos 1."""
    assert grado_curva([1, 2, 3]) == 2
    assert grado_curva([1, 0, 0, 0]) == 3
    assert grado_curva([5]) == 0


def test_grado_curva_ceros_iniciales():
    """Los ceros iniciales no cuentan."""
    assert grado_curva([0, 0, 1, 2, 3]) == 2


# ============================================================
# TESTS DE COHERENCIA CON EL CANON
# ============================================================

def test_no_usa_np_linspace():
    codigo = _codigo_sin_comentarios()
    assert "np.linspace(" not in codigo


def test_no_usa_np_cos_sin():
    codigo = _codigo_sin_comentarios()
    assert "np.cos(" not in codigo
    assert "np.sin(" not in codigo


def test_no_usa_np_sqrt():
    codigo = _codigo_sin_comentarios()
    assert "np.sqrt(" not in codigo


def test_no_usa_np_cross():
    codigo = _codigo_sin_comentarios()
    assert "np.cross(" not in codigo


def test_no_usa_np_linalg():
    codigo = _codigo_sin_comentarios()
    assert "np.linalg" not in codigo


def test_no_usa_np_array():
    codigo = _codigo_sin_comentarios()
    assert "np.array(" not in codigo


def test_no_usa_float():
    codigo = _codigo_sin_comentarios()
    lineas = codigo.split("\n")
    for linea in lineas:
        if "float(" in linea:
            assert False, f"Encontrado float( en: {linea}"


def test_no_usa_360():
    codigo = _codigo_sin_comentarios()
    assert "360" not in codigo


def test_no_usa_pi_euclidiano():
    codigo = _codigo_sin_comentarios()
    assert "3.14" not in codigo


def test_usa_PHI9():
    source = _source()
    assert "PHI9" in source


def test_usa_sin9_cos9():
    source = _source()
    assert "sin9" in source
    assert "cos9" in source


def test_todos_los_valores_son_fraction():
    """Verifica que varias funciones devuelven Fraction."""
    assert all(isinstance(c, Fraction) for c in polinomio_homogeneo([1, 2, 3]))
    assert isinstance(evaluar_polinomio([1, 2, 3], 2), Fraction)
    assert isinstance(curva_eliptica_cuadrado(2, 1, 1), Fraction)
    assert isinstance(parabola_helicoidal(2, 3), Fraction)
    assert isinstance(hiperbola_helicoidal_cuadrado(2, 3, 4), Fraction)
    assert isinstance(grado_curva([1, 2, 3]), int)