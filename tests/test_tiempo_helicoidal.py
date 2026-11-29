"""
Tests del módulo de tiempo helicoidal Base 9.
"""

import pytest
from fractions import Fraction

from base9.tiempo_helicoidal import (
    PHI9, PI9, THETA9, U9, E9, C9, CS9,
    T9, N09, F0, T_UC,
    tiempo_base9, tiempo_base10,
    frecuencia_base9, frecuencia_base10,
    periodo_desde_frecuencia, frecuencia_desde_periodo,
    tiempo_canonico, tiempo_desde_canonico,
    tiempo_viaje, tiempo_viaje_base9, velocidad_desde_tiempo,
    periodo_mas, frecuencia_mas, periodo_pendulo,
    vida_media, numero_vidas_medias,
    protocolo_tiempo,
    tabla_frecuencias_canonicas, tabla_tiempos_navegacion,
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
    assert THETA9 != Fraction(360)


def test_u9_es_36():
    assert U9 == THETA9 / 9


def test_cs9_equivalencia():
    assert CS9 == Fraction(342)


def test_t_uc_es_54():
    assert T_UC == Fraction(54)


# ============================================================
# TESTS DE CONVERSIÓN
# ============================================================

def test_tiempo_base9():
    assert tiempo_base9(Fraction(100)) == Fraction(90)
    assert tiempo_base9(Fraction(60)) == Fraction(54)
    assert tiempo_base9(Fraction(10)) == Fraction(9)


def test_tiempo_base10():
    assert tiempo_base10(Fraction(90)) == Fraction(100)
    assert tiempo_base10(Fraction(54)) == Fraction(60)


def test_conversion_ida_vuelta():
    for t in [Fraction(1), Fraction(10), Fraction(100)]:
        assert tiempo_base10(tiempo_base9(t)) == t


def test_tiempo_base9_entero():
    assert tiempo_base9(60) == Fraction(54)
    assert tiempo_base9(100) == Fraction(90)


# ============================================================
# TESTS DE FRECUENCIA
# ============================================================

def test_frecuencia_base9():
    assert frecuencia_base9(Fraction(100)) == Fraction(90)


def test_periodo_desde_frecuencia():
    assert periodo_desde_frecuencia(Fraction(81)) == Fraction(1, 81)
    assert periodo_desde_frecuencia(Fraction(162)) == Fraction(1, 162)


def test_frecuencia_desde_periodo():
    assert frecuencia_desde_periodo(Fraction(1, 81)) == Fraction(81)


# ============================================================
# TESTS DE TIEMPO CANÓNICO
# ============================================================

def test_tiempo_canonico():
    assert tiempo_canonico(Fraction(54)) == Fraction(1)
    assert tiempo_canonico(Fraction(108)) == Fraction(2)


def test_tiempo_desde_canonico():
    assert tiempo_desde_canonico(Fraction(1)) == Fraction(54)


# ============================================================
# TESTS DE MOVIMIENTO
# ============================================================

def test_tiempo_viaje():
    t10, t9 = tiempo_viaje(Fraction(100), Fraction(10))
    assert t10 == Fraction(10)
    assert t9 == Fraction(9)


def test_tiempo_viaje_base9():
    assert tiempo_viaje_base9(Fraction(9), Fraction(9)) == Fraction(1)


def test_tiempo_viaje_error():
    with pytest.raises(ValueError):
        tiempo_viaje(Fraction(100), Fraction(0))


# ============================================================
# TESTS DE MAS
# ============================================================

def test_periodo_mas():
    assert periodo_mas(Fraction(36)) == 2 * PI9 / 36


def test_frecuencia_mas():
    assert frecuencia_mas(Fraction(36)) == 36 / (2 * PI9)


def test_periodo_pendulo():
    L9 = Fraction(81)
    T2 = periodo_pendulo(L9)
    assert T2 == 4 * PI9 * PI9 * L9 / E9


# ============================================================
# TESTS DE DECAIMIENTO
# ============================================================

def test_vida_media():
    assert vida_media(Fraction(1, 81)) == Fraction(81)


def test_numero_vidas_medias():
    assert numero_vidas_medias(Fraction(81), Fraction(1, 81)) == Fraction(1)


# ============================================================
# TESTS DE PROTOCOLO
# ============================================================

def test_protocolo_tiempo():
    r = protocolo_tiempo({"t10": Fraction(100)})
    assert r["t9"] == Fraction(90)
    for i in range(1, 8):
        assert f"paso{i}" in r


# ============================================================
# TESTS DE TABLAS
# ============================================================

def test_tabla_frecuencias():
    tabla = tabla_frecuencias_canonicas()
    assert len(tabla) == 6


def test_tabla_navegacion():
    tabla = tabla_tiempos_navegacion()
    assert len(tabla) == 4


# ============================================================
# TESTS DE CERO ERROR
# ============================================================

def test_todos_fraction():
    assert isinstance(tiempo_base9(Fraction(100)), Fraction)
    assert isinstance(periodo_desde_frecuencia(Fraction(81)), Fraction)
    assert isinstance(vida_media(Fraction(1, 81)), Fraction)


def test_ejercicio_adn():
    f9 = Fraction(81, 2)
    T9_val = periodo_desde_frecuencia(f9)
    assert T9_val == Fraction(2, 81)


def test_ejercicio_velocidad_sonido():
    d9 = Fraction(9)
    t9 = tiempo_viaje_base9(d9, CS9)
    assert t9 == Fraction(1, 38)


def test_resumen():
    print("\n" + "=" * 60)
    print("RESUMEN: TIEMPO HELICOIDAL BASE 9")
    print("=" * 60)
    print(f"  φ₉ = {PHI9}")
    print(f"  π₉ = {PI9}")
    print(f"  Θ₉ = {THETA9}°")
    print(f"  T₉ = {T9}")
    print(f"  N₀₉ = {N09}")
    print(f"  t_uc = {T_UC} s")
    print(f"  c_{{s,9}} = {CS9} m/s")
    print("=" * 60)
    assert True