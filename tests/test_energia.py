"""
Tests de Energía Helicoidal Base 9.

Verifica que:
    - Todos los valores son Fraction
    - No usa math.radians, math.asin, math.sin, math.cos
    - No usa float(C_9), float(PHI9), float('inf')
"""

from fractions import Fraction
import importlib
import inspect
import pytest

from base9.energia import (
    C_9, G_9, FACTOR_EMISION_9, EFICIENCIA_SOLAR_9,
    CP_9, EFICIENCIA_HIDRO_9,
    potencia_solar, energia_solar_diaria,
    angulo_solar_reticula, irradiancia_cuadrado,
    potencia_eolica, limite_betz,
    velocidad_optima, energia_eolica_anual,
    potencia_hidro, energia_potencial_agua,
    energia_mareomotriz, energia_geotermica,
    energia_fision, energia_fusion, energia_enlace_nuclear,
    energia_bateria, energia_cinetica_volante,
    energia_potencial_gravitatoria, energia_compresion_aire_cuadrado,
    consumo_energetico, eficiencia_energetica,
    ahorro_energetico, huella_carbono, retorno_energetico,
    constantes_energia,
)
from base9.constantes import PHI9, PI9, U9


NOMBRE_MODULO = "base9.energia"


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
    assert G_9 == Fraction(81, 10)


def test_FACTOR_EMISION_9():
    assert FACTOR_EMISION_9 == Fraction(5, 10)


def test_EFICIENCIA_SOLAR_9():
    assert EFICIENCIA_SOLAR_9 == Fraction(2, 10)


def test_CP_9():
    assert CP_9 == Fraction(4, 10)


def test_EFICIENCIA_HIDRO_9():
    assert EFICIENCIA_HIDRO_9 == Fraction(9, 10)


# ============================================================
# TESTS SOLARES
# ============================================================

def test_potencia_solar():
    """P = I·A·η."""
    P = potencia_solar(100, 1)
    # 100·1·(2/10) = 20
    assert P == Fraction(20)


def test_energia_solar_diaria():
    """E = P·h."""
    E = energia_solar_diaria(10, 5)
    assert E == Fraction(50)


def test_angulo_solar_reticula():
    """Ángulo solar en retícula."""
    ang = angulo_solar_reticula(36, 36, 36)
    assert isinstance(ang, Fraction)


def test_angulo_solar_error():
    """Con ángulos no múltiplos de 36, falla."""
    with pytest.raises(ValueError):
        angulo_solar_reticula(10, 36, 36)


def test_irradiancia_cuadrado():
    """I² = I₀²·φ₉^(2k)."""
    I2 = irradiancia_cuadrado(10, k=0)
    assert I2 == Fraction(100)


# ============================================================
# TESTS EÓLICOS
# ============================================================

def test_potencia_eolica():
    """P = 0.5·ρ·A·v³·Cp."""
    P = potencia_eolica(1, 1, 2)
    # 0.5·1·1·8·(4/10) = 1.6
    assert P == Fraction(16, 10)


def test_limite_betz():
    """Límite de Betz: 16/27."""
    assert limite_betz() == Fraction(16, 27)


def test_velocidad_optima():
    """v_opt = (2/3)·v."""
    v_opt = velocidad_optima(9)
    assert v_opt == Fraction(6)


def test_energia_eolica_anual():
    """E = P·h·FC."""
    E = energia_eolica_anual(10)
    # 10 · 8760 · (3/10)
    assert E == Fraction(10) * Fraction(8760) * Fraction(3, 10)


# ============================================================
# TESTS HIDROELÉCTRICOS
# ============================================================

def test_potencia_hidro():
    """P = ρ·g·Q·h·η."""
    P = potencia_hidro(1, 1, 1, 1)
    # 1·1·1·1·(9/10)
    assert P == Fraction(9, 10)


def test_energia_potencial_agua():
    """E = m·g·h."""
    E = energia_potencial_agua(1, 1, 1)
    assert E == Fraction(1)


# ============================================================
# TESTS MAREOMOTRIZ Y GEOTÉRMICA
# ============================================================

def test_energia_mareomotriz():
    """E = 0.5·ρ·A·g·h²."""
    E = energia_mareomotriz(1, 1, 2)
    # 0.5·1·1·(81/10)·4 = 16.2
    assert E == Fraction(1, 2) * G_9 * 4


def test_energia_geotermica():
    """E = m·Cp·ΔT."""
    E = energia_geotermica(1, 2, 3)
    assert E == Fraction(6)


# ============================================================
# TESTS NUCLEARES
# ============================================================

def test_energia_fision():
    """E = m·c₉²."""
    E = energia_fision(1)
    assert E == Fraction(81)


