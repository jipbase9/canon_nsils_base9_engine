"""
Tests de Cosmología Helicoidal Base 9 (v2.1).

Verifica que:
    - Todos los valores son Fraction
    - No usa math.sqrt, float(H0_9), float(G_9), float(C_9), float(E9)
    - Los exponentes fraccionarios se restringen a enteros
    - N_ESPECTRAL = 1 (entero, no 9/10)
    - espectro_potencia funciona por defecto con n = 1
"""

from fractions import Fraction
import importlib
import inspect
import pytest

from base9.cosmologia import (
    H0_9, G_9, C_9, T_CMB_9,
    OMEGA_MATERIA, OMEGA_RADIACION, OMEGA_VACIO, OMEGA_TOTAL,
    N_ESPECTRAL, X_HIDROGENO, Y_HELIO,
    constante_hubble, densidad_critica,
    parametro_densidad, parametro_densidad_materia,
    parametro_densidad_radiacion, parametro_densidad_vacio,
    densidad_total,
    ecuacion_friedmann,
    factor_escala, factor_escala_vacio,
    factor_escala_materia_cuadrado, factor_escala_radiacion_cuadrado,
    edad_universo,
    redshift, factor_escala_desde_z, velocidad_recesion,
    temperatura_cmb, temperatura_universo,
    abundancia_hidrogeno, abundancia_helio,
    densidad_materia_oscura, densidad_energia_oscura,
    densidad_energia_9, escalado_densidad,
    funcion_correlacion, espectro_potencia,
    horizonte_particula, horizonte_evento,
    distancia_comovil, tiempo_conformacional,
    constantes_cosmologicas,
)
from base9.constantes import PHI9, PI9


NOMBRE_MODULO = "base9.cosmologia"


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
# TESTS DE CONSTANTES
# ============================================================

def test_H0_9():
    assert H0_9 == Fraction(1, 9)


def test_G_9():
    assert G_9 == Fraction(81, 256)


def test_C_9():
    assert C_9 == Fraction(9)


def test_T_CMB_9():
    assert T_CMB_9 == Fraction(9, 4)


def test_OMEGA_MATERIA():
    assert OMEGA_MATERIA == Fraction(1, 4)


def test_OMEGA_VACIO():
    assert OMEGA_VACIO == Fraction(3, 4)


def test_OMEGA_TOTAL():
    assert OMEGA_TOTAL == Fraction(1)


def test_N_ESPECTRAL_ENTERO():
    """CORRECCIÓN CANÓNICA: N_ESPECTRAL = 1 (entero)."""
    assert N_ESPECTRAL == Fraction(1)
    assert N_ESPECTRAL.denominator == 1


# ============================================================
# TESTS DE HUBBLE Y DENSIDAD
# ============================================================

def test_constante_hubble():
    assert constante_hubble() == Fraction(1, 9)


def test_densidad_critica():
    """ρ_c = 3H²/(8π₉G₉)."""
    rho_c = densidad_critica()
    assert isinstance(rho_c, Fraction)


def test_parametro_densidad():
    """Ω = ρ/ρ_c."""
    omega = parametro_densidad(Fraction(1, 4), Fraction(1))
    assert omega == Fraction(1, 4)


def test_parametro_densidad_materia():
    assert parametro_densidad_materia() == Fraction(1, 4)


def test_parametro_densidad_vacio():
    assert parametro_densidad_vacio() == Fraction(3, 4)


def test_densidad_total():
    assert densidad_total() == Fraction(1)


# ============================================================
# TESTS DE FRIEDMANN
# ============================================================

def test_ecuacion_friedmann():
    """Con a=1, rho=1, k=0, Lambda=0."""
    resultado = ecuacion_friedmann(1, 1, k=0, Lambda=0)
    assert isinstance(resultado, Fraction)


def test_factor_escala_vacio():
    """Con H0·t = 9, a = 9^1 = 9."""
    a = factor_escala_vacio(9, H0=1)
    assert a == Fraction(9)


def test_factor_escala_vacio_error():
    """Con H0·t/9 no entero, falla."""
    with pytest.raises(ValueError):
        factor_escala_vacio(1, H0=1)


def test_factor_escala_materia_cuadrado():
    """Con t/t0 = 8 (cubo de 2), a² = 2⁴ = 16."""
    a2 = factor_escala_materia_cuadrado(8, t0=1)
    assert a2 == Fraction(16)


def test_factor_escala_materia_cuadrado_error():
    """Con t/t0 no cubo perfecto, falla."""
    with pytest.raises(ValueError):
        factor_escala_materia_cuadrado(2, t0=1)


def test_factor_escala_radiacion_cuadrado():
    """a² = t/t0."""
    a2 = factor_escala_radiacion_cuadrado(4, t0=1)
    assert a2 == Fraction(4)


# ============================================================
# TESTS DE EDAD
# ============================================================

def test_edad_universo():
    """t₀ = 1/H0 = 9."""
    t = edad_universo()
    assert t == Fraction(9)


# ============================================================
# TESTS DE REDSHIFT
# ============================================================

def test_redshift():
    """z = 1/a - 1."""
    z = redshift(1)
    assert z == Fraction(0)


def test_redshift_a_medio():
    """Con a = 1/2: z = 2 - 1 = 1."""
    z = redshift(Fraction(1, 2))
    assert z == Fraction(1)


def test_factor_escala_desde_z():
    """a = 1/(1+z)."""
    a = factor_escala_desde_z(1)
    assert a == Fraction(1, 2)


def test_velocidad_recesion():
    """v ≈ c·z."""
    v = velocidad_recesion(1)
    assert v == Fraction(9)


