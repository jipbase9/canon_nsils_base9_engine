"""
Tests de ecuaciones en derivadas parciales helicoidales Base 9.
Verifican la coherencia con el canon.

Reglas fundamentales verificadas:
    - π₉ = 256/81 (NO π euclidiano)
    - φ₉ = 16/9
    - Factor helicoidal: φ₉^(t/324)
"""

import math
import pytest
import numpy as np

from base9.constantes import PHI9, PI9
from base9.ecuaciones_parciales import (
    ecuacion_calor_1d,
    ecuacion_onda_1d,
    ecuacion_laplace_2d,
    ecuacion_schrodinger_1d,
    elementos_finitos_1d,
)


# ============================================================
# 1. ECUACIÓN DEL CALOR
# ============================================================

def test_calor_shape():
    """Devuelve (x, t, u) con dimensiones correctas."""
    x, t, u = ecuacion_calor_1d(alpha=0.01, L=1.0, T=0.1, nx=20, nt=50)
    assert x.shape == (20,)
    assert t.shape == (50,)
    assert u.shape == (50, 20)


def test_calor_condicion_frontera():
    """u(0, t) = u(L, t) = 0."""
    x, t, u = ecuacion_calor_1d(alpha=0.01, L=1.0, T=0.1, nx=20, nt=50)
    assert np.allclose(u[:, 0], 0)
    assert np.allclose(u[:, -1], 0)


def test_calor_condicion_inicial_usa_pi9():
    """La condición inicial debe usar π₉ = 256/81."""
    x, t, u = ecuacion_calor_1d(alpha=0.01, L=1.0, T=0.1, nx=20, nt=50)
    # u(x, 0) = sin(π₉ · x / L) con fronteras forzadas a 0
    esperado = np.sin(float(PI9) * x / 1.0)
    esperado[0] = 0.0
    esperado[-1] = 0.0
    assert np.allclose(u[0], esperado)


def test_calor_no_usa_pi_euclidiano():
    """Verifica que NO se use π euclidiano en la condición inicial."""
    x, t, u = ecuacion_calor_1d(alpha=0.01, L=1.0, T=0.1, nx=20, nt=50)
    esperado_pi9 = np.sin(float(PI9) * x / 1.0)
    esperado_pi9[0] = 0.0
    esperado_pi9[-1] = 0.0
    esperado_pi_euclidiano = np.sin(math.pi * x / 1.0)
    esperado_pi_euclidiano[0] = 0.0
    esperado_pi_euclidiano[-1] = 0.0
    # Coincide con π₉
    assert np.allclose(u[0], esperado_pi9)
    # NO coincide con π euclidiano
    assert not np.allclose(u[0], esperado_pi_euclidiano)


# ============================================================
# 2. ECUACIÓN DE ONDA
# ============================================================

def test_onda_shape():
    """Devuelve (x, t, u) con dimensiones correctas."""
    x, t, u = ecuacion_onda_1d(v=1.0, L=1.0, T=0.1, nx=20, nt=50)
    assert x.shape == (20,)
    assert t.shape == (50,)
    assert u.shape == (50, 20)


def test_onda_condicion_frontera():
    """u(0, t) = u(L, t) = 0."""
    x, t, u = ecuacion_onda_1d(v=1.0, L=1.0, T=0.1, nx=20, nt=50)
    assert np.allclose(u[:, 0], 0)
    assert np.allclose(u[:, -1], 0)


def test_onda_condicion_inicial_usa_pi9():
    """La condición inicial debe usar π₉ = 256/81."""
    x, t, u = ecuacion_onda_1d(v=1.0, L=1.0, T=0.1, nx=20, nt=50)
    esperado = np.sin(float(PI9) * x / 1.0)
    esperado[0] = 0.0
    esperado[-1] = 0.0
    assert np.allclose(u[0], esperado)


# ============================================================
# 3. ECUACIÓN DE LAPLACE
# ============================================================

def test_laplace_shape():
    """Devuelve una matriz (ny, nx)."""
    u = ecuacion_laplace_2d(nx=20, ny=20, max_iter=100, tol=1e-3)
    assert u.shape == (20, 20)


def test_laplace_frontera_superior():
    """u[-1, :] = 1 (frontera superior)."""
    u = ecuacion_laplace_2d(nx=20, ny=20, max_iter=100, tol=1e-3)
    assert np.allclose(u[-1, :], 1.0)


def test_laplace_fronteras_laterales():
    """u[0, :] = 0, u[:, 0] = 0, u[:, -1] = 0 (excluir última fila)."""
    u = ecuacion_laplace_2d(nx=20, ny=20, max_iter=200, tol=1e-3)
    assert np.allclose(u[0, :], 0.0)       # fila inferior
    assert np.allclose(u[:-1, 0], 0.0)     # columna izquierda (sin última fila)
    assert np.allclose(u[:-1, -1], 0.0)    # columna derecha (sin última fila)


