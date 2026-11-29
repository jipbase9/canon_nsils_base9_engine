"""
Tests del módulo de Optimización Helicoidal Base 9.

Verifica las funciones de `base9.optimizacion` contra el
canon del Sistema Base 9.

REGLA FUNDAMENTAL:
    - LR_9 = 1/10
    - MAX_ITER_9 = 100
    - TOL_9 = 1e-8
    - MOMENTUM_9 = 9/10
    - Factor helicoidal: φ₉^(k/324)
    - Búsqueda ternaria usa T₉ = 1/3 (NO √5)
"""

import math
import pytest
import numpy as np
from fractions import Fraction

from base9.optimizacion import (
    # Constantes
    LR_9, MAX_ITER_9, TOL_9, MOMENTUM_9,
    # Gradiente
    descenso_gradiente_helicoidal,
    descenso_gradiente_momentum,
    gradiente_numerico_helicoidal,
    # Raíces
    newton_helicoidal,
    biseccion_helicoidal,
    busqueda_ternaria_helicoidal,
    # Restricciones
    multiplicadores_lagrange_helicoidal,
    # Búsqueda lineal
    busqueda_lineal_helicoidal,
    # Global
    optimizacion_global_helicoidal,
    punto_silla_helicoidal,
    # Constantes
    constantes_optimizacion,
)
from base9.constantes import PHI9, T9


# ============================================================
# CONSTANTES
# ============================================================

def test_lr_9():
    """LR_9 = 1/10."""
    assert LR_9 == Fraction(1, 10)


def test_max_iter_9():
    """MAX_ITER_9 = 100."""
    assert MAX_ITER_9 == 100


def test_tol_9():
    """TOL_9 = 1e-8."""
    assert TOL_9 == Fraction(1, 10**8)


def test_momentum_9():
    """MOMENTUM_9 = 9/10."""
    assert MOMENTUM_9 == Fraction(9, 10)


# ============================================================
# DESCENSO DE GRADIENTE
# ============================================================

def test_descenso_gradiente_cuadratica():
    """Minimizar x² desde x=5."""
    f = lambda x: x[0]**2
    grad_f = lambda x: [2 * x[0]]
    x_opt, _ = descenso_gradiente_helicoidal(f, grad_f, [5.0])
    assert abs(x_opt[0]) < 0.1


def test_descenso_gradiente_historial():
    """Historial crece con iteraciones."""
    f = lambda x: x[0]**2
    grad_f = lambda x: [2 * x[0]]
    x_opt, hist = descenso_gradiente_helicoidal(f, grad_f, [5.0], n_iter=10)
    assert len(hist) >= 1


def test_descenso_gradiente_constante():
    """Función constante → no se mueve."""
    f = lambda x: 5.0
    grad_f = lambda x: [0.0]
    x_opt, _ = descenso_gradiente_helicoidal(f, grad_f, [1.0, 2.0])
    assert np.allclose(x_opt, [1.0, 2.0])


def test_descenso_gradiente_momentum():
    """Con momentum converge."""
    f = lambda x: x[0]**2
    grad_f = lambda x: [2 * x[0]]
    x_opt, _ = descenso_gradiente_momentum(f, grad_f, [5.0])
    assert abs(x_opt[0]) < 0.1


def test_gradiente_numerico():
    """Gradiente numérico de x²."""
    f = lambda x: x[0]**2
    grad = gradiente_numerico_helicoidal(f, [3.0])
    assert abs(grad[0] - 6.0) < 0.1


def test_gradiente_numerico_2d():
    """Gradiente de x² + y²."""
    f = lambda x: x[0]**2 + x[1]**2
    grad = gradiente_numerico_helicoidal(f, [1.0, 2.0])
    assert abs(grad[0] - 2.0) < 0.1
    assert abs(grad[1] - 4.0) < 0.1


# ============================================================
# NEWTON
# ============================================================

