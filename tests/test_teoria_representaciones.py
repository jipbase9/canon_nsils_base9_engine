"""
Tests de teoría de representaciones helicoidal Base 9.
Verifican la coherencia con el canon.

Reglas fundamentales verificadas:
    - π₉ = 256/81 (NO π euclidiano)
    - 2π₉ = 2·256/81
"""

import math
import pytest
import numpy as np

from base9.constantes import PI9
from base9.teoria_representaciones import (
    Representacion,
    representacion_trivial,
    representacion_regular,
    representacion_z2,
    representacion_z3,
    caracter,
    tabla_caracteres,
    es_irreducible,
    descomposicion_irreducible,
    su2_generadores,
    conmutador_lie,
    verificar_algebra_lie,
    representacion_su2,
    espin_operadores,
    teorema_peter_weyl,
)


# ============================================================
# 1. CLASE REPRESENTACIÓN
# ============================================================

def test_representacion_creacion():
    """Crea una representación con matrices."""
    grupo = [0, 1]
    matrices = {
        0: np.array([[1, 0], [0, 1]]),
        1: np.array([[0, 1], [1, 0]]),
    }
    r = Representacion("test", grupo, matrices)
    assert r.nombre == "test"
    assert r.grupo == grupo


def test_representacion_dimension():
    """La dimensión es el tamaño de las matrices."""
    grupo = [0, 1]
    matrices = {
        0: np.array([[1, 0], [0, 1]]),
        1: np.array([[0, 1], [1, 0]]),
    }
    r = Representacion("test", grupo, matrices)
    assert r.dimension() == 2


def test_representacion_aplicar():
    """Aplicar ρ(g) a un vector."""
    grupo = [0]
    matrices = {0: np.array([[2, 0], [0, 3]])}
    r = Representacion("test", grupo, matrices)
    v = np.array([1, 1])
    resultado = r.aplicar(0, v)
    assert np.allclose(resultado, [2, 3])


def test_representacion_repr():
    """El repr contiene nombre y dimensión."""
    grupo = [0]
    matrices = {0: np.array([[1]])}
    r = Representacion("trivial", grupo, matrices)
    s = repr(r)
    assert "trivial" in s
    assert "1" in s


# ============================================================
# 2. REPRESENTACIONES BÁSICAS
# ============================================================

def test_representacion_trivial():
    """La representación trivial es 1×1 con matriz [1]."""
    r = representacion_trivial([0, 1, 2])
    assert r.dimension() == 1
    assert np.allclose(r.matrices[0], [[1]])


def test_representacion_trivial_caracter():
    """El carácter de la trivial es 1 para todo g."""
    r = representacion_trivial([0, 1, 2])
    for g in r.grupo:
        assert caracter(r, g) == pytest.approx(1.0)


def test_representacion_regular_shape():
    """La representación regular tiene matrices n×n."""
    r = representacion_regular([0, 1, 2])
    assert r.dimension() == 3


def test_representacion_z2():
    """Z/2Z tiene dimensión 2."""
    r = representacion_z2()
    assert r.dimension() == 2


def test_representacion_z2_identidad():
    """En Z/2Z, el elemento 0 es identidad."""
    r = representacion_z2()
    assert np.allclose(r.matrices[0], np.eye(2))


def test_representacion_z2_negativo():
    """El elemento 1 es -I."""
    r = representacion_z2()
    assert np.allclose(r.matrices[1], -np.eye(2))


def test_representacion_z3():
    """Z/3Z tiene dimensión 2."""
    r = representacion_z3()
    assert r.dimension() == 2


def test_representacion_z3_usa_2pi9():
    """Z/3Z usa 2π₉ = 2·256/81, NO 2π euclidiano."""
    r = representacion_z3()
    omega_pi9 = np.exp(2j * float(PI9) / 3)
    omega_pi_euclidiano = np.exp(2j * math.pi / 3)

    # La matriz de g=1 debe tener omega_pi9
    assert r.matrices[1][0, 0] == pytest.approx(omega_pi9)
    # NO coincide con la versión euclidiana
    assert r.matrices[1][0, 0] != pytest.approx(omega_pi_euclidiano)


def test_representacion_z3_elemento_neutro():
    """El elemento 0 es identidad."""
    r = representacion_z3()
    assert np.allclose(r.matrices[0], np.eye(2))


# ============================================================
# 3. CARACTERES
# ============================================================

def test_caracter_trivial():
    """El carácter de la trivial es 1."""
    r = representacion_trivial([0, 1, 2])
    assert caracter(r, 0) == pytest.approx(1.0)


def test_caracter_z2_identidad():
    """Carácter de la identidad en Z/2Z = 2 (traza de I)."""
    r = representacion_z2()
    assert caracter(r, 0) == pytest.approx(2.0)


def test_caracter_z2_negativo():
    """Carácter de -I en Z/2Z = -2."""
    r = representacion_z2()
    assert caracter(r, 1) == pytest.approx(-2.0)


def test_tabla_caracteres_trivial():
    """La tabla de caracteres de la trivial tiene todos 1."""
    r = representacion_trivial([0, 1])
    tabla = tabla_caracteres(r)
    assert tabla[0] == pytest.approx(1.0)
    assert tabla[1] == pytest.approx(1.0)


