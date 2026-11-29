"""
Tests de las ecuaciones diferenciales helicoidales Base 9.

Verifica que:
    - NO usa constantes euclidianas (np.sin, np.cos, np.linspace, 360, π)
    - Opera en la retícula discreta de 36°
    - Todos los valores son Fraction (fracciones exactas)
    - Euler y RK4 funcionan en la retícula
    - El oscilador delega al módulo oscilador_helicoidal
    - La EDO básica usa e₉ = 9

Nota sobre imports:
    Se usa importlib.import_module() en lugar de `import base9.ecuaciones_diferenciales`
    porque en base9/__init__.py se importan FUNCIONES del módulo, lo que
    colisiona con el nombre del MÓDULO.
"""

from fractions import Fraction
import importlib
import inspect
import pytest

from base9.ecuaciones_diferenciales import (
    euler_helicoidal,
    runge_kutta_4_helicoidal,
    oscilador_helicoidal_edo,
    oscilador_radial_edo,
    oscilador_radial_inverso_edo,
    oscilador_angular_edo,
    ecuacion_onda_helicoidal,
    sistema_lineal_helicoidal,
    ecuacion_diferencial_basica,
    PASO_9,
    H_9,
)
from base9.constantes import PHI9, PSI9, PI9, THETA9, U9, E9
from base9.trigonometria import sin9, cos9


# ============================================================
# UTILIDADES
# ============================================================

NOMBRE_MODULO = "base9.ecuaciones_diferenciales"


def _modulo():
    return importlib.import_module(NOMBRE_MODULO)


def _source():
    return inspect.getsource(_modulo())


def _codigo_sin_comentarios():
    """Extrae el código fuente sin comentarios ni docstrings."""
    source = _source()
    lineas = []
    en_docstring_triple = False
    for linea in source.split("\n"):
        stripped = linea.strip()
        if stripped.startswith('"""') or stripped.startswith("'''"):
            if stripped.count('"""') >= 2 or stripped.count("'''") >= 2:
                continue
            en_docstring_triple = not en_docstring_triple
            continue
        if en_docstring_triple:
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

def test_paso_9_es_36():
    """El paso es u₉ = 36°."""
    assert PASO_9 == 36


def test_h_9_es_fraction():
    """H_9 es Fraction(36)."""
    assert H_9 == Fraction(36)
    assert isinstance(H_9, Fraction)


# ============================================================
# TESTS DE EULER HELICOIDAL
# ============================================================

def test_euler_devuelve_n_pasos():
    """Euler devuelve n_pasos valores."""
    f = lambda x, y: Fraction(0)  # derivada cero
    resultados = euler_helicoidal(f, y0=Fraction(1), n_pasos=9)
    assert len(resultados) == 9


def test_euler_todos_Fraction():
    """Todos los valores son Fraction."""
    f = lambda x, y: Fraction(1)
    resultados = euler_helicoidal(f, y0=Fraction(1), n_pasos=9)
    for x, y in resultados:
        assert isinstance(x, Fraction)
        assert isinstance(y, Fraction)


def test_euler_derivada_cero():
    """Con dy/dx = 0, y permanece constante."""
    f = lambda x, y: Fraction(0)
    resultados = euler_helicoidal(f, y0=Fraction(5), n_pasos=9)
    for x, y in resultados:
        assert y == Fraction(5)


def test_euler_angulos_en_reticula():
    """Los ángulos son múltiplos de 36°."""
    f = lambda x, y: Fraction(1)
    resultados = euler_helicoidal(f, y0=Fraction(0), n_pasos=9)
    for x, y in resultados:
        assert x % U9 == 0


def test_euler_derivada_constante():
    """Con dy/dx = 1, y crece según el factor helicoidal."""
    f = lambda x, y: Fraction(1)
    resultados = euler_helicoidal(f, y0=Fraction(0), n_pasos=9)
    # En k=0, x=0, factor = φ₉^0 = 1, h = 36
    # y(0) = 0, y(36) = 0 + 36·1·1 = 36
    _, y_0 = resultados[0]
    _, y_1 = resultados[1]
    assert y_0 == Fraction(0)
    assert y_1 == Fraction(36)


# ============================================================
# TESTS DE RUNGE-KUTTA 4 HELICOIDAL
# ============================================================

def test_rk4_devuelve_n_pasos():
    """RK4 devuelve n_pasos valores."""
    f = lambda x, y: Fraction(0)
    resultados = runge_kutta_4_helicoidal(f, y0=Fraction(1), n_pasos=9)
    assert len(resultados) == 9


