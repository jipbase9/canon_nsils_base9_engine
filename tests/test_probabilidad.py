"""
Tests del módulo de Probabilidad Helicoidal Base 9.

Verifica las funciones de `base9.probabilidad` contra el
canon del Sistema Base 9.

REGLA FUNDAMENTAL:
    - MU_9 = 40.5 (f₀)
    - SIGMA_9 = 1/9
    - E9_PROB = 9
    - π₉ = 256/81
    - NO se usa π euclidiano
    - NO se usa e euclidiano
"""

import math
import pytest
import numpy as np
from fractions import Fraction

from base9.probabilidad import (
    # Constantes
    MU_9, SIGMA_9, E9_PROB,
    # Espacio
    EspacioProbabilidadHelicoidal,
    # Probabilidad
    probabilidad_condicional, teorema_bayes, son_independientes,
    probabilidad_complemento, probabilidad_union,
    probabilidad_interseccion,
    # Distribuciones
    uniforme_helicoidal, normal_helicoidal,
    binomial_helicoidal, poisson_helicoidal,
    exponencial_helicoidal,
    # Estadísticos
    esperanza_discreta, varianza_discreta, desviacion_estandar,
    # Procesos
    cadena_markov_helicoidal, camino_aleatorio_helicoidal,
    # Monte Carlo
    simulacion_monte_carlo_helicoidal,
    # Constantes
    constantes_probabilidad,
)
from base9.constantes import PHI9, PI9, F0


# ============================================================
# CONSTANTES
# ============================================================

def test_mu_9():
    """MU_9 = f₀ = 40.5."""
    assert MU_9 == F0
    assert float(MU_9) == 40.5


def test_sigma_9():
    """SIGMA_9 = 1/9."""
    assert SIGMA_9 == Fraction(1, 9)


def test_e9_prob():
    """E9_PROB = 9."""
    assert E9_PROB == Fraction(9)


# ============================================================
# ESPACIO DE PROBABILIDAD
# ============================================================

def test_espacio_probabilidad_moneda():
    """Espacio de una moneda justa."""
    espacio = EspacioProbabilidadHelicoidal(
        "moneda",
        ["cara", "sello"],
        {"cara": 0.5, "sello": 0.5}
    )
    assert espacio.probabilidad(["cara"]) == 0.5
    assert espacio.probabilidad(["sello"]) == 0.5
    assert espacio.probabilidad(["cara", "sello"]) == 1.0


def test_espacio_probabilidad_axiomas():
    """Verifica axiomas de Kolmogorov."""
    espacio = EspacioProbabilidadHelicoidal(
        "dado",
        list(range(1, 10)),
        {i: 1/9 for i in range(1, 10)}
    )
    assert espacio.verificar_axiomas()


def test_espacio_probabilidad_axiomas_invalidos():
    """Probabilidades que no suman 1 fallan."""
    espacio = EspacioProbabilidadHelicoidal(
        "invalido",
        ["a", "b"],
        {"a": 0.3, "b": 0.3}
    )
    assert not espacio.verificar_axiomas()


def test_espacio_probabilidad_negativa():
    """Probabilidades negativas fallan."""
    espacio = EspacioProbabilidadHelicoidal(
        "invalido",
        ["a", "b"],
        {"a": 1.2, "b": -0.2}
    )
    assert not espacio.verificar_axiomas()


# ============================================================
# PROBABILIDAD CONDICIONAL Y TEOREMAS
# ============================================================

def test_probabilidad_condicional():
    """P(A|B) = P(A∩B)/P(B)."""
    p = probabilidad_condicional(0.3, 0.5)
    assert abs(p - 0.6) < 1e-9


def test_probabilidad_condicional_error():
    """P(B) = 0 lanza error."""
    with pytest.raises(ValueError):
        probabilidad_condicional(0.3, 0)


def test_teorema_bayes():
    """P(A|B) = P(B|A)·P(A)/P(B)."""
    p = teorema_bayes(0.8, 0.3, 0.5)
    assert abs(p - 0.48) < 1e-9


def test_son_independientes():
    """A y B independientes."""
    assert son_independientes(0.5, 0.5, 0.25)
    assert not son_independientes(0.5, 0.5, 0.3)


def test_probabilidad_complemento():
    """P(Aᶜ) = 1 - P(A)."""
    assert probabilidad_complemento(0.3) == 0.7
    assert probabilidad_complemento(0.0) == 1.0


def test_probabilidad_union():
    """P(A∪B) = P(A) + P(B) - P(A∩B)."""
    p = probabilidad_union(0.5, 0.3, 0.1)
    assert abs(p - 0.7) < 1e-9


