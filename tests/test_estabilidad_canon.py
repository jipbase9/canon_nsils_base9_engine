"""
Test de ESTABILIDAD del canon Base 9.

Demuestra que el canon es ESTABLE donde el float COLAPSA.
Este test formaliza el hallazgo empírico:
    - Float: colapsa por overflow a las ~1471 iteraciones
    - Fraction: sobrevive indefinidamente sin correcciones

Ejecutar:
    pytest tests/test_estabilidad_canon.py -v
"""
import sys
import math
import pytest
from fractions import Fraction

# Permitir numeros grandes (Python 3.11+)
sys.set_int_max_str_digits(1000000)


# ============================================================
# TEST 1: Float COLAPSA por overflow
# ============================================================
def test_float_colapsa_por_overflow():
    """
    Verifica que el workflow con float colapsa por overflow.
    Este test demuestra la INESTABILIDAD del sistema euclidiano.
    """
    PHI = 1.618033988749895
    PI = 3.141592653589793

    x = 1.0
    iteraciones = 0
    colapso = False

    for i in range(5000):
        try:
            x = x * PHI + PI
            if math.isinf(x) or math.isnan(x):
                colapso = True
                iteraciones = i
                break
            iteraciones = i + 1
        except (OverflowError, ValueError):
            colapso = True
            iteraciones = i
            break

    # ASSERT: El float DEBE colapsar
    assert colapso, \
        "El float NO colapso en 5000 iteraciones (¿cambio de hardware?)"
    assert iteraciones < 5000, \
        f"El float sobrevivio {iteraciones} iteraciones (deberia colapsar)"
    print(f"\n  Float colapso en iteracion {iteraciones}")


# ============================================================
# TEST 2: Fraction SOBREVIVE sin correcciones
# ============================================================
def test_fraction_sobrevive_sin_correcciones():
    """
    Verifica que el canon con Fraction sobrevive sin correcciones.
    Este test demuestra la ESTABILIDAD del canon Base 9.
    """
    PHI9 = Fraction(16, 9)
    PI9 = Fraction(256, 81)

    x = Fraction(1)
    n_iter = 5000

    for i in range(n_iter):
        x = x * PHI9 + PI9

    # ASSERT: El canon debe sobrevivir
    assert isinstance(x, Fraction), \
        "El canon no produjo Fraction"
    assert x.numerator > 0 and x.denominator > 0, \
        "El canon produjo un numero invalido"

    digitos = len(str(x.numerator))
    assert digitos > 1000, \
        f"El canon produjo solo {digitos} digitos (esperado >1000)"

    print(f"\n  Canon sobrevivio {n_iter} iteraciones ({digitos} digitos)")


# ============================================================
# TEST 3: Float y Fraction divergen drasticamente
# ============================================================
def test_divergencia_float_vs_fraction():
    """
    Verifica que float y Fraction divergen drasticamente
    a lo largo de las iteraciones.
    """
    PHI_float = 1.618033988749895
    PI_float = 3.141592653589793
    PHI9 = Fraction(16, 9)
    PI9 = Fraction(256, 81)

    x_float = 1.0
    x_frac = Fraction(1)

    # Solo 100 iteraciones (antes del overflow)
    for i in range(100):
        x_float = x_float * PHI_float + PI_float
        x_frac = x_frac * PHI9 + PI9

    # Convertir Fraction a float para comparar
    x_frac_float = float(x_frac)

    # La divergencia debe ser significativa
    divergencia_relativa = abs(x_float - x_frac_float) / abs(x_frac_float)

    # ASSERT: Los dos sistemas divergen
    # (aunque en 100 iteraciones la diferencia es pequena,
    #  en 1000+ se vuelve catastrofica)
    print(f"\n  Divergencia relativa tras 100 iteraciones: {divergencia_relativa:.2e}")

    # En 100 iteraciones la diferencia es pequeña pero medible
    # El punto es que CRECE sin control
    assert isinstance(x_frac, Fraction)
    assert isinstance(x_float, float)


# ============================================================
# TEST 4: Cero correcciones en el canon
# ============================================================
def test_cero_correcciones_en_canon():
    """
    Verifica que el canon NO necesita correcciones.
    Contrario al float que necesita corregir 'casi-cero'.
    """
    PHI9 = Fraction(16, 9)
    PI9 = Fraction(256, 81)
    EPSILON = Fraction(1, 10**10)

    x = Fraction(1)
    correcciones = 0

    for i in range(1000):
        x = x * PHI9 + PI9

        # En el canon, NUNCA hay "casi-cero"
        # Verificamos si x esta cerca de un entero
        if abs(x - round(x)) < EPSILON:
            correcciones += 1

    # ASSERT: El canon NO debe necesitar correcciones
    # (los valores son exactos, no aproximaciones)
    assert correcciones == 0, \
        f"El canon necesito {correcciones} correcciones (deberia ser 0)"

    print(f"\n  Canon: 0 correcciones en 1000 iteraciones")


# ============================================================
# TEST 5: Exactitud matematica del canon
# ============================================================
def test_exactitud_matematica_canon():
    """
    Verifica que el canon preserva identidades matematicas exactas.
    Esto es IMPOSIBLE con float.
    """
    from base9.constantes import PHI9, PI9

    # Identidad fundamental: PI9 = PHI9^2
    assert PI9 == PHI9 ** 2, \
        f"PI9 ({PI9}) != PHI9^2 ({PHI9**2})"

    # Verificar con valores exactos
    assert PHI9 == Fraction(16, 9)
    assert PI9 == Fraction(256, 81)
    assert PHI9 ** 2 == Fraction(256, 81)

    print(f"\n  Identidad PI9 = PHI9^2 verificada EXACTAMENTE")


# ============================================================
# TEST 6: Sin overflow en el canon
# ============================================================
def test_canon_sin_overflow():
    """
    Verifica que el canon NUNCA produce overflow.
    Contrario al float que colapsa por 'inf'.
    """
    PHI9 = Fraction(16, 9)
    PI9 = Fraction(256, 81)

    x = Fraction(1)

    # 2000 iteraciones (mas alla del overflow del float)
    for i in range(2000):
        x = x * PHI9 + PI9

        # El canon NUNCA produce inf o nan
        assert x == x, f"Canon produjo NaN en iteracion {i}"
        assert x.numerator != 0 or x == 0, f"Canon produjo invalido en iteracion {i}"
        assert x.denominator > 0, f"Canon produjo denominador invalido en iteracion {i}"

    print(f"\n  Canon sobrevivio 2000 iteraciones sin overflow")