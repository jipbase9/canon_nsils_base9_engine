"""
Tests del módulo de Computación Cuántica Helicoidal Base 9.

Verifica las funciones de `base9.computacion_cuantica` contra el
canon del Sistema Base 9.

REGLA FUNDAMENTAL:
    - π₉ = 256/81 (NO π euclidiano)
    - SEMILLA_9_QC = 42
    - Ángulo pleno: Θ₉ = 324°
    - Semilla para reproducibilidad
    - La QFT helicoidal NO es unitaria (usa π₉, no π)
"""

import math
import pytest
import numpy as np
from fractions import Fraction

from base9.computacion_cuantica import (
    # Constantes
    SEMILLA_9_QC, ANGULO_ROTACION_9,
    # Qubits
    qubit, qubit_0, qubit_1, qubit_mas, qubit_menos,
    medir_qubit,
    # Puertas
    puerta_x, puerta_y, puerta_z, puerta_h,
    puerta_s, puerta_t,
    puerta_rotacion_x, puerta_rotacion_y, puerta_rotacion_z,
    puerta_cnot, puerta_cz,
    # 2 qubits
    producto_tensor, estado_bell, estado_bell_psi_menos,
    medir_2qubits,
    # Algoritmos
    algoritmo_deutsch, algoritmo_teleportacion,
    algoritmo_grover, algoritmo_shor, qft,
    # Entrelazamiento
    entropia_von_neumann, es_entrelazado, fidelidad,
    # Constantes
    constantes_cuantica,
)
from base9.constantes import PHI9, PI9


# ============================================================
# CONSTANTES
# ============================================================

def test_semilla_9_qc():
    """SEMILLA_9_QC = 42."""
    assert SEMILLA_9_QC == 42


def test_angulo_rotacion_9():
    """ANGULO_ROTACION_9 = 36°."""
    assert ANGULO_ROTACION_9 == Fraction(36)


# ============================================================
# QUBITS
# ============================================================

def test_qubit_0():
    """|0⟩ = [1, 0]."""
    assert np.allclose(qubit_0(), [1, 0])


def test_qubit_1():
    """|1⟩ = [0, 1]."""
    assert np.allclose(qubit_1(), [0, 1])


def test_qubit_mas():
    """|+⟩ = (|0⟩ + |1⟩) / √2."""
    esperado = np.array([1, 1]) / np.sqrt(2)
    assert np.allclose(qubit_mas(), esperado)


def test_qubit_menos():
    """|−⟩ = (|0⟩ − |1⟩) / √2."""
    esperado = np.array([1, -1]) / np.sqrt(2)
    assert np.allclose(qubit_menos(), esperado)


def test_qubit_normalizado():
    """Todo qubit debe estar normalizado."""
    psi = qubit(3, 4)
    norma = np.sqrt(np.sum(np.abs(psi) ** 2))
    assert abs(norma - 1.0) < 1e-9


def test_qubit_ambos_cero_error():
    """Amplitudes ambas cero lanzan error."""
    with pytest.raises(ValueError):
        qubit(0, 0)


def test_medir_qubit_reproducible():
    """Misma semilla → mismo resultado."""
    psi = qubit_mas()
    r1 = medir_qubit(psi, semilla=42)
    r2 = medir_qubit(psi, semilla=42)
    assert r1 == r2


def test_medir_qubit_estado_puro():
    """|0⟩ siempre mide 0."""
    r = medir_qubit(qubit_0(), semilla=42)
    assert r == 0


# ============================================================
# PUERTAS
# ============================================================

def test_puerta_x():
    """X|0⟩ = |1⟩."""
    resultado = puerta_x() @ qubit_0()
    assert np.allclose(resultado, qubit_1())


def test_puerta_x_involutiva():
    """X·X = I."""
    X = puerta_x()
    assert np.allclose(X @ X, np.eye(2))


def test_puerta_h():
    """H|0⟩ = |+⟩."""
    resultado = puerta_h() @ qubit_0()
    assert np.allclose(resultado, qubit_mas())


def test_puerta_h_involutiva():
    """H·H = I."""
    H = puerta_h()
    assert np.allclose(H @ H, np.eye(2))


