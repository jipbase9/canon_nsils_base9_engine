"""
Tests del módulo de Teoría de Números Helicoidal Base 9.

Verifica las funciones de `base9.teoria_numeros` contra el
canon del Sistema Base 9.

REGLA FUNDAMENTAL:
    - Raíz digital: rd₉(n) = n mod 8 (NO mod 9)
    - Divisores de 9: {1, 3, 9, 27, 81}
    - Base numérica: 9
    - NO se usan criterios euclidianos puros
"""

import math
import pytest
from fractions import Fraction

from base9.teoria_numeros import (
    # Constantes
    BASE_9, RAIZ_MAX_9, DIVISORES_9,
    # Primos
    es_primo, es_primo_helicoidal,
    criba_eratostenes, primos_gemelos, primos_canon,
    # Factorización
    factorizar, factorizar_helicoidal,
    mcd, mcd_helicoidal, mcm,
    # Aritméticas
    phi_euler, tau_divisores, sigma_divisores,
    # Congruencias
    mod_inverso, teorema_chino_restos,
    # Diofánticas
    diofantina_lineal,
    # Raíz digital
    raiz_digital_9, es_divisible_por_3, es_divisible_por_9,
    # Constantes
    constantes_teoria_numeros,
)


# ============================================================
# CONSTANTES
# ============================================================

def test_base_9():
    """BASE_9 = 9."""
    assert BASE_9 == 9


def test_raiz_max_9():
    """RAIZ_MAX_9 = 8."""
    assert RAIZ_MAX_9 == 8


def test_divisores_9():
    """DIVISORES_9 = [1, 3, 9, 27, 81]."""
    assert DIVISORES_9 == [1, 3, 9, 27, 81]


# ============================================================
# PRIMOS
# ============================================================

def test_es_primo_pequenos():
    """Primos pequeños."""
    assert es_primo(2)
    assert es_primo(3)
    assert es_primo(5)
    assert es_primo(7)
    assert es_primo(11)


def test_no_es_primo():
    """No primos."""
    assert not es_primo(1)
    assert not es_primo(4)
    assert not es_primo(6)
    assert not es_primo(9)
    assert not es_primo(15)


def test_es_primo_negativo():
    """Negativos no son primos."""
    assert not es_primo(-1)
    assert not es_primo(-7)


def test_es_primo_helicoidal_3():
    """3 es primo en el canon."""
    assert es_primo_helicoidal(3)


def test_es_primo_helicoidal_multiplos_3():
    """Múltiplos de 3 no son primos (excepto 3)."""
    assert not es_primo_helicoidal(6)
    assert not es_primo_helicoidal(9)
    assert not es_primo_helicoidal(15)


def test_es_primo_helicoidal_primos():
    """Primos que no son múltiplos de 3."""
    assert es_primo_helicoidal(2)
    assert es_primo_helicoidal(5)
    assert es_primo_helicoidal(7)
    assert es_primo_helicoidal(11)


def test_criba_hasta_20():
    """Criba hasta 20."""
    primos = criba_eratostenes(20)
    esperados = [2, 3, 5, 7, 11, 13, 17, 19]
    assert primos == esperados


def test_criba_hasta_1():
    """Criba hasta 1 = []."""
    assert criba_eratostenes(1) == []


def test_primos_gemelos_hasta_50():
    """Primos gemelos hasta 50."""
    gemelos = primos_gemelos(50)
    # (3,5), (5,7), (11,13), (17,19), (29,31), (41,43)
    assert len(gemelos) >= 5
    for p, q in gemelos:
        assert q - p == 2


def test_primos_canon():
    """Primos del canon excluyen múltiplos de 3."""
    primos = primos_canon(30)
    for p in primos:
        if p != 3:
            assert p % 3 != 0


# ============================================================
# FACTORIZACIÓN
# ============================================================

def test_factorizar_60():
    """Factorizar 60 = 2²·3·5."""
    factores = factorizar(60)
    assert factores == {2: 2, 3: 1, 5: 1}


def test_factorizar_primo():
    """Factorizar un primo."""
    factores = factorizar(17)
    assert factores == {17: 1}


def test_factorizar_1():
    """Factorizar 1 = {}."""
    assert factorizar(1) == {}


def test_factorizar_helicoidal_prioriza_3():
    """Factorizar helicoidal extrae 3 primero."""
    factores = factorizar_helicoidal(54)  # 2·3³
    assert 3 in factores
    assert factores[3] == 3


def test_mcd():
    """MCD(12, 18) = 6."""
    assert mcd(12, 18) == 6


def test_mcd_coprimos():
    """MCD de coprimos = 1."""
    assert mcd(7, 11) == 1


def test_mcm():
    """MCM(4, 6) = 12."""
    assert mcm(4, 6) == 12


def test_mcm_propiedad():
    """mcd·mcm = a·b."""
    a, b = 12, 18
    assert mcd(a, b) * mcm(a, b) == a * b


# ============================================================
# FUNCIONES ARITMÉTICAS
# ============================================================

def test_phi_euler_10():
    """φ(10) = 4."""
    assert phi_euler(10) == 4


def test_phi_euler_primo():
    """φ(p) = p-1 para p primo."""
    assert phi_euler(7) == 6
    assert phi_euler(11) == 10


def test_phi_euler_1():
    """φ(1) = 1."""
    assert phi_euler(1) == 1


