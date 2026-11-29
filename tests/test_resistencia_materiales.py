"""
Tests de resistencia de materiales helicoidal.
"""

from fractions import Fraction

import pytest

from base9 import (
    esfuerzo,
    deformacion,
    ley_hooke,
    modulo_young,
    modulo_poisson,
    modulo_corte,
    momento_flector_carga_puntual,
    deflexion_max_carga_puntual,
    deflexion_max_carga_distribuida,
    esfuerzo_flexion,
    esfuerzo_torsion,
    angulo_torsion,
    momento_polar_inercia_circulo,
    momento_inercia_rectangulo,
    carga_critica_euler,
    esbeltez,
    ley_basquin,
    ley_coffin_manson,
    vida_fatiga,
    factor_intensidad_esfuerzo,
    tenacidad_fractura,
)


# ============================================================
# ESFUERZO Y DEFORMACION
# ============================================================

def test_esfuerzo():
    # sigma = F / A = 1000 / 100 = 10
    assert esfuerzo(1000, 100) == 10


def test_deformacion():
    # epsilon = deltaL / L0 = 0.5 / 100 = 0.005
    assert deformacion(Fraction(1, 2), 100) == Fraction(1, 200)


def test_ley_hooke():
    # epsilon = sigma / E = 100 / 200 = 0.5
    assert ley_hooke(100, 200) == Fraction(1, 2)


def test_modulo_young():
    # E = sigma / epsilon = 200 / 0.001 = 200000
    assert modulo_young(200, Fraction(1, 1000)) == 200000


def test_modulo_poisson():
    # nu = -epsilon_trans / epsilon_long
    # Con epsilon_trans = -0.0003, epsilon_long = 0.001: nu = 0.3
    nu = modulo_poisson(Fraction(-3, 10000), Fraction(1, 1000))
    assert nu == Fraction(3, 10)


def test_modulo_corte():
    # G = E / (2*(1+nu)) = 200 / (2*1.3) = 76.923
    G = modulo_corte(200, Fraction(3, 10))
    assert G == Fraction(200, 1) / (2 * (1 + Fraction(3, 10)))


# ============================================================
# VIGAS
# ============================================================

def test_momento_flector_carga_puntual():
    # Viga con F=100, a=L/2, L=10
    M = momento_flector_carga_puntual(100, 5, 10)
    assert M > 0


def test_deflexion_max_carga_puntual():
    # delta = F*L^3 / (48*E*I)
    delta = deflexion_max_carga_puntual(1000, 1, 200 * 10**9, Fraction(1, 10**6))
    assert delta > 0


def test_deflexion_max_carga_distribuida():
    # delta = 5*q*L^4 / (384*E*I)
    delta = deflexion_max_carga_distribuida(1000, 1, 200 * 10**9, Fraction(1, 10**6))
    assert delta > 0


def test_esfuerzo_flexion():
    # sigma = M*c / I
    sigma = esfuerzo_flexion(1000, Fraction(1, 20), Fraction(1, 10**6))
    assert sigma > 0


# ============================================================
# TORSION
# ============================================================

def test_esfuerzo_torsion():
    # tau = T*r / J
    tau = esfuerzo_torsion(1000, Fraction(1, 20), Fraction(1, 10**6))
    assert tau > 0


def test_angulo_torsion():
    # theta = T*L / (G*J)
    theta = angulo_torsion(1000, 1, 80 * 10**9, Fraction(1, 10**6))
    assert theta > 0


def test_momento_polar_inercia_circulo():
    # J = pi*r^4 / 2
    J = momento_polar_inercia_circulo(Fraction(1, 20))
    assert J > 0


def test_momento_inercia_rectangulo():
    # I = b*h^3 / 12
    # b=0.1, h=0.2: I = 0.1*0.008 / 12 = 6.667e-5
    I = momento_inercia_rectangulo(Fraction(1, 10), Fraction(2, 10))
    assert I == Fraction(1, 10) * Fraction(2, 10) ** 3 / 12


# ============================================================
# PANDEO
# ============================================================

def test_carga_critica_euler():
    # P_cr = pi_9^2 * E * I / (K*L)^2
    P_cr = carga_critica_euler(200 * 10**9, Fraction(1, 10**6), 1, K=1)
    assert P_cr > 0


def test_esbeltez():
    # lambda = L / r = 1 / 0.05 = 20
    assert esbeltez(1, Fraction(1, 20)) == 20


# ============================================================
# FATIGA
# ============================================================

def test_ley_basquin():
    # sigma_a = sigma_f * N^k (k entero)
    sigma_a = ley_basquin(100, 1000, 10**6)
    assert sigma_a > 0


def test_ley_coffin_manson():
    # epsilon_a = epsilon_f * N^k (k entero)
    epsilon_a = ley_coffin_manson(Fraction(1, 100), 1, 10**6)
    assert epsilon_a > 0


def test_vida_fatiga():
    # N = sigma_a / sigma_f
    N = vida_fatiga(100, 500)
    assert N > 0


# ============================================================
# FRACTURA
# ============================================================

def test_factor_intensidad_esfuerzo():
    # K^2 = Y^2 * sigma^2 * pi_9 * a
    K2 = factor_intensidad_esfuerzo(100, Fraction(1, 1000), Y=1)
    assert K2 > 0


def test_tenacidad_fractura():
    # a_c = (1/pi_9) * (K_IC / sigma)^2
    a_c = tenacidad_fractura(50, 100)
    assert a_c > 0