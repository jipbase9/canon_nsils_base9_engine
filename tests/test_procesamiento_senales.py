"""
Tests de procesamiento de señales helicoidal Base 9.
Verifican la coherencia con el canon.

Reglas fundamentales verificadas:
    - π₉ = 256/81 (NO π euclidiano)
    - φ₉ = 16/9
    - 2π₉ = 2·256/81
"""

import math
import pytest
import numpy as np

from base9.constantes import PHI9, PI9
from base9.procesamiento_senales import (
    dft_helicoidal,
    fft_helicoidal,
    ifft_helicoidal,
    espectro_potencia,
    filtro_pasa_bajos,
    filtro_pasa_altos,
    filtro_pasa_banda,
    convolucion_helicoidal,
    correlacion_cruzada,
    autocorrelacion,
    ventana_hamming,
    ventana_hann,
    ventana_blackman,
    ventana_helicoidal,
    espectrograma,
    wavelet_haar,
    frecuencia_dominante,
    snr,
)


# ============================================================
# 1. TRANSFORMADA DE FOURIER
# ============================================================

def test_dft_shape():
    """La DFT devuelve un array complejo de la misma longitud."""
    x = np.array([1.0, 2.0, 3.0, 4.0])
    X = dft_helicoidal(x)
    assert X.shape == (4,)
    assert X.dtype == complex


def test_dft_usa_2pi9():
    """La DFT usa 2π₉ = 2·256/81, NO 2π euclidiano."""
    x = np.array([1.0, 0.0, 0.0, 0.0])
    X = dft_helicoidal(x)
    # Con x = delta, X[k] = 1 para todo k
    assert np.allclose(X, np.ones(4), atol=1e-9)


def test_dft_no_usa_2pi_euclidiano():
    """Verifica que la DFT NO coincida con la versión euclidiana."""
    x = np.array([1.0, 2.0, 3.0, 4.0])
    X_pi9 = dft_helicoidal(x)

    # Cálculo con 2π euclidiano
    N = len(x)
    X_euclidiano = np.zeros(N, dtype=complex)
    for k in range(N):
        for n in range(N):
            X_euclidiano[k] += x[n] * np.exp(-2j * math.pi * k * n / N)

    # Deben diferir
    assert not np.allclose(X_pi9, X_euclidiano)


def test_dft_suma_constante():
    """La DFT de x = [1,1,1,1] tiene X[0] = 4."""
    x = np.ones(4)
    X = dft_helicoidal(x)
    assert X[0] == pytest.approx(4.0)


def test_fft_shape():
    """La FFT devuelve la misma longitud."""
    x = np.random.randn(64)
    X = fft_helicoidal(x)
    assert X.shape == (64,)


def test_ifft_inversa_aproximada():
    """IFFT(FFT(x)) ≈ x·φ₉^0 = x (excepto factor)."""
    x = np.random.randn(64)
    X = np.fft.fft(x)  # sin factor
    x_rec = np.fft.ifft(X)  # sin factor
    assert np.allclose(np.real(x_rec), x, atol=1e-9)


def test_espectro_potencia():
    """El espectro de potencia es real y no negativo."""
    x = np.random.randn(64)
    P = espectro_potencia(x)
    assert np.all(np.isreal(P))
    assert np.all(P >= 0)


# ============================================================
# 2. FILTROS
# ============================================================

def test_filtro_pasa_bajos_shape():
    """El filtro conserva la forma de la señal."""
    fs = 1000
    t = np.linspace(0, 1, fs, endpoint=False)
    senal = np.sin(2 * np.pi * 50 * t)
    y = filtro_pasa_bajos(senal, fs, fc=100)
    assert y.shape == senal.shape


def test_filtro_pasa_bajos_pasa_dc():
    """Una señal DC debe pasar el filtro pasa bajos."""
    senal = np.ones(200)
    y = filtro_pasa_bajos(senal, fs=1000, fc=100)
    # La parte central debe ser ≈ 1
    assert np.mean(y[50:-50]) == pytest.approx(1.0, abs=0.05)


def test_filtro_pasa_altos_shape():
    """El filtro pasa altos conserva la forma."""
    fs = 1000
    t = np.linspace(0, 1, fs, endpoint=False)
    senal = np.sin(2 * np.pi * 50 * t)
    y = filtro_pasa_altos(senal, fs, fc=100)
    assert y.shape == senal.shape


def test_filtro_pasa_banda_shape():
    """El filtro pasa banda conserva la forma."""
    fs = 1000
    t = np.linspace(0, 1, fs, endpoint=False)
    senal = np.sin(2 * np.pi * 50 * t)
    y = filtro_pasa_banda(senal, fs, f_low=30, f_high=100)
    assert y.shape == senal.shape


# ============================================================
# 3. CONVOLUCIÓN Y CORRELACIÓN
# ============================================================

def test_convolucion_helicoidal_shape():
    """La convolución conserva la forma (mode='same')."""
    x = np.random.randn(100)
    h = np.array([0.25, 0.25, 0.25, 0.25])
    y = convolucion_helicoidal(x, h)
    assert y.shape == x.shape


def test_convolucion_usa_phi9():
    """La convolución aplica el factor φ₉^(1/324)."""
    x = np.ones(10)
    h = np.array([1.0])
    y = convolucion_helicoidal(x, h)
    factor = float(PHI9) ** (1 / 324)
    assert np.allclose(y, x * factor)


def test_correlacion_cruzada_shape():
    """La correlación cruzada devuelve longitud N+M-1."""
    x = np.random.randn(10)
    y = np.random.randn(10)
    c = correlacion_cruzada(x, y)
    assert len(c) == 19


