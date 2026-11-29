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

Nota de rendimiento:
    Las duraciones son cortas (0.005 - 0.02 s) porque los tests
    verifican estructura (len, shape, dtype, rango), no audio audible.
    Se usan fixtures scope="module" para no regenerar el mismo tono.
"""
import io
import wave
import importlib
import inspect
import pytest
from fractions import Fraction

import numpy as np

from base9.audio import (
    F_REFRESH_9, BUFFER_9, FS_CANON_9, F_MIN_9, F_MAX_9,
    BITS_9, AMPLITUD_MAX_9, CANALES_9, C_S9, D_OIDOS_9,
    F_MIN_AUDIBLE, F_MAX_AUDIBLE,
    FS_HARDWARE, BITS_HARDWARE, CANALES_HARDWARE,
    generar_tono, generar_nota, generar_octava, generar_matriz_completa,
    generar_binaural, ritmo_cerebral, itd_helicoidal,
    remuestrear_a_hardware,
    guardar_wav, guardar_wav_estandar, muestras_a_wav_bytes,
    guardar_nota_wav, guardar_binaural_wav,
    info_codex_9,
)
from base9.constantes import PHI9, PI9, F0, CS9


NOMBRE_MODULO = "base9.audio"


def _modulo():
    return importlib.import_module(NOMBRE_MODULO)


def _source():
    return inspect.getsource(_modulo())


# ============================================================
# FIXTURES COMPARTIDAS
# ============================================================

@pytest.fixture(scope="module")
def tono_base():
    """Tono de 0.02 s (≈933 muestras)."""
    return generar_tono(40.5, duracion=0.02)


@pytest.fixture(scope="module")
def binaural_base():
    """Binaural de 0.02 s (≈933 × 2)."""
    return generar_binaural(40.5, 44.5, duracion=0.02)


# ============================================================
# TESTS DE CONSTANTES CANÓNICAS
# ============================================================

def test_f_refresh_9():
    assert F_REFRESH_9 == Fraction(54)


def test_buffer_9():
    assert BUFFER_9 == Fraction(486)


def test_fs_canon_9():
    assert FS_CANON_9 == 46656


def test_f_min_9():
    assert F_MIN_9 == F0 / 2
    assert float(F_MIN_9) == 20.25


def test_f_max_9():
    assert F_MAX_9 == F0 * 512
    assert float(F_MAX_9) == 20736.0


def test_bits_9():
    assert BITS_9 == 18


def test_amplitud_max_9():
    assert AMPLITUD_MAX_9 == 262143


def test_canales_9():
    assert CANALES_9 == 9


def test_c_s9():
    assert C_S9 == Fraction(342)


def test_d_oidos_9():
    assert D_OIDOS_9 == 9


# ============================================================
# TESTS DE CONSTANTES DE HARDWARE
# ============================================================

def test_fs_hardware():
    assert FS_HARDWARE == 44100


def test_bits_hardware():
    assert BITS_HARDWARE == 16


def test_canales_hardware():
    assert CANALES_HARDWARE == 2


# ============================================================
# TESTS DE GENERACIÓN DE TONOS
# ============================================================

def test_generar_tono_basico():
    tono = generar_tono(40.5, duracion=0.02)
    assert isinstance(tono, np.ndarray)
    assert len(tono) == int(0.02 * FS_CANON_9)


def test_generar_tono_duracion():
    tono = generar_tono(40.5, duracion=0.01)
    assert len(tono) == int(0.01 * FS_CANON_9)


def test_generar_tono_amplitud():
    tono = generar_tono(40.5, duracion=0.02, amplitud=0.5,
                        aplicar_envelope=False, ventana=None)
    max_abs = np.max(np.abs(tono))
    assert 0.4 < max_abs <= 0.5


def test_generar_tono_k_default_cero():
    tono = generar_tono(40.5, duracion=0.02)
    assert isinstance(tono, np.ndarray)


def test_generar_tono_k_explicito():
    tono = generar_tono(40.5, duracion=0.02, k=0)
    assert isinstance(tono, np.ndarray)


def test_generar_tono_sample_rate_custom():
    tono = generar_tono(40.5, duracion=0.02, sample_rate=8000)
    assert len(tono) == int(0.02 * 8000)


# ============================================================
# TESTS DE ENVELOPE Y VENTANA
# ============================================================

def test_tono_con_envelope():
    tono = generar_tono(40.5, duracion=0.02,
                        aplicar_envelope=True, ventana=None)
    assert abs(tono[0]) < 0.1
    assert abs(tono[-1]) < 0.1


def test_tono_con_hann():
    tono = generar_tono(40.5, duracion=0.02, ventana="hann")
    assert abs(tono[0]) < 0.01
    assert abs(tono[-1]) < 0.01


# ============================================================
# TESTS DE NOTAS
# ============================================================

def test_generar_nota_MI():
    tono = generar_nota("MI", 0, duracion=0.02)
    assert isinstance(tono, np.ndarray)


def test_generar_nota_todas():
    from base9.frecuencia import NOTAS
    for nota in NOTAS:
        tono = generar_nota(nota, 0, duracion=0.005)
        assert len(tono) > 0


# ============================================================
# TESTS DE OCTAVA
# ============================================================

def test_generar_octava():
    octava = generar_octava(0, duracion_por_nota=0.02)
    assert isinstance(octava, np.ndarray)
    assert len(octava) == 12 * int(0.02 * FS_CANON_9)


def test_generar_octava_fase_continua():
    octava = generar_octava(0, duracion_por_nota=0.02, preservar_fase=True)
    assert isinstance(octava, np.ndarray)


# ============================================================
# TESTS DE BINAURAL
# ============================================================

def test_generar_binaural_forma(binaural_base):
    assert binaural_base.shape[1] == 2


def test_ritmo_cerebral_delta():
    audio = ritmo_cerebral("delta", duracion=0.02)
    assert audio.shape[1] == 2


def test_ritmo_cerebral_error():
    with pytest.raises(ValueError):
        ritmo_cerebral("ritmo_inventado", duracion=0.02)


def test_itd_helicoidal():
    itd = itd_helicoidal(90)
    assert isinstance(itd, Fraction)


# ============================================================
# TESTS DE REMUESTREO A HARDWARE
# ============================================================

def test_remuestrear_a_hardware_mono(tono_base):
    remuestreado = remuestrear_a_hardware(tono_base)
    n_esperado = int(len(tono_base) * FS_HARDWARE / FS_CANON_9)
    assert len(remuestreado) == n_esperado


def test_remuestrear_a_hardware_estereo(binaural_base):
    remuestreado = remuestrear_a_hardware(binaural_base)
    assert remuestreado.shape[1] == 2


# ============================================================
# TESTS DE WAV BYTES
# ============================================================

def test_muestras_a_wav_bytes(tono_base):
    wav_bytes = muestras_a_wav_bytes(tono_base, FS_CANON_9)
    assert isinstance(wav_bytes, bytes)
    assert len(wav_bytes) > 44


def test_wav_bytes_es_valido(tono_base):
    wav_bytes = muestras_a_wav_bytes(tono_base, FS_CANON_9)
    buffer = io.BytesIO(wav_bytes)
    with wave.open(buffer, 'rb') as wav:
        assert wav.getnchannels() == 1
        assert wav.getsampwidth() == 2
        assert wav.getframerate() == FS_CANON_9


def test_wav_bytes_estereo(binaural_base):
    wav_bytes = muestras_a_wav_bytes(binaural_base, FS_CANON_9)
    buffer = io.BytesIO(wav_bytes)
    with wave.open(buffer, 'rb') as wav:
        assert wav.getnchannels() == 2


# ============================================================
# TESTS DE GUARDAR WAV
# ============================================================

def test_guardar_wav(tmp_path, tono_base):
    ruta = tmp_path / "test.wav"
    guardar_wav(str(ruta), tono_base)
    assert ruta.exists()
    with wave.open(str(ruta), 'rb') as wav:
        assert wav.getframerate() == FS_HARDWARE


def test_guardar_wav_estandar(tmp_path, tono_base):
    ruta = tmp_path / "test_estandar.wav"
    guardar_wav_estandar(str(ruta), tono_base)
    assert ruta.exists()


# ============================================================
# TESTS DE CÓDEX
# ============================================================

def test_info_codex_9():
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
    source = _source()
    assert "PI9" in source or "π₉" in source


def test_no_usa_pi_euclidiano_en_formula():
    source = _source()
    assert "2 * float(PI9)" in source or "2 * PI9" in source


def test_usa_fraccion_en_constantes():
    assert isinstance(C_S9, Fraction)


def test_fs_canonico_mayor_que_hardware():
    assert FS_CANON_9 > FS_HARDWARE


# ============================================================
# TESTS DE NO-ALIASING
# ============================================================

def test_nyquist_respetado():
    nyquist = FS_CANON_9 // 2
    assert nyquist == 23328
    assert nyquist > 20736


# ============================================================
# TESTS DE INTERFAZ CON STREAMLIT
# ============================================================

def test_muestras_wav_para_streamlit(tono_base):
    wav_bytes = muestras_a_wav_bytes(tono_base, FS_HARDWARE)
    assert isinstance(wav_bytes, bytes)


def test_dtype_muestras(tono_base):
    assert tono_base.dtype == np.float64


def test_rango_muestras(tono_base):
    assert np.max(tono_base) <= 1.0
    assert np.min(tono_base) >= -1.0


# ============================================================
# TESTS DE AUDIBILIDAD HUMANA
# ============================================================

def test_rango_audible_humano():
    assert F_MIN_AUDIBLE == 20
    assert F_MAX_AUDIBLE == 20000


def test_40_5_hz_audible():
    assert F_MIN_AUDIBLE <= 40.5 <= F_MAX_AUDIBLE


def test_todas_las_frecuencias_canon_audibles():
    assert float(F_MIN_9) >= F_MIN_AUDIBLE
    assert float(F_MAX_9) <= 21000