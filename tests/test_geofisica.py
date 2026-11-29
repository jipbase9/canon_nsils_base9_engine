"""
Tests de Geofísica Helicoidal Base 9.

Verifica que `base9/geofisica.py` cumple el canon:
    - Todos los valores son Fraction
    - NO usa math, numpy, float(PHI9)
    - NO usa √ (raíces)
    - NO usa π, e euclidianos
"""
from fractions import Fraction
import importlib
import inspect
import pytest

from base9.geofisica import (
    R_T_9, M_T_9, G_9, G_T_9, RHO_T_9, OMEGA_T_9, C_S9_GEO,
    CAPAS_TIERRA,
    densidad_media, gravedad_superficial,
    radio_terrestre, masa_terrestre, capa_a_profundidad,
    velocidad_onda_P, velocidad_onda_S_cuadrado,
    relacion_vP_vS_cuadrado,
    magnitud_sismo, energia_sismo_cuadrado, frecuencia_sismo_k,
    tiempo_viaje, ley_snell_sin_theta2,
    campo_geomagnetico, momento_dipolar,
    tiempo_inversion_geomagnetica, declinacion_magnetica_cuadrado,
    gradiente_geotermico, flujo_geotermico, numero_rayleigh,
    distancia_geodesica_cuadrado,
    marea_helicoidal, periodo_marea,
    rotacion_terrestre, periodo_rotacion, tiempo_precesion,
    velocidad_placa, velocidad_subduccion, velocidad_dorsal,
    deriva_continental, ciclo_wilson,
    radio_plano_9, radio_esferico_9,
    constantes_geofisicas,
)
from base9.constantes import PHI9, PI9


NOMBRE_MODULO = "base9.geofisica"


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
# CONSTANTES
# ============================================================

def test_radio_terrestre():
    assert R_T_9 == Fraction(729)


def test_masa_terrestre():
    assert M_T_9 == Fraction(9 ** 6)


def test_gravedad():
    assert G_T_9 == Fraction(9)


def test_densidad():
    assert RHO_T_9 == Fraction(9)


def test_rotacion():
    assert OMEGA_T_9 == Fraction(1, 9)


def test_velocidad_sonido():
    assert C_S9_GEO == Fraction(342)


# ============================================================
# ESTRUCTURA
# ============================================================

def test_capas():
    assert len(CAPAS_TIERRA) == 5


def test_capa_corteza():
    assert capa_a_profundidad(5)["nombre"] == "Corteza"


def test_capa_nucleo_interno():
    assert capa_a_profundidad(700)["nombre"] == "Núcleo interno"


def test_capa_fuera_rango():
    with pytest.raises(ValueError):
        capa_a_profundidad(1000)


# ============================================================
# SISMOLOGÍA
# ============================================================

def test_velocidad_P():
    assert velocidad_onda_P() == Fraction(342)


def test_velocidad_S_cuadrado():
    v2 = velocidad_onda_S_cuadrado()
    assert isinstance(v2, Fraction)
    assert v2 == Fraction(342 ** 2, 3)


def test_relacion_vP_vS():
    assert relacion_vP_vS_cuadrado() == Fraction(3)


def test_magnitud_sismo():
    M = magnitud_sismo(9)
    assert isinstance(M, Fraction)


def test_magnitud_sismo_negativa():
    with pytest.raises(ValueError):
        magnitud_sismo(-1)


def test_energia_sismo_cuadrado():
    E2 = energia_sismo_cuadrado(1)
    assert isinstance(E2, Fraction)


def test_frecuencia_sismo_k_cero():
    f = frecuencia_sismo_k(0)
    assert f == Fraction(0)


def test_frecuencia_sismo_k_uno():
    f = frecuencia_sismo_k(1)
    assert isinstance(f, Fraction)
    # f = (81/2) · 324 · 1 · (16/9) = 23328
    assert f == Fraction(23328)


def test_frecuencia_sismo_k_dos():
    f = frecuencia_sismo_k(2)
    assert isinstance(f, Fraction)


def test_tiempo_viaje():
    assert tiempo_viaje(342, 342) == Fraction(1)


def test_tiempo_viaje_default():
    assert tiempo_viaje(684) == Fraction(2)


def test_ley_snell():
    s2 = ley_snell_sin_theta2(1, 1, 36)
    assert isinstance(s2, Fraction)


# ============================================================
# GEOMAGNETISMO
# ============================================================

