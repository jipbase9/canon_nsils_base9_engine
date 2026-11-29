"""
Tests de Electrónica Helicoidal Base 9.

Verifica que:
    - Todos los valores son Fraction
    - No usa math.log, math.sqrt, float(PHI9), float(PI9)
    - Las raíces se reformulan como cuadrados
"""

from fractions import Fraction
import importlib
import inspect
import pytest

from base9.electronica import (
    E9_ELEC, V_T_9, I_S_9,
    ley_ohm, potencia_electrica,
    resistencias_serie, resistencias_paralelo,
    capacitores_serie, capacitores_paralelo,
    inductores_serie, inductores_paralelo,
    divisor_voltaje, divisor_corriente,
    ley_kirchhoff_corriente, ley_kirchhoff_voltaje,
    corriente_diodo, corriente_transistor_emisor,
    corriente_base, ganancia_amplificador,
    ganancia_db_electronica, ancho_banda_ganancia,
    amplificador_inversor, amplificador_no_inversor,
    integrador_rc,
    filtro_rc_pasa_bajos, filtro_rl_pasa_altos,
    resonancia_cuadrado, factor_calidad_cuadrado,
    frecuencia_corte_9,
    impedancia_rc, impedancia_rl, impedancia_rlc,
    resonancia_lc_cuadrado,
    punto_q_transistor, transconductancia,
    rms_cuadrado, pico_desde_rms_cuadrado, factor_rizo,
    constantes_electronica,
)
from base9.constantes import PHI9, PI9


NOMBRE_MODULO = "base9.electronica"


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

def test_E9_ELEC():
    assert E9_ELEC == Fraction(9)


def test_V_T_9():
    assert V_T_9 == Fraction(26, 1000)


def test_I_S_9():
    assert I_S_9 == Fraction(1, 10**12)


# ============================================================
# TESTS DE CIRCUITOS
# ============================================================

def test_ley_ohm_V():
    """V = I·R."""
    V = ley_ohm(I=2, R=3)
    assert V == Fraction(6)


def test_ley_ohm_I():
    """I = V/R."""
    I = ley_ohm(V=6, R=3)
    assert I == Fraction(2)


def test_ley_ohm_R():
    """R = V/I."""
    R = ley_ohm(V=6, I=2)
    assert R == Fraction(3)


def test_potencia_electrica():
    """P = V·I."""
    P = potencia_electrica(V=2, I=3)
    assert P == Fraction(6)


def test_resistencias_serie():
    """R_eq = Σ R_i."""
    R = resistencias_serie([1, 2, 3])
    assert R == Fraction(6)


def test_resistencias_paralelo():
    """1/R_eq = Σ 1/R_i."""
    R = resistencias_paralelo([2, 2])
    assert R == Fraction(1)


def test_capacitores_serie():
    """1/C_eq = Σ 1/C_i."""
    C = capacitores_serie([2, 2])
    assert C == Fraction(1)


def test_capacitores_paralelo():
    """C_eq = Σ C_i."""
    C = capacitores_paralelo([1, 2, 3])
    assert C == Fraction(6)


def test_inductores_serie():
    """L_eq = Σ L_i."""
    L = inductores_serie([1, 2, 3])
    assert L == Fraction(6)


def test_inductores_paralelo():
    """1/L_eq = Σ 1/L_i."""
    L = inductores_paralelo([2, 2])
    assert L == Fraction(1)


# ============================================================
# TESTS DE DIVISORES
# ============================================================

def test_divisor_voltaje():
    """V_out = V_in·R2/(R1+R2)."""
    V = divisor_voltaje(9, 1, 2)
    # 9·2/3 = 6
    assert V == Fraction(6)


def test_divisor_corriente():
    """I_1 = I_in·R2/(R1+R2)."""
    I = divisor_corriente(9, 1, 2)
    assert I == Fraction(6)


# ============================================================
# TESTS DE KIRCHHOFF
# ============================================================

def test_kirchhoff_corriente():
    """Σ I = 0."""
    s = ley_kirchhoff_corriente([1, -1, 2, -2])
    assert s == Fraction(0)


def test_kirchhoff_voltaje():
    """Σ V = 0."""
    s = ley_kirchhoff_voltaje([1, -1])
    assert s == Fraction(0)


# ============================================================
# TESTS DE SEMICONDUCTORES
# ============================================================

def test_corriente_diodo():
    """I = I_s·(9^k - 1)."""
    # k = V/(n·V_T) = 1
    V = V_T_9  # n=1
    I = corriente_diodo(V)
    # I_s·(9 - 1) = 8·I_s
    assert I == 8 * I_S_9


def test_corriente_diodo_error():
    """Con k no entero, falla."""
    with pytest.raises(ValueError):
        corriente_diodo(Fraction(1, 100))


def test_corriente_transistor():
    """I_C = β·I_B."""
    I_C = corriente_transistor_emisor(1, 100)
    assert I_C == Fraction(100)


def test_corriente_base():
    """I_B = I_C/β."""
    I_B = corriente_base(100, 100)
    assert I_B == Fraction(1)


def test_ganancia_amplificador():
    """A = V_out/V_in."""
    A = ganancia_amplificador(10, 2)
    assert A == Fraction(5)


def test_ganancia_db_electronica():
    """A_dB = 20·log₉(A)."""
    # A = 9 → log₉(9) = 1 → 20 dB
    A_dB = ganancia_db_electronica(9)
    assert A_dB == Fraction(20)


def test_ganancia_db_error():
    """Con A no potencia de 9, falla."""
    with pytest.raises(ValueError):
        ganancia_db_electronica(10)


