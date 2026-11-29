"""
Tests de Relatividad Helicoidal Base 9.

Verifica que:
    - Todos los valores son Fraction
    - No usa math.sqrt, float(C_9), float(PHI9), float('inf')
    - No usa np.trace, np.ndarray
    - Las raíces se reformulan como cuadrados
"""

from fractions import Fraction
import importlib
import inspect
import pytest

from base9.relatividad import (
    C_9, G_9, HBAR_9, ALPHA_9,
    gamma_cuadrado, gamma_lorentz_helicoidal_cuadrado,
    contraccion_longitud_cuadrado, contraccion_volumen_cuadrado,
    dilatacion_tiempo_cuadrado,
    transformacion_lorentz,
    composicion_velocidades, intervalo_espaciotiempo_cuadrado,
    masa_relativista_cuadrado, momento_relativista_cuadrado,
    energia_total_cuadrado, energia_reposo,
    energia_reposo_cuadrado, energia_momento_cuadrado,
    energia_umbral,
    tiempo_propio_cuadrado, paradoja_gemelos_cuadrado,
    doppler_relativista_cuadrado,
    radio_schwarzschild, tiempo_gravitacional_cuadrado,
    curvatura_escalar_traza, velocidad_limite,
    constantes_relatividad,
)
from base9.constantes import PHI9, PI9, T9, U9, THETA9


# ============================================================
# UTILIDADES
# ============================================================

NOMBRE_MODULO = "base9.relatividad"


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

def test_C_9():
    assert C_9 == Fraction(9)


def test_G_9():
    assert G_9 == Fraction(81, 256)


def test_HBAR_9():
    assert HBAR_9 == Fraction(81, 16)


def test_ALPHA_9():
    assert ALPHA_9 == Fraction(8, 121)


# ============================================================
# TESTS DE GAMMA
# ============================================================

def test_gamma_cuadrado_v_cero():
    """Con v=0, γ² = 1."""
    assert gamma_cuadrado(0) == Fraction(1)


def test_gamma_cuadrado_v_3():
    """Con v=3, c=9: γ² = 1/(1-1/9) = 9/8."""
    assert gamma_cuadrado(3) == Fraction(9, 8)


def test_gamma_cuadrado_v_negativo():
    """Con v=-3, γ² = 9/8."""
    assert gamma_cuadrado(-3) == Fraction(9, 8)


def test_gamma_cuadrado_error():
    """Con |v| >= c, error."""
    with pytest.raises(ValueError):
        gamma_cuadrado(9)
    with pytest.raises(ValueError):
        gamma_cuadrado(10)


def test_gamma_cuadrado_fraction():
    """El resultado es Fraction."""
    g2 = gamma_cuadrado(Fraction(3, 2))
    assert isinstance(g2, Fraction)



def test_gamma_helicoidal_cuadrado():
    """γ₉² = γ² · φ₉^(2k)."""
    g2 = gamma_lorentz_helicoidal_cuadrado(3, delta_theta=36)
    esperado = Fraction(9, 8) * PHI9 ** 2
    assert g2 == esperado


# ============================================================
# TESTS DE CONTRACCIÓN Y DILATACIÓN
# ============================================================

def test_contraccion_longitud_cuadrado():
    """L² = L₀² / γ²."""
    L2 = contraccion_longitud_cuadrado(10, 3)
    # 100 / (9/8) = 800/9
    assert L2 == Fraction(800, 9)


def test_contraccion_volumen_cuadrado():
    """V² = V₀² / γ²."""
    V2 = contraccion_volumen_cuadrado(10, 3)
    assert V2 == Fraction(800, 9)


def test_dilatacion_tiempo_cuadrado():
    """t² = γ² · t₀²."""
    t2 = dilatacion_tiempo_cuadrado(2, 3)
    # (9/8) · 4 = 9/2
    assert t2 == Fraction(9, 2)


# ============================================================
# TESTS DE TRANSFORMACIONES
# ============================================================

def test_transformacion_lorentz():
    """Devuelve (x'², t'²)."""
    x2, t2 = transformacion_lorentz(1, 1, 3)
    assert isinstance(x2, Fraction)
    assert isinstance(t2, Fraction)


