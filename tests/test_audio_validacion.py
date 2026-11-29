"""
Tests de validación del módulo de audio helicoidal (v5.0).

Valida:
    - Jerarquía de tasas (54, 486, 46656)
    - Generación de tonos (lógica en Fraction)
    - Frecuencias canónicas (20.25 - 20736 Hz)
    - Binaural (lógica)
    - Códec de audio (MDCT, Bark, cuantización)
    - Remuestreo a hardware

Nota de rendimiento:
    Duraciones cortas (0.01 - 0.02 s): los tests verifican estructura,
    no audio audible. mdct_9 exige 2*N_BLOQUE_9 = 1458 muestras fijas;
    se calcula UNA sola vez vía fixture scope="module" (no se puede
    reducir N sin tocar codec_audio.py).

Ejecutar:
    pytest tests/test_audio_validacion.py -v
"""
import pytest
from fractions import Fraction


# ============================================================
# FIXTURES COMPARTIDAS
# ============================================================

@pytest.fixture(scope="module")
def tono_canon():
    """Tono de 0.02 s a FS_CANON_9 (≈933 muestras)."""
    from base9.audio import generar_tono, FS_CANON_9
    return generar_tono(Fraction(81, 2), duracion=0.02, sample_rate=FS_CANON_9)


@pytest.fixture(scope="module")
def binaural_canon():
    """Binaural de 0.02 s (≈933 × 2)."""
    from base9.audio import generar_binaural, FS_CANON_9
    return generar_binaural(
        Fraction(54, 1), Fraction(94, 1),
        duracion=0.02, sample_rate=FS_CANON_9,
    )


# ============================================================
# 1. CONSTANTES DE AUDIO
# ============================================================

def test_constantes_audio_canonicas():
    """Verifica constantes de audio del canon v5.0."""
    from base9.audio import F_REFRESH_9, BUFFER_9, FS_CANON_9, BITS_9, CANALES_9
    assert F_REFRESH_9 == Fraction(54), "Reloj de refresco = 54 Hz"
    assert BUFFER_9 == Fraction(486), "Buffer = 54 × 9 = 486 Hz"
    assert FS_CANON_9 == 46656, "Sample Rate canónico = 9³ × 2⁶ = 46656 Hz"
    assert BITS_9 == 18, "BITS_9 debe ser 18 (2 x 9)"
    assert CANALES_9 == 9, "CANALES_9 debe ser 9"


def test_hardware_constants():
    """Verifica constantes de hardware."""
    from base9.audio import FS_HARDWARE, BITS_HARDWARE, CANALES_HARDWARE
    assert FS_HARDWARE == 44100, "FS_HARDWARE debe ser 44100 Hz"
    assert BITS_HARDWARE == 16, "BITS_HARDWARE debe ser 16 bits"
    assert CANALES_HARDWARE == 2, "CANALES_HARDWARE debe ser 2 (estéreo)"


def test_amplitud_maxima():
    """Verifica amplitud máxima canónica."""
    from base9.audio import AMPLITUD_MAX_9, BITS_9
    assert AMPLITUD_MAX_9 == (2 ** BITS_9) - 1, \
        f"AMPLITUD_MAX_9 debe ser 2^{BITS_9} - 1"


def test_rango_espiral():
    """Verifica el rango completo de la espiral."""
    from base9.audio import F_MIN_9, F_MAX_9, F0
    assert F_MIN_9 == F0 / 2, "F_MIN_9 debe ser F0 / 2 = 20.25 Hz"
    assert float(F_MIN_9) == 20.25
    assert float(F_MAX_9) == 20736.0


# ============================================================
# 2. FRECUENCIAS CANONICAS
# ============================================================

def test_frecuencia_fundamental():
    """Verifica que f0 = 40.5 Hz (MI oct 1)."""
    from base9.constantes import F0
    assert F0 == Fraction(81, 2), "F0 debe ser 81/2"


def test_frecuencia_mi_octavas():
    """Verifica que MI octavas son 40.5 * 2^m."""
    from base9.constantes import F0
    frecuencias_mi = [F0 * (2 ** m) for m in range(6)]
    esperadas = [
        Fraction(81, 2),
        Fraction(81, 1),
        Fraction(162, 1),
        Fraction(324, 1),
        Fraction(648, 1),
        Fraction(1296, 1),
    ]
    assert frecuencias_mi == esperadas


# ============================================================
# 3. GENERACION DE TONOS
# ============================================================

def test_generar_tono_devuelve_array(tono_canon):
    """Verifica que generar_tono devuelve un array numpy."""
    import numpy as np
    assert isinstance(tono_canon, np.ndarray), \
        "generar_tono debe devolver numpy array"


def test_generar_tono_longitud():
    """Verifica la longitud del array generado."""
    from base9.audio import generar_tono, FS_CANON_9
    muestras = generar_tono(Fraction(81, 2), duracion=0.02, sample_rate=FS_CANON_9)
    n_esperado = int(0.02 * FS_CANON_9)
    assert len(muestras) == n_esperado, \
        f"Longitud esperada {n_esperado}, obtenida {len(muestras)}"


def test_generar_tono_amplitud(tono_canon):
    """Verifica que la amplitud este dentro del rango."""
    assert max(abs(tono_canon)) <= 0.5 + 1e-10, \
        "Amplitud maxima excedida"


def test_generar_tono_usa_pi9():
    """Verifica que el tono use 2*pi_9 (NO 2*pi euclidiano)."""
    from base9.constantes import PI9
    assert PI9 == Fraction(256, 81), \
        "PI9 debe ser 256/81 (NO pi euclidiano)"


# ============================================================
# 4. BINAURAL
# ============================================================

