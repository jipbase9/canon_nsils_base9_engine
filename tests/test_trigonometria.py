# -*- coding: utf-8 -*-
"""
Test de Trigonometría Helicoidal Base 9.
"""
from fractions import Fraction
import pytest
from base9.trigonometria import (
    sin9, cos9, tan9,
    identidad_pitagorica,
    verificar_periodicidad,
)

# ============================================================
# TESTS DE VALORES NOTABLES
# ============================================================

def test_sin9_notables():
    assert sin9(0) == Fraction(0)
    assert sin9(36) == Fraction(4, 9)
    assert sin9(72) == Fraction(8, 9)
    assert sin9(108) == Fraction(4, 9)
    assert sin9(144) == Fraction(0)
    assert sin9(180) == Fraction(-8, 9)
    assert sin9(216) == Fraction(-4, 9)
    assert sin9(252) == Fraction(-4, 9)
    assert sin9(288) == Fraction(8, 9)
    assert sin9(324) == Fraction(0)


def test_cos9_notables():
    assert cos9(0) == Fraction(8, 9)
    assert cos9(36) == Fraction(8, 9)
    assert cos9(72) == Fraction(4, 9)
    assert cos9(108) == Fraction(-4, 9)
    assert cos9(144) == Fraction(-8, 9)
    assert cos9(180) == Fraction(-4, 9)
    assert cos9(216) == Fraction(4, 9)
    assert cos9(252) == Fraction(-8, 9)
    assert cos9(288) == Fraction(4, 9)
    assert cos9(324) == Fraction(8, 9)


def test_tan9_notables():
    assert tan9(0) == Fraction(0)
    assert tan9(36) == Fraction(1, 2)
    assert tan9(72) == Fraction(2)
    assert tan9(108) == Fraction(-1)
    assert tan9(216) == Fraction(-1)
    assert tan9(252) == Fraction(1, 2)


# ============================================================
# TESTS DE INTERPOLACIÓN (valores intermedios)
# ============================================================

def test_interpolacion_sin9():
    assert sin9(18) == Fraction(2, 9)
    assert sin9(54) == Fraction(6, 9)


def test_interpolacion_cos9():
    assert cos9(18) == Fraction(8, 9)
    assert cos9(90) == Fraction(0)


# ============================================================
# TESTS DE IDENTIDAD PITAGÓRICA
# ============================================================

def test_identidad_pitagorica_80_81():
    for theta in [36, 72, 180, 252, 288]:
        mod_sq, esperado = identidad_pitagorica(theta)
        assert mod_sq == Fraction(80, 81)
        assert esperado == Fraction(80, 81)


def test_identidad_pitagorica_32_81():
    for theta in [108, 216]:
        mod_sq, esperado = identidad_pitagorica(theta)
        assert mod_sq == Fraction(32, 81)
        assert esperado == Fraction(32, 81)


def test_identidad_pitagorica_64_81():
    for theta in [0, 144, 324]:
        mod_sq, esperado = identidad_pitagorica(theta)
        assert mod_sq == Fraction(64, 81)
        assert esperado == Fraction(64, 81)


# ============================================================
# TESTS DE PERIODICIDAD
# ============================================================

def test_periodicidad():
    for theta in [0, 36, 72, 108, 144, 180, 216, 252, 288]:
        ok_sin, ok_cos = verificar_periodicidad(theta)
        assert ok_sin is True
        assert ok_cos is True


# ============================================================
# TESTS DE FRACCIONES
# ============================================================

def test_todo_es_fraction():
    for theta in [0, 18, 36, 54, 72, 108]:  # Excluimos 90
        assert isinstance(sin9(theta), Fraction)
        assert isinstance(cos9(theta), Fraction)
        assert isinstance(tan9(theta), Fraction)
    
    # tan9(90) debe lanzar ValueError (indefinida)
    with pytest.raises(ValueError):
        tan9(90)