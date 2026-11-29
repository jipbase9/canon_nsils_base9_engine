"""
Tests del módulo de velocidad de la luz helicoidal Base 9.
"""

import pytest
from fractions import Fraction

from base9.velocidad_luz import (
    PHI9, PI9, THETA9, U9, E9, C9, CS9,
    T9, N09, F0, T_UC,
    velocidad_luz,
    velocidad_luz_desde_theta,
    velocidad_luz_desde_n09,
    velocidad_luz_desde_u9,
    velocidad_luz_cuadrado,
    tiempo_viaje_luz,
    distancia_viaje_luz,
    longitud_onda_luz,
    frecuencia_luz,
    factor_lorentz_cuadrado,
    energia_reposo,
    energia_total_cuadrado,
    momento_cuadrado,
    energia_foton,
    momento_foton,
    metros_a_canonicos,
    segundos_a_canonicos,
    protocolo_luz,
)


# ============================================================
# TESTS DE CONSTANTES
# ============================================================

def test_constantes_canonicas():
    assert PHI9 == Fraction(16, 9)
    assert PI9 == Fraction(256, 81)
    assert THETA9 == Fraction(324)
    assert U9 == Fraction(36)
    assert E9 == Fraction(9)
    assert C9 == Fraction(9)
    assert CS9 == Fraction(342)
    assert T9 == Fraction(1, 3)
    assert N09 == Fraction(9, 10)
    assert F0 == Fraction(81, 2)
    assert T_UC == Fraction(54)


def test_pi9_es_phi9_cuadrado():
    assert PI9 == PHI9 * PHI9


def test_theta9_es_324():
    assert THETA9 == Fraction(324)


def test_u9_es_36():
    assert U9 == THETA9 / 9


# ============================================================
# TESTS DE VELOCIDAD DE LA LUZ
# ============================================================

def test_velocidad_luz():
    assert velocidad_luz() == Fraction(9)


def test_velocidad_luz_desde_theta():
    assert velocidad_luz_desde_theta() == Fraction(9)


def test_velocidad_luz_desde_n09():
    assert velocidad_luz_desde_n09() == Fraction(9)


def test_velocidad_luz_desde_u9():
    assert velocidad_luz_desde_u9() == Fraction(9)


def test_velocidad_luz_cuadrado():
    assert velocidad_luz_cuadrado() == Fraction(81)


def test_c9_es_entero():
    assert C9.denominator == 1


# ============================================================
# TESTS DE TIEMPO Y DISTANCIA
# ============================================================

def test_tiempo_viaje_luz():
    assert tiempo_viaje_luz(Fraction(9)) == Fraction(1)
    assert tiempo_viaje_luz(Fraction(81)) == Fraction(9)
    assert tiempo_viaje_luz(Fraction(729)) == Fraction(81)


def test_distancia_viaje_luz():
    assert distancia_viaje_luz(Fraction(1)) == Fraction(9)
    assert distancia_viaje_luz(Fraction(9)) == Fraction(81)
    assert distancia_viaje_luz(Fraction(81)) == Fraction(729)


def test_tiempo_distancia_ida_vuelta():
    for d in [Fraction(9), Fraction(81), Fraction(729)]:
        t = tiempo_viaje_luz(d)
        assert distancia_viaje_luz(t) == d


def test_longitud_onda_luz():
    assert longitud_onda_luz(Fraction(81)) == Fraction(1, 9)
    assert longitud_onda_luz(Fraction(162)) == Fraction(1, 18)
    assert longitud_onda_luz(Fraction(324)) == Fraction(1, 36)


def test_frecuencia_luz():
    assert frecuencia_luz(Fraction(1, 9)) == Fraction(81)
    assert frecuencia_luz(Fraction(1, 18)) == Fraction(162)
    assert frecuencia_luz(Fraction(1, 36)) == Fraction(324)


def test_longitud_frecuencia_ida_vuelta():
    for f in [Fraction(81), Fraction(162), Fraction(324)]:
        lam = longitud_onda_luz(f)
        assert frecuencia_luz(lam) == f


