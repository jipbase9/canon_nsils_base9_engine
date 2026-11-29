"""
Tests de constantes del Sistema Base 9 Helicoidal.

REGLA FUNDAMENTAL:
    - TODO en base 9, cero euclidiano
    - Solo Fraction e int (sin floats)
    - Constantes del canon: PHI9, PSI9, DELTA9, PI9, T9, E9, N09, F0, CS9, C9
    - Retícula de 36° (U9) y círculo pleno 324° (THETA9)

NOTA SOBRE Fraction Y CS9:
    CS9 se declara como Fraction(684, 2), pero Python normaliza
    automáticamente a Fraction(342, 1) al construir el objeto.
    Por eso los tests verifican el valor (342) y no la forma
    literal (684/2), que solo existe en el código fuente.

Verifica:
    - Valores exactos de cada constante del canon
    - Relaciones internas (φ₉² = π₉, φ₉·ψ₉ = T₉, F₀ = e₉²/2, ...)
    - Tipos de dato (Fraction, int) — sin floats
    - Ausencia de contaminación euclidiana
    - Coherencia de NOMBRES con las constantes reales
    - Equivalencia de CS9 con la notación 420₉ del canon
"""

from fractions import Fraction

import pytest

from base9.constantes import (
    PHI9, PSI9, DELTA9,
    PI9, T9, E9, N09,
    F0, CS9, C9,
    U9, THETA9,
    NOMBRES,
)


# ============================================================
# 1. VALORES EXACTOS DE CADA CONSTANTE
# ============================================================

def test_phi9():
    """φ₉ = 16/9."""
    assert PHI9 == Fraction(16, 9)
    assert isinstance(PHI9, Fraction)


def test_psi9():
    """ψ₉ = 3/16."""
    assert PSI9 == Fraction(3, 16)
    assert isinstance(PSI9, Fraction)


def test_delta9():
    """δ₉ = 229/144."""
    assert DELTA9 == Fraction(229, 144)
    assert isinstance(DELTA9, Fraction)


def test_pi9():
    """π₉ = 256/81."""
    assert PI9 == Fraction(256, 81)
    assert isinstance(PI9, Fraction)


def test_t9():
    """T₉ = 1/3."""
    assert T9 == Fraction(1, 3)
    assert isinstance(T9, Fraction)


def test_e9():
    """e₉ = 9."""
    assert E9 == Fraction(9, 1)
    assert isinstance(E9, Fraction)


def test_n09():
    """N₀₉ = 9/10."""
    assert N09 == Fraction(9, 10)
    assert isinstance(N09, Fraction)


def test_f0():
    """F₀ = 81/2 = 40.5 Hz (Fraction puro, sin float)."""
    assert F0 == Fraction(81, 2)
    assert F0 == Fraction(405, 10)
    assert isinstance(F0, Fraction)


def test_cs9():
    """
    CS9 = 684/2 = 342 m/s₁₀ = 420₉.

    Se declara como Fraction(684, 2) pero Python normaliza
    a Fraction(342, 1). Verificamos el valor efectivo.
    """
    assert CS9 == Fraction(684, 2)   # forma declarada
    assert CS9 == Fraction(342, 1)   # forma normalizada
    assert CS9 == 342                # valor decimal
    assert isinstance(CS9, Fraction)


def test_c9():
    """c₉ = 9."""
    assert C9 == 9
    assert isinstance(C9, int)


def test_u9():
    """u₉ = 36°."""
    assert U9 == 36
    assert isinstance(U9, int)


def test_theta9():
    """Θ₉ = 324°."""
    assert THETA9 == 324
    assert isinstance(THETA9, int)


# ============================================================
# 2. RELACIONES INTERNAS DEL CANON
# ============================================================

def test_pi9_es_phi9_cuadrado():
    """π₉ = φ₉² (relación fundamental)."""
    assert PI9 == PHI9 ** 2


def test_delta9_es_phi9_menos_psi9():
    """δ₉ = φ₉ - ψ₉."""
    assert DELTA9 == PHI9 - PSI9


def test_phi9_por_psi9_es_t9():
    """φ₉ · ψ₉ = T₉ (relación de conjugación)."""
    assert PHI9 * PSI9 == T9


def test_phi9_mas_psi9():
    """φ₉ + ψ₉ = 283/144."""
    assert PHI9 + PSI9 == Fraction(283, 144)


def test_theta9_es_9_veces_u9():
    """Θ₉ = 9 · u₉."""
    assert THETA9 == 9 * U9


def test_f0_deriva_de_e9():
    """F₀ = e₉² / 2."""
    assert F0 == E9 ** 2 / 2


def test_n09_deriva_de_e9():
    """N₀₉ = e₉ / 10."""
    assert N09 == E9 / 10


def test_n09_es_uno_menos_un_decimo():
    """N₀₉ = 1 - 1/10."""
    assert N09 == 1 - Fraction(1, 10)


