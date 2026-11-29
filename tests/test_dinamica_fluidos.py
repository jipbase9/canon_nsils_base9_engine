"""
Tests de Dinamica de Fluidos Helicoidal Base 9.

Verifica:
    - Propiedades de fluidos (Reynolds, Mach)
    - Ecuacion de Bernoulli
    - Viscosidad (Poiseuille, Stokes, velocidad terminal)
    - Ondas en fluidos (gravedad, capilar, sonido)
    - Navier-Stokes simplificado
    - Flujo potencial (uniforme, fuente, vortice)
    - Capa limite (Blasius)
    - Canon puro: constantes CS9 y PI9
"""

from fractions import Fraction
import pytest

from base9.dinamica_fluidos import (
    numero_reynolds, regimen_flujo, numero_mach, regimen_mach,
    presion_bernoulli, caudal, ecuacion_continuidad,
    ley_poiseuille, ley_stokes, velocidad_terminal,
    velocidad_onda_gravedad, velocidad_onda_capilar,
    velocidad_sound_fluido, velocidad_sonido_base9,
    navier_stokes_1d, ecuacion_continuidad_fluido,
    flujo_potencial_uniforme, flujo_potencial_fuente,
    flujo_potencial_vortice,
    espesor_capa_limite, coeficiente_friccion,
)
from base9.constantes import CS9, PI9


# ============================================================
# 1. PROPIEDADES DE FLUIDOS
# ============================================================

def test_numero_reynolds():
    Re = numero_reynolds(1000, 1, 1, 0.001)
    assert Re == 1_000_000


def test_numero_reynolds_mu_cero():
    with pytest.raises(ValueError):
        numero_reynolds(1000, 1, 1, 0)


def test_regimen_flujo_laminar():
    assert regimen_flujo(1000) == "laminar"


def test_regimen_flujo_transicion():
    assert regimen_flujo(3000) == "transicion"


def test_regimen_flujo_turbulento():
    assert regimen_flujo(5000) == "turbulento"


def test_numero_mach_default():
    """Sin c, usa CS9 = 342."""
    M = numero_mach(342)
    assert M == Fraction(1)


def test_numero_mach_explicito():
    M = numero_mach(100, 200)
    assert M == Fraction(1, 2)


def test_regimen_mach_subsonico():
    assert regimen_mach(0.5) == "subsonico"


def test_regimen_mach_transonico():
    assert regimen_mach(1.0) == "transonico"


def test_regimen_mach_supersonico():
    assert regimen_mach(3) == "supersonico"


def test_regimen_mach_hipersonico():
    assert regimen_mach(10) == "hipersonico"


# ============================================================
# 2. BERNOULLI
# ============================================================

def test_presion_bernoulli():
    """P1 = v1 = v2 = h1 = h2 = 0 → P2 = 0."""
    P2 = presion_bernoulli(0, 0, 0, 0, 0)
    assert P2 == 0


def test_presion_bernoulli_cambia_con_v():
    """P2 aumenta si v2 < v1 (Bernoulli)."""
    P2 = presion_bernoulli(100, 10, 0, 5, 0)
    assert P2 > 100


def test_caudal():
    Q = caudal(10, 2)
    assert Q == 5


def test_caudal_area_cero():
    assert caudal(10, 0) == 0


def test_ecuacion_continuidad():
    """A1=2, v1=3, A2=1 → v2 = 6."""
    v2 = ecuacion_continuidad(2, 3, 1)
    assert v2 == 6


def test_ecuacion_continuidad_a2_cero():
    assert ecuacion_continuidad(2, 3, 0) == 0


# ============================================================
# 3. VISCOSIDAD
# ============================================================

def test_ley_poiseuille():
    Q = ley_poiseuille(100, 1, 1, 1)
    assert Q > 0


def test_ley_poiseuille_mu_cero():
    with pytest.raises(ValueError):
        ley_poiseuille(100, 1, 1, 0)


def test_ley_stokes():
    F = ley_stokes(1, 1, 1)
    assert F > 0


def test_velocidad_terminal():
    v = velocidad_terminal(0.01, 2000, 1000, 0.001)
    assert v > 0


def test_velocidad_terminal_mu_cero():
    with pytest.raises(ValueError):
        velocidad_terminal(0.01, 2000, 1000, 0)


# ============================================================
# 4. ONDAS EN FLUIDOS
# ============================================================

def test_velocidad_onda_gravedad():
    v = velocidad_onda_gravedad(9.8, 100)
    assert v > 0


def test_velocidad_onda_capilar():
    v = velocidad_onda_capilar(0.07, 1000, 0.01)
    assert v > 0


def test_velocidad_onda_capilar_rho_cero():
    with pytest.raises(ValueError):
        velocidad_onda_capilar(0.07, 0, 0.01)


def test_velocidad_sound_fluido():
    c = velocidad_sound_fluido(1000, 1)
    assert c > 0


def test_velocidad_sound_fluido_rho_cero():
    with pytest.raises(ValueError):
        velocidad_sound_fluido(1000, 0)


def test_velocidad_sonido_base9():
    """c_s,9 = CS9 = 342 m/s = 420_9."""
    c = velocidad_sonido_base9()
    assert c == CS9
    assert c == 342


# ============================================================
# 5. NAVIER-STOKES
# ============================================================

def test_navier_stokes_1d():
    u = [1.0, 1.0, 1.0, 1.0, 1.0]
    u_new = navier_stokes_1d(u, 0.1, 0.1, 0.01, 0.01)
    assert len(u_new) == len(u)


def test_ecuacion_continuidad_fluido():
    rho = [1.0, 1.0, 1.0, 1.0, 1.0]
    v = [1.0, 1.0, 1.0, 1.0, 1.0]
    rho_new = ecuacion_continuidad_fluido(rho, v, 0.1, 0.01)
    assert len(rho_new) == len(rho)


# ============================================================
# 6. FLUJO POTENCIAL
# ============================================================

def test_flujo_potencial_uniforme():
    phi, psi = flujo_potencial_uniforme(1, 2, 3)
    assert phi == 2
    assert psi == 3


def test_flujo_potencial_fuente():
    phi, psi = flujo_potencial_fuente(1, 1, 0)
    assert isinstance(phi, (int, float))
    assert isinstance(psi, (int, float))


def test_flujo_potencial_vortice():
    phi, psi = flujo_potencial_vortice(1, 1, 1)
    assert isinstance(phi, (int, float))
    assert isinstance(psi, (int, float))


# ============================================================
# 7. CAPA LIMITE
# ============================================================

def test_espesor_capa_limite():
    delta = espesor_capa_limite(1, 10000)
    assert delta > 0


def test_espesor_capa_limite_re_cero():
    with pytest.raises(ValueError):
        espesor_capa_limite(1, 0)


def test_coeficiente_friccion():
    Cf = coeficiente_friccion(10000)
    assert Cf > 0


def test_coeficiente_friccion_re_cero():
    with pytest.raises(ValueError):
        coeficiente_friccion(0)