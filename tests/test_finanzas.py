"""
Tests de finanzas helicoidales.
"""

import pytest
from base9 import (
    interes_simple,
    interes_compuesto,
    interes_continuo,
    tasa_efectiva_anual,
    valor_presente,
    valor_futuro,
    anualidad_pago,
    rendimiento_esperado,
    varianza_portafolio,
    desviacion_portafolio,
    sharpe_ratio,
    beta_activo,
    capm,
    black_scholes_call,
    black_scholes_put,
    paridad_call_put,
    delta_call,
    valor_en_riesgo,
    var_historico,
    maximo_drawdown,
    valoracion_dividendos,
    valoracion_flujos_libres,
    precio_beneficio,
)


# ============================================================
# INTERES
# ============================================================

def test_interes_simple():
    # I = 1000 * 0.05 * 2 = 100
    assert interes_simple(1000, 0.05, 2) == pytest.approx(100, abs=1e-9)


def test_interes_compuesto():
    # A = 1000 * (1 + 0.05/1)^(1*2) = 1102.5
    A = interes_compuesto(1000, 0.05, 2, n=1)
    assert A == pytest.approx(1102.5, abs=1e-9)


def test_interes_continuo():
    # A = 1000 * e^(0.05*2) = 1105.17
    A = interes_continuo(1000, 0.05, 2)
    assert A == pytest.approx(1105.170918, abs=1e-3)


def test_tasa_efectiva_anual():
    # TEA = (1 + 0.12/12)^12 - 1 = 0.126825
    TEA = tasa_efectiva_anual(0.12, 12)
    assert TEA == pytest.approx(0.126825, abs=1e-5)


def test_valor_presente():
    # VP = 1000 / (1.05)^2 = 907.03
    VP = valor_presente(1000, 0.05, 2)
    assert VP == pytest.approx(907.029478, abs=1e-3)


def test_valor_futuro():
    # VF = 1000 * (1.05)^2 = 1102.5
    VF = valor_futuro(1000, 0.05, 2)
    assert VF == pytest.approx(1102.5, abs=1e-9)


def test_anualidad_pago():
    # PMT de un prestamo de 10000 al 5% por 5 anios
    PMT = anualidad_pago(10000, 0.05, 5)
    assert PMT > 0


# ============================================================
# PORTAFOLIOS
# ============================================================

def test_rendimiento_esperado():
    # 0.6 * 0.1 + 0.4 * 0.15 = 0.12
    R = rendimiento_esperado([0.6, 0.4], [0.1, 0.15])
    assert R == pytest.approx(0.12, abs=1e-9)


def test_varianza_portafolio():
    # pesos [0.5, 0.5], cov = [[0.04, 0.01], [0.01, 0.09]]
    pesos = [0.5, 0.5]
    cov = [[0.04, 0.01], [0.01, 0.09]]
    V = varianza_portafolio(pesos, cov)
    assert V > 0


def test_desviacion_portafolio():
    pesos = [0.5, 0.5]
    cov = [[0.04, 0.01], [0.01, 0.09]]
    sigma = desviacion_portafolio(pesos, cov)
    assert sigma > 0


def test_sharpe_ratio():
    # (0.12 - 0.03) / 0.15 = 0.6
    S = sharpe_ratio(0.12, 0.03, 0.15)
    assert S == pytest.approx(0.6, abs=1e-9)


def test_beta_activo():
    # beta = 0.03 / 0.04 = 0.75
    B = beta_activo(0.03, 0.04)
    assert B == pytest.approx(0.75, abs=1e-9)


def test_capm():
    # E[R] = 0.03 + 1.2 * 0.06 = 0.102
    R = capm(0.03, 1.2, 0.06)
    assert R == pytest.approx(0.102, abs=1e-9)


# ============================================================
# OPCIONES
# ============================================================

def test_black_scholes_call():
    # S=100, K=100, T=1, r=0.05, sigma=0.2
    # Call ~ 10.45
    C = black_scholes_call(100, 100, 1, 0.05, 0.2)
    assert C > 10
    assert C < 11


def test_black_scholes_put():
    # Put correspondiente
    P = black_scholes_put(100, 100, 1, 0.05, 0.2)
    assert P > 5
    assert P < 7


def test_paridad_call_put():
    # C - P = S - K*e^(-rT)
    S, K, T, r, sigma = 100, 100, 1, 0.05, 0.2
    C = black_scholes_call(S, K, T, r, sigma)
    P = black_scholes_put(S, K, T, r, sigma)
    paridad = paridad_call_put(C, P, S, K, r, T)
    assert abs(paridad) < 1e-6


def test_delta_call():
    # Delta de call en el dinero ~ 0.5
    D = delta_call(100, 100, 1, 0.05, 0.2)
    assert 0.5 < D < 0.7


# ============================================================
# RIESGO
# ============================================================

def test_valor_en_riesgo():
    # VaR = -(0.05 - 1.645*0.15) = 0.19675
    VaR = valor_en_riesgo(0.05, 0.15, 0.95)
    assert VaR == pytest.approx(0.19675, abs=1e-4)


def test_var_historico():
    # 100 rendimientos entre -0.1 y 0.1
    import numpy as np
    np.random.seed(42)
    rendimientos = np.random.normal(0, 0.05, 1000)
    VaR = var_historico(rendimientos, 0.95)
    assert VaR > 0


def test_maximo_drawdown():
    # Precios: 100, 120, 90, 110
    # Max DD = (120 - 90) / 120 = 0.25
    precios = [100, 120, 90, 110]
    DD = maximo_drawdown(precios)
    assert DD == pytest.approx(0.25, abs=1e-9)


# ============================================================
# VALORACION
# ============================================================

def test_valoracion_dividendos():
    # P = 5 / (0.1 - 0.03) = 71.43
    P = valoracion_dividendos(5, 0.1, 0.03)
    assert P == pytest.approx(71.428571, abs=1e-3)


def test_valoracion_flujos_libres():
    # VT = 100 * (1.03) / (0.10 - 0.03) = 1471.43
    VT = valoracion_flujos_libres(100, 0.10, 0.03)
    assert VT == pytest.approx(1471.428571, abs=1e-3)


def test_precio_beneficio():
    # P/E = 100 / 5 = 20
    PE = precio_beneficio(100, 5)
    assert PE == 20