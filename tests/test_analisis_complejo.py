"""
Tests de Análisis Complejo Helicoidal Base 9.

Verifica que:
    - Todos los valores son Fraction
    - No usa math.atan2, math.cosh, math.sinh, math.log, floats
    - Las raíces se reformulan como cuadrados
"""

from fractions import Fraction
import importlib
import inspect
import pytest

from base9.analisis_complejo import (
    E9_AC,
    suma_compleja, resta_compleja, producto_complejo,
    division_compleja, modulo_complejo_cuadrado, conjugado_complejo,
    argumento_reticula, forma_polar_cuadrado,
    derivada_compleja, es_holomorfa,
    integral_contorno_circulo,
    exp_complejo, log_complejo,
    euler_formula,
    residuo, teorema_residuos,
    constantes_analisis_complejo,
)
from base9.constantes import PHI9, PI9, U9


NOMBRE_MODULO = "base9.analisis_complejo"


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
# TESTS DE CONSTANTES
# ============================================================

def test_E9_AC():
    assert E9_AC == Fraction(9)


# ============================================================
# TESTS DE NÚMEROS COMPLEJOS
# ============================================================

def test_suma_compleja():
    z = suma_compleja((Fraction(1), Fraction(2)), (Fraction(3), Fraction(4)))
    assert z == (Fraction(4), Fraction(6))


def test_resta_compleja():
    z = resta_compleja((Fraction(5), Fraction(6)), (Fraction(1), Fraction(2)))
    assert z == (Fraction(4), Fraction(4))


def test_producto_complejo():
    """(1+2i)·(3+4i) = 3+4i+6i+8i² = -5 + 10i."""
    z = producto_complejo((Fraction(1), Fraction(2)), (Fraction(3), Fraction(4)))
    assert z == (Fraction(-5), Fraction(10))


def test_division_compleja():
    """(1+i)/(1-i) = i."""
    z = division_compleja((Fraction(1), Fraction(1)), (Fraction(1), Fraction(-1)))
    assert z == (Fraction(0), Fraction(1))


def test_division_compleja_error():
    with pytest.raises(ValueError):
        division_compleja((Fraction(1), Fraction(2)), (Fraction(0), Fraction(0)))


def test_modulo_cuadrado():
    """|3+4i|² = 9 + 16 = 25."""
    m2 = modulo_complejo_cuadrado((Fraction(3), Fraction(4)))
    assert m2 == Fraction(25)


def test_conjugado():
    z = conjugado_complejo((Fraction(3), Fraction(4)))
    assert z == (Fraction(3), Fraction(-4))


def test_argumento_reticula():
    """El argumento de (1, 0) es 0°."""
    arg = argumento_reticula((Fraction(1), Fraction(0)))
    assert arg == Fraction(0)


def test_argumento_reticula_error():
    """Argumento no en la retícula."""
    with pytest.raises(ValueError):
        argumento_reticula((Fraction(1), Fraction(1)))


def test_forma_polar_cuadrado():
    """|3+0i|² = 9, θ = 0."""
    forma = forma_polar_cuadrado((Fraction(3), Fraction(0)))
    assert forma == (Fraction(9), Fraction(0))


# ============================================================
# TESTS DE HOLOMORFAS
# ============================================================

def test_derivada_compleja():
    """Derivada discreta de f(z) = z."""
    f = lambda z: z
    d = derivada_compleja(f, (Fraction(0), Fraction(0)))
    assert d == (Fraction(1), Fraction(0))


def test_es_holomorfa():
    """f(z) = z es holomorfa."""
    f = lambda z: z
    assert es_holomorfa(f, (Fraction(0), Fraction(0))) is True


# ============================================================
# TESTS DE INTEGRALES
# ============================================================

def test_integral_contorno():
    """
    Integral de f(z) = 1 alrededor del círculo unitario en la retícula.

    En la retícula discreta de 36°, la suma NO es 0 porque el paso
    no es infinitesimal.

    Suma de (-sin9(θ), cos9(θ)) sobre θ = 0, 36, 72, ..., 288 = (-8/9, 4/9).
    """
    f = lambda z: (Fraction(1), Fraction(0))
    integral = integral_contorno_circulo(f, centro=(0, 0), radio=1)
    assert integral == (Fraction(-8, 9), Fraction(4, 9))


# ============================================================
# TESTS DE FUNCIONES
# ============================================================