def test_transformacion_lorentz_reposo():
    """Con v=0: x'² = x², t'² = t²."""
    x2, t2 = transformacion_lorentz(5, 3, 0)
    assert x2 == Fraction(25)
    assert t2 == Fraction(9)


def test_composicion_velocidades():
    """u' = (u-v)/(1-uv/c²)."""
    u_prima = composicion_velocidades(3, 3, 9)
    # (3-3)/(1-9/81) = 0
    assert u_prima == Fraction(0)


def test_composicion_velocidades_no_relativista():
    """Con u=c/2, v=c/2: u' = 8c/5 / (1 + 1/4)."""
    u_prima = composicion_velocidades(Fraction(9, 2), Fraction(9, 2), 9)
    # (9/2 - 9/2) / (1 - 81/4/81) = 0
    assert u_prima == Fraction(0)


def test_intervalo_espaciotiempo():
    """ds² = c² dt² - dx²."""
    ds2 = intervalo_espaciotiempo_cuadrado(1, 1, 9)
    # 81 - 1 = 80
    assert ds2 == Fraction(80)


def test_intervalo_nulo():
    """Con dx = c·dt, ds² = 0."""
    ds2 = intervalo_espaciotiempo_cuadrado(9, 1, 9)
    # 81 · 1 - 81 = 0
    assert ds2 == Fraction(0)


# ============================================================
# TESTS DE MASA Y ENERGÍA
# ============================================================

def test_masa_relativista_cuadrado():
    """m² = γ² · m₀²."""
    m2 = masa_relativista_cuadrado(1, 3)
    assert m2 == Fraction(9, 8)


def test_momento_relativista_cuadrado():
    """p² = γ² · m₀² · v²."""
    p2 = momento_relativista_cuadrado(1, 3)
    # (9/8) · 9 = 81/8
    assert p2 == Fraction(81, 8)


def test_energia_total_cuadrado():
    """E² = γ² · m₀² · c⁴."""
    E2 = energia_total_cuadrado(1, 3)
    # (9/8) · 1 · 9⁴ = (9/8) · 6561 = 59049/8
    assert E2 == Fraction(59049, 8)


def test_energia_reposo():
    """E₀ = m₀ · c²."""
    E0 = energia_reposo(1)
    # 1 · 81 = 81
    assert E0 == Fraction(81)


def test_energia_reposo_cuadrado():
    """E₀² = m₀² · c⁴."""
    E02 = energia_reposo_cuadrado(1)
    # 1 · 6561 = 6561
    assert E02 == Fraction(6561)


def test_energia_momento_cuadrado():
    """E² = p² c² + m₀² c⁴."""
    E2 = energia_momento_cuadrado(0, 1)
    # 0 + 1 · 6561 = 6561
    assert E2 == Fraction(6561)


def test_energia_momento_cuadrado_con_p():
    """E² = p² c² + m₀² c⁴."""
    E2 = energia_momento_cuadrado(1, 1)
    # 1 · 81 + 1 · 6561 = 6642
    assert E2 == Fraction(6642)


def test_energia_umbral():
    """E_umbral = ((m1+m2)² - m0²) · c² / (2·m0)."""
    E_umbral = energia_umbral(1, 1, 1)
    # ((2)² - 1) · 81 / 2 = 3 · 81 / 2 = 243/2
    assert E_umbral == Fraction(243, 2)


# ============================================================
# TESTS DE TIEMPO PROPIO
# ============================================================

def test_tiempo_propio_cuadrado():
    """dτ² = dt² / γ²."""
    dtau2 = tiempo_propio_cuadrado(1, 3)
    # 1 / (9/8) = 8/9
    assert dtau2 == Fraction(8, 9)


def test_paradoja_gemelos_cuadrado():
    """Igual que tiempo propio."""
    dtau2 = paradoja_gemelos_cuadrado(1, 3)
    assert dtau2 == Fraction(8, 9)


# ============================================================
# TESTS DE DOPPLER
# ============================================================

def test_doppler_relativista_cuadrado_v_cero():
    """Con v=0, f² = f₀²."""
    f2 = doppler_relativista_cuadrado(1, 0)
    assert f2 == Fraction(1)