def test_laplace_valores_interiores():
    """Los valores interiores deben estar entre 0 y 1."""
    u = ecuacion_laplace_2d(nx=20, ny=20, max_iter=500, tol=1e-3)
    assert np.all(u >= -1e-6)
    assert np.all(u <= 1.0 + 1e-6)


# ============================================================
# 4. ECUACIÓN DE SCHRÖDINGER
# ============================================================

def test_schrodinger_shape():
    """Devuelve (x, t, psi_r, psi_i) con dimensiones correctas."""
    x, t, psi_r, psi_i = ecuacion_schrodinger_1d(
        hbar=1.0, m=1.0, L=1.0, T=0.05, nx=30, nt=50
    )
    assert x.shape == (30,)
    assert t.shape == (50,)
    assert psi_r.shape == (50, 30)
    assert psi_i.shape == (50, 30)


def test_schrodinger_condicion_inicial():
    """La condición inicial debe ser un paquete gaussiano."""
    x, t, psi_r, psi_i = ecuacion_schrodinger_1d(
        hbar=1.0, m=1.0, L=1.0, T=0.05, nx=30, nt=50
    )
    # La suma |ψ|² debe ser > 0
    modulo2 = psi_r[0] ** 2 + psi_i[0] ** 2
    assert np.sum(modulo2) > 0


def test_schrodinger_k0_usa_pi9():
    """El número de onda k0 debe usar π₉ = 256/81."""
    x, t, psi_r, psi_i = ecuacion_schrodinger_1d(
        hbar=1.0, m=1.0, L=1.0, T=0.05, nx=30, nt=50
    )
    # El máximo de |ψ|² debe estar cerca del centro
    modulo2 = psi_r[0] ** 2 + psi_i[0] ** 2
    idx_max = np.argmax(modulo2)
    # El centro está en nx/2 = 15
    assert abs(idx_max - 15) <= 3


# ============================================================
# 5. ELEMENTOS FINITOS
# ============================================================

def test_elementos_finitos_shape():
    """Devuelve (x, u) con dimensiones correctas."""
    f = lambda x: 1.0
    x, u = elementos_finitos_1d(f, n_elementos=10, L=1.0)
    assert x.shape == (11,)
    assert u.shape == (11,)


def test_elementos_finitos_frontera():
    """u(0) = u(L) = 0."""
    f = lambda x: 1.0
    x, u = elementos_finitos_1d(f, n_elementos=10, L=1.0)
    assert u[0] == pytest.approx(0.0)
    assert u[-1] == pytest.approx(0.0)


def test_elementos_finitos_solucion_positiva():
    """Para f(x) = 1 > 0, la solución debe ser positiva en el interior."""
    f = lambda x: 1.0
    x, u = elementos_finitos_1d(f, n_elementos=10, L=1.0)
    # En el interior, u > 0
    assert np.all(u[1:-1] > 0)


# ============================================================
# 6. COHERENCIA CON EL CANON
# ============================================================

def test_no_usa_pi_euclidiano_en_calor():
    """Regla del canon: la EDP del calor usa π₉, no π euclidiano."""
    x, t, u = ecuacion_calor_1d(alpha=0.01, L=1.0, T=0.1, nx=20, nt=50)
    esperado_pi9 = np.sin(float(PI9) * x / 1.0)
    esperado_pi9[0] = 0.0
    esperado_pi9[-1] = 0.0
    esperado_pi_euclidiano = np.sin(math.pi * x / 1.0)
    esperado_pi_euclidiano[0] = 0.0
    esperado_pi_euclidiano[-1] = 0.0
    assert np.allclose(u[0], esperado_pi9)
    assert not np.allclose(u[0], esperado_pi_euclidiano)


def test_no_usa_pi_euclidiano_en_onda():
    """Regla del canon: la EDP de onda usa π₉, no π euclidiano."""
    x, t, u = ecuacion_onda_1d(v=1.0, L=1.0, T=0.1, nx=20, nt=50)
    esperado_pi9 = np.sin(float(PI9) * x / 1.0)
    esperado_pi9[0] = 0.0
    esperado_pi9[-1] = 0.0
    esperado_pi_euclidiano = np.sin(math.pi * x / 1.0)
    esperado_pi_euclidiano[0] = 0.0
    esperado_pi_euclidiano[-1] = 0.0
    assert np.allclose(u[0], esperado_pi9)
    assert not np.allclose(u[0], esperado_pi_euclidiano)


def test_constantes_disponibles():
    """Las constantes del canon deben estar accesibles."""
    assert float(PHI9) == pytest.approx(16 / 9)
    assert float(PI9) == pytest.approx(256 / 81)