"""
Tests de Física Helicoidal Base 9 (v3.0).

REGLA FUNDAMENTAL:
    - TODO en base 9, cero euclidiano
    - Solo Fraction e int (sin floats en el motor)
    - CS9 = 342 m/s₁₀ = 420₉
    - Θ₉ = 324° (no 360°, no 2π)
    - Nivel de intensidad y presión son frecuencias (no logaritmos)
    - factor_radial solo acepta θ múltiplo de 36°

Verifica que:
    - Todos los valores son Fraction (fracciones exactas)
    - No usa np.sin, np.cos, np.linspace, math.log
    - No usa 2*PI9 (corregido a THETA9)
    - No usa ** (potencia euclidiana)
    - nivel_intensidad y nivel_presion usan f₀·(I/I₀)
    - La onda helicoidal redondea a la retícula de 36°
    - factor_radial solo acepta k entero (θ múltiplo de 36°)
"""

from fractions import Fraction
import importlib
import inspect
import pytest

from base9.fisica import (
    H9, G9, ALPHA9, K_B9, Z_AIRE_9,
    onda_helicoidal,
    onda_2d,
    onda_3d,
    longitud_onda_helicoidal,
    periodo_helicoidal,
    frecuencia_angular,
    numero_onda,
    frecuencia_fundamental,
    velocidad_sonido,
    impedancia_acustica,
    impedancia_aire,
    intensidad_acustica,
    potencia_acustica,
    nivel_intensidad,
    nivel_presion,
    frecuencias_octava,
    doppler_binaural,
    energia_cinetica,
    energia_potencial,
    energia_total,
    fuerza_newton_helicoidal,
    momentum_lineal,
    energia_reposo,
    constantes_fisicas,
)
from base9.constantes import PHI9, PI9, THETA9, U9, CS9, C9, F0


# ============================================================
# UTILIDADES
# ============================================================

NOMBRE_MODULO = "base9.fisica"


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

def test_H9():
    assert H9 == Fraction(81, 16)


def test_G9():
    assert G9 == Fraction(81, 256)


def test_ALPHA9():
    assert ALPHA9 == Fraction(8, 121)


def test_K_B9():
    assert K_B9 == Fraction(81, 16)


def test_Z_AIRE_9():
    """Z_aire = ρ·CS9 con CS9 = 342 (420₉)."""
    assert Z_AIRE_9 == Fraction(342)


def test_constantes_fisicas_incluye_h9():
    """La tabla debe incluir ℏ₉ = 81/16."""
    consts = constantes_fisicas()
    assert "h9" in consts
    assert "81/16" in consts["h9"]["valor"]


def test_constantes_fisicas_incluye_alpha9():
    """La tabla debe incluir α₉ = 8/121."""
    consts = constantes_fisicas()
    assert "alpha9" in consts
    assert "8/121" in consts["alpha9"]["valor"]


def test_constantes_fisicas_incluye_k_b9():
    """La tabla debe incluir K_B9 = 81/16."""
    consts = constantes_fisicas()
    assert "K_B9" in consts
    assert "81/16" in consts["K_B9"]["valor"]


# ============================================================
# TESTS DE ONDA HELICOIDAL
# ============================================================

def test_onda_helicoidal_frac():
    """La onda devuelve Fraction."""
    resultado = onda_helicoidal(1, 1, 1, 0, 0)
    assert isinstance(resultado, Fraction)


def test_onda_helicoidal_amplitud_cero():
    """Con A=0, resultado = 0."""
    resultado = onda_helicoidal(0, 1, 1, 36, 0)
    assert resultado == Fraction(0)


def test_onda_helicoidal_en_reticula():
    """En x=36, t=0, k=1, omega=1: fase=36, sin9(36)=4/9."""
    resultado = onda_helicoidal(1, 1, 1, 36, 0)
    assert resultado == Fraction(4, 9)


def test_onda_helicoidal_amplitud():
    """Con A=5, resultado = 5 * sin9(fase)."""
    resultado = onda_helicoidal(5, 1, 1, 36, 0)
    assert resultado == Fraction(5) * Fraction(4, 9)