# ============================================================
# 3. CS9: EQUIVALENCIA BASE 9 / BASE 10
# ============================================================

def test_cs9_equivalencia_base9():
    """420₉ = 342₁₀ (verificación del canon)."""
    from base9.conversion import a_base10
    assert a_base10("420") == 342
    assert CS9 == 342


def test_cs9_en_base9():
    """CS9 (342 decimal) se escribe 420 en base 9."""
    from base9.conversion import a_base9
    assert a_base9(342) == "420"


def test_cs9_es_fraction_puro():
    """
    CS9 debe ser Fraction, no float ni int.

    Python normaliza Fraction(684, 2) → Fraction(342, 1):
    el numerador efectivo es 342 y el denominador es 1.
    """
    assert isinstance(CS9, Fraction)
    assert not isinstance(CS9, float)
    # Python normaliza la fracción al construirla
    assert CS9.numerator == 342
    assert CS9.denominator == 1


def test_cs9_normalizado():
    """
    Fraction normaliza automáticamente:
        Fraction(684, 2) → Fraction(342, 1)

    Verificamos que el valor efectivo es 342.
    """
    assert CS9.numerator == 342
    assert CS9.denominator == 1
    assert CS9.numerator % 2 == 0  # 342 es par


def test_cs9_expresion_fraction():
    """
    CS9 se declara como Fraction(684, 2) en constantes.py,
    pero Python lo normaliza a Fraction(342, 1).

    Verificamos que ambas formas son iguales (mismo número).
    """
    assert CS9 == Fraction(684, 2)   # forma declarada
    assert CS9 == Fraction(342, 1)   # forma normalizada
    assert CS9 == 342                # valor decimal


def test_cs9_divisible_por_2_en_forma_declarada():
    """
    La forma declarada del canon es 684/2.
    Verificamos que 684 es divisible por 2 (numerador original).
    """
    # 684 = 2 · 342
    assert 684 % 2 == 0
    assert 684 // 2 == 342
    assert CS9 == Fraction(684, 2)


# ============================================================
# 4. PROHIBICIÓN EUCLIDIANA (a nivel de valores)
# ============================================================

def test_pi9_no_es_pi_euclidiano():
    """π₉ ≠ π euclidiano."""
    assert PI9 != Fraction(3141592653589793, 10**15)
    assert float(PI9) - 3.141592653589793 > Fraction(1, 100)


def test_phi9_no_es_phi_euclidiano():
    """φ₉ ≠ φ euclidiano."""
    assert PHI9 != Fraction(1618033988749895, 10**15)
    assert float(PHI9) - 1.618033988749895 > Fraction(1, 10)


def test_e9_no_es_e_euclidiano():
    """e₉ ≠ e euclidiano."""
    assert E9 != Fraction(2718281828459045, 10**15)
    assert float(E9) - 2.718281828459045 > 5


def test_c9_no_es_c_euclidiana():
    """c₉ ≠ c euclidiana."""
    assert C9 != 299792458
    assert abs(C9 - 299792458) > 1


def test_theta9_no_es_360():
    """Θ₉ ≠ 360°."""
    assert THETA9 != 360
    assert THETA9 == 324


# ============================================================
# 5. TIPOS DE DATO (canon puro)
# ============================================================

def test_constantes_algebraicas_son_fraction():
    """Todas las constantes algebraicas son Fraction."""
    for nombre, valor in [
        ("PHI9", PHI9), ("PSI9", PSI9), ("DELTA9", DELTA9),
        ("PI9", PI9), ("T9", T9), ("E9", E9), ("N09", N09),
        ("F0", F0), ("CS9", CS9),
    ]:
        assert isinstance(valor, Fraction), f"{nombre} debe ser Fraction"


def test_constantes_enteras_son_int():
    """Las constantes enteras son int."""
    for nombre, valor in [
        ("C9", C9), ("U9", U9), ("THETA9", THETA9),
    ]:
        assert isinstance(valor, int), f"{nombre} debe ser int"
        assert not isinstance(valor, bool), f"{nombre} no debe ser bool"


def test_no_hay_floats_en_constantes():
    """Ninguna constante algebraica es float."""
    for nombre, valor in [
        ("PHI9", PHI9), ("PSI9", PSI9), ("DELTA9", DELTA9),
        ("PI9", PI9), ("T9", T9), ("E9", E9), ("N09", N09),
        ("F0", F0), ("CS9", CS9),
    ]:
        assert not isinstance(valor, float), \
            f"{nombre} no debe ser float"


# ============================================================
# 6. COHERENCIA DE NOMBRES
# ============================================================

def test_nombres_cubre_todas_las_constantes():
    """NOMBRES debe incluir todas las constantes exportadas."""
    esperadas = {
        "PHI9", "PSI9", "DELTA9", "PI9", "T9", "E9", "N09",
        "F0", "CS9", "C9", "U9", "THETA9",
        # --- NUEVAS CONSTANTES AÑADIDAS AL CANON ---
        "ALPHA9", "BETA9", "GAMMA9",
    }
    assert set(NOMBRES.keys()) == esperadas