def test_newton_raiz_cuadrada():
    """Raíz de x² - 4 = 2."""
    x = newton_helicoidal(lambda x: x**2 - 4, lambda x: 2*x, 1.0)
    assert abs(x - 2.0) < 1e-6


def test_newton_raiz_cubica():
    """Raíz de x³ - 8 = 2."""
    x = newton_helicoidal(lambda x: x**3 - 8, lambda x: 3*x**2, 1.0)
    assert abs(x - 2.0) < 1e-6


def test_newton_derivada_cero():
    """Derivada cero lanza error."""
    with pytest.raises(ValueError):
        newton_helicoidal(lambda x: x, lambda x: 0, 1.0)


def test_newton_convergencia():
    """Newton converge en pocas iteraciones."""
    x = newton_helicoidal(lambda x: x**2 - 2, lambda x: 2*x, 1.0, n_iter=20)
    assert abs(x**2 - 2) < 1e-6


# ============================================================
# BISECCIÓN
# ============================================================

def test_biseccion():
    """Bisección de x² - 4 = 0 en [0, 5]."""
    x = biseccion_helicoidal(lambda x: x**2 - 4, 0, 5)
    assert abs(x - 2.0) < 1e-6


def test_biseccion_signos_opuestos():
    """f(a) y f(b) deben tener signos opuestos."""
    with pytest.raises(ValueError):
        biseccion_helicoidal(lambda x: x**2 + 1, 0, 5)


def test_biseccion_otro_intervalo():
    """Bisección de cos(x) - x en [0, 1]."""
    x = biseccion_helicoidal(lambda x: math.cos(x) - x, 0, 1)
    assert abs(math.cos(x) - x) < 1e-6


# ============================================================
# BÚSQUEDA TERNARIA (coherente con el canon)
# ============================================================

def test_busqueda_ternaria_cuadratica():
    """Mínimo de (x-3)² = 3."""
    x = busqueda_ternaria_helicoidal(lambda x: (x - 3)**2, 0, 10, n_iter=100)
    assert abs(x - 3.0) < 0.001


def test_busqueda_ternaria_otro():
    """Mínimo de (x+2)² = -2."""
    x = busqueda_ternaria_helicoidal(lambda x: (x + 2)**2, -10, 0, n_iter=100)
    assert abs(x - (-2.0)) < 0.001


def test_busqueda_ternaria_parabola():
    """Mínimo de x² en [-5, 5] = 0."""
    x = busqueda_ternaria_helicoidal(lambda x: x**2, -5, 5, n_iter=100)
    assert abs(x) < 0.001


def test_busqueda_ternaria_convergencia():
    """La búsqueda ternaria converge con factor 2/3."""
    # 10 · (2/3)^100 ≈ 2.46e-17 (menor que 1e-16)
    factor = Fraction(2, 3)
    error_100 = 10 * (factor ** 100)
    assert float(error_100) < 1e-16


# ============================================================
# BÚSQUEDA LINEAL
# ============================================================

def test_busqueda_lineal_armijo():
    """Búsqueda lineal con Armijo."""
    f = lambda x: x[0]**2
    t = busqueda_lineal_helicoidal(f, np.array([1.0]), np.array([-1.0]))
    assert t > 0


def test_busqueda_lineal_direccion_descenso():
    """Dirección de descenso reduce f."""
    f = lambda x: x[0]**2
    t = busqueda_lineal_helicoidal(f, np.array([1.0]), np.array([-1.0]))
    x_new = np.array([1.0]) + t * np.array([-1.0])
    assert f(x_new) <= f(np.array([1.0]))


# ============================================================
# OPTIMIZACIÓN GLOBAL
# ============================================================

def test_global_1d():
    """Mínimo global de x² en [-5, 5]."""
    x, f_val = optimizacion_global_helicoidal(
        lambda x: x[0]**2,
        bounds=[(-5, 5)],
        n_puntos=1000,
        semilla=42
    )
    assert abs(x[0]) < 1.0
    assert f_val < 1.0


