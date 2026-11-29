"""
Tests de Dualidad Geometrica Helicoidal Base 9.

Verifica:
    - Radio plano y radio esferico
    - Generacion de espirales (plana y esferica)
    - Invariancia plano/esfera
    - Distancia helicoidal
    - Uso de constantes del canon (PHI9, THETA9)
"""

import numpy as np
import pytest

from base9.dualidad import (
    radio_plano,
    radio_esferico,
    generar_espiral_plana,
    generar_espiral_esferica,
    verificar_invariancia,
    distancia_helicoidal,
)
from base9.constantes import PHI9, THETA9


# ============================================================
# 1. RADIO PLANO
# ============================================================

def test_radio_plano_theta_0():
    """En theta=0, r = r0 (sin factor)."""
    r = radio_plano(1, 0)
    assert r == 1.0


def test_radio_plano_theta_36():
    """En theta=36, r = r0 * phi_9 = 16/9."""
    r = radio_plano(1, 36)
    assert abs(r - 16/9) < 1e-9


def test_radio_plano_theta_72():
    """En theta=72, r = r0 * phi_9^2 = 256/81."""
    r = radio_plano(1, 72)
    assert abs(r - 256/81) < 1e-9


def test_radio_plano_r0_diferente():
    """r0 = 9, theta = 36 -> r = 9 * 16/9 = 16."""
    r = radio_plano(9, 36)
    assert abs(r - 16) < 1e-9


# ============================================================
# 2. RADIO ESFERICO
# ============================================================

def test_radio_esferico_phi_0():
    """En phi=0, r_esferico = r_plano."""
    r_esf = radio_esferico(1, 36, 0)
    r_plano = radio_plano(1, 36)
    assert abs(r_esf - r_plano) < 1e-9


def test_radio_esferico_phi_324():
    """En phi=324, factor adicional = phi_9^1 = 16/9."""
    r_esf = radio_esferico(1, 0, 324)
    assert abs(r_esf - 16/9) < 1e-9


def test_radio_esferico_ambos():
    """theta=36, phi=324 -> r = phi_9 * phi_9 = (16/9)^2."""
    r = radio_esferico(1, 36, 324)
    assert abs(r - (16/9) ** 2) < 1e-9


def test_radio_esferico_r0():
    """r0 = 9 -> resultado escala linealmente."""
    r = radio_esferico(9, 0, 0)
    assert abs(r - 9) < 1e-9


# ============================================================
# 3. ESPIRAL PLANA
# ============================================================

def test_espiral_plana_longitud():
    """Debe devolver n_puntos puntos."""
    xs, ys, thetas = generar_espiral_plana(n_puntos=100)
    assert len(xs) == 100
    assert len(ys) == 100
    assert len(thetas) == 100


def test_espiral_plana_punto_inicial():
    """Primer punto: theta=0, r=r0, x=r0, y=0."""
    xs, ys, thetas = generar_espiral_plana(r0=1, n_puntos=10)
    assert abs(xs[0] - 1) < 1e-9
    assert abs(ys[0]) < 1e-9
    assert thetas[0] == 0


def test_espiral_plana_crece():
    """El radio debe crecer con theta."""
    xs, ys, thetas = generar_espiral_plana(n_puntos=50)
    r_primero = np.sqrt(xs[0]**2 + ys[0]**2)
    r_ultimo = np.sqrt(xs[-1]**2 + ys[-1]**2)
    assert r_ultimo > r_primero


def test_espiral_plana_default_n_puntos():
    """Valor por defecto de n_puntos."""
    xs, ys, thetas = generar_espiral_plana()
    assert len(xs) == 500


# ============================================================
# 4. ESPIRAL ESFERICA
# ============================================================

def test_espiral_esferica_shape():
    """Debe devolver matrices 2D (n_puntos x n_puntos)."""
    X, Y, Z = generar_espiral_esferica(n_puntos=10)
    assert X.shape == (10, 10)
    assert Y.shape == (10, 10)
    assert Z.shape == (10, 10)


def test_espiral_esferica_default():
    """Valor por defecto: 50x50."""
    X, Y, Z = generar_espiral_esferica()
    assert X.shape == (50, 50)


def test_espiral_esferica_radio_crece():
    """El radio en el origen debe ser menor que en el extremo."""
    X, Y, Z = generar_espiral_esferica(r0=1, n_puntos=20)
    r_00 = np.sqrt(X[0, 0]**2 + Y[0, 0]**2 + Z[0, 0]**2)
    r_nn = np.sqrt(X[-1, -1]**2 + Y[-1, -1]**2 + Z[-1, -1]**2)
    assert r_nn > r_00


# ============================================================
# 5. INVARIANCIA
# ============================================================

def test_verificar_invariancia_theta_36():
    """Plano y esferico(phi=0) coinciden."""
    plano, esferico, son_iguales = verificar_invariancia(theta=36, phi=0)
    assert son_iguales is True
    assert abs(plano - esferico) < 1e-9


def test_verificar_invariancia_theta_0():
    """En theta=0, ambos son r0."""
    plano, esferico, son_iguales = verificar_invariancia(theta=0, phi=0)
    assert son_iguales is True
    assert plano == 1.0


def test_verificar_invariancia_multiples_theta():
    """Para varios theta, plano == esferico(phi=0)."""
    for theta in [36, 72, 108, 144]:
        plano, esferico, son_iguales = verificar_invariancia(theta=theta, phi=0)
        assert son_iguales is True, f"Falla en theta={theta}"


# ============================================================
# 6. DISTANCIA HELICOIDAL
# ============================================================

def test_distancia_helicoidal_mismo_punto():
    """Distancia de un punto a sí mismo = 0."""
    d = distancia_helicoidal((1, 0), (1, 0))
    assert d == 0


def test_distancia_helicoidal_solo_radio():
    """Si theta=0, d = |r2 - r1|."""
    d = distancia_helicoidal((1, 0), (3, 0))
    assert abs(d - 2) < 1e-9


def test_distancia_helicoidal_solo_theta():
    """Si r=1, dt = radians(t2) - radians(t1)."""
    d = distancia_helicoidal((1, 0), (1, 36))
    esperado = np.radians(36)
    assert abs(d - esperado) < 1e-9


def test_distancia_helicoidal_combinada():
    """Caso general."""
    d = distancia_helicoidal((1, 0), (2, 36))
    dr = 1
    dt = 2 * np.radians(36) - 1 * np.radians(0)
    esperado = np.sqrt(dr**2 + dt**2)
    assert abs(d - esperado) < 1e-9


# ============================================================
# 7. CONSTANTES DEL CANON
# ============================================================

def test_constantes_phi9():
    """PHI9 = 16/9."""
    from fractions import Fraction
    assert PHI9 == Fraction(16, 9)


def test_constantes_theta9():
    """THETA9 = 324."""
    assert THETA9 == 324


def test_radio_plano_usa_phi9():
    """Radio plano en theta=36 debe dar exactamente PHI9."""
    from fractions import Fraction
    r = radio_plano(1, 36)
    assert abs(r - float(PHI9)) < 1e-9