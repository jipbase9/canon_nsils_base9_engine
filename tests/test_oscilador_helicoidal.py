"""
Tests del oscilador helicoidal Base 9.

Verifica que:
    - NO usa constantes euclidianas (np.sin, np.cos, np.linspace, 360, π)
    - Solo usa la retícula angular de 36°
    - Usa φ₉ y ψ₉ para la componente radial
    - Usa sin₉ y cos₉ para la componente angular
    - Los valores son fracciones exactas (Fraction)
    - Cinemática: velocidad y aceleración radial
    - Dinámica: momento angular, energías

Nota sobre imports:
    Se usa importlib.import_module() en lugar de `import base9.oscilador_helicoidal`
    porque en base9/__init__.py se importa la FUNCIÓN oscilador_helicoidal,
    lo que colisiona con el nombre del MÓDULO oscilador_helicoidal.
"""

from fractions import Fraction
import importlib
import inspect
import pytest

from base9.oscilador_helicoidal import (
    oscilador_radial,
    oscilador_radial_inverso,
    oscilador_angular,
    oscilador_helicoidal,
    velocidad_radial,
    aceleracion_radial,
    momento_angular,
    energia_cinetica_helicoidal,
    energia_radial,
    energia_total_helicoidal,
    periodo_helicoidal,
    frecuencia_helicoidal,
    PERIODO_ANGULAR_9,
    PASO_ANGULAR_9,
    N_PASOS_POR_CICLO,
    OMEGA_9,
)
from base9.constantes import PHI9, PSI9, DELTA9, T9, THETA9, U9, PI9
from base9.trigonometria import sin9, cos9


# ============================================================
# UTILIDADES
# ============================================================

NOMBRE_MODULO = "base9.oscilador_helicoidal"


def _modulo():
    """Importa el módulo (no la función) usando importlib."""
    return importlib.import_module(NOMBRE_MODULO)


def _source():
    """Código fuente completo del módulo."""
    return inspect.getsource(_modulo())


def _codigo_sin_comentarios():
    """
    Extrae el código fuente del módulo sin comentarios ni docstrings.

    Evita falsos positivos cuando el docstring menciona algo
    (por ejemplo "NO usa np.sin") pero el código no lo usa.
    """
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

def test_periodo_es_324():
    """El período angular es 324°."""
    assert PERIODO_ANGULAR_9 == 324


def test_paso_es_36():
    """El paso angular es 36° = u₉."""
    assert PASO_ANGULAR_9 == 36


def test_9_pasos_por_ciclo():
    """Hay 9 pasos por ciclo."""
    assert N_PASOS_POR_CICLO == 9


def test_periodo_helicoidal_324():
    """La función periodo_helicoidal devuelve 324."""
    assert periodo_helicoidal() == 324


def test_frecuencia_helicoidal():
    """La frecuencia es 1/324."""
    assert frecuencia_helicoidal() == Fraction(1, 324)


def test_omega9_es_2():
    """ω₉ = 2."""
    assert OMEGA_9 == Fraction(2)


# ============================================================
# TESTS DEL OSCILADOR RADIAL
# ============================================================

def test_oscilador_radial_valores():
    """El oscilador radial produce 9 valores por ciclo."""
    resultados = oscilador_radial(1, 9)
    assert len(resultados) == 9
    theta_0, r_0 = resultados[0]
    assert theta_0 == 0
    assert r_0 == Fraction(1)


def test_oscilador_radial_crece():
    """El radio crece con θ: r(36) = φ₉ = 16/9."""
    resultados = oscilador_radial(1, 9)
    theta_36, r_36 = resultados[1]
    assert theta_36 == 36
    assert r_36 == PHI9


def test_oscilador_radial_valores_exactos():
    """Los valores son fracciones exactas (Fraction)."""
    resultados = oscilador_radial(1, 9)
    for theta, r in resultados:
        assert isinstance(r, Fraction)


def test_oscilador_radial_en_72():
    """r(72) = φ₉² = π₉ = 256/81."""
    resultados = oscilador_radial(1, 9)
    theta_72, r_72 = resultados[2]
    assert theta_72 == 72
    assert r_72 == PHI9 ** 2
    assert r_72 == PI9


def test_oscilador_radial_inverso_decrece():
    """El oscilador inverso decrece con θ: r(36) = ψ₉ = 3/16."""
    resultados = oscilador_radial_inverso(1, 9)
    theta_36, r_36 = resultados[1]
    assert r_36 == PSI9
    assert r_36 < Fraction(1)


def test_oscilador_radial_inverso_valores_exactos():
    """El oscilador inverso también produce fracciones exactas."""
    resultados = oscilador_radial_inverso(1, 9)
    for theta, r in resultados:
        assert isinstance(r, Fraction)