def test_onda_helicoidal_redondeo_reticula():
    """Fase no múltiplo de 36 se redondea al múltiplo más cercano."""
    # x=18, k=1, omega=0, t=0 → fase=18, redondeada a 0 → sin9(0)=0
    resultado = onda_helicoidal(1, 1, 1, 18, 0)
    assert resultado == Fraction(0)


def test_onda_2d():
    """Onda 2D devuelve lista de tuplas."""
    resultados = onda_2d(1, 1, 1, 0, 72, 0)
    assert len(resultados) == 3
    for x, psi in resultados:
        assert isinstance(x, Fraction)
        assert isinstance(psi, Fraction)


def test_onda_2d_error_no_reticula():
    """x_inicio no múltiplo de 36 debe fallar."""
    with pytest.raises(ValueError):
        onda_2d(1, 1, 1, 10, 72, 0)


def test_onda_3d():
    """Onda 3D devuelve lista de tuplas."""
    resultados = onda_3d(1, 1, 1, 0, 36, 0, 36, 0)
    assert len(resultados) == 4
    for x, y, psi in resultados:
        assert isinstance(x, Fraction)
        assert isinstance(y, Fraction)
        assert isinstance(psi, Fraction)


def test_onda_3d_error_no_reticula():
    """y_fin no múltiplo de 36 debe fallar."""
    with pytest.raises(ValueError):
        onda_3d(1, 1, 1, 0, 36, 0, 50, 0)


# ============================================================
# TESTS DE PARÁMETROS DE ONDA (CORREGIDOS v3.0)
# ============================================================

def test_longitud_onda():
    """λ₉ = CS9 / f con CS9 = 342 m/s (420₉)."""
    resultado = longitud_onda_helicoidal(1)
    assert resultado == Fraction(342)
    assert isinstance(resultado, Fraction)


def test_longitud_onda_2():
    """λ₉ con f=2 y CS9 = 342: λ = 342/2 = 171."""
    resultado = longitud_onda_helicoidal(2)
    assert resultado == Fraction(171)


def test_periodo():
    """T₉ = 1/f."""
    resultado = periodo_helicoidal(2)
    assert resultado == Fraction(1, 2)


def test_frecuencia_angular_usa_theta9():
    """
    CORRECCIÓN v3.0: ω₉ = Θ₉ · f = 324 · f (NO 2π · f).
    Con f=1: ω₉ = 324.
    """
    resultado = frecuencia_angular(1)
    assert resultado == Fraction(324)
    assert resultado == THETA9


def test_frecuencia_angular_no_usa_2pi():
    """La frecuencia angular NO debe ser 2·π₉·f."""
    resultado = frecuencia_angular(1)
    dos_pi9 = 2 * PI9
    assert resultado != dos_pi9


def test_numero_onda_usa_theta9():
    """
    CORRECCIÓN v3.0: k₉ = Θ₉ / λ₉ = 324 / λ₉ (NO 2π / λ).
    Con f=1: λ₉ = 342, k₉ = 324/342 = 54/57 = 18/19.
    """
    resultado = numero_onda(1)
    lambda9 = longitud_onda_helicoidal(1)
    assert resultado == THETA9 / lambda9
    assert resultado == Fraction(324, 342)
    assert resultado == Fraction(18, 19)


def test_numero_onda_no_usa_2pi():
    """El número de onda NO debe ser 2·π₉ / λ₉."""
    resultado = numero_onda(1)
    lambda9 = longitud_onda_helicoidal(1)
    dos_pi9_sobre_lambda = 2 * PI9 / lambda9
    assert resultado != dos_pi9_sobre_lambda


# ============================================================
# TESTS DE ACÚSTICA
# ============================================================

def test_frecuencia_fundamental():
    assert frecuencia_fundamental() == F0


def test_velocidad_sonido():
    """c_s,9 = 342 m/s (420₉)."""
    assert velocidad_sonido() == CS9
    assert velocidad_sonido() == Fraction(342)


def test_impedancia_acustica():
    """Z = ρ·CS9 con CS9 = 342."""
    resultado = impedancia_acustica(1)
    assert resultado == Fraction(342)


def test_impedancia_aire():
    """Z_aire = CS9 = 342 m/s (420₉)."""
    assert impedancia_aire() == Fraction(342)