def test_nombres_apuntan_a_constantes_reales():
    """Cada nombre en NOMBRES debe corresponder a una constante definida."""
    import base9.constantes as c
    for nombre in NOMBRES:
        assert hasattr(c, nombre), f"{nombre} en NOMBRES no existe"


def test_nombres_cs9_menciona_base9():
    """El nombre de CS9 debe mencionar la notación 420₉."""
    assert "420" in NOMBRES["CS9"], \
        "NOMBRES['CS9'] debe mencionar 420₉"
    assert "342" in NOMBRES["CS9"], \
        "NOMBRES['CS9'] debe mencionar 342"


# ============================================================
# 7. EXPORTS (coherencia con __all__)
# ============================================================

def test_all_contiene_todas_las_constantes():
    """__all__ de constantes debe incluir todas las constantes."""
    from base9 import constantes
    esperadas = {
        "PHI9", "PSI9", "DELTA9", "PI9", "T9", "E9", "N09",
        "F0", "CS9", "C9", "U9", "THETA9", "NOMBRES",
        # --- NUEVAS CONSTANTES AÑADIDAS AL CANON ---
        "ALPHA9", "BETA9", "GAMMA9",
    }
    assert set(constantes.__all__) == esperadas


def test_all_sin_duplicados():
    """__all__ no debe tener duplicados."""
    from base9 import constantes
    from collections import Counter
    duplicados = [k for k, v in Counter(constantes.__all__).items() if v > 1]
    assert not duplicados, f"Duplicados en __all__: {duplicados}"


# ============================================================
# 8. COHERENCIA CON EL RESTO DEL MOTOR
# ============================================================

def test_phi9_es_fraction_mas_que_float():
    """φ₉ debe preservar exactitud en cadenas largas."""
    acumulado = Fraction(1)
    for _ in range(10):
        acumulado *= PHI9
    assert isinstance(acumulado, Fraction)
    assert acumulado == PHI9 ** 10


def test_theta9_divisible_por_9():
    """Θ₉ debe ser divisible por 9."""
    assert THETA9 % 9 == 0


def test_u9_divide_theta9_exactamente():
    """u₉ divide a Θ₉ exactamente."""
    assert THETA9 // U9 == 9


# ============================================================
# 9. CS9 EN BASE 9 (420₉)
# ============================================================

def test_cs9_notacion_canonica():
    """CS9 = 342 decimal = 420 en base 9."""
    from base9.conversion import a_base9
    assert a_base9(CS9.numerator // CS9.denominator) == "420"


def test_cs9_coherente_con_tratados():
    """
    Los tratados dicen: c_s,9 = 342 m/s₁₀ = 420₉.
    Verificamos que CS9 = 342 (decimal) y que 420₉ = 342.
    """
    from base9.conversion import a_base10
    # 420₉ = 342₁₀
    assert a_base10("420") == 342
    # CS9 = 342 m/s
    assert CS9 == 342


# ============================================================
# 10. VERIFICACIÓN DE TIPOS ESTRICTA
# ============================================================

def test_todas_las_constantes_son_tipos_primitivos_exactos():
    """
    Las constantes solo pueden ser Fraction o int.
    Ninguna float, ninguna bool.
    """
    todas = [
        PHI9, PSI9, DELTA9, PI9, T9, E9, N09,
        F0, CS9, C9, U9, THETA9,
    ]
    for valor in todas:
        assert isinstance(valor, (Fraction, int)), \
            f"{valor} debe ser Fraction o int, no {type(valor).__name__}"
        assert not isinstance(valor, bool), \
            f"{valor} no debe ser bool"
        assert not isinstance(valor, float), \
            f"{valor} no debe ser float"


def test_constantes_cs9_sin_decimales():
    """CS9 debe representar exactamente 342, sin parte fraccionaria."""
    assert CS9.denominator == 1
    assert CS9.numerator == 342
    assert CS9 == int(CS9)


# ============================================================
# 11. NORMALIZACIÓN DE FRACTION (documentación viva)
# ============================================================

def test_fraction_normaliza_684_2():
    """
    Verificación documental: Fraction(684, 2) normaliza a 342/1.

    Esto NO es un bug, es el comportamiento de Fraction en Python.
    """
    f = Fraction(684, 2)
    assert f.numerator == 342
    assert f.denominator == 1
    assert f == Fraction(342, 1)


def test_fraction_normaliza_varios_casos():
    """
    Documentamos que Fraction SIEMPRE normaliza al MCD.
    """
    assert Fraction(4, 8) == Fraction(1, 2)
    assert Fraction(100, 100) == Fraction(1, 1)
    assert Fraction(684, 2) == Fraction(342, 1)
    assert Fraction(10, 5) == Fraction(2, 1)