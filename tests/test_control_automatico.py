"""
Tests de Control Automático Helicoidal Base 9.

Verifica que:
    - Todos los valores son Fraction
    - No usa math.exp, cmath, np.array, np.linalg, float(PHI9), float(E9_CTRL)
    - La respuesta al escalón usa retícula de 36°
"""

from fractions import Fraction
import importlib
import inspect
import pytest

from base9.control_automatico import (
    E9_CTRL, T_ESTAB_9, TOL_9_CTRL,
    transformada_laplace,
    laplace_escalon, laplace_exponencial,
    laplace_seno, laplace_coseno, laplace_retardo,
    SistemaControl,
    sistema_primer_orden, sistema_segundo_orden,
    sistema_integrador, sistema_retardo,
    frecuencia_natural_9,
    PID,
    criterio_routh_hurwitz, margen_ganancia,
    estabilidad_helicoidal,
    respuesta_escalon, tiempo_establecimiento,
    sobreimpulso, error_estado_estacionario,
    constantes_control,
)
from base9.constantes import PHI9, PI9


NOMBRE_MODULO = "base9.control_automatico"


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

def test_E9_CTRL():
    assert E9_CTRL == Fraction(9)


def test_T_ESTAB_9():
    assert T_ESTAB_9 == Fraction(2, 100)


def test_TOL_9_CTRL():
    assert TOL_9_CTRL == Fraction(1, 1000)


# ============================================================
# TESTS DE LAPLACE
# ============================================================

def test_laplace_escalon():
    """L{1} = 1/s."""
    L = laplace_escalon(2)
    assert L == Fraction(1, 2)


def test_laplace_exponencial():
    """L{e^(-at)} = 1/(s + a)."""
    L = laplace_exponencial(2, 3)
    assert L == Fraction(1, 5)


def test_laplace_seno():
    """L{sin(ωt)} = ω/(s² + ω²)."""
    L = laplace_seno(3, 4)
    # 4/(9 + 16) = 4/25
    assert L == Fraction(4, 25)


def test_laplace_coseno():
    """L{cos(ωt)} = s/(s² + ω²)."""
    L = laplace_coseno(3, 4)
    # 3/(9 + 16) = 3/25
    assert L == Fraction(3, 25)


def test_laplace_retardo():
    """L{f(t-τ)} = 9^(-τs/9)."""
    # -τ·s/9 = -1 → 1/9
    L = laplace_retardo(1, 9)
    assert L == Fraction(1, 9)


def test_laplace_retardo_error():
    """Si -τ·s/9 no es entero, falla."""
    with pytest.raises(ValueError):
        laplace_retardo(1, 1)


def test_transformada_laplace():
    """Transformada discreta."""
    f = lambda t: Fraction(1)
    F = transformada_laplace(f, 0, n_pasos=1)
    # f(0) · 9^0 · 36 = 36
    assert F == Fraction(36)


# ============================================================
# TESTS DE SISTEMAS
# ============================================================

def test_sistema_primer_orden():
    """G(s) = K/(τs+1)."""
    G = sistema_primer_orden(2, 3)
    # G(0) = 2/1 = 2
    assert G.ganancia_dc() == Fraction(2)


def test_sistema_segundo_orden():
    """G(s) = Kωn²/(s²+2ζωn·s+ωn²)."""
    G = sistema_segundo_orden(1, 2, 1)
    # G(0) = 1·4/4 = 1
    assert G.ganancia_dc() == Fraction(1)


def test_sistema_integrador():
    """G(s) = K/s."""
    G = sistema_integrador(2)
    # Polo en 0, ganancia DC = None
    assert G.ganancia_dc() is None


def test_sistema_control_evaluar():
    """Evaluación de G(s)."""
    G = sistema_primer_orden(2, 3)
    # G(1) = 2/(3·1 + 1) = 2/4 = 1/2
    assert G.evaluar(1) == Fraction(1, 2)


def test_sistema_polos_reales_primer_orden():
    """Polos de G(s) = K/(τs+1)."""
    G = sistema_primer_orden(2, 3)
    # τs + 1 = 0 → s = -1/3
    polos = G.polos_reales()
    assert polos == [Fraction(-1, 3)]


def test_sistema_polos_reales_segundo_orden():
    """Polos de G(s) = Kωn²/(s²+2ζωn·s+ωn²)."""
    G = sistema_segundo_orden(1, 2, 1)
    # s² + 4s + 4 = 0 → s = -2 (doble)
    polos = G.polos_reales()
    assert polos == [Fraction(-2), Fraction(-2)]


def test_frecuencia_natural_9():
    """ω₉ = 2π₉·ω_n."""
    w = frecuencia_natural_9(1)
    assert w == 2 * PI9


# ============================================================
# TESTS DE PID
# ============================================================

def test_PID_calcular():
    """PID calcula la salida."""
    pid = PID(Kp=1, Ki=0, Kd=0)
    salida = pid.calcular(1, 0, 36)
    # error=1, integral=36, factor=φ₉^1=16/9
    # salida = 1·16/9 = 16/9
    assert salida == Fraction(16, 9)


def test_PID_reset():
    """PID se reinicia."""
    pid = PID(Kp=1, Ki=1, Kd=0)
    pid.calcular(1, 0, 36)
    pid.reset()
    assert pid.integral == Fraction(0)
    assert pid.error_anterior == Fraction(0)