def test_intensidad_acustica():
    """I = 1/(2·CS9) con CS9 = 342: I = 1/684."""
    resultado = intensidad_acustica(1, 1)
    assert resultado == Fraction(1) / (2 * Fraction(342))
    assert resultado == Fraction(1, 684)
    assert isinstance(resultado, Fraction)


def test_potencia_acustica():
    resultado = potencia_acustica(2, 3)
    assert resultado == Fraction(6)


# ============================================================
# TESTS DE NIVEL (CORREGIDOS v3.0: frecuencia, no logaritmo)
# ============================================================

def test_nivel_intensidad_es_frecuencia():
    """
    CORRECCIÓN v3.0: L₉ = f₀ · (I/I₀) en Hz.
    Con I=81, I₀=1: L₉ = 40.5 · 81 = 3280.5 = 6561/2.
    """
    resultado = nivel_intensidad(81)
    assert resultado == F0 * 81
    assert resultado == Fraction(6561, 2)
    assert isinstance(resultado, Fraction)


def test_nivel_intensidad_ratio_1():
    """Con I=I₀: L₉ = f₀ · 1 = 40.5."""
    resultado = nivel_intensidad(1)
    assert resultado == F0


def test_nivel_intensidad_no_usa_logaritmo():
    """El nivel de intensidad NO debe ser 10·log₉(I/I₀)."""
    resultado = nivel_intensidad(81)
    # Un logaritmo daría 20 (10·log₉(81) = 10·2 = 20)
    assert resultado != Fraction(20)


def test_nivel_presion_es_frecuencia():
    """
    CORRECCIÓN v3.0: L₉ = f₀ · (p/p₀) en Hz.
    Con p=81, p₀=1: L₉ = 40.5 · 81 = 6561/2.
    """
    resultado = nivel_presion(81)
    assert resultado == F0 * 81
    assert resultado == Fraction(6561, 2)


def test_nivel_presion_no_usa_logaritmo():
    """El nivel de presión NO debe ser 20·log₉(p/p₀)."""
    resultado = nivel_presion(81)
    # Un logaritmo daría 40 (20·log₉(81) = 20·2 = 40)
    assert resultado != Fraction(40)


def test_nivel_intensidad_no_falla_con_cualquier_ratio():
    """
    CORRECCIÓN v3.0: ya no se restringe a potencias de 9.
    nivel_intensidad(54) ahora es válido (f₀ · 54).
    """
    resultado = nivel_intensidad(54)
    assert resultado == F0 * 54
    assert resultado == Fraction(2187)


# ============================================================
# TESTS DE FRECUENCIAS DE OCTAVA
# ============================================================

def test_frecuencias_octava():
    """La octava 0 tiene 12 frecuencias."""
    freqs = frecuencias_octava(0)
    assert len(freqs) == 12
    # MI en la octava 0 = 40.5 = 81/2
    assert freqs[0] == Fraction(81, 2)


def test_frecuencias_octava_todas_fraction():
    freqs = frecuencias_octava(0)
    for f in freqs:
        assert isinstance(f, Fraction)


# ============================================================
# TESTS DE DOPPLER (CORREGIDOS v3.0)
# ============================================================

def test_doppler_binaural_estacionario():
    """Con v_obs = v_src = 0, f_obs = f_src · φ₉^k."""
    resultado = doppler_binaural(1, 0, 0, theta=36)
    assert resultado == PHI9  # φ₉^1 = 16/9


def test_doppler_binaural_theta_0():
    """Con theta = 0, factor = 1."""
    resultado = doppler_binaural(1, 0, 0, theta=0)
    assert resultado == Fraction(1)


def test_doppler_binaural_theta_72():
    """Con theta = 72, factor = φ₉^2 = 256/81."""
    resultado = doppler_binaural(1, 0, 0, theta=72)
    assert resultado == PHI9 ** 2


def test_doppler_binaural_es_fraction():
    resultado = doppler_binaural(1, 0, 0, theta=36)
    assert isinstance(resultado, Fraction)


def test_doppler_binaural_error_theta_no_multiplo_36():
    """CORRECCIÓN v3.0: θ debe ser múltiplo de 36 (k entero)."""
    with pytest.raises(ValueError):
        doppler_binaural(1, 0, 0, theta=45)