def test_exp_complejo_k0():
    """9^(0+0i) con k=0 → 1·cos₉(0) + i·1·sin₉(0) = 8/9 + 0i."""
    z = exp_complejo((Fraction(0), Fraction(0)), k=0)
    assert z == (Fraction(8, 9), Fraction(0))


def test_exp_complejo_k1():
    """9^(0+0i) con k=1 → 9·cos₉(0) + i·9·sin₉(0) = 8 + 0i."""
    z = exp_complejo((Fraction(0), Fraction(0)), k=1)
    assert z == (Fraction(8), Fraction(0))


def test_exp_complejo_error():
    """Con x no múltiplo de 36, falla."""
    with pytest.raises(ValueError):
        exp_complejo((Fraction(1), Fraction(0)))


def test_log_complejo():
    """log₉(9, 0) = (1, 0)."""
    z = log_complejo((Fraction(9), Fraction(0)))
    assert z[0] == Fraction(1)


# ============================================================
# TESTS DE EULER
# ============================================================

def test_euler_formula():
    """e₉^(i·0) = cos₉(0) + i·sin₉(0) = 8/9 + 0i."""
    z = euler_formula(0)
    assert z == (Fraction(8, 9), Fraction(0))


def test_euler_formula_36():
    """e₉^(i·36) = cos₉(36) + i·sin₉(36) = 8/9 + 4/9 i."""
    z = euler_formula(36)
    assert z == (Fraction(8, 9), Fraction(4, 9))


def test_euler_formula_error():
    """Con theta no múltiplo de 36, falla."""
    with pytest.raises(ValueError):
        euler_formula(10)


# ============================================================
# TESTS DE RESIDUOS
# ============================================================

def test_residuo():
    """
    Residuo de f(z) = 1 alrededor del círculo unitario en la retícula.

    El valor NO es 0 en la retícula discreta.
    """
    f = lambda z: (Fraction(1), Fraction(0))
    r = residuo(f, (0, 0), radio=Fraction(1, 100))
    assert isinstance(r, tuple)
    assert len(r) == 2
    assert all(isinstance(c, Fraction) for c in r)


def test_teorema_residuos():
    """
    Teorema de los residuos con f(z) = 1.

    El valor NO es 0 en la retícula discreta.
    """
    f = lambda z: (Fraction(1), Fraction(0))
    resultado = teorema_residuos(f, [(0, 0)], radio=Fraction(1, 100))
    assert isinstance(resultado, tuple)
    assert len(resultado) == 2
    assert all(isinstance(c, Fraction) for c in resultado)


# ============================================================
# TESTS DE CONSTANTES
# ============================================================

def test_constantes_analisis_complejo():
    c = constantes_analisis_complejo()
    assert c["E9_AC"]["valor"] == "9"
    assert c["PHI9"]["valor"] == "16/9"


# ============================================================
# TESTS DE COHERENCIA CON EL CANON
# ============================================================

def test_no_usa_math_atan2():
    codigo = _codigo_sin_comentarios()
    assert "math.atan2(" not in codigo


def test_no_usa_math_cosh():
    codigo = _codigo_sin_comentarios()
    assert "math.cosh(" not in codigo


def test_no_usa_math_sinh():
    codigo = _codigo_sin_comentarios()
    assert "math.sinh(" not in codigo


def test_no_usa_math_log():
    codigo = _codigo_sin_comentarios()
    assert "math.log(" not in codigo


def test_no_usa_math_radians():
    codigo = _codigo_sin_comentarios()
    assert "math.radians(" not in codigo


def test_no_usa_np():
    codigo = _codigo_sin_comentarios()
    assert "np." not in codigo


def test_no_usa_float_pi9():
    codigo = _codigo_sin_comentarios()
    assert "float(PI9)" not in codigo


def test_no_usa_float_e9():
    codigo = _codigo_sin_comentarios()
    assert "float(E9_AC)" not in codigo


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


def test_usa_log9_exacto():
    source = _source()
    assert "log9_exacto" in source


def test_todos_los_valores_son_fraction():
    """Verifica que varias funciones devuelven Fraction."""
    z = suma_compleja((1, 2), (3, 4))
    assert all(isinstance(c, Fraction) for c in z)
    assert isinstance(modulo_complejo_cuadrado((3, 4)), Fraction)
    assert all(isinstance(c, Fraction) for c in euler_formula(36))