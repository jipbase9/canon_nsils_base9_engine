"""
Tests de Robótica Helicoidal Base 9 — Canónico.

Verifica que `base9/robotica.py`:
    - Todos los valores son Fraction
    - NO usa math.acos, math.atan2, math.degrees, np.linalg, float(PHI9)
    - PID_robot usa el PID de control_automatico
    - NO usa π euclidiano ni 360°
"""

from fractions import Fraction
import importlib
import inspect
import pytest

from base9.robotica import (
    THETA9_ROB, FACTOR_H9, G_9,
    matriz_rotacion_helicoidal,
    cinematica_directa_2d, cinematica_directa_3d,
    matriz_dh_helicoidal,
    transformacion_homogenea,
    cinematica_inversa_2d_cuadrado,
    jacobiano_2d,
    determinante_jacobiano, es_singularidad,
    matriz_inercia_2d, terminos_coriolis_2d,
    terminos_gravitacionales_2d,
    PID_robot,
    interpolacion_lineal_helicoidal, trayectoria_espiral_canonica,
    resolucion_encoder, velocidad_motor_dc,
    fuerza_actuador_lineal,
    cinematica_diferencial, odometria, filtro_kalman_1d,
    constantes_robotica,
)
from base9.control_automatico import PID
from base9.constantes import PHI9, PI9, U9


NOMBRE_MODULO = "base9.robotica"


def _modulo():
    return importlib.import_module(NOMBRE_MODULO)


def _source():
    return inspect.getsource(_modulo())


def _codigo_sin_comentarios():
    source = _source()
    lineas = []
    en_docstring = False
    for linea in source.split("\n"):
        stripped = linea.strip()
        if stripped.startswith('"""') or stripped.startswith("'''"):
            if stripped.count('"""') >= 2 or stripped.count("'''") >= 2:
                continue
            en_docstring = not en_docstring
            continue
        if en_docstring:
            continue
        if stripped.startswith("#"):
            continue
        if not stripped:
            continue
        lineas.append(linea)
    return "\n".join(lineas)


# ============================================================
# TESTS DE CONSTANTES
# ============================================================

def test_THETA9_ROB():
    assert THETA9_ROB == Fraction(324)


def test_FACTOR_H9():
    assert FACTOR_H9 == PHI9


def test_G_9():
    assert G_9 == Fraction(81, 10)


# ============================================================
# TESTS DE CINEMÁTICA DIRECTA
# ============================================================

def test_matriz_rotacion():
    R = matriz_rotacion_helicoidal(0)
    assert len(R) == 2
    assert len(R[0]) == 2


def test_matriz_rotacion_fraction():
    R = matriz_rotacion_helicoidal(36)
    for fila in R:
        for v in fila:
            assert isinstance(v, Fraction)


def test_matriz_rotacion_error():
    with pytest.raises(ValueError):
        matriz_rotacion_helicoidal(10)


def test_cinematica_directa_2d():
    x, y = cinematica_directa_2d(0, 0, 1, 1)
    assert isinstance(x, Fraction)
    assert isinstance(y, Fraction)


def test_cinematica_directa_2d_cero():
    x, y = cinematica_directa_2d(0, 0, 1, 2)
    assert x == Fraction(8, 3)
    assert y == Fraction(0)


def test_cinematica_directa_3d():
    x, y, z = cinematica_directa_3d(0, 0, 0, 1, 1, 1)
    assert isinstance(x, Fraction)
    assert isinstance(y, Fraction)
    assert isinstance(z, Fraction)


def test_matriz_dh():
    T = matriz_dh_helicoidal(1, 0, 1, 0)
    assert len(T) == 4
    assert len(T[0]) == 4


def test_transformacion_homogenea():
    """Alias de matriz_dh_helicoidal."""
    T = transformacion_homogenea(1, 0, 1, 0)
    T_dh = matriz_dh_helicoidal(1, 0, 1, 0)
    assert T == T_dh


# ============================================================
# TESTS DE CINEMÁTICA INVERSA (CANÓNICA)
# ============================================================

def test_cinematica_inversa_cuadrado():
    r = cinematica_inversa_2d_cuadrado(1, 0, 1, 1)
    assert "r2" in r
    assert "cos_theta2" in r
    assert "sin_theta2_cuadrado" in r


def test_cinematica_inversa_cuadrado_fraction():
    r = cinematica_inversa_2d_cuadrado(1, 0, 1, 1)
    for v in r.values():
        assert isinstance(v, Fraction)


def test_jacobiano_2d():
    J = jacobiano_2d(0, 0, 1, 1)
    assert len(J) == 2
    assert len(J[0]) == 2


def test_determinante_jacobiano():
    J = [[Fraction(1), Fraction(2)], [Fraction(3), Fraction(4)]]
    det = determinante_jacobiano(J)
    assert det == Fraction(-2)


