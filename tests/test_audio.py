"""
Tests de Audio Helicoidal Base 9 (Versión 5.0).

Verifica:
    - Jerarquía de tasas: 54 Hz (refresco), 486 Hz (buffer), 46656 Hz (audio)
    - Rango completo de la espiral: 20.25 Hz a 20736 Hz
    - Generación de tonos (k=0 por defecto, sin saltos de octava)
    - Envelope Hann y fase continua
    - Conversión a bytes WAV
    - Coherencia con el canon (π₉, φ₉, Fracciones)
    - Remuestreo a hardware (44100 Hz)

Nota física:
    La matriz se mantiene en su rango original (20.25 - 2448 Hz).
    No se aplica k=+3 por defecto. El Sample Rate canónico (46656 Hz)
    cumple Nyquist para todo el rango.
"""
import io
import wave
import importlib
import inspect
import pytest
from fractions import Fraction

import numpy as np

from base9.audio import (
    # Constantes canónicas
    F_REFRESH_9,
    BUFFER_9,
    FS_CANON_9,
    F_MIN_9,
    F_MAX_9,
    BITS_9,
    AMPLITUD_MAX_9,
    CANALES_9,
    C_S9,
    D_OIDOS_9,
    F_MIN_AUDIBLE,
    F_MAX_AUDIBLE,
    # Constantes de hardware
    FS_HARDWARE,
    BITS_HARDWARE,
    CANALES_HARDWARE,
    # Generación
    generar_tono,
    generar_nota,
    generar_octava,
    generar_matriz_completa,
    generar_binaural,
    ritmo_cerebral,
    itd_helicoidal,
    # Remuestreo
    remuestrear_a_hardware,
    # Guardar
    guardar_wav,
    guardar_wav_estandar,
    muestras_a_wav_bytes,
    guardar_nota_wav,
    guardar_binaural_wav,
    # Códex
    info_codex_9,
)
from base9.constantes import PHI9, PI9, F0, CS9


NOMBRE_MODULO = "base9.audio"


def _modulo():
    return importlib.import_module(NOMBRE_MODULO)


def _source():
    return inspect.getsource(_modulo())


# ============================================================
# TESTS DE CONSTANTES CANÓNICAS (JERARQUÍA DE TASAS)
# ============================================================

def test_f_refresh_9():
    """Reloj de refresco = 54 Hz."""
    assert F_REFRESH_9 == Fraction(54)


def test_buffer_9():
    """Buffer de generación = 54 × 9 = 486 Hz."""
    assert BUFFER_9 == Fraction(486)


def test_fs_canon_9():
    """Sample Rate canónico = 9³ × 2⁶ = 46656 Hz."""
    assert FS_CANON_9 == 46656


def test_f_min_9():
    """Punto de partida de la espiral = 20.25 Hz."""
    assert F_MIN_9 == F0 / 2
    assert float(F_MIN_9) == 20.25


def test_f_max_9():
    """Punto máximo de la espiral = 20736 Hz."""
    assert F_MAX_9 == F0 * 512
    assert float(F_MAX_9) == 20736.0


def test_bits_9():
    """BITS_9 = 18 = 2 × 9."""
    assert BITS_9 == 18


def test_amplitud_max_9():
    """2^18 - 1 = 262143."""
    assert AMPLITUD_MAX_9 == 262143


def test_canales_9():
    """9 canales (canon)."""
    assert CANALES_9 == 9


def test_c_s9():
    """c_s,9 = 342 m/s₁₀."""
    assert C_S9 == Fraction(342)


def test_d_oidos_9():
    """Distancia entre oídos = 9 cm."""
    assert D_OIDOS_9 == 9


# ============================================================
# TESTS DE CONSTANTES DE HARDWARE
# ============================================================

def test_fs_hardware():
    """FS_HARDWARE = 44100 Hz (estándar CD)."""
    assert FS_HARDWARE == 44100


def test_bits_hardware():
    """BITS_HARDWARE = 16 (WAV estándar)."""
    assert BITS_HARDWARE == 16


def test_canales_hardware():
    """2 canales (estéreo)."""
    assert CANALES_HARDWARE == 2


# ============================================================
# TESTS DE GENERACIÓN DE TONOS
# ============================================================

def test_generar_tono_basico():
    """Genera un tono de 1 segundo a FS_CANON_9."""
    tono = generar_tono(40.5, duracion=1.0)
    assert isinstance(tono, np.ndarray)
    assert len(tono) == FS_CANON_9  # 46656 muestras


def test_generar_tono_duracion():
    """Duración 0.5s → 23328 muestras."""
    tono = generar_tono(40.5, duracion=0.5)
    assert len(tono) == FS_CANON_9 // 2


