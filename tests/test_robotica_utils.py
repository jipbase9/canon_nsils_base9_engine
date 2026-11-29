"""
Tests de Robótica Helicoidal Base 9 — Utilidades (Uso Variable).

Verifica que `base9/robotica_utils.py` funciona correctamente
con math, numpy y scipy.
"""

import math
import pytest

from base9.robotica_utils import (
    cinematica_inversa_2d,
    ecuacion_dinamica,
    control_lqr,
    trayectoria_espiral,
    planificacion_trapezoidal,
)


# ============================================================
# TESTS DE CINEMÁTICA INVERSA
# ============================================================

def test_cinematica_inversa_alcance():
    """Punto dentro del alcance devuelve ángulos."""
    r = cinematica_inversa_2d(1.0, 0.0, 1.0, 1.0)
    assert r is not None
    t1, t2 = r
    assert isinstance(t1, float)
    assert isinstance(t2, float)


def test_cinematica_inversa_fuera_alcance():
    """Punto fuera del alcance devuelve None."""
    r = cinematica_inversa_2d(10.0, 10.0, 1.0, 1.0)
    assert r is None


def test_cinematica_inversa_verifica_solucion():
    """Los ángulos devueltos reproducen la posición."""
    import math
    x, y = 1.0, 0.5
    L1, L2 = 1.0, 0.8
    t1_deg, t2_deg = cinematica_inversa_2d(x, y, L1, L2)
    t1 = math.radians(t1_deg)
    t2 = math.radians(t2_deg)
    x_calc = L1 * math.cos(t1) + L2 * math.cos(t1 + t2)
    y_calc = L1 * math.sin(t1) + L2 * math.sin(t1 + t2)
    assert abs(x_calc - x) < 1e-9
    assert abs(y_calc - y) < 1e-9


# ============================================================
# TESTS DE DINÁMICA
# ============================================================

def test_ecuacion_dinamica_identidad():
    """Con M=I, C=0, G=0, q̈ = τ."""
    import numpy as np
    M = [[1, 0], [0, 1]]
    C = [0, 0]
    G = [0, 0]
    tau = [1, 2]
    qdd = ecuacion_dinamica(M, C, G, tau)
    assert np.allclose(qdd, [1, 2])


def test_ecuacion_dinamica_simple():
    """Con M=2I, τ=[2,4], q̈=[1,2]."""
    import numpy as np
    M = [[2, 0], [0, 2]]
    C = [0, 0]
    G = [0, 0]
    tau = [2, 4]
    qdd = ecuacion_dinamica(M, C, G, tau)
    assert np.allclose(qdd, [1, 2])


# ============================================================
# TESTS DE LQR
# ============================================================

def test_control_lqr_basico():
    """LQR devuelve una matriz K."""
    import numpy as np
    A = np.array([[0, 1], [-1, -1]])
    B = np.array([[0], [1]])
    Q = np.eye(2)
    R = np.array([[1]])
    K = control_lqr(A, B, Q, R)
    assert K.shape == (1, 2)
    assert np.all(np.isfinite(K))


def test_control_lqr_estabiliza():
    """El sistema en lazo cerrado es estable."""
    import numpy as np
    A = np.array([[0, 1], [-1, -1]])
    B = np.array([[0], [1]])
    Q = np.eye(2)
    R = np.array([[1]])
    K = control_lqr(A, B, Q, R)
    A_cl = A - B @ K
    eigvals = np.linalg.eigvals(A_cl)
    assert np.all(np.real(eigvals) < 0)


# ============================================================
# TESTS DE TRAYECTORIA ESPIRAL
# ============================================================

def test_trayectoria_espiral_forma():
    """Devuelve dos arrays del mismo tamaño."""
    rs, thetas = trayectoria_espiral(1.0, 324, 100)
    assert len(rs) == 100
    assert len(thetas) == 100


def test_trayectoria_espiral_inicio():
    """El primer radio es r0."""
    rs, thetas = trayectoria_espiral(2.0, 324, 10)
    assert rs[0] == pytest.approx(2.0)
    assert thetas[0] == pytest.approx(0.0)


def test_trayectoria_espiral_crece():
    """Los radios crecen monótonamente."""
    rs, _ = trayectoria_espiral(1.0, 324, 100)
    for i in range(1, len(rs)):
        assert rs[i] >= rs[i - 1]


# ============================================================
# TESTS DE PLANIFICACIÓN TRAPEZOIDAL
# ============================================================

def test_planificacion_triangular():
    """Trayectoria corta: perfil triangular."""
    T = planificacion_trapezoidal(0, 1, 10, 10)
    assert T > 0


def test_planificacion_trapezoidal_perfil():
    """Trayectoria larga: perfil trapezoidal."""
    T = planificacion_trapezoidal(0, 100, 5, 10)
    assert T > 0


def test_planificacion_distancia_cero():
    """Sin distancia, tiempo = 0."""
    T = planificacion_trapezoidal(5, 5, 10, 10)
    assert T == 0.0


def test_planificacion_tiempo_forzado():
    """Si se pasa T, se devuelve T."""
    T = planificacion_trapezoidal(0, 1, 10, 10, T=99.0)
    assert T == 99.0