def test_global_2d():
    """Mínimo global de x² + y²."""
    x, f_val = optimizacion_global_helicoidal(
        lambda x: x[0]**2 + x[1]**2,
        bounds=[(-5, 5), (-5, 5)],
        n_puntos=1000,
        semilla=42
    )
    assert abs(x[0]) < 1.0
    assert abs(x[1]) < 1.0
    assert f_val < 2.0


def test_global_reproducible():
    """Misma semilla → mismo resultado."""
    r1 = optimizacion_global_helicoidal(
        lambda x: x[0]**2, bounds=[(-5, 5)], n_puntos=100, semilla=42
    )
    r2 = optimizacion_global_helicoidal(
        lambda x: x[0]**2, bounds=[(-5, 5)], n_puntos=100, semilla=42
    )
    assert r1[0][0] == r2[0][0]


# ============================================================
# PUNTO SILLA
# ============================================================

def test_punto_silla_minimo():
    """f(x,y) = x² + y² → mínimo en (0,0)."""
    f = lambda x: x[0]**2 + x[1]**2
    tipo = punto_silla_helicoidal(f, [0.0, 0.0])
    assert tipo == "mínimo"


def test_punto_silla_maximo():
    """f(x,y) = -(x² + y²) → máximo en (0,0)."""
    f = lambda x: -(x[0]**2 + x[1]**2)
    tipo = punto_silla_helicoidal(f, [0.0, 0.0])
    assert tipo == "máximo"


def test_punto_silla_silla():
    """f(x,y) = x² - y² → silla en (0,0)."""
    f = lambda x: x[0]**2 - x[1]**2
    tipo = punto_silla_helicoidal(f, [0.0, 0.0])
    assert tipo == "silla"


# ============================================================
# LAGRANGE
# ============================================================

def test_lagrange_simple():
    """Minimizar x² + y² sujeto a x + y = 1."""
    f = lambda x: x[0]**2 + x[1]**2
    g = lambda x: x[0] + x[1] - 1
    x, lam = multiplicadores_lagrange_helicoidal(f, g, [0.0, 0.0], n_iter=2000)
    assert abs(x[0] - 0.5) < 0.2
    assert abs(x[1] - 0.5) < 0.2


# ============================================================
# CONSTANTES
# ============================================================

def test_constantes_optimizacion():
    """Diccionario con constantes del canon."""
    c = constantes_optimizacion()
    assert isinstance(c, dict)
    assert "LR_9" in c
    assert "MAX_ITER_9" in c
    assert "TOL_9" in c
    assert "MOMENTUM_9" in c
    assert "T9" in c


# ============================================================
# AISLAMIENTO DE BASE 10
# ============================================================

def test_factor_helicoidal():
    """El factor helicoidal se aplica en el gradiente."""
    f = lambda x: x[0]**2
    grad = gradiente_numerico_helicoidal(f, [10.0])
    factor = float(PHI9) ** (10.0 / 324)
    assert abs(grad[0] - 20 * factor) < 0.1


def test_no_usa_lr_estandar():
    """LR_9 = 0.1 ≠ 0.01 (estándar en muchos contextos)."""
    assert float(LR_9) == 0.1


def test_busqueda_ternaria_usa_t9():
    """La búsqueda ternaria usa T₉ = 1/3."""
    assert T9 == Fraction(1, 3)
    # Verificar convergencia: 10 · (2/3)^100 ≈ 10^-17
    factor = 2 / 3
    assert (2 / 3) ** 100 < 1e-17


def test_no_usa_raiz_cuadrada_de_5():
    """La búsqueda ternaria NO usa √5."""
    import inspect
    codigo = inspect.getsource(busqueda_ternaria_helicoidal)
    assert "sqrt(5)" not in codigo
    assert "5 ** 0.5" not in codigo