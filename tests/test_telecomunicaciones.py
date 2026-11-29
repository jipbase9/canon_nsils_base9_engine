"""
Tests de Telecomunicaciones Helicoidal Base 9.

Verifica que:
    - Todos los valores son Fraction
    - No usa math.log2, math.log10, math.erfc, np.random, np.sqrt
    - Las modulaciones usan la retícula de 36°
"""

from fractions import Fraction
import importlib
import inspect
import pytest

from base9.telecomunicaciones import (
    SEMILLA_9_TELECOM, F_REF_9,
    modulacion_am, modulacion_fm, modulacion_pm,
    modulacion_ask, modulacion_fsk, modulacion_psk, modulacion_qam,
    ancho_banda_am, ancho_banda_fm,
    capacidad_shannon_helicoidal,
    relacion_snr, snr_db_helicoidal, figura_ruido_db,
    ganancia_antena, ganancia_db_telecom_helicoidal,
    potencia_recibida, apertura_antena, dipolo_longitud,
    perdida_espacio_libre_cuadrado,
    modelo_hata_simplificado,
    eficiencia_espectral, throughput,
    constantes_telecom,
)
from base9.constantes import PHI9, PI9, U9


NOMBRE_MODULO = "base9.telecomunicaciones"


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

def test_SEMILLA_9_TELECOM():
    assert SEMILLA_9_TELECOM == 42


def test_F_REF_9():
    assert F_REF_9 == Fraction(40)


# ============================================================
# TESTS DE MODULACIÓN
# ============================================================

def test_modulacion_am():
    """AM: s = (1+m)·portadora."""
    p = [Fraction(1), Fraction(2), Fraction(3)]
    m = [Fraction(0), Fraction(1), Fraction(2)]
    s = modulacion_am(p, m)
    assert s == [Fraction(1), Fraction(4), Fraction(9)]


def test_modulacion_am_error():
    """Longitudes distintas."""
    p = [Fraction(1), Fraction(2)]
    m = [Fraction(0)]
    with pytest.raises(ValueError):
        modulacion_am(p, m)


def test_modulacion_fm():
    """FM discreta."""
    s = modulacion_fm(1, 1, 1, n_pasos=9)
    assert len(s) == 9
    for v in s:
        assert isinstance(v, Fraction)


def test_modulacion_pm():
    """PM discreta."""
    m = [Fraction(0)] * 9
    s = modulacion_pm(1, 1, m, n_pasos=9)
    assert len(s) == 9


def test_modulacion_ask():
    """ASK con bits."""
    s = modulacion_ask([1, 0, 1], 1, n_pasos=9)
    assert len(s) == 9


def test_modulacion_fsk():
    """FSK con bits."""
    s = modulacion_fsk([1, 0, 1], 1, 2, n_pasos=9)
    assert len(s) == 9


def test_modulacion_psk():
    """PSK con bits."""
    s = modulacion_psk([1, 0, 1], 1, n_pasos=9)
    assert len(s) == 9


def test_modulacion_qam():
    """QAM con bits I y Q."""
    s = modulacion_qam([1, 0, 1], [0, 1, 0], 1, n_pasos=9)
    assert len(s) == 9


# ============================================================
# TESTS DE ANCHO DE BANDA
# ============================================================

def test_ancho_banda_am():
    """BW = 2·f_m."""
    bw = ancho_banda_am(5)
    assert bw == Fraction(10)


def test_ancho_banda_fm():
    """BW = 2·(β+1)·f_m."""
    bw = ancho_banda_fm(2, 5)
    assert bw == Fraction(30)


# ============================================================
# TESTS DE CANAL
# ============================================================

def test_capacidad_shannon_helicoidal():
    """C = B·log₉(1+SNR)."""
    # SNR = 8 → 1+SNR = 9 → log₉(9) = 1
    C = capacidad_shannon_helicoidal(1, 8)
    assert C == Fraction(1)


def test_capacidad_shannon_error():
    """Si 1+SNR no es potencia de 9, falla."""
    with pytest.raises(ValueError):
        capacidad_shannon_helicoidal(1, 10)


