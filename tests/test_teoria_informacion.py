"""
Tests de teoría de la información helicoidal.
"""

import pytest
from base9 import (
    entropia_shannon,
    entropia_helicoidal,
    entropia_datos,
    codigo_huffman,
    longitud_media_codigo,
    capacidad_canal_shannon,
    razon_compresion,
    redundancia,
    divergencia_kl,
    entropia_cruzada,
)


def test_entropia_shannon_moneda():
    # Moneda justa: H = 1 bit
    H = entropia_shannon([0.5, 0.5])
    assert abs(H - 1.0) < 1e-9


def test_entropia_shannon_certeza():
    # Evento seguro: H = 0
    H = entropia_shannon([1.0, 0.0])
    assert H == 0


def test_entropia_shannon_dado():
    # Dado justo: H = log2(6) ≈ 2.585
    import math
    H = entropia_shannon([1/6] * 6)
    assert abs(H - math.log2(6)) < 1e-9


def test_entropia_datos():
    datos = [1, 1, 2, 2, 3, 3]
    H = entropia_datos(datos)
    # 3 símbolos equiprobables: H = log2(3) ≈ 1.585
    import math
    assert abs(H - math.log2(3)) < 1e-9


def test_codigo_huffman():
    frecuencias = {"a": 5, "b": 2, "c": 1}
    codigos = codigo_huffman(frecuencias)
    assert "a" in codigos
    assert "b" in codigos
    assert "c" in codigos


def test_capacidad_canal():
    # C = B · log2(1 + SNR)
    # B = 1000 Hz, SNR = 1 → C = 1000 · 1 = 1000 bits/s
    C = capacidad_canal_shannon(1000, 1)
    assert abs(C - 1000) < 1e-9


def test_razon_compresion():
    assert razon_compresion(100, 50) == 2.0


def test_redundancia():
    # R = L - H
    R = redundancia(0.5, 1.0)
    assert R == 0.5


def test_divergencia_kl_iguales():
    # D(P || P) = 0
    p = [0.5, 0.5]
    D = divergencia_kl(p, p)
    assert abs(D) < 1e-9


def test_divergencia_kl_positiva():
    # D(P || Q) > 0 si P ≠ Q
    p = [0.5, 0.5]
    q = [0.9, 0.1]
    D = divergencia_kl(p, q)
    assert D > 0


def test_entropia_cruzada():
    p = [0.5, 0.5]
    q = [0.5, 0.5]
    H = entropia_cruzada(p, q)
    # H(P, P) = H(P) = 1
    assert abs(H - 1.0) < 1e-9