"""
Tests de Física Cuántica Helicoidal Base 9 (v1.1).
Corregido para reflejar cos₉(0) = 8/9 (canon) y evitar falsos positivos en docstrings.
"""

from fractions import Fraction
import importlib
import inspect
import pytest

from base9.cuantica import (
    I9, I9_NEG, I9_CUAD, I9_UNIDAD,
    mult_complejo, euler_helicoidal,
    funcion_onda, schrodinger_libre,
    niveles_energia, niveles_hidrogeno, niveles_oscilador,
    incertidumbre, espin, entrelazamiento,
    decoherencia, integral_camino,
)
from base9.constantes import PHI9, THETA9, F0
from base9.fisica import H9, ALPHA9


# ============================================================
# UTILIDADES
# ============================================================

def _modulo():
    return importlib.import_module("base9.cuantica")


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
# TESTS DE i₉
# ============================================================

def test_i9_definicion():
    assert I9 == (Fraction(0), Fraction(1))


def test_i9_cuadrado():
    assert mult_complejo(I9, I9) == I9_CUAD
    assert I9_CUAD == (Fraction(-1), Fraction(0))


def test_i9_cubo():
    assert mult_complejo(I9_CUAD, I9) == I9_NEG


def test_i9_cuarta():
    assert mult_complejo(I9_NEG, I9) == I9_UNIDAD


# ============================================================
# TESTS DE EULER (Corregidos: cos₉(0) = 8/9)
# ============================================================

def test_euler_helicoidal_0():
    """e₉^{i₉·0} = (cos₉0, sin₉0) = (8/9, 0)."""
    assert euler_helicoidal(0) == (Fraction(8, 9), Fraction(0))


def test_euler_helicoidal_36():
    """e₉^{i₉·36} = (cos₉36, sin₉36) = (8/9, 4/9)."""
    assert euler_helicoidal(36) == (Fraction(8, 9), Fraction(4, 9))


def test_euler_helicoidal_redondeo():
    """e₉^{i₉·18} se redondea a 0: e₉^{i₉·0} = (8/9, 0)."""
    assert euler_helicoidal(18) == (Fraction(8, 9), Fraction(0))


# ============================================================
# TESTS DE FUNCIÓN DE ONDA
# ============================================================

def test_funcion_onda_es_tupla_fraction():
    resultado = funcion_onda(1, 1, 1, 0, 0)
    assert isinstance(resultado, tuple)
    assert len(resultado) == 2
    assert isinstance(resultado[0], Fraction)
    assert isinstance(resultado[1], Fraction)


def test_funcion_onda_reticula():
    """x=36, k=1, omega=0, t=0 → fase=36 → (cos₉36, sin₉36) = (8/9, 4/9)."""
    resultado = funcion_onda(1, 1, 0, 36, 0)
    assert resultado == (Fraction(8, 9), Fraction(4, 9))


def test_schrodinger_libre():
    resultado = schrodinger_libre(1, 1, 36, 0)
    assert isinstance(resultado, tuple)


# ============================================================
# TESTS DE CUANTIZACIÓN
# ============================================================

def test_niveles_energia():
    """E_{n=1, k=0} = f₀ = 40.5."""
    assert niveles_energia(1) == F0


def test_niveles_energia_con_k():
    """E_{n=1, k=1} = 40.5 · 16/9 = 72."""
    assert niveles_energia(1, 1) == F0 * PHI9
    assert niveles_energia(1, 1) == Fraction(72)


def test_niveles_hidrogeno():
    """Hidrógeno nivel 1: -13.6 · 81/256 = -1101.6 / 256."""
    resultado = niveles_hidrogeno(1)
    assert resultado == Fraction(-11016, 2560)


def test_niveles_oscilador():
    """Oscilador n=0: ℏ₉ · ω₉ · 1/2."""
    resultado = niveles_oscilador(0, 1)
    assert resultado == H9 * Fraction(1, 2)


# ============================================================
# TESTS DE INCERTIDUMBRE
# ============================================================

def test_incertidumbre_valida():
    """df=1, dt=1: 1·1 = 1 >= 1/324."""
    assert incertidumbre(1, 1) == Fraction(1)


def test_incertidumbre_limite():
    """df=1/324, dt=1: producto = 1/324."""
    resultado = incertidumbre(Fraction(1, THETA9), 1)
    assert resultado == Fraction(1, THETA9)


def test_incertidumbre_error():
    """df=1/1000, dt=1: producto < 1/324 → error."""
    with pytest.raises(ValueError):
        incertidumbre(Fraction(1, 1000), 1)


# ============================================================
# TESTS DE ESPÍN
# ============================================================

def test_espin():
    """s₉ = 1/2 · α₉ = 1/2 · 8/121 = 4/121."""
    assert espin() == Fraction(4, 121)


def test_espin_con_alpha():
    assert espin(Fraction(1, 2)) == Fraction(1, 4)


# ============================================================
# TESTS DE ENTRELAZAMIENTO
# ============================================================

def test_entrelazamiento_verdadero():
    """f1 = f2 · φ₉^1 → entrelazadas."""
    assert entrelazamiento(F0 * PHI9, F0, 1) is True


def test_entrelazamiento_falso():
    assert entrelazamiento(F0 * 2, F0, 1) is False


# ============================================================
# TESTS DE DECOHERENCIA
# ============================================================

def test_decoherencia():
    """rho(t) = 1 · φ₉^(-1·1) = 9/16."""
    resultado = decoherencia(1, 1, 1)
    assert resultado == PHI9 ** (-1)
    assert resultado == Fraction(9, 16)


def test_decoherencia_con_k():
    resultado = decoherencia(1, 1, 1, 1)
    assert resultado == (PHI9 ** (-1)) * PHI9


# ============================================================
# TESTS DE INTEGRAL DE CAMINO (Corregidos)
# ============================================================

def test_integral_camino_una_accion():
    """K = e₉^{i₉S/ℏ₉}."""
    resultado = integral_camino([H9])  # S = ℏ₉ → fase = 1
    assert resultado == euler_helicoidal(1)


def test_integral_camino_dos_acciones():
    """K = e₉^{i₉·0} ⊕ e₉^{i₉·0} = (16/9, 0)."""
    resultado = integral_camino([0, 0])
    assert resultado == (Fraction(16, 9), Fraction(0))


# ============================================================
# TESTS DE COHERENCIA CON EL CANON
# ============================================================

def test_no_usa_sqrt_menos_1():
    codigo = _codigo_sin_comentarios()
    assert "sqrt(-1)" not in codigo
    assert "cmath" not in codigo


def test_no_usa_2pi():
    codigo = _codigo_sin_comentarios()
    assert "2 * PI9" not in codigo
    assert "2*PI9" not in codigo


def test_no_usa_euclidiano():
    codigo = _codigo_sin_comentarios()
    assert "math.exp" not in codigo
    assert "np.exp" not in codigo
    assert "math.pi" not in codigo


def test_usa_i9():
    codigo = _codigo_sin_comentarios()
    assert "I9 = " in codigo
    assert "(Fraction(0), Fraction(1))" in codigo


def test_usa_h9():
    codigo = _codigo_sin_comentarios()
    assert "H9" in codigo