def test_es_singularidad():
    J = [[Fraction(1), Fraction(2)], [Fraction(2), Fraction(4)]]
    assert es_singularidad(J) is True

    J_no_sing = [[Fraction(1), Fraction(2)], [Fraction(3), Fraction(4)]]
    assert es_singularidad(J_no_sing) is False


# ============================================================
# TESTS DE DINÁMICA
# ============================================================

def test_matriz_inercia():
    M = matriz_inercia_2d(1, 1, 1, 1, 0)
    assert len(M) == 2
    assert len(M[0]) == 2


def test_matriz_inercia_fraction():
    M = matriz_inercia_2d(1, 1, 1, 1, 0)
    for fila in M:
        for v in fila:
            assert isinstance(v, Fraction)


def test_terminos_coriolis():
    C = terminos_coriolis_2d(1, 1, 1, 0, 1, 1)
    assert len(C) == 2


def test_terminos_gravitacionales():
    G = terminos_gravitacionales_2d(1, 1, 1, 1, 0, 0)
    assert len(G) == 2


# ============================================================
# TESTS DE CONTROL
# ============================================================

def test_PID_robot_es_PID():
    pid = PID_robot(Kp=1, Ki=0, Kd=0)
    assert isinstance(pid, PID)


def test_PID_robot_calcular():
    pid = PID_robot(Kp=1, Ki=0, Kd=0)
    salida = pid.calcular(1, 0, 36)
    assert isinstance(salida, Fraction)


# ============================================================
# TESTS DE PLANIFICACIÓN (CANÓNICA)
# ============================================================

def test_interpolacion_lineal():
    q = interpolacion_lineal_helicoidal(0, 10, 0, 9)
    assert q == Fraction(0)


def test_trayectoria_espiral_canonica():
    r = trayectoria_espiral_canonica()
    assert len(r) == 9


def test_trayectoria_espiral_canonica_fraction():
    r = trayectoria_espiral_canonica()
    for radio, theta in r:
        assert isinstance(radio, Fraction)
        assert isinstance(theta, Fraction)


# ============================================================
# TESTS DE SENSORES
# ============================================================

def test_resolucion_encoder():
    dtheta = resolucion_encoder(1)
    assert dtheta == Fraction(324, 9)
    assert dtheta == Fraction(36)


def test_velocidad_motor_dc():
    w = velocidad_motor_dc(10, 1, 2, 1)
    assert w == Fraction(8)


def test_fuerza_actuador():
    F = fuerza_actuador_lineal(2, 3)
    assert F == Fraction(6)


# ============================================================
# TESTS DE ROBÓTICA MÓVIL
# ============================================================

def test_cinematica_diferencial():
    v, omega = cinematica_diferencial(1, 3, 2)
    assert v == Fraction(2)
    assert omega == Fraction(1)


def test_odometria():
    x, y, theta = odometria(0, 0, 0, 1, 0, 36)
    assert isinstance(x, Fraction)
    assert isinstance(y, Fraction)


def test_filtro_kalman():
    x_new, P_new = filtro_kalman_1d(1, 1, 1, 1, 1, 1, 1)
    assert isinstance(x_new, Fraction)
    assert isinstance(P_new, Fraction)


# ============================================================
# TESTS DE CONSTANTES
# ============================================================

def test_constantes_robotica():
    c = constantes_robotica()
    assert c["THETA9_ROB"]["valor"] == "324"
    assert c["G_9"]["valor"] == "81/10"


# ============================================================
# TESTS DE COHERENCIA CON EL CANON
# ============================================================

def test_no_usa_math_acos():
    assert "math.acos(" not in _codigo_sin_comentarios()


def test_no_usa_math_atan2():
    assert "math.atan2(" not in _codigo_sin_comentarios()


def test_no_usa_math_degrees():
    assert "math.degrees(" not in _codigo_sin_comentarios()


def test_no_usa_math_sqrt():
    assert "math.sqrt(" not in _codigo_sin_comentarios()


def test_no_usa_np_linalg():
    assert "np.linalg" not in _codigo_sin_comentarios()


def test_no_usa_np_array():
    assert "np.array(" not in _codigo_sin_comentarios()


def test_no_usa_float_phi9():
    assert "float(PHI9)" not in _codigo_sin_comentarios()


def test_no_usa_360():
    assert "360" not in _codigo_sin_comentarios()


def test_no_usa_pi_euclidiano():
    assert "3.14" not in _codigo_sin_comentarios()


def test_usa_fraction():
    assert "Fraction" in _source()


def test_usa_sin9_cos9():
    source = _source()
    assert "sin9" in source
    assert "cos9" in source


def test_usa_PID_base():
    source = _source()
    assert "from .control_automatico import PID" in source


def test_todos_los_valores_son_fraction():
    x, y = cinematica_directa_2d(0, 0, 1, 1)
    assert isinstance(x, Fraction)
    assert isinstance(y, Fraction)
    assert isinstance(resolucion_encoder(1), Fraction)
    assert isinstance(velocidad_motor_dc(1, 1, 1, 1), Fraction)
    assert isinstance(fuerza_actuador_lineal(1, 1), Fraction)