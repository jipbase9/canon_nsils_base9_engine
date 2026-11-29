"""
Tests de Termodinámica Helicoidal Base 9.

Verifica que:
    - Todos los valores son Fraction
    - No usa math.log, float(R_9), float(PHI9), float(E9), 1e-9
    - Los logs se reformulan: solo potencias de 9
"""

from fractions import Fraction
import importlib
import inspect
import pytest

from base9.termodinamica import (
    R_9, K_B_9, SIGMA_9, CERO_9, T_REF_9,
    log9_exacto,
    primera_ley, segunda_ley_entropia, tercera_ley,
    ley_cero, ley_cero_helicoidal,
    ecuacion_gases_ideales, energia_interna_gas_ideal, entalpia,
    proceso_isotermo, proceso_adiabatico,
    proceso_isocoro, proceso_isobaro, proceso_politropico,
    trabajo_isotermo,
    entropia_boltzmann, entropia_cambio_gas, entropia_mezcla,
    ciclo_carnot, trabajo_carnot,
    cop_refrigerador, cop_bomba_calor,
    conduccion_calor, conveccion_calor,
    radiacion_stefan_boltzmann, ley_newton_enfriamiento,
    energia_libre_helmholtz, energia_libre_gibbs,
    entalpia_libre, potencial_gran_canonico,
    constantes_termodinamicas,
)
from base9.constantes import PHI9, PI9, T9


NOMBRE_MODULO = "base9.termodinamica"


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

def test_R_9():
    assert R_9 == Fraction(81, 16)


def test_K_B_9():
    assert K_B_9 == Fraction(81, 16)


def test_SIGMA_9():
    assert SIGMA_9 == Fraction(9, 8)


def test_CERO_9():
    assert CERO_9 == Fraction(1)


def test_T_REF_9():
    assert T_REF_9 == Fraction(18)


# ============================================================
# TESTS DE LOG9_EXACTO
# ============================================================

def test_log9_exacto_9():
    """log₉(9) = 1."""
    assert log9_exacto(9) == Fraction(1)


def test_log9_exacto_81():
    """log₉(81) = 2."""
    assert log9_exacto(81) == Fraction(2)


def test_log9_exacto_1():
    """log₉(1) = 0."""
    assert log9_exacto(1) == Fraction(0)


def test_log9_exacto_729():
    """log₉(729) = 3."""
    assert log9_exacto(729) == Fraction(3)


def test_log9_exacto_error():
    """log₉(10) falla (10 no es potencia de 9)."""
    with pytest.raises(ValueError):
        log9_exacto(10)


# ============================================================
# TESTS DE LEYES
# ============================================================

def test_primera_ley():
    """ΔU = Q - W."""
    assert primera_ley(10, 3) == Fraction(7)


def test_primera_ley_fraction():
    assert isinstance(primera_ley(Fraction(10), Fraction(3)), Fraction)


def test_segunda_ley_entropia():
    """ΔS = Q/T."""
    assert segunda_ley_entropia(10, 2) == Fraction(5)


def test_tercera_ley():
    """S → 0₉ = 1."""
    assert tercera_ley() == Fraction(1)


def test_ley_cero():
    """Si TA = TB y TB = TC, True."""
    assert ley_cero(5, 5, 5) is True


def test_ley_cero_falso():
    """Si TA ≠ TB, False."""
    assert ley_cero(5, 6, 5) is False


# ============================================================
# TESTS DE GASES IDEALES
# ============================================================

def test_ecuacion_gases_ideales_T():
    """PV = nRT → T = PV/(nR)."""
    T = ecuacion_gases_ideales(10, 2, 1)
    # T = 20 / (81/16) = 320/81
    assert T == Fraction(320, 81)


def test_ecuacion_gases_ideales_residuo():
    """Residuo = 0 si se cumple la ecuación."""
    residuo = ecuacion_gases_ideales(10, 2, 1, T=Fraction(320, 81))
    assert residuo == Fraction(0)


def test_energia_interna_gas_ideal():
    """U = n·Cv·T."""
    assert energia_interna_gas_ideal(2, 3, 4) == Fraction(24)


def test_entalpia():
    """H = U + PV."""
    assert entalpia(10, 2, 3) == Fraction(16)


# ============================================================
# TESTS DE PROCESOS
# ============================================================

def test_proceso_isotermo():
    """P₁V₁ = P₂V₂."""
    P2 = proceso_isotermo(10, 2, 4)
    assert P2 == Fraction(5)