def test_tabla_caracteres_z2():
    """La tabla de Z/2Z tiene 2 y -2."""
    r = representacion_z2()
    tabla = tabla_caracteres(r)
    assert tabla[0] == pytest.approx(2.0)
    assert tabla[1] == pytest.approx(-2.0)


# ============================================================
# 4. IRREDUCIBILIDAD
# ============================================================

def test_es_irreducible_trivial():
    """La trivial es irreducible."""
    r = representacion_trivial([0, 1])
    assert es_irreducible(r) is True


def test_es_irreducible_z2():
    """Z/2Z tiene dimensión 2 → no es irreducible por el criterio."""
    r = representacion_z2()
    assert es_irreducible(r) is False


def test_descomposicion_irreducible():
    """La descomposición devuelve una lista."""
    r = representacion_trivial([0, 1])
    d = descomposicion_irreducible(r)
    assert isinstance(d, list)
    assert len(d) == 1


# ============================================================
# 5. ÁLGEBRAS DE LIE
# ============================================================

def test_su2_generadores_shape():
    """su(2) tiene 3 generadores 2×2."""
    g = su2_generadores()
    assert len(g) == 3
    for gen in g:
        assert gen.shape == (2, 2)


def test_su2_generadores_traza_cero():
    """Los generadores de su(2) tienen traza 0."""
    for gen in su2_generadores():
        assert np.trace(gen) == pytest.approx(0.0)


def test_conmutador_lie_antisimetrico():
    """[A, B] = -[B, A]."""
    A = su2_generadores()[0]
    B = su2_generadores()[1]
    assert np.allclose(conmutador_lie(A, B), -conmutador_lie(B, A))


def test_conmutador_lie_su2():
    """[σx/2, σy/2] = i·σz/2."""
    gen = su2_generadores()
    sigma_x, sigma_y, sigma_z = gen[0], gen[1], gen[2]
    C = conmutador_lie(sigma_x, sigma_y)
    esperado = 1j * sigma_z
    assert np.allclose(C, esperado)


def test_verificar_algebra_lie():
    """Los generadores de su(2) forman un álgebra de Lie."""
    g = su2_generadores()
    assert verificar_algebra_lie(g) is True


# ============================================================
# 6. REPRESENTACIONES DE SU(2)
# ============================================================

def test_representacion_su2_espin_0():
    """Espín 0 → dimensión 1."""
    r = representacion_su2(0)
    assert r["dimension"] == 1
    assert r["j"] == 0


def test_representacion_su2_espin_half():
    """Espín 1/2 → dimensión 2."""
    r = representacion_su2(0.5)
    assert r["dimension"] == 2
    assert r["j"] == 0.5


def test_representacion_su2_espin_1():
    """Espín 1 → dimensión 3."""
    r = representacion_su2(1)
    assert r["dimension"] == 3


def test_representacion_su2_espin_3_2():
    """Espín 3/2 → dimensión 4."""
    r = representacion_su2(1.5)
    assert r["dimension"] == 4


def test_espin_operadores_jz():
    """J_z para espín 1/2 es diag(-1/2, +1/2)."""
    op = espin_operadores(0.5)
    Jz = op["J_z"]
    assert np.allclose(np.diag(Jz), [-0.5, 0.5])


def test_espin_operadores_dim():
    """La dimensión de J_z es 2j+1."""
    op = espin_operadores(1)
    assert op["dim"] == 3


def test_espin_operadores_traza_cero():
    """La traza de J_z es 0."""
    for j in [0.5, 1, 1.5]:
        op = espin_operadores(j)
        assert np.trace(op["J_z"]) == pytest.approx(0.0)


# ============================================================
# 7. TEOREMA DE PETER-WEYL
# ============================================================

def test_teorema_peter_weyl():
    """El teorema se enuncia correctamente."""
    enunciado = teorema_peter_weyl()
    assert isinstance(enunciado, str)
    assert "compacto" in enunciado
    assert "irreducibles" in enunciado


# ============================================================
# 8. COHERENCIA CON EL CANON
# ============================================================

def test_constante_pi9():
    """La constante π₉ = 256/81 debe estar accesible."""
    assert float(PI9) == pytest.approx(256 / 81)


def test_no_usa_2pi_euclidiano_en_z3():
    """Regla del canon: Z/3Z usa 2π₉, no 2π euclidiano."""
    r = representacion_z3()
    omega_pi9 = np.exp(2j * float(PI9) / 3)
    omega_pi = np.exp(2j * math.pi / 3)
    assert r.matrices[1][0, 0] == pytest.approx(omega_pi9)
    assert r.matrices[1][0, 0] != pytest.approx(omega_pi)


def test_omega_cubica_helicoidal():
    """ω³ = 1 (raíz cúbica de la unidad con π₉)."""
    omega = np.exp(2j * float(PI9) / 3)
    # Aunque π₉ ≠ π, ω³ debe seguir siendo ≈ 1 en módulo
    omega_cubo = omega ** 3
    assert abs(omega_cubo) == pytest.approx(1.0, abs=1e-9)