# ============================================================
# TESTS DE AMPLIFICADORES
# ============================================================

def test_amplificador_inversor():
    """A = -R_f/R_in."""
    A = amplificador_inversor(2, 10)
    assert A == Fraction(-5)


def test_amplificador_no_inversor():
    """A = 1 + R_f/R_in."""
    A = amplificador_no_inversor(2, 10)
    assert A == Fraction(6)


# ============================================================
# TESTS DE FILTROS
# ============================================================

def test_filtro_rc():
    """f_c = 1/(2·π₉·R·C)."""
    f_c = filtro_rc_pasa_bajos(1, 1)
    assert f_c == Fraction(1) / (2 * PI9)


def test_filtro_rl():
    """f_c = R/(2·π₉·L)."""
    f_c = filtro_rl_pasa_altos(1, 1)
    assert f_c == Fraction(1) / (2 * PI9)


def test_resonancia_cuadrado():
    """f₀² = 1/(4·π₉²·L·C)."""
    f2 = resonancia_cuadrado(1, 1)
    assert f2 == Fraction(1) / (4 * PI9 ** 2)


def test_factor_calidad_cuadrado():
    """Q² = L/(R²·C)."""
    Q2 = factor_calidad_cuadrado(1, 2, 3)
    assert Q2 == Fraction(2, 3)


def test_frecuencia_corte_9():
    """f_9 = f_c·φ₉^k."""
    f9 = frecuencia_corte_9(1, k=1)
    assert f9 == PHI9


# ============================================================
# TESTS DE IMPEDANCIAS
# ============================================================

def test_impedancia_rc():
    """Z = (R, -1/(ωC))."""
    Z = impedancia_rc(1, 2, 3)
    # X = -1/(3·2) = -1/6
    assert Z == (Fraction(1), Fraction(-1, 6))


def test_impedancia_rl():
    """Z = (R, ωL)."""
    Z = impedancia_rl(1, 2, 3)
    # X = 3·2 = 6
    assert Z == (Fraction(1), Fraction(6))


def test_impedancia_rlc():
    """Z = (R, ωL - 1/(ωC))."""
    Z = impedancia_rlc(1, 2, 3, 4)
    # X = 4·2 - 1/(4·3) = 8 - 1/12 = 95/12
    assert Z == (Fraction(1), Fraction(95, 12))


def test_resonancia_lc_cuadrado():
    """ω₀² = 1/(L·C)."""
    w2 = resonancia_lc_cuadrado(2, 3)
    assert w2 == Fraction(1, 6)


# ============================================================
# TESTS DE TRANSISTORES
# ============================================================

def test_punto_q():
    """V_CE = V_CC - I_C·R_C."""
    V_CE = punto_q_transistor(10, 2, 3)
    assert V_CE == Fraction(4)


def test_transconductancia():
    """g_m = I_C/V_T."""
    g_m = transconductancia(V_T_9)
    assert g_m == Fraction(1)


# ============================================================
# TESTS DE CONVERSIÓN
# ============================================================

def test_rms_cuadrado():
    """V_rms² = V_pico²/2."""
    v2 = rms_cuadrado(2)
    assert v2 == Fraction(2)


def test_pico_desde_rms_cuadrado():
    """V_pico² = 2·V_rms²."""
    v2 = pico_desde_rms_cuadrado(1)
    assert v2 == Fraction(2)


def test_factor_rizo():
    """r = V_rizo/V_dc."""
    r = factor_rizo(1, 10)
    assert r == Fraction(1, 10)


# ============================================================
# TESTS DE CONSTANTES
# ============================================================

def test_constantes_electronica():
    c = constantes_electronica()
    assert c["E9_ELEC"]["valor"] == "9"
    assert c["PHI9"]["valor"] == "16/9"


# ============================================================
# TESTS DE COHERENCIA CON EL CANON
# ============================================================

def test_no_usa_math_log():
    codigo = _codigo_sin_comentarios()
    assert "math.log(" not in codigo


def test_no_usa_math_sqrt():
    codigo = _codigo_sin_comentarios()
    assert "math.sqrt(" not in codigo


def test_no_usa_np():
    codigo = _codigo_sin_comentarios()
    assert "np." not in codigo


def test_no_usa_float_phi9():
    codigo = _codigo_sin_comentarios()
    assert "float(PHI9)" not in codigo


def test_no_usa_float_pi9():
    codigo = _codigo_sin_comentarios()
    assert "float(PI9)" not in codigo


def test_no_usa_1j():
    """No usa números complejos 1j."""
    codigo = _codigo_sin_comentarios()
    assert "1j" not in codigo


def test_no_usa_360():
    codigo = _codigo_sin_comentarios()
    assert "360" not in codigo


def test_no_usa_pi_euclidiano():
    codigo = _codigo_sin_comentarios()
    assert "3.14" not in codigo


def test_usa_fraction():
    source = _source()
    assert "Fraction" in source


def test_usa_log9_exacto():
    source = _source()
    assert "log9_exacto" in source


def test_todos_los_valores_son_fraction():
    """Verifica que varias funciones devuelven Fraction."""
    assert isinstance(ley_ohm(I=2, R=3), Fraction)
    assert isinstance(potencia_electrica(V=2, I=3), Fraction)
    assert isinstance(divisor_voltaje(9, 1, 2), Fraction)
    assert isinstance(ganancia_amplificador(10, 2), Fraction)
    assert isinstance(punto_q_transistor(10, 2, 3), Fraction)
    assert isinstance(factor_rizo(1, 10), Fraction)