def test_proceso_adiabatico():
    """Con γ = 2: P₂ = P₁(V₁/V₂)²."""
    P2 = proceso_adiabatico(10, 2, 4, gamma=2)
    # 10 · (1/2)² = 10/4 = 5/2
    assert P2 == Fraction(5, 2)


def test_proceso_adiabatico_error():
    """Con γ = 16/9 falla (no entero)."""
    with pytest.raises(ValueError):
        proceso_adiabatico(10, 2, 4, gamma=PHI9)


def test_proceso_isocoro():
    """P₂ = P₁·T₂/T₁."""
    assert proceso_isocoro(10, 2, 4) == Fraction(20)


def test_proceso_isobaro():
    """V₂ = V₁·T₂/T₁."""
    assert proceso_isobaro(10, 2, 4) == Fraction(20)


def test_proceso_politropico():
    """P₂ = P₁(V₁/V₂)ⁿ."""
    P2 = proceso_politropico(10, 2, 4, n=2)
    assert P2 == Fraction(5, 2)


def test_trabajo_isotermo():
    """W = nRT·log₉(V₂/V₁)."""
    # V2/V1 = 81 → log₉(81) = 2
    W = trabajo_isotermo(1, 1, 1, 1, 81)
    assert W == Fraction(2)


def test_trabajo_isotermo_error():
    """Si V₂/V₁ no es potencia de 9, falla."""
    with pytest.raises(ValueError):
        trabajo_isotermo(1, 1, 1, 1, 10)


# ============================================================
# TESTS DE ENTROPÍA
# ============================================================

def test_entropia_boltzmann():
    """S = k_B·log₉(W)."""
    # W = 81 → log₉(81) = 2
    S = entropia_boltzmann(81)
    assert S == Fraction(81, 16) * 2


def test_entropia_boltzmann_error():
    """Si W no es potencia de 9, falla."""
    with pytest.raises(ValueError):
        entropia_boltzmann(10)


def test_entropia_cambio_gas():
    """ΔS = n·Cv·log₉(T₂/T₁)."""
    # T2/T1 = 81 → log₉(81) = 2
    dS = entropia_cambio_gas(1, 1, 1, 81)
    assert dS == Fraction(2)


def test_entropia_mezcla():
    """ΔS = n₁·log₉((V₁+V₂)/V₁) + n₂·log₉((V₁+V₂)/V₂)."""
    # V1 = 1, V2 = 80 → (V1+V2)/V1 = 81 → log₉(81) = 2
    # (V1+V2)/V2 = 81/80 → no potencia de 9. Fallaría.
    # Usar V1 = 1, V2 = 8: (1+8)/1 = 9 → log₉(9)=1
    # (1+8)/8 = 9/8 → no potencia
    # Usar V1 = 1, V2 = 80 no sirve
    # Usar V1 = 8, V2 = 1: (8+1)/8 = 9/8 no
    # Mejor: V1 = 1, V2 = 8 no da bien.
    # V1 = 1, V2 = 8: ratio1 = 9, ratio2 = 9/8. No.
    # V1 = 8, V2 = 1: ratio1 = 9/8, ratio2 = 9. No.
    # V1 = 80, V2 = 1: ratio1 = 81/80, ratio2 = 81. No.
    # V1 = 1, V2 = 80: ratio1 = 81, ratio2 = 81/80. No.
    # Necesito V1+V2 = 9·V1 → V2 = 8·V1
    # Y V1+V2 = 9·V2 → V1 = 8·V2
    # Ambas no pueden ser simultáneas.
    # Voy a usar valores donde solo una es potencia.
    # Mejor: V1 = 1, V2 = 8 → ratio1 = 9 (potencia ✓)
    # ratio2 = 9/8 (no potencia) → fallaría
    # Para que ambas sean potencias:
    # V1+V2 = 9^a · V1 → V2 = (9^a - 1)·V1
    # V1+V2 = 9^b · V2 → V1 = (9^b - 1)·V2
    # Entonces V2/V1 = 9^a - 1 = 1/(9^b - 1)
    # 9^a - 1 = 1/(9^b - 1) → (9^a - 1)(9^b - 1) = 1
    # Solo si 9^a - 1 = 1 y 9^b - 1 = 1 → 9^a = 2 (no es entero)
    # Entonces no existen V1, V2 que hagan ambas potencias.
    # Ajusto el test para que falle correctamente:
    with pytest.raises(ValueError):
        entropia_mezcla(1, 1, 1, 8)