# ============================================================
# TESTS DE CMB
# ============================================================

def test_temperatura_cmb():
    assert temperatura_cmb() == Fraction(9, 4)


def test_temperatura_universo():
    """T(a) = T₀/a."""
    T = temperatura_universo(1)
    assert T == Fraction(9, 4)


def test_temperatura_universo_a_medio():
    """Con a = 1/2: T = (9/4)/(1/2) = 9/2."""
    T = temperatura_universo(Fraction(1, 2))
    assert T == Fraction(9, 2)


# ============================================================
# TESTS DE NUCLEOSÍNTESIS
# ============================================================

def test_abundancia_hidrogeno():
    assert abundancia_hidrogeno() == Fraction(3, 4)


def test_abundancia_helio():
    assert abundancia_helio() == Fraction(1, 4)


# ============================================================
# TESTS DE MATERIA Y ENERGÍA OSCURA
# ============================================================

def test_densidad_materia_oscura():
    assert densidad_materia_oscura() == Fraction(1, 4)


def test_densidad_energia_oscura():
    assert densidad_energia_oscura() == Fraction(3, 4)


def test_densidad_energia_9():
    rho = densidad_energia_9()
    assert isinstance(rho, Fraction)


def test_escalado_densidad():
    """ρ(a) = ρ₀ · a^(-3(1+w))."""
    rho = escalado_densidad(1, 2, w=1)
    # exponente = -3(1+1) = -6
    # ρ = 1 · 2^(-6) = 1/64
    assert rho == Fraction(1, 64)


def test_escalado_densidad_error():
    """Con w fraccionario, falla."""
    with pytest.raises(ValueError):
        escalado_densidad(1, 2, w=Fraction(1, 2))


# ============================================================
# TESTS DE ESTRUCTURA (CORREGIDOS)
# ============================================================

def test_funcion_correlacion():
    """ξ(r) = (r/r0)^(-2)."""
    xi = funcion_correlacion(2, r0=1, n=2)
    # 2^(-2) = 1/4
    assert xi == Fraction(1, 4)


def test_funcion_correlacion_error():
    """Con n fraccionario, falla."""
    with pytest.raises(ValueError):
        funcion_correlacion(2, r0=1, n=Fraction(1, 2))


def test_espectro_potencia():
    """P(k) = k^n con n entero."""
    P = espectro_potencia(2, n=2)
    assert P == Fraction(4)


def test_espectro_potencia_default():
    """CORRECCIÓN CANÓNICA: P(k) = k^1 con n = N_ESPECTRAL = 1."""
    P = espectro_potencia(2)  # usa N_ESPECTRAL = 1
    assert P == Fraction(2)


def test_espectro_potencia_error():
    """Con n fraccionario (1/2), falla."""
    with pytest.raises(ValueError):
        espectro_potencia(2, n=Fraction(1, 2))


# ============================================================
# TESTS DE HORIZONTE
# ============================================================

def test_horizonte_particula():
    """d_H = c·t."""
    d = horizonte_particula(1)
    assert d == Fraction(9)


def test_horizonte_evento():
    """d_evento = c/H0."""
    d = horizonte_evento()
    # 9 / (1/9) = 81
    assert d == Fraction(81)


def test_distancia_comovil():
    """d_C ≈ (c/H0)·z."""
    d = distancia_comovil(1)
    assert d == Fraction(81)


def test_tiempo_conformacional():
    """η ≈ -1/(H0·a)."""
    eta = tiempo_conformacional(1, 1)
    assert eta == Fraction(-9)


# ============================================================
# TESTS DE CONSTANTES
# ============================================================

def test_constantes_cosmologicas():
    c = constantes_cosmologicas()
    assert c["H0_9"]["valor"] == "1/9"
    assert c["OMEGA_TOTAL"]["valor"] == "1"


# ============================================================
# TESTS DE COHERENCIA CON EL CANON
# ============================================================

def test_no_usa_math_sqrt():
    codigo = _codigo_sin_comentarios()
    assert "math.sqrt(" not in codigo


def test_no_usa_math_log():
    codigo = _codigo_sin_comentarios()
    assert "math.log(" not in codigo


def test_no_usa_float_h0():
    codigo = _codigo_sin_comentarios()
    assert "float(H0_9)" not in codigo


def test_no_usa_float_g9():
    codigo = _codigo_sin_comentarios()
    assert "float(G_9)" not in codigo


def test_no_usa_float_c9():
    codigo = _codigo_sin_comentarios()
    assert "float(C_9)" not in codigo


def test_no_usa_float_pi9():
    codigo = _codigo_sin_comentarios()
    assert "float(PI9)" not in codigo


def test_no_usa_float_e9():
    codigo = _codigo_sin_comentarios()
    assert "float(E9)" not in codigo


def test_no_usa_np():
    codigo = _codigo_sin_comentarios()
    assert "np." not in codigo


def test_no_usa_360():
    codigo = _codigo_sin_comentarios()
    assert "360" not in codigo


def test_no_usa_pi_euclidiano():
    codigo = _codigo_sin_comentarios()
    assert "3.14" not in codigo


def test_usa_fraction():
    source = _source()
    assert "Fraction" in source


def test_todos_los_valores_son_fraction():
    assert isinstance(constante_hubble(), Fraction)
    assert isinstance(densidad_critica(), Fraction)
    assert isinstance(edad_universo(), Fraction)
    assert isinstance(redshift(2), Fraction)
    assert isinstance(velocidad_recesion(1), Fraction)
    assert isinstance(temperatura_cmb(), Fraction)
    assert isinstance(horizonte_particula(1), Fraction)