def test_campo_geomagnetico():
    assert campo_geomagnetico() == Fraction(9)


def test_momento_dipolar():
    assert momento_dipolar() == Fraction(729)


def test_tiempo_inversion():
    assert tiempo_inversion_geomagnetica() == Fraction(9 ** 5)


def test_declinacion_magnetica():
    assert declinacion_magnetica_cuadrado(1, 1) == Fraction(1)


def test_declinacion_magnetica_cero():
    with pytest.raises(ValueError):
        declinacion_magnetica_cuadrado(0, 1)


# ============================================================
# GEOTERMIA
# ============================================================

def test_gradiente():
    assert gradiente_geotermico() == Fraction(1, 9)


def test_flujo_geotermico():
    assert flujo_geotermico(9) == Fraction(-1)


def test_numero_rayleigh():
    Ra = numero_rayleigh(1, 1, 1, 1, 1, 1, 1)
    assert Ra == Fraction(1)


def test_numero_rayleigh_cero():
    with pytest.raises(ValueError):
        numero_rayleigh(1, 1, 1, 1, 1, 0, 1)


# ============================================================
# GEODESIA
# ============================================================

def test_distancia_geodesica():
    assert distancia_geodesica_cuadrado(1, 1, 1) == Fraction(2)


# ============================================================
# MAREAS
# ============================================================

def test_rotacion_terrestre():
    assert rotacion_terrestre() == Fraction(1, 9)


def test_periodo_rotacion():
    T = periodo_rotacion()
    assert isinstance(T, Fraction)


def test_tiempo_precesion():
    assert tiempo_precesion() == Fraction(9 ** 5)


def test_periodo_marea():
    T = periodo_marea()
    assert isinstance(T, Fraction)


# ============================================================
# TECTÓNICA
# ============================================================

def test_velocidad_placa():
    assert velocidad_placa() == Fraction(9)


def test_velocidad_subduccion():
    assert velocidad_subduccion() == Fraction(9)


def test_velocidad_dorsal():
    assert velocidad_dorsal() == Fraction(9)


def test_deriva_continental_k_cero():
    v = deriva_continental(0)
    assert v == Fraction(9)


def test_deriva_continental_k_uno():
    v = deriva_continental(1)
    assert v == Fraction(9) * PHI9


def test_ciclo_wilson():
    assert ciclo_wilson() == Fraction(9 ** 5)


# ============================================================
# DUALIDAD
# ============================================================

def test_radio_plano():
    assert radio_plano_9(0) == R_T_9


def test_radio_plano_36():
    assert radio_plano_9(36) == R_T_9 * PHI9


def test_radio_plano_error():
    with pytest.raises(ValueError):
        radio_plano_9(10)


def test_radio_esferico():
    r = radio_esferico_9(0, 0)
    assert r == R_T_9


def test_radio_esferico_theta_error():
    with pytest.raises(ValueError):
        radio_esferico_9(10, 0)


# ============================================================
# COHERENCIA CON EL CANON
# ============================================================

def test_no_usa_math_sqrt():
    assert "math.sqrt(" not in _codigo_sin_comentarios()


def test_no_usa_np_linalg():
    assert "np.linalg" not in _codigo_sin_comentarios()


def test_no_usa_np_array():
    assert "np.array(" not in _codigo_sin_comentarios()


def test_no_usa_float_phi9():
    assert "float(PHI9)" not in _codigo_sin_comentarios()


def test_no_usa_6371():
    assert "6371" not in _codigo_sin_comentarios()


def test_no_usa_6674():
    assert "6.674" not in _codigo_sin_comentarios()


def test_no_usa_360():
    assert "360" not in _codigo_sin_comentarios()


def test_usa_fraction():
    assert "Fraction" in _source()


def test_usa_phi9_pi9():
    source = _source()
    assert "PHI9" in source
    assert "PI9" in source


def test_todos_fraction():
    assert isinstance(R_T_9, Fraction)
    assert isinstance(M_T_9, Fraction)
    assert isinstance(G_T_9, Fraction)
    assert isinstance(RHO_T_9, Fraction)
    assert isinstance(C_S9_GEO, Fraction)


# ============================================================
# CONSTANTES GEOFÍSICAS
# ============================================================

def test_constantes_geofisicas():
    c = constantes_geofisicas()
    assert "R_T_9" in c
    assert c["R_T_9"]["valor"] == "729"