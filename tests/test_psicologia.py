"""
Tests de psicologia helicoidal.
"""

import pytest
from base9 import (
    condicionamiento_clasico,
    condicionamiento_operante,
    curva_aprendizaje,
    ley_practica,
    olvido_ebbinghaus,
    capacidad_memoria_corto_plazo,
    chunking,
    curva_posicion_serial,
    tiempo_reaccion_ley_hick,
    ley_stevens,
    ley_weber_fechner,
    umbral_diferencial,
    modelo_rescorla_wagner,
    utilidad_esperada,
    aversion_riesgo,
    teoria_prospectos,
    modelo_circumplejo,
    intensidad_emocional,
    big_five,
    mbti,
)


# ============================================================
# APRENDIZAJE
# ============================================================

def test_condicionamiento_clasico():
    # Con 0 repeticiones: fuerza = 1 - e^0 = 0
    assert condicionamiento_clasico("luz", "salivacion", 0) == pytest.approx(0, abs=1e-9)
    # Con muchas repeticiones: fuerza se acerca a 1
    fuerza = condicionamiento_clasico("luz", "salivacion", 100)
    assert fuerza > 0.99


def test_condicionamiento_operante():
    # Fuerza = recompensa - castigo
    assert condicionamiento_operante(10, 3) == 7
    assert condicionamiento_operante(0, 5) == -5


def test_curva_aprendizaje():
    # Con 0 ensayos: y = 0
    assert curva_aprendizaje(0) == pytest.approx(0, abs=1e-9)
    # Con muchos ensayos: y → 1
    y = curva_aprendizaje(1000)
    assert y > 0.99


def test_ley_practica():
    # T = a * n^b, con b negativo, T decrece con n
    T1 = ley_practica(1)
    T10 = ley_practica(10)
    assert T10 < T1


def test_olvido_ebbinghaus():
    # R(0) = 1
    assert olvido_ebbinghaus(0) == pytest.approx(1, abs=1e-9)
    # R(t) decrece con t
    assert olvido_ebbinghaus(10) < 1
    assert olvido_ebbinghaus(100) < olvido_ebbinghaus(10)


# ============================================================
# MEMORIA
# ============================================================

def test_capacidad_memoria_corto_plazo():
    # 7 +- 2 items
    assert capacidad_memoria_corto_plazo() == 9


def test_chunking():
    # Agrupar [1,2,3,4,5,6] en chunks de 2: [[1,2],[3,4],[5,6]]
    resultado = chunking([1, 2, 3, 4, 5, 6], 2)
    assert resultado == [[1, 2], [3, 4], [5, 6]]


def test_curva_posicion_serial():
    # La curva debe tener n elementos
    curva = curva_posicion_serial(10)
    assert len(curva) == 10
    # El primer y último elemento deben ser mayores que el del medio
    assert curva[0] > curva[5]
    assert curva[-1] > curva[5]


# ============================================================
# COGNICION
# ============================================================

def test_tiempo_reaccion_ley_hick():
    # TR crece con n
    TR1 = tiempo_reaccion_ley_hick(1)
    TR10 = tiempo_reaccion_ley_hick(10)
    assert TR10 > TR1


def test_ley_stevens():
    # S = k * I^alpha
    S = ley_stevens(4, k=1.0, alpha=0.5)
    assert S == pytest.approx(2, abs=1e-9)


def test_ley_weber_fechner():
    # S = k * ln(I/I0)
    S = ley_weber_fechner(1, k=1.0, S0=1.0)
    assert S == pytest.approx(0, abs=1e-9)


def test_umbral_diferencial():
    # delta_I = k * I
    dI = umbral_diferencial(100, k=0.1)
    assert dI == pytest.approx(10, abs=1e-9)


# ============================================================
# CONDUCTA
# ============================================================

def test_modelo_rescorla_wagner():
    # Delta V = alpha * beta * (lambda - V)
    # Con V=0, alpha=0.5, lambda=1: Delta V = 0.5
    dV = modelo_rescorla_wagner(0, 0.5, None, 1)
    assert dV > 0


def test_utilidad_esperada():
    # E[U] = 0.5 * 100 + 0.5 * 0 = 50
    E = utilidad_esperada([0.5, 0.5], [100, 0])
    assert E == pytest.approx(50, abs=1e-9)


def test_aversion_riesgo():
    # U = W^alpha
    U = aversion_riesgo(None, 100, alpha=0.5)
    assert U == pytest.approx(10, abs=1e-9)


def test_teoria_prospectos():
    # Ganancias y perdidas
    # Ganancia 100, perdida 50: 100 - 2.25*50 = -12.5
    resultado = teoria_prospectos(100, 50)
    assert resultado == pytest.approx(-12.5, abs=1e-9)


# ============================================================
# EMOCIONES
# ============================================================

def test_modelo_circumplejo():
    assert modelo_circumplejo(1, 1) == "alegría"
    assert modelo_circumplejo(1, -1) == "calma"
    assert modelo_circumplejo(-1, 1) == "ansiedad"
    assert modelo_circumplejo(-1, -1) == "tristeza"


def test_intensidad_emocional():
    # Intensidad = sqrt(valencia^2 + activacion^2)
    # Con valencia=3, activacion=4: intensidad=5
    I = intensidad_emocional(3, 4)
    assert I == pytest.approx(5, abs=1e-9)


# ============================================================
# PERSONALIDAD
# ============================================================

def test_big_five():
    resultado = big_five(0.8, 0.9, 0.5, 0.7, 0.3)
    assert resultado["apertura"] == 0.8
    assert resultado["responsabilidad"] == 0.9
    assert resultado["extraversion"] == 0.5
    assert resultado["amabilidad"] == 0.7
    assert resultado["neuroticismo"] == 0.3


def test_mbti():
    # E > I, S > N, T > F, J > P -> ESTJ
    tipo = mbti(1, 0, 1, 0, 1, 0, 1, 0)
    assert tipo == "ESTJ"
    # I > E, N > S, F > T, P > J -> INFP
    tipo = mbti(0, 1, 0, 1, 0, 1, 0, 1)
    assert tipo == "INFP"