def test_rk4_todos_Fraction():
    """Todos los valores son Fraction."""
    f = lambda x, y: Fraction(1)
    resultados = runge_kutta_4_helicoidal(f, y0=Fraction(1), n_pasos=9)
    for x, y in resultados:
        assert isinstance(x, Fraction)
        assert isinstance(y, Fraction)


def test_rk4_derivada_cero():
    """Con dy/dx = 0, y permanece constante."""
    f = lambda x, y: Fraction(0)
    resultados = runge_kutta_4_helicoidal(f, y0=Fraction(5), n_pasos=9)
    for x, y in resultados:
        assert y == Fraction(5)


def test_rk4_angulos_en_reticula():
    """Los ángulos son múltiplos de 36°."""
    f = lambda x, y: Fraction(1)
    resultados = runge_kutta_4_helicoidal(f, y0=Fraction(0), n_pasos=9)
    for x, y in resultados:
        assert x % U9 == 0


# ============================================================
# TESTS DEL OSCILADOR HELICOIDAL (delega al módulo)
# ============================================================

def test_oscilador_edo_devuelve_n_pasos():
    """El oscilador devuelve n_pasos valores."""
    resultados = oscilador_helicoidal_edo(r0=1, n_pasos=9)
    assert len(resultados) == 9


def test_oscilador_edo_estructura():
    """Cada resultado tiene (θ, r, x, y)."""
    resultados = oscilador_helicoidal_edo(r0=1, n_pasos=9)
    for item in resultados:
        assert len(item) == 4
        theta, r, x, y = item
        assert isinstance(theta, (int, Fraction))
        assert isinstance(r, Fraction)
        assert isinstance(x, Fraction)
        assert isinstance(y, Fraction)


def test_oscilador_edo_crece():
    """El radio crece con θ."""
    resultados = oscilador_helicoidal_edo(r0=1, n_pasos=9)
    r_0 = resultados[0][1]
    r_36 = resultados[1][1]
    assert r_36 > r_0
    assert r_36 == PHI9


def test_oscilador_radial_edo():
    """La componente radial delega correctamente."""
    resultados = oscilador_radial_edo(r0=1, n_pasos=9)
    assert len(resultados) == 9
    for theta, r in resultados:
        assert isinstance(r, Fraction)


def test_oscilador_radial_inverso_edo():
    """La componente radial inversa delega correctamente."""
    resultados = oscilador_radial_inverso_edo(r0=1, n_pasos=9)
    assert len(resultados) == 9
    # r(36) = ψ₉ = 3/16
    _, r_36 = resultados[1]
    assert r_36 == PSI9


def test_oscilador_angular_edo():
    """La componente angular delega correctamente."""
    resultados = oscilador_angular_edo(n_pasos=9)
    assert len(resultados) == 9
    # En θ=0: x = cos₉(0) = 8/9, y = sin₉(0) = 0
    theta_0, x_0, y_0 = resultados[0]
    assert x_0 == Fraction(8, 9)
    assert y_0 == Fraction(0)


# ============================================================
# TESTS DE ECUACIÓN DE ONDA
# ============================================================

def test_onda_devuelve_n_pasos():
    """La ecuación de onda devuelve n_pasos valores."""
    resultados = ecuacion_onda_helicoidal(
        A=Fraction(1), k=Fraction(1), omega=Fraction(1), n_pasos=9
    )
    assert len(resultados) == 9


def test_onda_estructura():
    """Cada resultado tiene (θ, t, ψ)."""
    resultados = ecuacion_onda_helicoidal(
        A=Fraction(1), k=Fraction(1), omega=Fraction(1), n_pasos=9
    )
    for item in resultados:
        assert len(item) == 3
        theta, t, psi = item
        assert isinstance(theta, Fraction)
        assert isinstance(t, Fraction)
        assert isinstance(psi, Fraction)


def test_onda_amplitud_cero():
    """Con A=0, ψ=0."""
    resultados = ecuacion_onda_helicoidal(
        A=Fraction(0), k=Fraction(1), omega=Fraction(1), n_pasos=9
    )
    for theta, t, psi in resultados:
        assert psi == Fraction(0)


# ============================================================
# TESTS DE SISTEMA LINEAL
# ============================================================

def test_sistema_lineal_devuelve_n_pasos():
    """El sistema lineal devuelve n_pasos valores."""
    A_mat = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)]]
    y0 = [Fraction(1), Fraction(1)]
    resultados = sistema_lineal_helicoidal(A_mat, y0, n_pasos=9)
    assert len(resultados) == 9