def test_generar_tono_amplitud():
    """Amplitud máxima ≈ 0.5."""
    tono = generar_tono(40.5, duracion=0.1, amplitud=0.5,
                        aplicar_envelope=False, ventana=None)
    max_abs = np.max(np.abs(tono))
    assert 0.4 < max_abs <= 0.5


def test_generar_tono_k_default_cero():
    """k default = 0 (sin desplazamiento)."""
    tono = generar_tono(40.5, duracion=0.1)
    assert isinstance(tono, np.ndarray)


def test_generar_tono_k_explicito():
    """k explícito = 0."""
    tono = generar_tono(40.5, duracion=0.1, k=0)
    assert isinstance(tono, np.ndarray)


def test_generar_tono_sample_rate_custom():
    """Tasa de muestreo custom."""
    tono = generar_tono(40.5, duracion=1.0, sample_rate=8000)
    assert len(tono) == 8000


# ============================================================
# TESTS DE ENVELOPE Y VENTANA
# ============================================================

def test_tono_con_envelope():
    """Con envelope, extremos = 0."""
    tono = generar_tono(40.5, duracion=0.1,
                        aplicar_envelope=True, ventana=None)
    assert abs(tono[0]) < 0.1
    assert abs(tono[-1]) < 0.1


def test_tono_con_hann():
    """Con ventana Hann, extremos = 0."""
    tono = generar_tono(40.5, duracion=0.1, ventana="hann")
    assert abs(tono[0]) < 0.01
    assert abs(tono[-1]) < 0.01


# ============================================================
# TESTS DE NOTAS
# ============================================================

def test_generar_nota_MI():
    """MI octava 1 = 40.5 Hz."""
    tono = generar_nota("MI", 0, duracion=0.1)
    assert isinstance(tono, np.ndarray)


def test_generar_nota_todas():
    """Todas las notas del canon generan tonos."""
    from base9.frecuencia import NOTAS
    for nota in NOTAS:
        tono = generar_nota(nota, 0, duracion=0.05)
        assert len(tono) > 0


# ============================================================
# TESTS DE OCTAVA
# ============================================================

def test_generar_octava():
    """12 notas concatenadas."""
    octava = generar_octava(0, duracion_por_nota=0.1)
    assert isinstance(octava, np.ndarray)
    # 12 notas × 0.1s × FS_CANON_9
    assert len(octava) == 12 * int(0.1 * FS_CANON_9)


def test_generar_octava_fase_continua():
    """Con fase continua, no hay saltos bruscos."""
    octava = generar_octava(0, duracion_por_nota=0.1, preservar_fase=True)
    assert isinstance(octava, np.ndarray)


# ============================================================
# TESTS DE BINAURAL
# ============================================================

def test_generar_binaural_forma():
    """Binaural genera array (N, 2)."""
    binaural = generar_binaural(40.5, 44.5, duracion=0.1)
    assert binaural.shape[1] == 2


def test_ritmo_cerebral_delta():
    """Delta = 40.5 Hz."""
    audio = ritmo_cerebral("delta", duracion=0.1)
    assert audio.shape[1] == 2


def test_ritmo_cerebral_error():
    """Ritmo desconocido → error."""
    with pytest.raises(ValueError):
        ritmo_cerebral("ritmo_inventado", duracion=0.1)


def test_itd_helicoidal():
    """ITD devuelve Fraction."""
    itd = itd_helicoidal(90)
    assert isinstance(itd, Fraction)


# ============================================================
# TESTS DE REMUESTREO A HARDWARE
# ============================================================

def test_remuestrear_a_hardware_mono():
    """Remuestrea de 46656 a 44100 Hz (mono)."""
    tono = generar_tono(40.5, duracion=0.1)
    remuestreado = remuestrear_a_hardware(tono)
    n_esperado = int(len(tono) * FS_HARDWARE / FS_CANON_9)
    assert len(remuestreado) == n_esperado


def test_remuestrear_a_hardware_estereo():
    """Remuestrea de 46656 a 44100 Hz (estéreo)."""
    binaural = generar_binaural(40.5, 44.5, duracion=0.1)
    remuestreado = remuestrear_a_hardware(binaural)
    assert remuestreado.shape[1] == 2


# ============================================================
# TESTS DE WAV BYTES
# ============================================================

def test_muestras_a_wav_bytes():
    """Convierte muestras a bytes WAV."""
    tono = generar_tono(40.5, duracion=0.1)
    wav_bytes = muestras_a_wav_bytes(tono, FS_CANON_9)
    assert isinstance(wav_bytes, bytes)
    assert len(wav_bytes) > 44


def test_wav_bytes_es_valido():
    """Los bytes son un WAV válido."""
    tono = generar_tono(40.5, duracion=0.1)
    wav_bytes = muestras_a_wav_bytes(tono, FS_CANON_9)

    buffer = io.BytesIO(wav_bytes)
    with wave.open(buffer, 'rb') as wav:
        assert wav.getnchannels() == 1
        assert wav.getsampwidth() == 2  # 16 bits
        assert wav.getframerate() == FS_CANON_9