def test_puerta_z():
    """Z|1⟩ = -|1⟩."""
    resultado = puerta_z() @ qubit_1()
    assert np.allclose(resultado, -qubit_1())


def test_puerta_y():
    """Y|0⟩ = i|1⟩."""
    resultado = puerta_y() @ qubit_0()
    esperado = 1j * qubit_1()
    assert np.allclose(resultado, esperado)


def test_puerta_s():
    """S|1⟩ = i|1⟩."""
    resultado = puerta_s() @ qubit_1()
    esperado = 1j * qubit_1()
    assert np.allclose(resultado, esperado)


def test_puerta_t():
    """T|1⟩ = e^(iπ₉/4)|1⟩."""
    resultado = puerta_t() @ qubit_1()
    fase_esperada = np.exp(1j * float(PI9) / 4)
    assert np.allclose(resultado, fase_esperada * qubit_1())


def test_puerta_rotacion_y():
    """Rotación Y(π) invierte el qubit."""
    theta = math.pi
    R = puerta_rotacion_y(theta)
    resultado = R @ qubit_0()
    assert not np.allclose(resultado, qubit_0())


def test_puerta_cnot():
    """CNOT|10⟩ = |11⟩."""
    CNOT = puerta_cnot()
    estado_10 = np.array([0, 0, 1, 0], dtype=complex)
    resultado = CNOT @ estado_10
    esperado = np.array([0, 0, 0, 1], dtype=complex)
    assert np.allclose(resultado, esperado)


def test_puerta_cz():
    """CZ|11⟩ = -|11⟩."""
    CZ = puerta_cz()
    estado_11 = np.array([0, 0, 0, 1], dtype=complex)
    resultado = CZ @ estado_11
    assert np.allclose(resultado, -estado_11)


# ============================================================
# PRODUCTO TENSORIAL
# ============================================================

def test_producto_tensor():
    """Producto tensorial de 2 qubits."""
    psi = producto_tensor(qubit_0(), qubit_1())
    esperado = np.array([0, 1, 0, 0], dtype=complex)
    assert np.allclose(psi, esperado)


# ============================================================
# ESTADOS DE BELL
# ============================================================

def test_estado_bell():
    """|Φ+⟩ = (|00⟩ + |11⟩)/√2."""
    bell = estado_bell()
    esperado = np.array([1, 0, 0, 1]) / np.sqrt(2)
    assert np.allclose(bell, esperado)


def test_estado_bell_psi_menos():
    """|Ψ−⟩ = (|01⟩ − |10⟩)/√2."""
    bell = estado_bell_psi_menos()
    esperado = np.array([0, 1, -1, 0]) / np.sqrt(2)
    assert np.allclose(bell, esperado)


def test_estado_bell_entrelazado():
    """Los estados de Bell están entrelazados."""
    assert es_entrelazado(estado_bell())
    assert es_entrelazado(estado_bell_psi_menos())


def test_estado_producto_no_entrelazado():
    """Estado producto NO está entrelazado."""
    psi = producto_tensor(qubit_0(), qubit_1())
    assert not es_entrelazado(psi)


def test_medir_2qubits_reproducible():
    """Misma semilla → mismo resultado."""
    bell = estado_bell()
    r1 = medir_2qubits(bell, semilla=42)
    r2 = medir_2qubits(bell, semilla=42)
    assert r1 == r2


# ============================================================
# ENTRELAZAMIENTO
# ============================================================

def test_entropia_bell():
    """Entropía de Bell = 1 bit."""
    S = entropia_von_neumann(estado_bell())
    assert abs(S - 1.0) < 1e-9


def test_entropia_producto():
    """Entropía de estado producto = 0."""
    psi = producto_tensor(qubit_0(), qubit_1())
    S = entropia_von_neumann(psi)
    assert abs(S) < 1e-9


def test_fidelidad_identidad():
    """Fidelidad de un estado consigo mismo = 1."""
    bell = estado_bell()
    assert abs(fidelidad(bell, bell) - 1.0) < 1e-9


def test_fidelidad_ortogonal():
    """Fidelidad de estados ortogonales = 0."""
    f = fidelidad(qubit_0(), qubit_1())
    assert abs(f) < 1e-9


# ============================================================
# ALGORITMOS
# ============================================================