# ============================================================
# TESTS DEL OSCILADOR ANGULAR
# ============================================================

def test_oscilador_angular_valores():
    """El oscilador angular produce 9 valores por ciclo."""
    resultados = oscilador_angular(9)
    assert len(resultados) == 9


def test_oscilador_angular_en_cero():
    """En θ=0: cos₉(0)=8/9, sin₉(0)=0."""
    resultados = oscilador_angular(9)
    theta_0, x_0, y_0 = resultados[0]
    assert theta_0 == 0
    assert x_0 == Fraction(8, 9)
    assert y_0 == Fraction(0)


def test_oscilador_angular_en_36():
    """En θ=36: cos₉(36)=8/9, sin₉(36)=4/9."""
    resultados = oscilador_angular(9)
    theta_36, x_36, y_36 = resultados[1]
    assert theta_36 == 36
    assert x_36 == Fraction(8, 9)
    assert y_36 == Fraction(4, 9)


def test_oscilador_angular_en_72():
    """En θ=72: cos₉(72)=4/9, sin₉(72)=8/9."""
    resultados = oscilador_angular(9)
    theta_72, x_72, y_72 = resultados[2]
    assert theta_72 == 72
    assert x_72 == Fraction(4, 9)
    assert y_72 == Fraction(8, 9)


def test_oscilador_angular_usa_sin9_cos9():
    """Verifica que el oscilador angular usa sin₉ y cos₉."""
    resultados = oscilador_angular(9)
    for theta, x, y in resultados:
        assert x == cos9(theta)
        assert y == sin9(theta)


# ============================================================
# TESTS DEL OSCILADOR HELICOIDAL COMPLETO
# ============================================================

def test_oscilador_helicoidal_valores():
    """El oscilador helicoidal produce 9 valores por ciclo."""
    resultados = oscilador_helicoidal(1, 9)
    assert len(resultados) == 9


def test_oscilador_helicoidal_r0_igual_1():
    """Con r0=1, el primer radio es 1, x=cos₉(0), y=sin₉(0)."""
    resultados = oscilador_helicoidal(1, 9)
    theta_0, r_0, x_0, y_0 = resultados[0]
    assert r_0 == Fraction(1)
    assert x_0 == cos9(0)
    assert y_0 == sin9(0)


def test_oscilador_helicoidal_crecimiento():
    """El radio crece con θ."""
    resultados = oscilador_helicoidal(1, 9)
    r_0 = resultados[0][1]
    r_36 = resultados[1][1]
    assert r_36 > r_0


def test_oscilador_helicoidal_coordenadas():
    """Verifica x = r·cos₉(θ), y = r·sin₉(θ)."""
    resultados = oscilador_helicoidal(1, 9)
    for theta, r, x, y in resultados:
        assert x == r * cos9(theta)
        assert y == r * sin9(theta)


def test_oscilador_helicoidal_con_r0_distinto():
    """El oscilador funciona con r0 ≠ 1."""
    resultados = oscilador_helicoidal(5, 9)
    theta_0, r_0, x_0, y_0 = resultados[0]
    assert r_0 == Fraction(5)
    assert x_0 == Fraction(5) * cos9(0)
    assert y_0 == Fraction(5) * sin9(0)


# ============================================================
# TESTS DE ENERGÍA RADIAL (energía potencial)
# ============================================================

def test_energia_radial():
    """La energía radial es r²."""
    resultados = energia_radial(1, 9)
    theta_0, E_0 = resultados[0]
    assert E_0 == Fraction(1)
    theta_36, E_36 = resultados[1]
    assert E_36 == PHI9 ** 2
    assert E_36 == PI9


def test_energia_radial_crece():
    """La energía radial crece con θ."""
    resultados = energia_radial(1, 9)
    E_0 = resultados[0][1]
    E_36 = resultados[1][1]
    assert E_36 > E_0


# ============================================================
# TESTS DE VELOCIDAD Y ACELERACIÓN
# ============================================================

def test_velocidad_radial_valores():
    """La velocidad radial devuelve n_pasos valores."""
    resultados = velocidad_radial(1, 9)
    assert len(resultados) == 9


def test_velocidad_radial_crece():
    """La velocidad radial en k=0: r(36) - r(0) = φ₉ - 1 = 7/9."""
    resultados = velocidad_radial(1, 9)
    theta_0, dr_0 = resultados[0]
    assert dr_0 == PHI9 - Fraction(1)
    assert dr_0 == Fraction(7, 9)
    assert dr_0 > 0


def test_velocidad_radial_ultimo_cero():
    """El último paso no tiene siguiente, dr=0."""
    resultados = velocidad_radial(1, 9)
    theta_ultimo, dr_ultimo = resultados[-1]
    assert dr_ultimo == Fraction(0)