# ============================================================
# TESTS DE MECÁNICA (CORREGIDOS v3.0)
# ============================================================

def test_energia_cinetica():
    """E_c = (1/2) · m · v² · φ₉^k."""
    resultado = energia_cinetica(1, 1, theta=36)
    assert resultado == Fraction(1, 2) * PHI9


def test_energia_cinetica_theta_0():
    """Con theta = 0, factor = 1."""
    resultado = energia_cinetica(1, 1, theta=0)
    assert resultado == Fraction(1, 2)


def test_energia_cinetica_error_theta_no_multiplo_36():
    """CORRECCIÓN v3.0: θ debe ser múltiplo de 36."""
    with pytest.raises(ValueError):
        energia_cinetica(1, 1, theta=45)


def test_energia_potencial():
    resultado = energia_potencial(2, 3, 4)
    assert resultado == Fraction(24)


def test_energia_total():
    """E_total = E_c + E_p."""
    resultado = energia_total(1, 1, 1, 1, theta=36)
    Ec = energia_cinetica(1, 1, theta=36)
    Ep = energia_potencial(1, 1, 1)
    assert resultado == Ec + Ep


def test_fuerza_newton():
    resultado = fuerza_newton_helicoidal(2, 3)
    assert resultado == Fraction(6)


def test_momentum_lineal():
    resultado = momentum_lineal(2, 3)
    assert resultado == Fraction(6)


def test_energia_reposo():
    """E₀ = m · c₉² = m · 81."""
    resultado = energia_reposo(1)
    assert resultado == Fraction(81)


def test_energia_reposo_masa_5():
    resultado = energia_reposo(5)
    assert resultado == Fraction(405)


# ============================================================
# TESTS DE COHERENCIA CON EL CANON (v3.0)
# ============================================================

def test_no_usa_np_sin():
    codigo = _codigo_sin_comentarios()
    assert "np.sin(" not in codigo
    assert "np.cos(" not in codigo
    assert "np.linspace(" not in codigo


def test_no_usa_math_log():
    codigo = _codigo_sin_comentarios()
    assert "math.log(" not in codigo


def test_no_usa_2_pi9():
    """CORRECCIÓN v3.0: no debe haber '2 * PI9' en el código."""
    codigo = _codigo_sin_comentarios()
    assert "2 * PI9" not in codigo
    assert "2*PI9" not in codigo


def test_no_usa_potencia_euclidiana():
    """CORRECCIÓN v3.0: no debe haber '** 2' ni '**2'."""
    codigo = _codigo_sin_comentarios()
    assert "** 2" not in codigo
    assert "**2" not in codigo


def test_no_usa_360():
    codigo = _codigo_sin_comentarios()
    assert "360" not in codigo


def test_no_usa_pi_euclidiano():
    codigo = _codigo_sin_comentarios()
    assert "3.14" not in codigo
    assert "3.14159" not in codigo


def test_no_usa_float():
    codigo = _codigo_sin_comentarios()
    # No debe haber float( en el código
    assert "float(" not in codigo


def test_no_usa_logaritmo():
    """CORRECCIÓN v3.0: no debe haber logaritmos en nivel_intensidad/presion."""
    source = _source()
    # Buscar 'log' en el código (excepto en docstrings)
    codigo = _codigo_sin_comentarios()
    assert "log(" not in codigo
    assert "log₉" not in codigo.replace("nivel_intensidad", "").replace("nivel_presion", "")


def test_usa_factor_radial_entero():
    """CORRECCIÓN v3.0: debe usar _factor_radial_entero."""
    source = _source()
    assert "_factor_radial_entero" in source


def test_todos_los_valores_son_fraction():
    """Verifica que varias funciones devuelven Fraction."""
    assert isinstance(onda_helicoidal(1, 1, 1, 36, 0), Fraction)
    assert isinstance(longitud_onda_helicoidal(1), Fraction)
    assert isinstance(periodo_helicoidal(1), Fraction)
    assert isinstance(frecuencia_angular(1), Fraction)
    assert isinstance(numero_onda(1), Fraction)
    assert isinstance(impedancia_acustica(1), Fraction)
    assert isinstance(intensidad_acustica(1, 1), Fraction)
    assert isinstance(nivel_intensidad(81), Fraction)
    assert isinstance(nivel_presion(81), Fraction)
    assert isinstance(doppler_binaural(1, 0, 0), Fraction)
    assert isinstance(energia_cinetica(1, 1), Fraction)
    assert isinstance(energia_reposo(1), Fraction)