def test_relacion_snr():
    """SNR = P_s/P_r."""
    snr = relacion_snr(10, 2)
    assert snr == Fraction(5)


def test_snr_db():
    """SNR_dB = 10·log₉(SNR)."""
    # SNR = 9 → log₉(9) = 1 → 10 dB
    snr_db = snr_db_helicoidal(9)
    assert snr_db == Fraction(10)


def test_figura_ruido():
    """NF = 10·log₉(F)."""
    nf = figura_ruido_db(9)
    assert nf == Fraction(10)


# ============================================================
# TESTS DE ANTENAS
# ============================================================

def test_ganancia_antena():
    """G = 4π₉·A/λ²."""
    G = ganancia_antena(1, 1)
    assert G == 4 * PI9


def test_ganancia_db():
    """G_dB = 10·log₉(G)."""
    G_dB = ganancia_db_telecom_helicoidal(9)
    assert G_dB == Fraction(10)


def test_potencia_recibida():
    """P_r = P_t·G_t·G_r·(λ/(4π₉d))²."""
    P_r = potencia_recibida(1, 1, 1, 1, 1)
    assert isinstance(P_r, Fraction)


def test_apertura_antena():
    """A_ef = G·λ²/(4π₉)."""
    A = apertura_antena(1, 1)
    assert A == Fraction(1) / (4 * PI9)


def test_dipolo_longitud():
    """λ/2."""
    L = dipolo_longitud(10)
    assert L == Fraction(5)


# ============================================================
# TESTS DE PROPAGACIÓN
# ============================================================

def test_perdida_cuadrado():
    """FSPL² ≈ (d·f)²."""
    f2 = perdida_espacio_libre_cuadrado(2, 3)
    assert f2 == Fraction(36)


def test_modelo_hata():
    """L ≈ d/(h_b·h_m·f)."""
    L = modelo_hata_simplificado(2, 3, 4, 5)
    # 5/(3·4·2) = 5/24
    assert L == Fraction(5, 24)


# ============================================================
# TESTS DE SISTEMAS
# ============================================================

def test_eficiencia_espectral():
    """η = R_b/B."""
    eta = eficiencia_espectral(10, 2)
    assert eta == Fraction(5)


def test_throughput():
    """Throughput = R_b·(1-PER)."""
    t = throughput(10, Fraction(1, 10))
    assert t == Fraction(9)


# ============================================================
# TESTS DE CONSTANTES
# ============================================================

def test_constantes_telecom():
    c = constantes_telecom()
    assert c["SEMILLA_9_TELECOM"]["valor"] == "42"
    assert c["PHI9"]["valor"] == "16/9"


# ============================================================
# TESTS DE COHERENCIA CON EL CANON
# ============================================================

def test_no_usa_math_log2():
    codigo = _codigo_sin_comentarios()
    assert "math.log2(" not in codigo


def test_no_usa_math_log10():
    codigo = _codigo_sin_comentarios()
    assert "math.log10(" not in codigo


def test_no_usa_math_sqrt():
    codigo = _codigo_sin_comentarios()
    assert "math.sqrt(" not in codigo


def test_no_usa_math_erfc():
    codigo = _codigo_sin_comentarios()
    assert "math.erfc(" not in codigo


def test_no_usa_np_random():
    codigo = _codigo_sin_comentarios()
    assert "np.random" not in codigo


def test_no_usa_np_sqrt():
    codigo = _codigo_sin_comentarios()
    assert "np.sqrt(" not in codigo


def test_no_usa_float_pi9():
    codigo = _codigo_sin_comentarios()
    assert "float(PI9)" not in codigo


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


def test_usa_log9_exacto():
    source = _source()
    assert "log9_exacto" in source


def test_todos_los_valores_son_fraction():
    """Verifica que varias funciones devuelven Fraction."""
    assert isinstance(ancho_banda_am(5), Fraction)
    assert isinstance(relacion_snr(10, 2), Fraction)
    assert isinstance(potencia_recibida(1, 1, 1, 1, 1), Fraction)
    assert isinstance(eficiencia_espectral(10, 2), Fraction)