def test_doppler_relativista_cuadrado():
    """f² = f₀² · (1+β)/(1-β)."""
    f2 = doppler_relativista_cuadrado(1, Fraction(9, 2), 9)
    # β = 1/2, (1+1/2)/(1-1/2) = (3/2)/(1/2) = 3
    assert f2 == Fraction(3)


def test_doppler_error():
    """Con |v| >= c, error."""
    with pytest.raises(ValueError):
        doppler_relativista_cuadrado(1, 9)


# ============================================================
# TESTS DE GRAVEDAD
# ============================================================

def test_radio_schwarzschild():
    """r_s = 2 G M / c²."""
    rs = radio_schwarzschild(1)
    # 2 · (81/256) · 1 / 81 = 162/256/81 = 2/256 = 1/128
    assert rs == Fraction(1, 128)


def test_radio_schwarzschild_M_mayor():
    """Con M=256: r_s = 2."""
    rs = radio_schwarzschild(256)
    # 2 · (81/256) · 256 / 81 = 2
    assert rs == Fraction(2)


def test_tiempo_gravitacional_cuadrado():
    """(dt')² = dt² (1 - r_s/r)."""
    dt2 = tiempo_gravitacional_cuadrado(1, 1, 1)
    # rs = 1/128, r = 1
    # (1)² (1 - 1/128) = 127/128
    assert dt2 == Fraction(127, 128)


def test_curvatura_escalar_traza():
    """R = traza(g_inv · R_mu_nu)."""
    g_inv = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)]]
    R_mu_nu = [[Fraction(1), Fraction(2)], [Fraction(3), Fraction(4)]]
    R = curvatura_escalar_traza(R_mu_nu, g_inv)
    # traza = 1 + 4 = 5
    assert R == Fraction(5)


def test_velocidad_limite():
    """c₉ = 9."""
    assert velocidad_limite() == Fraction(9)


# ============================================================
# TESTS DE CONSTANTES
# ============================================================

def test_constantes_relatividad():
    """Diccionario con las constantes."""
    c = constantes_relatividad()
    assert c["c_9"]["valor"] == "9"
    assert c["G_9"]["valor"] == "81/256"


# ============================================================
# TESTS DE COHERENCIA CON EL CANON
# ============================================================

def test_no_usa_math_sqrt():
    codigo = _codigo_sin_comentarios()
    assert "math.sqrt(" not in codigo


def test_no_usa_math_log():
    codigo = _codigo_sin_comentarios()
    assert "math.log(" not in codigo


def test_no_usa_float_inf():
    codigo = _codigo_sin_comentarios()
    assert "float('inf')" not in codigo
    assert 'float("inf")' not in codigo


def test_no_usa_np_trace():
    codigo = _codigo_sin_comentarios()
    assert "np.trace" not in codigo


def test_no_usa_np_ndarray():
    codigo = _codigo_sin_comentarios()
    assert "np.ndarray" not in codigo


def test_no_usa_np_array():
    codigo = _codigo_sin_comentarios()
    assert "np.array(" not in codigo


def test_no_usa_float_c9():
    """No debe haber float(C_9) ni float(c)."""
    codigo = _codigo_sin_comentarios()
    assert "float(C_9)" not in codigo


def test_no_usa_float_phI9():
    codigo = _codigo_sin_comentarios()
    assert "float(PHI9)" not in codigo


def test_no_usa_360():
    codigo = _codigo_sin_comentarios()
    assert "360" not in codigo


def test_no_usa_pi_euclidiano():
    codigo = _codigo_sin_comentarios()
    assert "3.14" not in codigo


def test_usa_fraction():
    source = _source()
    assert "Fraction" in source


def test_todos_los_valores_son_fraction():
    """Verifica que varias funciones devuelven Fraction."""
    assert isinstance(gamma_cuadrado(3), Fraction)
    assert isinstance(contraccion_longitud_cuadrado(1, 3), Fraction)
    assert isinstance(dilatacion_tiempo_cuadrado(1, 3), Fraction)
    assert isinstance(composicion_velocidades(1, 1), Fraction)
    assert isinstance(intervalo_espaciotiempo_cuadrado(1, 1), Fraction)
    assert isinstance(energia_reposo(1), Fraction)
    assert isinstance(radio_schwarzschild(1), Fraction)