def test_longitud_onda_error():
    with pytest.raises(ValueError):
        longitud_onda_luz(Fraction(0))


# ============================================================
# TESTS DE RELATIVIDAD
# ============================================================

def test_factor_lorentz_cuadrado():
    assert factor_lorentz_cuadrado(Fraction(0)) == Fraction(1)
    v9 = Fraction(81, 10)  # 8.1 = 0.9c
    assert factor_lorentz_cuadrado(v9) == Fraction(100, 19)


def test_factor_lorentz_error():
    with pytest.raises(ValueError):
        factor_lorentz_cuadrado(Fraction(9))


def test_energia_reposo():
    assert energia_reposo(Fraction(1)) == Fraction(81)
    assert energia_reposo(Fraction(9)) == Fraction(729)
    assert energia_reposo(Fraction(91)) == Fraction(7371)


def test_energia_total_cuadrado():
    m9 = Fraction(91)
    v9 = Fraction(81, 10)
    E2 = energia_total_cuadrado(m9, v9)
    esperado = Fraction(100, 19) * 91 * 91 * 81 * 81
    assert E2 == esperado


def test_momento_cuadrado():
    m9 = Fraction(91)
    v9 = Fraction(81, 10)
    p2 = momento_cuadrado(m9, v9)
    esperado = Fraction(100, 19) * 91 * 91 * Fraction(81, 10) * Fraction(81, 10)
    assert p2 == esperado


def test_energia_foton():
    h9 = Fraction(81, 16)
    f9 = Fraction(81)
    E9 = energia_foton(f9, h9)
    assert E9 == Fraction(6561, 16)


def test_momento_foton():
    h9 = Fraction(81, 16)
    lambda9 = Fraction(1, 9)
    p9 = momento_foton(lambda9, h9)
    assert p9 == Fraction(729, 16)


# ============================================================
# TESTS DE UNIDADES
# ============================================================

def test_metros_a_canonicos():
    assert metros_a_canonicos(Fraction(100)) == Fraction(90)
    assert metros_a_canonicos(Fraction(60)) == Fraction(54)


def test_segundos_a_canonicos():
    assert segundos_a_canonicos(Fraction(100)) == Fraction(90)
    assert segundos_a_canonicos(Fraction(60)) == Fraction(54)


# ============================================================
# TESTS DE PROTOCOLO
# ============================================================

def test_protocolo_luz_distancia():
    r = protocolo_luz({"d9": Fraction(81)})
    assert r["paso5"]["t9"] == Fraction(9)
    for i in range(1, 8):
        assert f"paso{i}" in r


def test_protocolo_luz_frecuencia():
    r = protocolo_luz({"f9": Fraction(81)})
    assert r["paso5"]["lambda9"] == Fraction(1, 9)
    assert r["paso5"]["E9"] == Fraction(6561, 16)


def test_protocolo_luz_masa():
    r = protocolo_luz({"m9": Fraction(91), "v9": Fraction(81, 10)})
    assert r["paso5"]["gamma9_2"] == Fraction(100, 19)


# ============================================================
# TESTS DE CERO ERROR
# ============================================================

def test_todos_fraction():
    assert isinstance(velocidad_luz(), Fraction)
    assert isinstance(tiempo_viaje_luz(Fraction(9)), Fraction)
    assert isinstance(longitud_onda_luz(Fraction(81)), Fraction)
    assert isinstance(factor_lorentz_cuadrado(Fraction(0)), Fraction)
    assert isinstance(energia_reposo(Fraction(1)), Fraction)


def test_resumen():
    print("\n" + "=" * 60)
    print("RESUMEN: VELOCIDAD DE LA LUZ HELICOIDAL")
    print("=" * 60)
    print(f"  c₉ = {C9} m/s₉")
    print(f"  c₉² = {velocidad_luz_cuadrado()}")
    print(f"  Θ₉ = {THETA9}°")
    print(f"  N₀₉ = {N09}")
    print(f"  u₉ = {U9}°")
    print(f"  h₉ = {Fraction(81, 16)}")
    print("=" * 60)
    assert True