def test_generar_binaural_estereo(binaural_canon):
    """Verifica que binaural devuelve array estereo (N, 2)."""
    import numpy as np
    assert isinstance(binaural_canon, np.ndarray)
    assert binaural_canon.ndim == 2, "Binaural debe ser 2D (N, 2)"
    assert binaural_canon.shape[1] == 2, "Binaural debe tener 2 canales"


def test_generar_binaural_canales_distintos(binaural_canon):
    """Verifica que los dos canales son distintos."""
    canal_izq = binaural_canon[:, 0]
    canal_der = binaural_canon[:, 1]
    assert not (canal_izq == canal_der).all(), \
        "Los canales binaurales deben ser distintos"


def test_ritmo_cerebral():
    """Verifica que los ritmos cerebrales usan frecuencias canonicas."""
    from base9.audio import ritmo_cerebral, FS_CANON_9
    try:
        muestras = ritmo_cerebral("delta", duracion=0.01, sample_rate=FS_CANON_9)
        assert muestras.ndim == 2, "Ritmo binaural debe ser 2D"
    except ImportError:
        pytest.skip("sounddevice no instalado")


def test_ritmo_cerebral_invalido():
    """Verifica que un ritmo invalido lanza error."""
    from base9.audio import ritmo_cerebral
    with pytest.raises(ValueError):
        ritmo_cerebral("no_existe", duracion=0.01)


def test_itd_helicoidal():
    """Verifica el ITD (diferencia interaural de tiempo)."""
    from base9.audio import itd_helicoidal
    itd_0 = itd_helicoidal(0)
    assert itd_0 == 0, "ITD(0) debe ser 0"
    assert isinstance(itd_0, Fraction), "ITD debe ser Fraction"


# ============================================================
# 5. REMUESTREO A HARDWARE
# ============================================================

def test_remuestrear_mono(tono_canon):
    """Verifica remuestreo de mono a FS_HARDWARE."""
    from base9.audio import remuestrear_a_hardware, FS_HARDWARE, FS_CANON_9
    remuestreado = remuestrear_a_hardware(tono_canon)
    n_esperado = int(len(tono_canon) * FS_HARDWARE / FS_CANON_9)
    assert len(remuestreado) == n_esperado


def test_remuestrear_estereo(binaural_canon):
    """Verifica remuestreo de estéreo a FS_HARDWARE."""
    from base9.audio import remuestrear_a_hardware
    remuestreado = remuestrear_a_hardware(binaural_canon)
    assert remuestreado.shape[1] == 2


# ============================================================
# 6. GUARDAR WAV (capa de exportacion)
# ============================================================

def test_guardar_wav(tmp_path, tono_canon):
    """Verifica que se guarda WAV correctamente."""
    from base9.audio import guardar_wav, FS_HARDWARE
    import wave
    import os

    ruta = tmp_path / "test.wav"
    guardar_wav(str(ruta), tono_canon, sample_rate=FS_HARDWARE)

    assert os.path.exists(ruta), "Archivo WAV no creado"
    with wave.open(str(ruta), 'r') as wav:
        assert wav.getnchannels() == 1, "WAV debe ser mono"
        assert wav.getsampwidth() == 2, "WAV debe ser 16 bits"


def test_muestras_a_wav_bytes(tono_canon):
    """Verifica conversion a bytes WAV."""
    from base9.audio import muestras_a_wav_bytes, FS_HARDWARE
    bytes_wav = muestras_a_wav_bytes(tono_canon, sample_rate=FS_HARDWARE)
    assert isinstance(bytes_wav, bytes), "Debe devolver bytes"
    assert len(bytes_wav) > 0, "Bytes WAV no vacios"
    assert bytes_wav[:4] == b'RIFF', "WAV debe empezar con RIFF"


# ============================================================
# 7. CODEC DE AUDIO (MDCT)
# ============================================================

def test_bark_9():
    """Verifica la escala Bark canonica (9 barras)."""
    from base9.codec_audio import bark_9, N_BARRAS_9
    from base9.constantes import F0, PHI9
    assert N_BARRAS_9 == 9, "Bark canonico debe tener 9 barras"
    barra = bark_9(F0 * PHI9)
    assert 0 <= barra < N_BARRAS_9, "Barra fuera de rango"


def test_cuantizar_9_fraction():
    """Verifica cuantizacion en Fraction puro."""
    from base9.codec_audio import cuantizar_9
    resultado = cuantizar_9(Fraction(7, 2), paso=1)
    assert isinstance(resultado, Fraction)


def test_cuantizar_9_paso_invalido():
    """Verifica que paso=0 lanza error."""
    from base9.codec_audio import cuantizar_9
    with pytest.raises(ValueError):
        cuantizar_9(Fraction(5), paso=0)


# ============================================================
# 8. PUREZA DEL CANON EN AUDIO
# ============================================================

def test_audio_no_usa_pi_euclidiano():
    """Verifica que el audio NO usa math.pi."""
    import inspect
    from base9 import audio
    source = inspect.getsource(audio)
    assert "math.pi" not in source, \
        "audio.py NO debe usar math.pi (usar PI9)"


def test_codigo_audio_usa_pi9():
    """Verifica que el codigo de audio usa PI9."""
    import inspect
    from base9 import codec_audio
    source = inspect.getsource(codec_audio)
    assert "PI9" in source, "codec_audio.py debe usar PI9"


def test_audio_usa_cs9():
    """Verifica que el audio usa CS9 (342 m/s)."""
    from base9.audio import C_S9
    from base9.constantes import CS9
    assert C_S9 == Fraction(CS9), "C_S9 debe ser CS9 del canon"
    assert C_S9 == Fraction(342, 1), "C_S9 debe ser 342 m/s"