def test_sistema_lineal_y0():
    """y(0) = y0."""
    A_mat = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)]]
    y0 = [Fraction(3), Fraction(5)]
    resultados = sistema_lineal_helicoidal(A_mat, y0, n_pasos=9)
    _, y_0 = resultados[0]
    assert y_0 == [Fraction(3), Fraction(5)]


def test_sistema_lineal_todos_Fraction():
    """Todos los valores son Fraction."""
    A_mat = [[Fraction(1), Fraction(1)], [Fraction(0), Fraction(1)]]
    y0 = [Fraction(1), Fraction(1)]
    resultados = sistema_lineal_helicoidal(A_mat, y0, n_pasos=9)
    for theta, y in resultados:
        assert isinstance(theta, Fraction)
        for v in y:
            assert isinstance(v, Fraction)


# ============================================================
# TESTS DE EDO BÁSICA
# ============================================================

def test_edo_basica_devuelve_n_pasos():
    """La EDO básica devuelve n_pasos valores."""
    resultados = ecuacion_diferencial_basica(y0=Fraction(1), n_pasos=9)
    assert len(resultados) == 9


def test_edo_basica_y0():
    """y(0) = y0."""
    resultados = ecuacion_diferencial_basica(y0=Fraction(7), n_pasos=9)
    _, y_0 = resultados[0]
    assert y_0 == Fraction(7)


def test_edo_basica_todos_Fraction():
    """Todos los valores son Fraction."""
    resultados = ecuacion_diferencial_basica(y0=Fraction(1), n_pasos=9)
    for theta, y in resultados:
        assert isinstance(theta, Fraction)
        assert isinstance(y, Fraction)


def test_edo_basica_crece():
    """y = y₀ · 9^(θ/9) crece con θ (porque 9 > 1)."""
    resultados = ecuacion_diferencial_basica(y0=Fraction(1), n_pasos=9)
    y_0 = resultados[0][1]
    y_36 = resultados[1][1]
    # y(36) = 9^4 = 6561
    assert y_36 > y_0
    assert y_36 == Fraction(9) ** 4


# ============================================================
# TESTS DE COHERENCIA CON EL CANON
# ============================================================

def test_no_usa_np_sin():
    """El código (sin comentarios) no usa np.sin ni np.cos."""
    codigo = _codigo_sin_comentarios()
    assert "np.sin(" not in codigo
    assert "np.cos(" not in codigo
    assert "math.sin(" not in codigo
    assert "math.cos(" not in codigo


def test_no_usa_np_linspace():
    """El código (sin comentarios) no usa np.linspace."""
    codigo = _codigo_sin_comentarios()
    assert "np.linspace(" not in codigo
    assert "linspace(" not in codigo


def test_no_usa_360():
    """El código (sin comentarios) no usa 360°."""
    codigo = _codigo_sin_comentarios()
    assert "360" not in codigo


def test_no_usa_pi_euclidiano():
    """El código (sin comentarios) no usa π euclidiano."""
    codigo = _codigo_sin_comentarios()
    assert "3.14" not in codigo
    assert "3.14159" not in codigo


def test_no_usa_90():
    """El código (sin comentarios) no usa 90° (euclidiano)."""
    codigo = _codigo_sin_comentarios()
    # Buscar "90" pero no "190", "290", etc.
    for linea in codigo.split("\n"):
        if "90" in linea:
            # Verificar que no sea parte de otro número
            import re
            matches = re.findall(r'\b90\b', linea)
            assert len(matches) == 0, f"Encontrado 90 en: {linea}"


def test_usa_phi9():
    """El módulo debe usar φ₉."""
    source = _source()
    assert "PHI9" in source


def test_usa_sin9_cos9():
    """El módulo debe usar sin₉ y cos₉."""
    source = _source()
    assert "sin9" in source
    assert "cos9" in source


def test_no_importa_numpy():
    """El módulo NO debe importar numpy."""
    codigo = _codigo_sin_comentarios()
    assert "import numpy" not in codigo
    assert "import np" not in codigo


def test_no_usa_float():
    """El módulo NO debe usar float() en sus funciones core."""
    codigo = _codigo_sin_comentarios()
    # Buscar float( que no sea parte de un comentario
    # (permitimos float en imports si los hubiera, pero no debería)
    lineas_con_float = [
        l for l in codigo.split("\n")
        if "float(" in l
    ]
    assert len(lineas_con_float) == 0, \
        f"Encontrado float() en: {lineas_con_float}"