def test_energia_fusion():
    """E = m·c₉²."""
    E = energia_fusion(2)
    assert E == Fraction(162)


def test_energia_enlace_nuclear():
    """E = Δm·c₉²."""
    E = energia_enlace_nuclear(Fraction(1, 10))
    # (1/10)·81 = 81/10
    assert E == Fraction(81, 10)


# ============================================================
# TESTS ALMACENAMIENTO
# ============================================================

def test_energia_bateria():
    """E = C·V."""
    E = energia_bateria(10, 12)
    assert E == Fraction(120)


def test_energia_cinetica_volante():
    """E = 0.5·I·ω²."""
    E = energia_cinetica_volante(2, 3)
    # 0.5·2·9 = 9
    assert E == Fraction(9)


def test_energia_potencial_gravitatoria():
    """E = m·g·h."""
    E = energia_potencial_gravitatoria(1, 1, 1)
    assert E == Fraction(1)


def test_energia_compresion_aire_cuadrado():
    """E² = (ΔP·V)²·φ₉^(2k)."""
    E2 = energia_compresion_aire_cuadrado(1, 1, 2, k=0)
    # (1)² = 1
    assert E2 == Fraction(1)


# ============================================================
# TESTS CONSUMO
# ============================================================

def test_consumo_energetico():
    """E = P·t."""
    E = consumo_energetico(10, 5)
    assert E == Fraction(50)


def test_eficiencia_energetica():
    """η = E_util/E_total."""
    eta = eficiencia_energetica(3, 4)
    assert eta == Fraction(3, 4)


def test_ahorro_energetico():
    """Ahorro = (E_antes - E_despues)/E_antes."""
    a = ahorro_energetico(10, 8)
    # (10-8)/10 = 2/10
    assert a == Fraction(2, 10)


def test_huella_carbono():
    """CO₂ = E·factor."""
    co2 = huella_carbono(10)
    # 10·(5/10) = 5
    assert co2 == Fraction(5)


def test_retorno_energetico():
    """EROI = E_producida/E_invertida."""
    eroi = retorno_energetico(10, 2)
    assert eroi == Fraction(5)


def test_retorno_energetico_none():
    """Si E_invertida = 0, devuelve None."""
    eroi = retorno_energetico(10, 0)
    assert eroi is None


# ============================================================
# TESTS DE CONSTANTES
# ============================================================

def test_constantes_energia():
    c = constantes_energia()
    assert c["C_9"]["valor"] == "9"
    assert c["PHI9"]["valor"] == "16/9"


# ============================================================
# TESTS DE COHERENCIA CON EL CANON
# ============================================================

def test_no_usa_math_radians():
    codigo = _codigo_sin_comentarios()
    assert "math.radians(" not in codigo


def test_no_usa_math_asin():
    codigo = _codigo_sin_comentarios()
    assert "math.asin(" not in codigo


def test_no_usa_math_sin_cos():
    codigo = _codigo_sin_comentarios()
    assert "math.sin(" not in codigo
    assert "math.cos(" not in codigo


def test_no_usa_math_sqrt():
    codigo = _codigo_sin_comentarios()
    assert "math.sqrt(" not in codigo


def test_no_usa_np():
    codigo = _codigo_sin_comentarios()
    assert "np." not in codigo


def test_no_usa_float_c9():
    codigo = _codigo_sin_comentarios()
    assert "float(C_9)" not in codigo


def test_no_usa_float_phi9():
    codigo = _codigo_sin_comentarios()
    assert "float(PHI9)" not in codigo


def test_no_usa_float_inf():
    codigo = _codigo_sin_comentarios()
    assert "float('inf')" not in codigo
    assert 'float("inf")' not in codigo


def test_no_usa_360():
    codigo = _codigo_sin_comentarios()
    assert "360" not in codigo


def test_no_usa_pi_euclidiano():
    codigo = _codigo_sin_comentarios()
    assert "3.14" not in codigo


def test_usa_fraction():
    source = _source()
    assert "Fraction" in source


def test_usa_sin9_cos9():
    source = _source()
    assert "sin9" in source
    assert "cos9" in source


def test_todos_los_valores_son_fraction():
    """Verifica que varias funciones devuelven Fraction."""
    assert isinstance(potencia_solar(100, 1), Fraction)
    assert isinstance(potencia_eolica(1, 1, 2), Fraction)
    assert isinstance(energia_fision(1), Fraction)
    assert isinstance(energia_bateria(10, 12), Fraction)
    assert isinstance(consumo_energetico(10, 5), Fraction)
    assert isinstance(huella_carbono(10), Fraction)