def test_probabilidad_interseccion():
    """
    P(A∩B) = P(B|A)·P(A).

    La función recibe (P_A, P_B, P_B_dado_A).

    Caso: P(A)=0.5, P(B)=0.6, P(B|A)=0.4
    → P(A∩B) = P(B|A)·P(A) = 0.4 · 0.5 = 0.2
    """
    p = probabilidad_interseccion(0.5, 0.6, 0.4)
    assert abs(p - 0.2) < 1e-9


def test_probabilidad_interseccion_otro():
    """Otro caso de P(A∩B)."""
    # P(A) = 0.3, P(B) = 0.4, P(B|A) = 0.5
    # → P(A∩B) = 0.5 · 0.3 = 0.15
    p = probabilidad_interseccion(0.3, 0.4, 0.5)
    assert abs(p - 0.15) < 1e-9


# ============================================================
# DISTRIBUCIONES
# ============================================================

def test_uniforme_helicoidal():
    """Distribución uniforme U(0, 9)."""
    u = uniforme_helicoidal(0, 9)
    assert abs(u(4.5) - 1/9) < 1e-9
    assert u(-1) == 0
    assert u(10) == 0


def test_normal_helicoidal_media():
    """N(40.5, 1/9) en x=40.5 es máxima."""
    pdf = normal_helicoidal()
    valor = pdf(40.5)
    assert valor > 0


def test_normal_helicoidal_usa_e9():
    """
    La normal usa e₉ = 9, no e ≈ 2.718.
    """
    pdf = normal_helicoidal()
    sigma = float(SIGMA_9)
    coef = 1 / (sigma * math.sqrt(2 * float(PI9)))

    # Verificar en x=41
    pdf_41 = pdf(41)
    exp_41_e9 = float(E9_PROB) ** (-0.5 * ((41 - 40.5) / sigma) ** 2)
    exp_41_e = math.e ** (-0.5 * ((41 - 40.5) / sigma) ** 2)

    assert abs(pdf_41 - coef * exp_41_e9) < 1e-9
    # NO debe coincidir con e euclidiano
    assert abs(pdf_41 - coef * exp_41_e) > 1e-6


def test_binomial_helicoidal():
    """B(10, 0.5)."""
    pmf = binomial_helicoidal(10, 0.5)
    assert pmf(5) > pmf(0)
    assert pmf(5) > pmf(10)
    total = sum(pmf(k) for k in range(11))
    assert abs(total - 1.0) < 1e-9


def test_binomial_fuera_rango():
    """Valores fuera de rango → 0."""
    pmf = binomial_helicoidal(10, 0.5)
    assert pmf(-1) == 0
    assert pmf(11) == 0


def test_poisson_helicoidal():
    """Poisson con e₉ = 9."""
    pmf = poisson_helicoidal(3)
    total = sum(pmf(k) for k in range(50))
    assert total > 0


def test_poisson_negativo():
    """k < 0 → 0."""
    pmf = poisson_helicoidal(3)
    assert pmf(-1) == 0


def test_exponencial_helicoidal():
    """Exponencial con e₉ = 9."""
    pdf = exponencial_helicoidal(1)
    assert pdf(0) == 1.0
    assert pdf(-1) == 0


# ============================================================
# ESTADÍSTICOS
# ============================================================

def test_esperanza_discreta():
    """E[X] = Σ xᵢ·P(X=xᵢ)."""
    E = esperanza_discreta([1, 2, 3], [0.2, 0.5, 0.3])
    assert abs(E - 2.1) < 1e-9


def test_varianza_discreta():
    """Var(X) = E[X²] - E[X]²."""
    V = varianza_discreta([1, 2, 3], [0.2, 0.5, 0.3])
    E_X2 = 1*0.2 + 4*0.5 + 9*0.3
    E_X = 2.1
    assert abs(V - (E_X2 - E_X**2)) < 1e-9


def test_desviacion_estandar():
    """σ = √Var(X)."""
    valores = [1, 2, 3]
    probs = [0.2, 0.5, 0.3]
    s = desviacion_estandar(valores, probs)
    v = varianza_discreta(valores, probs)
    assert abs(s - math.sqrt(v)) < 1e-9


# ============================================================
# PROCESOS ESTOCÁSTICOS
# ============================================================

def test_cadena_markov_longitud():
    """Cadena devuelve n_pasos + 1 estados."""
    matriz = {0: [0.5, 0.5], 1: [0.3, 0.7]}
    estados = cadena_markov_helicoidal(0, matriz, 10, semilla=42)
    assert len(estados) == 11