def test_tau_divisores_12():
    """τ(12) = 6."""
    assert tau_divisores(12) == 6


def test_tau_primo():
    """τ(p) = 2 para p primo."""
    assert tau_divisores(7) == 2


def test_sigma_divisores_12():
    """σ(12) = 28."""
    # 1 + 2 + 3 + 4 + 6 + 12 = 28
    assert sigma_divisores(12) == 28


def test_sigma_primo():
    """σ(p) = p+1 para p primo."""
    assert sigma_divisores(7) == 8


# ============================================================
# CONGRUENCIAS
# ============================================================

def test_mod_inverso():
    """3 · 5 ≡ 1 (mod 7)."""
    inv = mod_inverso(3, 7)
    assert (3 * inv) % 7 == 1


def test_mod_inverso_2():
    """7 · 3 ≡ 1 (mod 10)."""
    inv = mod_inverso(7, 10)
    assert (7 * inv) % 10 == 1


def test_mod_inverso_no_existe():
    """No existe inverso si no son coprimos."""
    with pytest.raises(ValueError):
        mod_inverso(4, 8)


def test_chino_restos():
    """
    Resolver x ≡ 2 (mod 3), x ≡ 3 (mod 5), x ≡ 2 (mod 7).

    Solución: x ≡ 23 (mod 105)
    """
    x = teorema_chino_restos([(2, 3), (3, 5), (2, 7)])
    assert x % 3 == 2
    assert x % 5 == 3
    assert x % 7 == 2


def test_chino_restos_simple():
    """Sistema simple: x ≡ 1 (mod 3), x ≡ 2 (mod 5)."""
    x = teorema_chino_restos([(1, 3), (2, 5)])
    assert x % 3 == 1
    assert x % 5 == 2


# ============================================================
# DIOFÁNTICAS
# ============================================================

def test_diofantina_solucion():
    """Resolver 2x + 3y = 7."""
    sol = diofantina_lineal(2, 3, 7)
    assert sol is not None
    x, y = sol
    assert 2*x + 3*y == 7


def test_diofantina_sin_solucion():
    """4x + 6y = 5 no tiene solución (mcd(4,6)=2, 5 no divisible)."""
    assert diofantina_lineal(4, 6, 5) is None


def test_diofantina_solucion_multiple():
    """Resolver 6x + 9y = 15 (múltiplo de 3)."""
    sol = diofantina_lineal(6, 9, 15)
    assert sol is not None
    x, y = sol
    assert 6*x + 9*y == 15


# ============================================================
# RAÍZ DIGITAL
# ============================================================

def test_raiz_digital_9():
    """rd₉(n) = n mod 8."""
    assert raiz_digital_9(0) == 0
    assert raiz_digital_9(8) == 0
    assert raiz_digital_9(9) == 1
    assert raiz_digital_9(17) == 1


def test_raiz_digital_rango():
    """La raíz digital está en [0, 8]."""
    for n in range(100):
        assert 0 <= raiz_digital_9(n) <= 8


def test_es_divisible_por_3():
    """Divisibilidad por 3."""
    assert es_divisible_por_3(9)
    assert es_divisible_por_3(12)
    assert not es_divisible_por_3(10)


def test_es_divisible_por_9():
    """Divisibilidad por 9."""
    assert es_divisible_por_9(9)
    assert es_divisible_por_9(81)
    assert not es_divisible_por_9(10)


# ============================================================
# CONSTANTES
# ============================================================

def test_constantes_teoria_numeros():
    """Diccionario con constantes del canon."""
    c = constantes_teoria_numeros()
    assert isinstance(c, dict)
    assert "BASE_9" in c
    assert "RAIZ_MAX_9" in c
    assert "DIVISORES_9" in c
    assert "PHI9" in c
    assert "PI9" in c


def test_constantes_estructura():
    """Cada constante tiene valor y descripción."""
    for nombre, info in constantes_teoria_numeros().items():
        assert "valor" in info
        assert "descripcion" in info


# ============================================================
# AISLAMIENTO DE BASE 10
# ============================================================

def test_raiz_digital_no_es_mod_9():
    """rd₉(n) = n mod 8 ≠ n mod 9."""
    n = 17
    assert raiz_digital_9(n) == 1  # 17 mod 8 = 1
    assert n % 9 == 8              # 17 mod 9 = 8
    assert raiz_digital_9(n) != n % 9


def test_raiz_max_9():
    """RAIZ_MAX_9 = 8 ≠ 9."""
    assert RAIZ_MAX_9 == 8
    assert RAIZ_MAX_9 != 9


def test_divisores_9_incluye_9():
    """9 es divisor de sí mismo."""
    assert 9 in DIVISORES_9
    assert 1 in DIVISORES_9
    assert 3 in DIVISORES_9


def test_primos_canon_excluye_multiplos_3():
    """El canon excluye múltiplos de 3 (excepto 3)."""
    primos = primos_canon(20)
    assert 3 in primos
    assert 6 not in primos
    assert 9 not in primos
    assert 12 not in primos
    assert 15 not in primos


def test_factorizar_helicoidal_prioriza_3():
    """El orden de factorización empieza por 3."""
    factores = factorizar_helicoidal(27)
    # La primera clave debe ser 3
    assert list(factores.keys())[0] == 3