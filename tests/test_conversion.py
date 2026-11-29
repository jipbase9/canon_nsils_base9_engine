"""
Tests de conversión base 9 ↔ base 10.
"""

import pytest
from base9.conversion import a_base9, a_base10


def test_cero():
    assert a_base9(0) == "0"
    assert a_base10("0") == 0


def test_uno():
    assert a_base9(1) == "1"
    assert a_base10("1") == 1


def test_ocho():
    assert a_base9(8) == "8"
    assert a_base10("8") == 8


def test_nueve():
    assert a_base9(9) == "10"
    assert a_base10("10") == 9


def test_ochenta_y_uno():
    assert a_base9(81) == "100"
    assert a_base10("100") == 81


def test_342():
    """342_10 = 420_9 (velocidad del sonido)"""
    assert a_base9(342) == "420"
    assert a_base10("420") == 342


def test_729():
    """729_10 = 1000_9 (9³)"""
    assert a_base9(729) == "1000"
    assert a_base10("1000") == 729


def test_roundtrip():
    """Convertir y volver debe dar el mismo número."""
    for n in [0, 1, 5, 8, 9, 10, 42, 81, 100, 342, 420, 729, 1000]:
        assert a_base10(a_base9(n)) == n


def test_digito_invalido():
    with pytest.raises(ValueError):
        a_base10("9")  # 9 no es dígito válido en base 9


def test_negativos():
    assert a_base9(-10) == "-11"
    assert a_base10("-11") == -10