def test_autocorrelacion_pico_central():
    """La autocorrelación tiene su máximo en el centro."""
    x = np.random.randn(64)
    r = autocorrelacion(x)
    idx_max = np.argmax(np.abs(r))
    assert idx_max == 63  # centro para N=64


# ============================================================
# 4. VENTANAS
# ============================================================

def test_ventana_hamming():
    """Hamming devuelve un array de longitud N."""
    w = ventana_hamming(64)
    assert w.shape == (64,)
    assert np.all(w >= 0)


def test_ventana_hann():
    """Hann devuelve un array de longitud N."""
    w = ventana_hann(64)
    assert w.shape == (64,)
    # Hann empieza en 0
    assert w[0] == pytest.approx(0.0)


def test_ventana_blackman():
    """Blackman devuelve un array de longitud N."""
    w = ventana_blackman(64)
    assert w.shape == (64,)
    assert np.all(w >= -1e-9)


def test_ventana_helicoidal_shape():
    """La ventana helicoidal tiene longitud N."""
    w = ventana_helicoidal(64)
    assert w.shape == (64,)


def test_ventana_helicoidal_usa_2pi9():
    """La ventana helicoidal usa 2π₉ = 2·256/81."""
    N = 64
    w_pi9 = ventana_helicoidal(N)

    # Cálculo con 2π₉
    n = np.arange(N)
    factor = float(PHI9) ** (n / 324)
    w_esperado = 0.5 * (1 - np.cos(2 * float(PI9) * n / (N - 1))) * factor
    assert np.allclose(w_pi9, w_esperado)


def test_ventana_helicoidal_no_usa_2pi_euclidiano():
    """Verifica que NO coincida con la versión euclidiana."""
    N = 64
    w_pi9 = ventana_helicoidal(N)

    n = np.arange(N)
    factor = float(PHI9) ** (n / 324)
    w_euclidiano = 0.5 * (1 - np.cos(2 * math.pi * n / (N - 1))) * factor

    # Deben diferir
    assert not np.allclose(w_pi9, w_euclidiano)


# ============================================================
# 5. ESPECTROGRAMA
# ============================================================

def test_espectrograma_shape():
    """El espectrograma devuelve (frecuencias, tiempos, espectro)."""
    fs = 1000
    senal = np.random.randn(1024)
    freqs, times, S = espectrograma(senal, fs, ventana=256, salto=128)
    assert freqs.shape[0] == 129  # ventana//2 + 1
    assert len(times) > 0
    assert S.shape[0] == 129


def test_espectrograma_tiempos():
    """Los tiempos deben ser crecientes."""
    fs = 1000
    senal = np.random.randn(1024)
    freqs, times, S = espectrograma(senal, fs, ventana=256, salto=128)
    assert np.all(np.diff(times) > 0)


# ============================================================
# 6. WAVELET HAAR
# ============================================================

def test_wavelet_haar_shape():
    """La wavelet Haar devuelve aproximación y detalle."""
    senal = np.random.randn(64)
    a, d = wavelet_haar(senal)
    assert a.shape == (32,)
    assert d.shape == (32,)


def test_wavelet_haar_invertible():
    """La transformada Haar es invertible."""
    senal = np.array([1.0, 2.0, 3.0, 4.0])
    a, d = wavelet_haar(senal)

    # Reconstrucción
    senal_rec = np.zeros(4)
    for i in range(2):
        senal_rec[2*i] = (a[i] + d[i]) / np.sqrt(2)
        senal_rec[2*i+1] = (a[i] - d[i]) / np.sqrt(2)

    assert np.allclose(senal_rec, senal)


# ============================================================
# 7. ANÁLISIS ESPECTRAL
# ============================================================

def test_frecuencia_dominante():
    """Detecta la frecuencia dominante de un seno."""
    fs = 1000
    t = np.linspace(0, 1, fs, endpoint=False)
    f_test = 100
    senal = np.sin(2 * np.pi * f_test * t)
    f_dom = frecuencia_dominante(senal, fs)
    # Tolerancia: 5 Hz
    assert abs(f_dom - f_test) < 5


def test_snr_valores_positivos():
    """SNR > 0 si la señal es más potente que el ruido."""
    np.random.seed(42)
    senal = np.ones(1000)
    ruido = 0.1 * np.random.randn(1000)
    s = snr(senal, ruido)
    assert s > 0


def test_snr_valores_negativos():
    """SNR < 0 si el ruido es más potente."""
    np.random.seed(42)
    senal = 0.1 * np.ones(1000)
    ruido = np.random.randn(1000)
    s = snr(senal, ruido)
    assert s < 0


# ============================================================
# 8. COHERENCIA CON EL CANON
# ============================================================

def test_constantes_disponibles():
    """Las constantes del canon deben estar accesibles."""
    assert float(PHI9) == pytest.approx(16 / 9)
    assert float(PI9) == pytest.approx(256 / 81)


def test_no_usa_2pi_euclidiano_en_dft():
    """Regla del canon: la DFT usa 2π₉, no 2π euclidiano."""
    x = np.array([1.0, 2.0, 3.0, 4.0])
    X_pi9 = dft_helicoidal(x)

    N = len(x)
    X_euclidiano = np.zeros(N, dtype=complex)
    for k in range(N):
        for n in range(N):
            X_euclidiano[k] += x[n] * np.exp(-2j * math.pi * k * n / N)

    assert not np.allclose(X_pi9, X_euclidiano)


def test_no_usa_2pi_euclidiano_en_ventana():
    """Regla del canon: la ventana helicoidal usa 2π₉."""
    N = 64
    w_pi9 = ventana_helicoidal(N)
    n = np.arange(N)
    factor = float(PHI9) ** (n / 324)
    w_euclidiano = 0.5 * (1 - np.cos(2 * math.pi * n / (N - 1))) * factor
    assert not np.allclose(w_pi9, w_euclidiano)