# ============================================================
# TESTS DE ESTABILIDAD
# ============================================================

def test_routh_hurwitz_grado_0():
    """Sistema de grado 0 es estable."""
    assert criterio_routh_hurwitz([1]) is True


def test_routh_hurwitz_grado_1_estable():
    """a·s + b con a, b > 0 es estable."""
    assert criterio_routh_hurwitz([1, 1]) is True


def test_routh_hurwitz_grado_1_inestable():
    """a·s + b con a > 0, b < 0 es inestable."""
    assert criterio_routh_hurwitz([1, -1]) is False


def test_routh_hurwitz_grado_2_estable():
    """a·s² + b·s + c con a, b, c > 0 es estable."""
    assert criterio_routh_hurwitz([1, 2, 3]) is True


def test_routh_hurwitz_grado_2_inestable():
    """Con b < 0 es inestable."""
    assert criterio_routh_hurwitz([1, -2, 3]) is False


def test_estabilidad_helicoidal_primer_orden():
    """Sistema de primer orden estable."""
    G = sistema_primer_orden(1, 1)
    assert estabilidad_helicoidal(G) is True


def test_estabilidad_helicoidal_integrador():
    """Integrador: polo en 0, no estricta estabilidad."""
    G = sistema_integrador(1)
    # polo en 0 → no es estrictamente estable
    assert estabilidad_helicoidal(G) is False


def test_margen_ganancia():
    """Margen de ganancia."""
    G = sistema_primer_orden(2, 1)
    mg = margen_ganancia(G)
    # G(0) = 2, margen = 1/2
    assert mg == Fraction(1, 2)


# ============================================================
# TESTS DE RESPUESTA
# ============================================================

def test_respuesta_escalon():
    """Respuesta al escalón devuelve n_pasos valores."""
    G = sistema_primer_orden(1, 1)
    r = respuesta_escalon(G)
    assert len(r) == 9


def test_respuesta_escalon_fraction():
    """Todos los valores son Fraction."""
    G = sistema_primer_orden(1, 1)
    for t, y in respuesta_escalon(G):
        assert isinstance(t, Fraction)
        assert isinstance(y, Fraction)


def test_tiempo_establecimiento():
    """Tiempo de establecimiento."""
    G = sistema_primer_orden(1, 1)
    r = respuesta_escalon(G)
    t_lista = [t for t, y in r]
    y_lista = [y for t, y in r]
    t_est = tiempo_establecimiento(y_lista, t_lista)
    assert isinstance(t_est, (int, Fraction))


def test_sobreimpulso():
    """Sobreimpulso."""
    y_lista = [Fraction(0), Fraction(1, 2), Fraction(1), Fraction(1)]
    s = sobreimpulso(y_lista)
    assert s == Fraction(0)


def test_error_estado_estacionario():
    """Error en estado estacionario."""
    y_lista = [Fraction(1, 2), Fraction(1)]
    t_lista = [0, 36]
    e = error_estado_estacionario(y_lista, t_lista)
    assert e == Fraction(0)


# ============================================================
# TESTS DE CONSTANTES
# ============================================================

def test_constantes_control():
    c = constantes_control()
    assert c["E9_CTRL"]["valor"] == "9"
    assert c["PHI9"]["valor"] == "16/9"


# ============================================================
# TESTS DE COHERENCIA CON EL CANON
# ============================================================

def test_no_usa_math_exp():
    codigo = _codigo_sin_comentarios()
    assert "math.exp(" not in codigo


def test_no_usa_math_sqrt():
    codigo = _codigo_sin_comentarios()
    assert "math.sqrt(" not in codigo


def test_no_usa_cmath():
    codigo = _codigo_sin_comentarios()
    assert "import cmath" not in codigo
    assert "cmath." not in codigo


def test_no_usa_np_array():
    codigo = _codigo_sin_comentarios()
    assert "np.array(" not in codigo


def test_no_usa_np_linspace():
    codigo = _codigo_sin_comentarios()
    assert "np.linspace(" not in codigo


def test_no_usa_np_linalg():
    codigo = _codigo_sin_comentarios()
    assert "np.linalg" not in codigo


def test_no_usa_float_phi9():
    codigo = _codigo_sin_comentarios()
    assert "float(PHI9)" not in codigo


def test_no_usa_float_e9():
    codigo = _codigo_sin_comentarios()
    assert "float(E9_CTRL)" not in codigo


def test_no_usa_360():
    codigo = _codigo_sin_comentarios()
    assert "360" not in codigo


def test_no_usa_pi_euclidiano():
    codigo = _codigo_sin_comentarios()
    assert "3.14" not in codigo


def test_usa_fraction():
    source = _source()
    assert "Fraction" in source


def test_usa_factor_radial():
    source = _source()
    assert "factor_radial" in source


def test_todos_los_valores_son_fraction():
    """Verifica que varias funciones devuelven Fraction."""
    assert isinstance(laplace_escalon(2), Fraction)
    assert isinstance(laplace_exponencial(2, 3), Fraction)
    assert isinstance(frecuencia_natural_9(1), Fraction)
    G = sistema_primer_orden(1, 1)
    assert isinstance(G.ganancia_dc(), Fraction)
    assert isinstance(G.evaluar(1), Fraction)