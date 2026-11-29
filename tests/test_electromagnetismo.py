"""
Tests de Electromagnetismo Helicoidal Base 9.

REFORMULACIÓN CANON:
    - resonancia_lc → resonancia_lc_cuadrado
    - vector_poynting → vector_poynting_canonico
    - Sin numpy, sin math, sin float
"""

from fractions import Fraction
import pytest

from base9.electromagnetismo import (
    EPSILON_0_9, MU_0_9, C_9, E_9, Z_0_9, K_E_9,
    fuerza_coulomb, campo_electrico, potencial_electrico,
    energia_potencial_electrica,
    ley_gauss_flujo, ley_gauss_campo,
    campo_magnetico_hilo, campo_magnetico_solenoide,
    campo_magnetico_espira,
    fem_inducida, flujo_magnetico,
    onda_em_1d, campo_magnetico_onda,
    vector_poynting_canonico,
    intensidad_onda_em, longitud_onda_em, frecuencia_corte,
    energia_campo_electrico, energia_campo_magnetico,
    densidad_energia_em, presion_radiacion,
    maxwell_gauss, maxwell_gauss_magnetico,
    maxwell_faraday, maxwell_ampere,
    ley_ohm, ley_kirchhoff_corriente, ley_kirchhoff_voltaje,
    impedancia_rc, impedancia_rl, impedancia_rlc,
    resonancia_lc_cuadrado, potencia_electrica, factor_potencia,
    ley_snell, coeficiente_reflexion, coeficiente_transmision,
    constantes_em,
)


# ============================================================
# CONSTANTES
# ============================================================

def test_epsilon_0_9():
    assert EPSILON_0_9 == Fraction(1)


def test_mu_0_9():
    assert MU_0_9 == Fraction(1)


def test_c_9():
    assert C_9 == Fraction(9)


def test_e_9():
    assert E_9 == Fraction(9)


def test_z_0_9():
    assert Z_0_9 == Fraction(1)


def test_k_e_9():
    assert K_E_9 == Fraction(1, 4)


# ============================================================
# COULOMB
# ============================================================

def test_fuerza_coulomb():
    assert isinstance(fuerza_coulomb(1, 1, 36), Fraction)


def test_fuerza_coulomb_r_cero():
    with pytest.raises(ValueError):
        fuerza_coulomb(1, 1, 0)


def test_campo_electrico():
    assert isinstance(campo_electrico(1, 36), Fraction)


def test_potencial_electrico():
    assert isinstance(potencial_electrico(1, 36), Fraction)


def test_energia_potencial_electrica():
    assert isinstance(energia_potencial_electrica(1, 1, 36), Fraction)


# ============================================================
# GAUSS
# ============================================================

def test_ley_gauss_flujo():
    assert ley_gauss_flujo(1) == Fraction(1)


def test_ley_gauss_campo():
    assert isinstance(ley_gauss_campo(1, 1), Fraction)


# ============================================================
# AMPÈRE
# ============================================================

def test_campo_magnetico_hilo():
    assert isinstance(campo_magnetico_hilo(1, 1), Fraction)


def test_campo_magnetico_solenoide():
    assert campo_magnetico_solenoide(10, 1, 1) == Fraction(10)


def test_campo_magnetico_espira():
    assert campo_magnetico_espira(1, 1) == Fraction(1, 2)


# ============================================================
# FARADAY
# ============================================================

def test_fem_inducida():
    assert fem_inducida(10, 2) == Fraction(-5)


def test_fem_inducida_t_cero():
    with pytest.raises(ValueError):
        fem_inducida(10, 0)


def test_flujo_magnetico():
    assert flujo_magnetico(1, 1, 0) == Fraction(8, 9)


# ============================================================
# ONDAS EM
# ============================================================

def test_campo_magnetico_onda():
    assert campo_magnetico_onda(9) == Fraction(1)


def test_vector_poynting_canonico():
    """S = (1/μ₀) · E × B con E=(1,0,0), B=(0,1,0) → S=(0,0,1)."""
    S = vector_poynting_canonico(1, 0, 0, 0, 1, 0)
    assert S == (Fraction(0), Fraction(0), Fraction(1))


