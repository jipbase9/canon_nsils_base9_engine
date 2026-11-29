"""
Tests de la clase H9 (número helicoidal).
"""

from fractions import Fraction
from base9.numero import H9


def test_creacion_basica():
    x = H9(a=2, b=1)
    assert x.a == 2
    assert x.b == 1


def test_multiplicacion():
    x = H9(a=1, b=1)
    y = H9(a=2, b=1)
    z = x * y
    assert z.a == 3
    assert z.b == 2


def test_suma():
    x = H9(a=1, b=1)
    y = H9(a=2, b=1)
    z = x + y
    assert z.a == 3
    assert z.b == 2


def test_resta():
    x = H9(a=3, b=2)
    y = H9(a=1, b=1)
    z = x - y
    assert z.a == 2
    assert z.b == 1


def test_division():
    x = H9(a=3, b=2)
    y = H9(a=1, b=1)
    z = x / y
    assert z.a == 2
    assert z.b == 1


def test_potencia():
    x = H9(a=1, b=1)
    z = x ** 2
    assert z.a == 2
    assert z.b == 2


def test_elemento_neutro():
    x = H9(a=2, b=1)
    uno = H9.uno()
    assert x * uno == x
    assert uno * x == x


def test_conmutatividad_multiplicacion():
    x = H9(a=1, b=2)
    y = H9(a=3, b=1)
    assert x * y == y * x


def test_asociatividad_multiplicacion():
    x = H9(a=1)
    y = H9(b=1)
    z = H9(c=1)
    assert (x * y) * z == x * (y * z)


def test_igualdad():
    assert H9(a=1, b=2) == H9(a=1, b=2)
    assert H9(a=1, b=2) != H9(a=1, b=3)


def test_conversion_a_float():
    """
    H9 expone a_fraccion() (canónico). La conversión a float
    es responsabilidad de la capa de interfaz.
    """
    x = H9(a=2)  # 9² = 81
    assert x.a_fraccion() == Fraction(81)
    assert abs(float(x.a_fraccion()) - 81.0) < 1e-9


def test_a_fraccion():
    x = H9(a=1)  # 9
    assert x.a_fraccion() == Fraction(9, 1)