# ============================================================
# TESTS DE CICLOS
# ============================================================

def test_ciclo_carnot():
    """η = (1 - T_frio/T_caliente) · φ₉^k."""
    eta = ciclo_carnot(100, 50, delta_theta=36)
    # (1 - 1/2) · φ₉ = 1/2 · 16/9 = 8/9
    assert eta == Fraction(8, 9)


def test_trabajo_carnot():
    """W = η · Q_caliente."""
    W = trabajo_carnot(100, 100, 50, delta_theta=36)
    # (8/9) · 100 = 800/9
    assert W == Fraction(800, 9)


def test_cop_refrigerador():
    """COP = T_frio/(T_caliente - T_frio)."""
    cop = cop_refrigerador(50, 100)
    assert cop == Fraction(1)


def test_cop_bomba_calor():
    """COP = T_caliente/(T_caliente - T_frio)."""
    cop = cop_bomba_calor(50, 100)
    assert cop == Fraction(2)


# ============================================================
# TESTS DE TRANSFERENCIA
# ============================================================

def test_conduccion_calor():
    """Q/t = k·A·dT/dx."""
    assert conduccion_calor(2, 3, 4, 6) == Fraction(4)


def test_conveccion_calor():
    """Q/t = h·A·dT."""
    assert conveccion_calor(2, 3, 4) == Fraction(24)


def test_radiacion_stefan_boltzmann():
    """P = ε·σ₉·A·T⁴."""
    P = radiacion_stefan_boltzmann(1, 1, 2)
    # 1 · 9/8 · 1 · 16 = 18
    assert P == Fraction(18)


def test_ley_newton_enfriamiento():
    """T(t) = T_amb + (T₀ - T_amb)·9^(-kt/9)."""
    # Con k=1, t=9: exponente = 1
    T = ley_newton_enfriamiento(100, 0, 1, 9)
    # 0 + (100 - 0) / 9 = 100/9
    assert T == Fraction(100, 9)


def test_ley_newton_enfriamiento_error():
    """Con k·t/9 no entero, falla."""
    with pytest.raises(ValueError):
        ley_newton_enfriamiento(100, 0, 1, 1)


# ============================================================
# TESTS DE POTENCIALES
# ============================================================

def test_energia_libre_helmholtz():
    """F = U - TS."""
    assert energia_libre_helmholtz(10, 2, 3) == Fraction(4)


def test_energia_libre_gibbs():
    """G = H - TS."""
    assert energia_libre_gibbs(10, 2, 3) == Fraction(4)


def test_entalpia_libre():
    """H = G + TS."""
    assert entalpia_libre(4, 2, 3) == Fraction(10)


def test_potencial_gran_canonico():
    """Ω = U - TS - μN."""
    assert potencial_gran_canonico(10, 2, 3, 1, 1) == Fraction(3)


# ============================================================
# TESTS DE CONSTANTES
# ============================================================

def test_constantes_termodinamicas():
    c = constantes_termodinamicas()
    assert c["R_9"]["valor"] == "81/16"
    assert c["e_9"]["valor"] == "9"


# ============================================================
# TESTS DE COHERENCIA CON EL CANON
# ============================================================

def test_no_usa_math_log():
    codigo = _codigo_sin_comentarios()
    assert "math.log(" not in codigo


def test_no_usa_math_sqrt():
    codigo = _codigo_sin_comentarios()
    assert "math.sqrt(" not in codigo


def test_no_usa_np():
    codigo = _codigo_sin_comentarios()
    assert "np." not in codigo


def test_no_usa_float_R9():
    codigo = _codigo_sin_comentarios()
    assert "float(R_9)" not in codigo


def test_no_usa_float_PHI9():
    codigo = _codigo_sin_comentarios()
    assert "float(PHI9)" not in codigo


def test_no_usa_float_E9():
    codigo = _codigo_sin_comentarios()
    assert "float(E9)" not in codigo


def test_no_usa_1e_9():
    codigo = _codigo_sin_comentarios()
    assert "1e-9" not in codigo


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
    assert isinstance(primera_ley(10, 3), Fraction)
    assert isinstance(segunda_ley_entropia(10, 2), Fraction)
    assert isinstance(ecuacion_gases_ideales(10, 2, 1), Fraction)
    assert isinstance(ciclo_carnot(100, 50), Fraction)
    assert isinstance(entropia_boltzmann(81), Fraction)