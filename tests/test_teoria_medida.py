"""
Tests de Teoria de la Medida Helicoidal Base 9.

Verifica:
    - Sigma-algebras
    - Medidas (Lebesgue, Dirac, contadora)
    - Integral de Lebesgue
    - Conjuntos medibles
    - Convergencia (casi segura, en medida)
    - Teoremas (monotona, dominada)
    - Canon puro: sin math, sin floats operativos
"""

import numpy as np
import pytest

from base9.teoria_medida import (
    SigmaAlgebra,
    Medida,
    medida_lebesgue_intervalo,
    medida_dirac,
    medida_contadora,
    integral_lebesgue,
    integral_simple,
    es_medible_cero,
    casi_todas_partes,
    convergencia_casi_segura,
    convergencia_en_medida,
    teorema_convergencia_monotona,
    teorema_convergencia_dominada,
)


# ============================================================
# 1. SIGMA-ALGEBRAS
# ============================================================

def test_sigma_algebra_creacion():
    """Debe contener vacio y X."""
    sigma = SigmaAlgebra({1, 2, 3})
    assert sigma.es_sigma_algebra() is True


def test_sigma_algebra_agregar():
    """Agrega un conjunto y su complemento."""
    sigma = SigmaAlgebra({1, 2, 3})
    sigma.agregar({1})
    assert frozenset({1}) in sigma.conjuntos
    assert frozenset({2, 3}) in sigma.conjuntos


def test_sigma_algebra_cerrada_complemento():
    """Debe ser cerrada bajo complemento."""
    sigma = SigmaAlgebra({1, 2, 3, 4})
    sigma.agregar({1, 2})
    assert sigma.es_sigma_algebra() is True


def test_sigma_algebra_repr():
    """Representacion en string."""
    sigma = SigmaAlgebra({1, 2})
    assert "SigmaAlgebra" in repr(sigma)


# ============================================================
# 2. MEDIDAS
# ============================================================

def test_medida_creacion():
    """Crea medida con sigma-algebra."""
    sigma = SigmaAlgebra({1, 2, 3})
    mu = Medida("test", sigma)
    assert mu.nombre == "test"


def test_medida_asignar_y_medir():
    """Asigna y mide."""
    sigma = SigmaAlgebra({1, 2, 3})
    mu = Medida("test", sigma)
    mu.asignar({1, 2}, 5)
    assert mu.medir({1, 2}) == 5


def test_medida_vacia_es_cero():
    """La medida del vacio es cero."""
    sigma = SigmaAlgebra({1, 2, 3})
    mu = Medida("test", sigma)
    assert mu.medir(set()) == 0


def test_medida_negativa_no_es_medida():
    """Medida negativa viola axiomas."""
    sigma = SigmaAlgebra({1, 2, 3})
    mu = Medida("test", sigma)
    mu.asignar({1}, -1)
    assert mu.es_medida() is False


# ============================================================
# 3. MEDIDAS ESPECIFICAS
# ============================================================

def test_medida_lebesgue_intervalo():
    """Medida de Lebesgue: b - a."""
    assert medida_lebesgue_intervalo(0, 1) == 1
    assert medida_lebesgue_intervalo(2, 5) == 3


def test_medida_dirac_punto_en_A():
    """delta_p(A) = 1 si p en A."""
    assert medida_dirac(1, {1, 2, 3}) == 1


def test_medida_dirac_punto_no_en_A():
    """delta_p(A) = 0 si p no en A."""
    assert medida_dirac(5, {1, 2, 3}) == 0


def test_medida_contadora():
    """Cuenta elementos."""
    assert medida_contadora({1, 2, 3}) == 3
    assert medida_contadora(set()) == 0


# ============================================================
# 4. INTEGRAL DE LEBESGUE
# ============================================================

def test_integral_lebesgue_constante():
    """Integral de f(x)=1 en [0,1] = 1."""
    f = lambda x: 1.0
    resultado = integral_lebesgue(f, 0, 1, n=1000)
    assert abs(resultado - 1) < 0.01


def test_integral_lebesgue_lineal():
    """Integral de f(x)=x en [0,1] = 0.5."""
    f = lambda x: x
    resultado = integral_lebesgue(f, 0, 1, n=1000)
    assert abs(resultado - 0.5) < 0.01


def test_integral_simple():
    """Integral de funcion simple: Sum a_i * mu(A_i)."""
    resultado = integral_simple(None, [1, 2, 3], [0.1, 0.2, 0.3])
    assert abs(resultado - (1*0.1 + 2*0.2 + 3*0.3)) < 1e-9


# ============================================================
# 5. CONJUNTOS MEDIBLES
# ============================================================

def test_es_medible_cero():
    """Verifica si un conjunto tiene medida cero."""
    sigma = SigmaAlgebra({1, 2, 3})
    mu = Medida("test", sigma)
    mu.asignar({1, 2}, 0)
    assert es_medible_cero({1, 2}, mu) is True


def test_casi_todas_partes():
    """Propiedad se cumple en todos los puntos."""
    resultado = casi_todas_partes(lambda x: x > 0, [1, 2, 3], None)
    assert resultado is True


def test_casi_todas_partes_falla():
    """Propiedad falla en algun punto."""
    resultado = casi_todas_partes(lambda x: x > 0, [1, -1, 3], None)
    assert resultado is False


# ============================================================
# 6. CONVERGENCIA
# ============================================================

def test_convergencia_casi_segura():
    """Sucesion que converge al limite."""
    sucesion = [1.0, 1.0, 1.0, 1.0, 1.0]
    assert convergencia_casi_segura(sucesion, 1.0) is True


def test_convergencia_casi_segura_falla():
    """Sucesion que no converge."""
    sucesion = [0.0, 0.5, 1.0, 1.5, 2.0]
    assert convergencia_casi_segura(sucesion, 1.0) is False


def test_convergencia_casi_segura_vacia():
    """Sucesion vacia devuelve False."""
    assert convergencia_casi_segura([], 1.0) is False


def test_convergencia_en_medida():
    """Sucesion que converge en medida."""
    sucesion = [1.0] * 100
    assert convergencia_en_medida(sucesion, 1.0) is True


def test_convergencia_en_medida_vacia():
    """Sucesion vacia devuelve False."""
    assert convergencia_en_medida([], 1.0) is False


# ============================================================
# 7. TEOREMAS
# ============================================================

def test_convergencia_monotona():
    """Funciones monotonas crecientes."""
    f1 = lambda x: 1
    f2 = lambda x: 2
    f3 = lambda x: 3
    assert teorema_convergencia_monotona([f1, f2, f3], 0) is True


def test_convergencia_monotona_falla():
    """Funciones no monotonas."""
    f1 = lambda x: 3
    f2 = lambda x: 2
    f3 = lambda x: 1
    assert teorema_convergencia_monotona([f1, f2, f3], 0) is False


def test_convergencia_dominada():
    """Funciones acotadas por M."""
    f1 = lambda x: 1
    f2 = lambda x: 2
    f3 = lambda x: 3
    assert teorema_convergencia_dominada([f1, f2, f3], 0, M=5) is True


def test_convergencia_dominada_falla():
    """Funcion que excede M."""
    f1 = lambda x: 10
    assert teorema_convergencia_dominada([f1], 0, M=5) is False