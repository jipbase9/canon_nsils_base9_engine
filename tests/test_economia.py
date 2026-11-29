"""
Tests de economía helicoidal.
"""

import pytest
from base9 import (
    demanda_lineal,
    oferta_lineal,
    equilibrio_mercado,
    elasticidad_precio,
    excedente_consumidor,
    excedente_productor,
    pib,
    deflactor_pib,
    inflacion,
    tasa_desempleo,
    multiplicador_keynesiano,
    curva_phillips,
    utilidad_cobb_douglas,
    costo_total,
    costo_medio,
    costo_marginal,
    beneficio,
    punto_equilibrio_empresa,
    modelo_solow,
    estado_estacionario,
    funcion_produccion_cobb_douglas,
    ecuacion_fisher,
    valor_presente_neto,
    tasa_interna_retorno,
)


# ============================================================
# OFERTA Y DEMANDA
# ============================================================

def test_demanda_lineal():
    # Q_d = 100 - 2*P
    assert demanda_lineal(100, 2, 10) == 80
    assert demanda_lineal(100, 2, 0) == 100


def test_oferta_lineal():
    # Q_s = 20 + 3*P
    assert oferta_lineal(20, 3, 10) == 50
    assert oferta_lineal(20, 3, 0) == 20


def test_equilibrio_mercado():
    # Q_d = 100 - 2P, Q_s = 20 + 3P
    # 100 - 2P = 20 + 3P  ->  P = 16, Q = 68
    P, Q = equilibrio_mercado(100, 2, 20, 3)
    assert abs(P - 16) < 1e-9
    assert abs(Q - 68) < 1e-9


def test_elasticidad_precio():
    # De (Q=10, P=5) a (Q=15, P=6): E = (0.5)/(0.2) = 2.5
    E = elasticidad_precio(10, 15, 5, 6)
    assert abs(E - 2.5) < 1e-9


def test_excedente_consumidor():
    # EC = 0.5 * (20 - 10) * 100 = 500
    EC = excedente_consumidor(20, 10, 100)
    assert EC == 500


def test_excedente_productor():
    # EP = 0.5 * (10 - 5) * 100 = 250
    EP = excedente_productor(5, 10, 100)
    assert EP == 250


# ============================================================
# MACROECONOMIA
# ============================================================

def test_pib():
    # PIB = C + I + G + (X - M) = 100 + 50 + 30 + (20 - 10) = 190
    assert pib(100, 50, 30, 20, 10) == 190


def test_deflactor_pib():
    # Deflactor = 200 / 180 * 100 ~ 111.11
    D = deflactor_pib(200, 180)
    assert abs(D - 111.111111) < 1e-3


def test_inflacion():
    # Inflacion = (110 - 100) / 100 * 100 = 10%
    I = inflacion(100, 110)
    assert abs(I - 10) < 1e-9


def test_tasa_desempleo():
    # Desempleo = 10 / 200 * 100 = 5%
    T = tasa_desempleo(10, 200)
    assert abs(T - 5) < 1e-9


def test_multiplicador_keynesiano():
    # PMC = 0.8 -> k = 1/(1-0.8) = 5
    assert multiplicador_keynesiano(0.8) == pytest.approx(5, abs=1e-9)


def test_curva_phillips():
    # pi = 0.05 - 0.5*(0.10) = 0
    P = curva_phillips(0.10, 0.05, 0.5)
    assert abs(P) < 1e-9


# ============================================================
# MICROECONOMIA
# ============================================================

def test_utilidad_cobb_douglas():
    # U = 4^0.5 * 9^0.5 = 2 * 3 = 6
    U = utilidad_cobb_douglas(4, 9, 0.5, 0.5)
    assert abs(U - 6) < 1e-9


def test_costo_total():
    # CT = 100 + 5*10 = 150
    assert costo_total(100, 5, 10) == 150


def test_costo_medio():
    # CMe = 150 / 10 = 15
    assert costo_medio(150, 10) == 15


def test_costo_marginal():
    # CMg = (200 - 150) / (20 - 10) = 5
    assert costo_marginal(150, 200, 10, 20) == 5


def test_beneficio():
    # Beneficio = 200 - 150 = 50
    assert beneficio(200, 150) == 50


def test_punto_equilibrio_empresa():
    # IT = CT -> beneficio = 0
    assert punto_equilibrio_empresa(100, 100) == 0


# ============================================================
# MODELOS ECONOMICOS
# ============================================================

def test_modelo_solow():
    # delta_k = 0.2 * 1^0.3 - (0.05 + 0.02 + 0.03) * 1
    # = 0.2 - 0.1 = 0.1
    delta_k = modelo_solow(1, 0.2, 0.05, 0.3, 0.02, 0.03)
    assert abs(delta_k - 0.1) < 1e-9


def test_estado_estacionario():
    # k* = (0.2 / (0.05 + 0.02 + 0.03))^(1/0.7)
    # = 2^(1.4286) ~ 2.639
    k_star = estado_estacionario(0.2, 0.05, 0.3, 0.02, 0.03)
    assert k_star > 2


def test_funcion_produccion_cobb_douglas():
    # Y = 1 * 8^0.3 * 27^0.7
    Y = funcion_produccion_cobb_douglas(8, 27, 1, 0.3)
    assert Y > 0


def test_ecuacion_fisher():
    # i = 0.02 + 0.03 = 0.05
    assert ecuacion_fisher(0.05, 0.02, 0.03) == pytest.approx(0.05, abs=1e-9)


def test_valor_presente_neto():
    # VPN = -100 + 50/1.1 + 60/1.1^2 = -100 + 45.45 + 49.59 ~ -4.96
    flujos = [-100, 50, 60]
    VPN = valor_presente_neto(flujos, 0.1)
    assert VPN < 0  # No rentable


def test_tasa_interna_retorno():
    # Flujos: -100, 110 -> TIR ~ 0.1
    flujos = [-100, 110]
    TIR = tasa_interna_retorno(flujos)
    assert abs(TIR - 0.1) < 0.01