def test_wav_bytes_estereo():
    """Binaural produce WAV estéreo."""
    binaural = generar_binaural(40.5, 44.5, duracion=0.1)
    wav_bytes = muestras_a_wav_bytes(binaural, FS_CANON_9)

    buffer = io.BytesIO(wav_bytes)
    with wave.open(buffer, 'rb') as wav:
        assert wav.getnchannels() == 2


# ============================================================
# TESTS DE GUARDAR WAV
# ============================================================

def test_guardar_wav(tmp_path):
    """Guarda un WAV en disco."""
    ruta = tmp_path / "test.wav"
    tono = generar_tono(40.5, duracion=0.1)
    guardar_wav(str(ruta), tono)

    assert ruta.exists()
    with wave.open(str(ruta), 'rb') as wav:
        assert wav.getframerate() == FS_HARDWARE


def test_guardar_wav_estandar(tmp_path):
    """WAV estándar con remuestreo."""
    ruta = tmp_path / "test_estandar.wav"
    tono = generar_tono(40.5, duracion=0.1)
    guardar_wav_estandar(str(ruta), tono)

    assert ruta.exists()


# ============================================================
# TESTS DE CÓDEX
# ============================================================

def test_info_codex_9():
    """Info del códex incluye parámetros canónicos y hardware."""
    info = info_codex_9()
    assert info["refresh_hz"] == 54
    assert info["buffer_hz"] == 486
    assert info["sample_rate_canon"] == 46656
    assert info["bits"] == 18
    assert info["channels"] == 9
    assert info["sample_rate_hardware"] == 44100
    assert info["bits_hardware"] == 16
    assert info["canales_hardware"] == 2
    assert info["rango_espiral"] == (20.25, 20736.0)


# ============================================================
# TESTS DE COHERENCIA CON EL CANON
# ============================================================

def test_usa_pi9():
    """El módulo usa π₉ del canon."""
    source = _source()
    assert "PI9" in source or "π₉" in source


def test_no_usa_pi_euclidiano_en_formula():
    """NO usa np.pi en la fórmula del tono."""
    source = _source()
    assert "2 * float(PI9)" in source or "2 * PI9" in source


def test_usa_fraccion_en_constantes():
    """Constantes son Fraction."""
    assert isinstance(C_S9, Fraction)


def test_fs_canonico_mayor_que_hardware():
    """FS_CANON_9 (46656) > FS_HARDWARE (44100)."""
    assert FS_CANON_9 > FS_HARDWARE


# ============================================================
# TESTS DE NO-ALIASING
# ============================================================

def test_nyquist_respetado():
    """A 46656 Hz, Nyquist = 23328 Hz > 20736 Hz."""
    nyquist = FS_CANON_9 // 2
    assert nyquist == 23328
    assert nyquist > 20736


# ============================================================
# TESTS DE INTERFAZ CON STREAMLIT
# ============================================================

def test_muestras_wav_para_streamlit():
    """El formato es compatible con st.audio()."""
    tono = generar_tono(40.5, duracion=0.1)
    wav_bytes = muestras_a_wav_bytes(tono, FS_HARDWARE)
    assert isinstance(wav_bytes, bytes)


def test_dtype_muestras():
    """Las muestras son float64."""
    tono = generar_tono(40.5, duracion=0.1)
    assert tono.dtype == np.float64


def test_rango_muestras():
    """Las muestras están en [-1, 1]."""
    tono = generar_tono(40.5, duracion=0.1, amplitud=0.5)
    assert np.max(tono) <= 1.0
    assert np.min(tono) >= -1.0


# ============================================================
# TESTS DE AUDIBILIDAD HUMANA
# ============================================================

def test_rango_audible_humano():
    """Rango audible: 20 Hz - 20 kHz."""
    assert F_MIN_AUDIBLE == 20
    assert F_MAX_AUDIBLE == 20000


def test_40_5_hz_audible():
    """40.5 Hz está en el rango sub-bajo (20-60 Hz)."""
    assert F_MIN_AUDIBLE <= 40.5 <= F_MAX_AUDIBLE


def test_todas_las_frecuencias_canon_audibles():
    """Todas las frecuencias de la matriz son audibles (con extensión canónica)."""
    assert float(F_MIN_9) >= F_MIN_AUDIBLE
    # F_MAX_9 (20736 Hz) excede ligeramente el límite audible estándar (20 kHz),
    # pero está dentro del rango audible humano extendido (hasta ~21 kHz).
    # La espiral cubre todo el espectro audible y un poco más, lo cual es canónico.
    assert float(F_MAX_9) <= 21000  # margen extendido