def test_vector_poynting_ortogonal():
    """E y B ortogonales producen S no nulo."""
    S = vector_poynting_canonico(2, 0, 0, 0, 3, 0)
    assert S == (Fraction(0), Fraction(0), Fraction(6))


def test_vector_poynting_paralelo():
    """E y B paralelos → S = (0,0,0)."""
    S = vector_poynting_canonico(1, 1, 1, 1, 1, 1)
    assert S == (Fraction(0), Fraction(0), Fraction(0))


def test_intensidad_onda_em():
    assert intensidad_onda_em(2) == Fraction(2)


def test_longitud_onda_em():
    assert longitud_onda_em(1) == Fraction(9)


def test_frecuencia_corte():
    assert frecuencia_corte(9) == Fraction(1)


# ============================================================
# ENERGÍA EM
# ============================================================

def test_energia_campo_electrico():
    assert energia_campo_electrico(1, 1) == Fraction(1, 2)


def test_energia_campo_magnetico():
    assert energia_campo_magnetico(1, 1) == Fraction(1, 2)


def test_densidad_energia_em():
    assert densidad_energia_em(1, 1) == Fraction(1)


def test_presion_radiacion():
    assert presion_radiacion(9) == Fraction(1)


# ============================================================
# MAXWELL
# ============================================================

def test_maxwell_gauss():
    assert maxwell_gauss(1) == Fraction(1)


def test_maxwell_gauss_magnetico():
    assert maxwell_gauss_magnetico() == Fraction(0)


def test_maxwell_faraday():
    assert maxwell_faraday(1) == Fraction(-1)


def test_maxwell_ampere():
    assert maxwell_ampere(1, 1) == Fraction(2)


# ============================================================
# CIRCUITOS
# ============================================================

def test_ley_ohm():
    assert ley_ohm(9, 3) == Fraction(3)


def test_ley_ohm_r_cero():
    with pytest.raises(ValueError):
        ley_ohm(9, 0)


def test_ley_kirchhoff_corriente():
    assert ley_kirchhoff_corriente([1, -1, 2, -2]) == Fraction(0)


def test_ley_kirchhoff_voltaje():
    assert ley_kirchhoff_voltaje([5, -5]) == Fraction(0)


def test_impedancia_rc():
    Z = impedancia_rc(1, 1, 1)
    assert isinstance(Z, tuple) and len(Z) == 2


def test_impedancia_rl():
    assert impedancia_rl(1, 1, 1) == (Fraction(1), Fraction(1))


def test_impedancia_rlc():
    assert impedancia_rlc(1, 1, 1, 1) == (Fraction(1), Fraction(0))


def test_resonancia_lc_cuadrado():
    """ω₀² = 1/(L·C) con L=C=1 → 1."""
    assert resonancia_lc_cuadrado(1, 1) == Fraction(1)


def test_resonancia_lc_cuadrado_2_2():
    """ω₀² = 1/(2·2) = 1/4."""
    assert resonancia_lc_cuadrado(2, 2) == Fraction(1, 4)


def test_resonancia_lc_cuadrado_error():
    with pytest.raises(ValueError):
        resonancia_lc_cuadrado(0, 1)
    with pytest.raises(ValueError):
        resonancia_lc_cuadrado(1, 0)


def test_potencia_electrica():
    assert potencia_electrica(1, 1, 0) == Fraction(8, 9)


def test_factor_potencia():
    assert factor_potencia(0) == Fraction(8, 9)


# ============================================================
# SNELL
# ============================================================

def test_coeficiente_reflexion():
    assert coeficiente_reflexion(1, 2) == Fraction(1, 9)


def test_coeficiente_transmision():
    assert coeficiente_transmision(1, 2) == Fraction(8, 9)


# ============================================================
# CONSTANTES
# ============================================================

def test_constantes_em():
    c = constantes_em()
    assert "epsilon_0_9" in c
    assert "mu_0_9" in c
    assert "c_9" in c
    assert "PI9" in c
    assert "PHI9" in c