def test_aceleracion_radial_valores():
    """La aceleración radial devuelve n_pasos valores."""
    resultados = aceleracion_radial(1, 9)
    assert len(resultados) == 9


def test_aceleracion_radial_en_extremos_cero():
    """Los extremos (k=0, k=n-1) tienen aceleración 0."""
    resultados = aceleracion_radial(1, 9)
    assert resultados[0][1] == Fraction(0)
    assert resultados[-1][1] == Fraction(0)


def test_aceleracion_radial_positiva():
    """
    La aceleración radial en k=1: r(72) - 2·r(36) + r(0)
    = φ₉² - 2·φ₉ + 1 = 256/81 - 32/9 + 1 = 49/81
    """
    resultados = aceleracion_radial(1, 9)
    _, d2r_1 = resultados[1]
    assert d2r_1 == Fraction(49, 81)
    assert d2r_1 > 0


# ============================================================
# TESTS DE MOMENTO ANGULAR
# ============================================================

def test_momento_angular_valores():
    """El momento angular devuelve n_pasos valores."""
    resultados = momento_angular(1, 9)
    assert len(resultados) == 9


def test_momento_angular_en_cero():
    """En θ=0: L = r² · 36 = 1 · 36 = 36."""
    resultados = momento_angular(1, 9)
    theta_0, L_0 = resultados[0]
    assert L_0 == Fraction(36)


def test_momento_angular_crece():
    """El momento angular crece con θ."""
    resultados = momento_angular(1, 9)
    L_0 = resultados[0][1]
    L_36 = resultados[1][1]
    assert L_36 > L_0


# ============================================================
# TESTS DE ENERGÍA CINÉTICA Y TOTAL
# ============================================================

def test_energia_cinetica_valores():
    """La energía cinética devuelve n_pasos valores."""
    resultados = energia_cinetica_helicoidal(1, 9)
    assert len(resultados) == 9


def test_energia_cinetica_en_cero():
    """En θ=0: E_c = (1/2)·(7/9)² = 49/162."""
    resultados = energia_cinetica_helicoidal(1, 9)
    theta_0, Ec_0 = resultados[0]
    assert Ec_0 == Fraction(1, 2) * (Fraction(7, 9) ** 2)
    assert Ec_0 == Fraction(49, 162)


def test_energia_total_valores():
    """La energía total devuelve n_pasos valores."""
    resultados = energia_total_helicoidal(1, 9)
    assert len(resultados) == 9


def test_energia_total_en_cero():
    """En θ=0: E_total = 49/162 + 1 = 211/162."""
    resultados = energia_total_helicoidal(1, 9)
    theta_0, E_total_0 = resultados[0]
    assert E_total_0 == Fraction(49, 162) + Fraction(1)
    assert E_total_0 == Fraction(211, 162)


def test_energia_total_crece():
    """La energía total crece con θ."""
    resultados = energia_total_helicoidal(1, 9)
    E_0 = resultados[0][1]
    E_36 = resultados[1][1]
    assert E_36 > E_0


# ============================================================
# TESTS DE TIPOS
# ============================================================

def test_todas_las_funciones_devuelven_Fraction():
    """Todas las funciones dinámicas devuelven Fraction."""
    for func in [
        velocidad_radial,
        aceleracion_radial,
        momento_angular,
        energia_cinetica_helicoidal,
        energia_radial,
        energia_total_helicoidal,
    ]:
        resultados = func(1, 9)
        for theta, valor in resultados:
            assert isinstance(valor, Fraction), \
                f"{func.__name__} no devuelve Fraction"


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


def test_usa_phi9():
    """El módulo debe usar φ₉."""
    source = _source()
    assert "PHI9" in source, "El módulo debe usar PHI9"


def test_usa_psi9():
    """El módulo debe usar ψ₉."""
    source = _source()
    assert "PSI9" in source, "El módulo debe usar PSI9"


def test_usa_sin9_cos9():
    """El módulo debe usar sin₉ y cos₉."""
    source = _source()
    assert "sin9" in source, "El módulo debe usar sin9"
    assert "cos9" in source, "El módulo debe usar cos9"


def test_todos_los_valores_son_Fraction():
    """Todos los valores del oscilador deben ser Fraction."""
    resultados = oscilador_helicoidal(1, 9)
    for theta, r, x, y in resultados:
        assert isinstance(r, Fraction)
        assert isinstance(x, Fraction)
        assert isinstance(y, Fraction)


def test_no_usa_floats_en_valores():
    """Los valores devueltos NO deben ser floats."""
    resultados = oscilador_helicoidal(1, 9)
    for theta, r, x, y in resultados:
        assert not isinstance(r, float)
        assert not isinstance(x, float)
        assert not isinstance(y, float)