def test_cadena_markov_reproducible():
    """Misma semilla → misma cadena."""
    matriz = {0: [0.5, 0.5], 1: [0.3, 0.7]}
    e1 = cadena_markov_helicoidal(0, matriz, 10, semilla=42)
    e2 = cadena_markov_helicoidal(0, matriz, 10, semilla=42)
    assert e1 == e2


def test_cadena_markov_estado_inicial():
    """El primer estado es el inicial."""
    matriz = {0: [0.5, 0.5], 1: [0.3, 0.7]}
    estados = cadena_markov_helicoidal(1, matriz, 5, semilla=42)
    assert estados[0] == 1


def test_camino_aleatorio_longitud():
    """Camino devuelve n_pasos + 1 posiciones."""
    posiciones = camino_aleatorio_helicoidal(10, semilla=42)
    assert len(posiciones) == 11


def test_camino_aleatorio_inicio():
    """El primer punto es 0."""
    posiciones = camino_aleatorio_helicoidal(10, semilla=42)
    assert posiciones[0] == 0


def test_camino_aleatorio_reproducible():
    """Misma semilla → mismo camino."""
    p1 = camino_aleatorio_helicoidal(10, semilla=42)
    p2 = camino_aleatorio_helicoidal(10, semilla=42)
    assert p1 == p2


# ============================================================
# MONTE CARLO
# ============================================================

def test_monte_carlo_constante():
    """E[c] = c."""
    resultado = simulacion_monte_carlo_helicoidal(
        lambda x: 1.0, n=1000, semilla=42
    )
    assert abs(resultado - 1.0) < 0.01


def test_monte_carlo_identidad():
    """E[X] en [0,1] = 0.5."""
    resultado = simulacion_monte_carlo_helicoidal(
        lambda x: x, n=10000, semilla=42
    )
    assert abs(resultado - 0.5) < 0.05


def test_monte_carlo_pi():
    """Aproximación de π₉ con Monte Carlo."""
    resultado = simulacion_monte_carlo_helicoidal(
        lambda x: 4 / (1 + x**2), n=10000, dominio=(0, 1), semilla=42
    )
    # ∫₀¹ 4/(1+x²) dx = π
    assert abs(resultado - math.pi) < 0.1


def test_monte_carlo_reproducible():
    """Misma semilla → mismo resultado."""
    r1 = simulacion_monte_carlo_helicoidal(lambda x: x**2, n=1000, semilla=42)
    r2 = simulacion_monte_carlo_helicoidal(lambda x: x**2, n=1000, semilla=42)
    assert abs(r1 - r2) < 1e-9


# ============================================================
# CONSTANTES
# ============================================================

def test_constantes_probabilidad():
    """Diccionario con constantes del canon."""
    c = constantes_probabilidad()
    assert isinstance(c, dict)
    assert "MU_9" in c
    assert "SIGMA_9" in c
    assert "E9_PROB" in c
    assert "PI9" in c
    assert "PHI9" in c


def test_constantes_estructura():
    """Cada constante tiene valor y descripción."""
    for nombre, info in constantes_probabilidad().items():
        assert "valor" in info
        assert "descripcion" in info


# ============================================================
# AISLAMIENTO DE BASE 10
# ============================================================

def test_no_usa_pi_euclidiano():
    """π₉ = 256/81 ≠ π euclidiano."""
    pi_euclidiano = 3.141592653589793
    assert abs(float(PI9) - pi_euclidiano) > 0.01


def test_no_usa_e_euclidiano():
    """e₉ = 9 ≠ e ≈ 2.718."""
    assert float(E9_PROB) == 9
    assert float(E9_PROB) != math.e


def test_no_usa_mu_cero():
    """MU_9 = 40.5 ≠ 0."""
    assert float(MU_9) == 40.5
    assert float(MU_9) != 0


def test_no_usa_sigma_uno():
    """SIGMA_9 = 1/9 ≠ 1."""
    assert float(SIGMA_9) == 1/9
    assert float(SIGMA_9) != 1


def test_normal_usa_pi9_y_e9():
    """La normal usa π₉ y e₉."""
    pdf = normal_helicoidal()
    sigma = float(SIGMA_9)
    x = float(MU_9) + sigma
    valor = pdf(x)
    coef = 1 / (sigma * math.sqrt(2 * float(PI9)))
    exp_e9 = float(E9_PROB) ** (-0.5)
    esperado = coef * exp_e9
    assert abs(valor - esperado) < 1e-9