# ============================================================
# TESTS DE CS9 EN FÍSICA (coherencia con el canon)
# ============================================================

def test_cs9_es_342():
    """CS9 = 342 m/s₁₀ (420₉)."""
    assert CS9 == 342


def test_cs9_en_base9():
    """342 decimal = 420 en base 9."""
    from base9.conversion import a_base9
    assert a_base9(342) == "420"


def test_velocidad_sonido_es_342():
    """La velocidad del sonido del canon es 342 m/s."""
    assert velocidad_sonido() == Fraction(342)


def test_impedancia_y_velocidad_coherentes():
    """Z_aire = ρ · c_s con ρ = 1 → Z_aire = c_s = 342."""
    assert impedancia_aire() == velocidad_sonido()
    assert impedancia_aire() == Fraction(342)


def test_longitud_onda_inversa_con_frecuencia():
    """λ = CS9 / f. Con CS9 = 342: λ·f = CS9."""
    for f in [1, 2, 3, 6, 9]:
        lambda9 = longitud_onda_helicoidal(f)
        assert lambda9 * Fraction(f) == Fraction(342)


# ============================================================
# TESTS DE FRECUENCIA ANGULAR Y NÚMERO DE ONDA (v3.0)
# ============================================================

def test_frecuencia_angular_es_theta9_por_f():
    """ω₉ = Θ₉ · f = 324 · f."""
    for f in [1, 2, 3, 6, 9]:
        assert frecuencia_angular(f) == THETA9 * Fraction(f)


def test_numero_onda_es_theta9_sobre_lambda():
    """k₉ = Θ₉ / λ₉ = 324 / λ₉."""
    for f in [1, 2, 3, 6, 9]:
        lambda9 = longitud_onda_helicoidal(f)
        assert numero_onda(f) == THETA9 / lambda9


def test_frecuencia_angular_y_numero_onda_coherentes():
    """ω₉ / k₉ = (Θ₉·f) / (Θ₉/λ₉) = f · λ₉ = CS9 = 342."""
    for f in [1, 2, 3]:
        omega = frecuencia_angular(f)
        k = numero_onda(f)
        # ω/k = (324·f) / (324/λ) = f·λ = CS9
        assert omega / k == Fraction(342)


# ============================================================
# TESTS DE NIVEL (v3.0: frecuencia, no logaritmo)
# ============================================================

def test_nivel_intensidad_es_lineal():
    """L₉(I) = f₀ · I es lineal en I."""
    for I in [1, 2, 3, 6, 9, 18, 27]:
        assert nivel_intensidad(I) == F0 * Fraction(I)


def test_nivel_presion_es_lineal():
    """L₉(p) = f₀ · p es lineal en p."""
    for p in [1, 2, 3, 6, 9, 18, 27]:
        assert nivel_presion(p) == F0 * Fraction(p)


def test_nivel_intensidad_con_I0():
    """L₉(I, I₀) = f₀ · (I/I₀)."""
    assert nivel_intensidad(81, 9) == F0 * 9
    assert nivel_intensidad(162, 2) == F0 * 81


# ============================================================
# RESUMEN
# ============================================================

def test_resumen():
    """Imprime un resumen de los tests de física v3.0."""
    print("\n📊 RESUMEN TESTS FÍSICA v3.0:")
    print("   - Constantes: H9, G9, ALPHA9, K_B9, Z_AIRE_9")
    print("   - Ondas: onda_helicoidal, onda_2d, onda_3d")
    print("   - Parámetros: λ₉, T₉, ω₉, k₉ (con Θ₉=324°)")
    print("   - Acústica: Z, I, P, L (frecuencia)")
    print("   - Mecánica: Ec, Ep, Et, F, p, E₀")
    print("   - Coherencia: sin 2π, sin 360, sin log, sin **")
    print()