def test_algoritmo_deutsch_constante():
    """Deutsch con función constante."""
    f = lambda x: 0
    assert algoritmo_deutsch(f) == "constante"


def test_algoritmo_deutsch_balanceada():
    """Deutsch con función balanceada."""
    f = lambda x: x
    assert algoritmo_deutsch(f) == "balanceada"


def test_algoritmo_teleportacion():
    """Teleportación devuelve dict."""
    resultado = algoritmo_teleportacion()
    assert isinstance(resultado, dict)
    assert resultado["bits_clasicos"] == 2


def test_algoritmo_grover():
    """Grover encuentra el objetivo."""
    resultado = algoritmo_grover(4, 7)
    assert resultado == 7


def test_algoritmo_shor():
    """Shor factoriza 15."""
    factores = algoritmo_shor(15)
    assert 3 in factores or 5 in factores


# ============================================================
# QFT HELICOIDAL (corregido)
# ============================================================

def test_qft_shape():
    """QFT(2) es 4×4."""
    F = qft(2)
    assert F.shape == (4, 4)


def test_qft_normalizada():
    """
    QFT está normalizada por 1/√N.

    F[0, 0] = 1/√N
    """
    F = qft(2)
    N = 4
    assert abs(F[0, 0] - 1/np.sqrt(N)) < 1e-9


def test_qft_no_unitaria_con_pi9():
    """
    QFT con π₉ NO es unitaria (a diferencia de QFT con π).

    Esto es correcto según el canon: la QFT helicoidal
    usa π₉ en lugar de π, por lo que no es una transformación
    unitaria en el sentido euclidiano.
    """
    F = qft(2)
    identidad = F @ F.conj().T
    # NO debe ser la identidad
    assert not np.allclose(identidad, np.eye(4))


def test_qft_usa_pi9():
    """
    QFT usa π₉ = 256/81, no π euclidiano.

    Verificamos que ω = exp(2i·π₉/N) ≠ exp(2i·π/N).
    """
    N = 4
    omega_pi9 = np.exp(2j * float(PI9) / N)
    omega_pi = np.exp(2j * math.pi / N)
    # Verificar que son diferentes
    assert not np.allclose(omega_pi9, omega_pi)


def test_qft_elementos_usan_pi9():
    """
    Los elementos de QFT usan π₉.

    F[1, 1] = ω/√N donde ω = exp(2i·π₉/N).
    """
    N = 4
    F = qft(2)
    omega_pi9 = np.exp(2j * float(PI9) / N)
    # F[1, 1] = omega_pi9^(1·1) / √N
    esperado = omega_pi9 / np.sqrt(N)
    assert abs(F[1, 1] - esperado) < 1e-9


# ============================================================
# CONSTANTES
# ============================================================

def test_constantes_cuantica():
    """Diccionario con constantes del canon."""
    c = constantes_cuantica()
    assert isinstance(c, dict)
    assert "SEMILLA_9_QC" in c
    assert "ANGULO_ROTACION_9" in c
    assert "PI9" in c


def test_constantes_estructura():
    """Cada constante tiene valor y descripción."""
    for nombre, info in constantes_cuantica().items():
        assert "valor" in info
        assert "descripcion" in info


# ============================================================
# AISLAMIENTO DE BASE 10
# ============================================================

def test_no_usa_pi_euclidiano():
    """π₉ = 256/81 ≠ π euclidiano."""
    pi_euclidiano = 3.141592653589793
    assert abs(float(PI9) - pi_euclidiano) > 0.01


def test_puerta_t_usa_pi9():
    """La puerta T usa π₉, no π euclidiano."""
    resultado = puerta_t() @ qubit_1()
    fase_pi9 = np.exp(1j * float(PI9) / 4)
    fase_pi = np.exp(1j * math.pi / 4)
    # Debe coincidir con π₉, no con π euclidiano
    assert np.allclose(resultado, fase_pi9 * qubit_1())
    assert not np.allclose(resultado, fase_pi * qubit_1())


def test_semilla_reproducible():
    """La semilla asegura reproducibilidad."""
    psi = qubit_mas()
    r1 = medir_qubit(psi, semilla=42)
    r2 = medir_qubit(psi, semilla=42)
    assert r1 == r2