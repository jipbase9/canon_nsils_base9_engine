"""
Test de verificación: Fibonacci tiende a Base 9, NO a Base 10.

Demuestra que la sucesión helicoidal usa φ₉ = 16/9 (racional exacto)
y NO φ = 1.618033988... (irracional euclidiano).

REGLA FUNDAMENTAL: NO se mezclan los sistemas.
"""

import pytest
from fractions import Fraction

from base9 import fibonacci_helicoidal, fibonacci_helicoidal_binet
from base9.constantes import PHI9, PSI9, DELTA9


# ============================================================
# CONSTANTES DE REFERENCIA (SISTEMA EUCLIDIANO - BASE 10)
# ============================================================

# φ euclidiano (irracional, NO debe aparecer en el motor Base 9)
PHI_EUCLIDIANO = 1.618033988749895

# ψ euclidiano (conjugado, irracional)
PSI_EUCLIDIANO = -0.618033988749895


# ============================================================
# TEST PRINCIPAL: LA SUCESIÓN TIENDE A BASE 9
# ============================================================

def test_fibonacci_tiende_a_base9():
    """
    TEST PRINCIPAL.

    Verifica que el ratio F₉(n)/F₉(n-1) es EXACTAMENTE φ₉ = 16/9
    (racional, base 9), y NO converge a φ = 1.618... (irracional, base 10).
    """
    fib = fibonacci_helicoidal(50)
    phi9 = PHI9  # Fraction(16, 9)
    phi_euclidiano = PHI_EUCLIDIANO

    # --------------------------------------------------------
    # Verificación 1: El ratio es EXACTAMENTE φ₉ para todo n
    # --------------------------------------------------------
    for n in range(1, 50):
        ratio = fib[n] / fib[n-1]
        assert ratio == phi9, \
            (f"FALLO en n={n}: ratio = {ratio} ({float(ratio):.6f}), "
             f"esperado φ₉ = {phi9} ({float(phi9):.6f})")

    # --------------------------------------------------------
    # Verificación 2: El ratio NO es φ euclidiano
    # --------------------------------------------------------
    ratio_ultimo = float(fib[49] / fib[48])
    diferencia = abs(ratio_ultimo - phi_euclidiano)
    assert diferencia > 0.1, \
        (f"ALERTA: El ratio {ratio_ultimo:.6f} está demasiado cerca de "
         f"φ euclidiano {phi_euclidiano:.6f}. "
         f"¡Se está mezclando Base 10 con Base 9!")

    # --------------------------------------------------------
    # Verificación 3: El ratio es constante (propiedad geométrica)
    # --------------------------------------------------------
    ratios = [fib[i] / fib[i-1] for i in range(1, 50)]
    for i, r in enumerate(ratios):
        assert r == ratios[0], \
            f"El ratio en n={i+1} ({r}) difiere del primero ({ratios[0]})"


# ============================================================
# TESTS ESPECÍFICOS DE BASE 9
# ============================================================

def test_ratio_exacto_16_sobre_9():
    """El ratio debe ser exactamente 16/9 en forma de fracción."""
    fib = fibonacci_helicoidal(20)

    for n in range(1, 20):
        ratio = fib[n] / fib[n-1]
        assert ratio.numerator == 16, f"Numerador = {ratio.numerator}, esperado 16"
        assert ratio.denominator == 9, f"Denominador = {ratio.denominator}, esperado 9"


def test_sucesion_es_geometrica_pura():
    """
    La sucesión es geométrica pura: F₉(n) = F₉(0) · φ₉ⁿ.
    Verifica que F₉(n) = (16/9)ⁿ exactamente.
    """
    fib = fibonacci_helicoidal(30)

    for n in range(30):
        esperado = Fraction(1) * (PHI9 ** n)
        assert fib[n] == esperado, \
            f"F₉({n}) = {fib[n]}, esperado {esperado}"


def test_no_es_sucesion_aditiva():
    """
    La sucesión NO cumple la relación aditiva clásica:
        F(n) = F(n-1) + F(n-2)
    Esto demuestra que NO es Fibonacci euclidiano.
    """
    fib = fibonacci_helicoidal(15)

    for n in range(2, 15):
        suma_aditiva = fib[n-1] + fib[n-2]
        assert fib[n] != suma_aditiva, \
            (f"ALERTA: F₉({n}) = {fib[n]} coincide con la suma aditiva "
             f"{suma_aditiva}. ¡Se está usando Fibonacci euclidiano!")


def test_valores_coinciden_con_pdf():
    """
    Verifica que los valores coinciden EXACTAMENTE con la tabla del PDF
    (Parte 3.1 del Tratado de Fibonacci Base 9).
    """
    valores_pdf = [
        (0, Fraction(1), 1.0000),
        (1, Fraction(16, 9), 1.7778),
        (2, Fraction(256, 81), 3.1605),
        (3, Fraction(4096, 729), 5.6187),
        (4, Fraction(65536, 6561), 9.9887),
        (5, Fraction(1048576, 59049), 17.758),
        (6, Fraction(16777216, 531441), 31.569),
    ]

    fib = fibonacci_helicoidal(7)

    for n, valor_exacto, valor_decimal in valores_pdf:
        assert fib[n] == valor_exacto, \
            f"F₉({n}) = {fib[n]}, esperado {valor_exacto}"
        assert abs(float(fib[n]) - valor_decimal) < 0.001, \
            f"F₉({n}) decimal = {float(fib[n]):.4f}, esperado {valor_decimal}"


# ============================================================
# TESTS DE CONVERGENCIA Y DIVERGENCIA
# ============================================================

def test_convergencia_a_phi9_no_a_phi():
    """
    Test clave: la proporción converge a φ₉ = 1.7778, NO a φ = 1.618.
    """
    fib = fibonacci_helicoidal(30)

    # Tomar las últimas 10 proporciones
    proporciones = [float(fib[i] / fib[i-1]) for i in range(21, 30)]
    promedio = sum(proporciones) / len(proporciones)

    # Debe estar MUY cerca de φ₉
    phi9 = float(PHI9)  # 1.7778
    error_phi9 = abs(promedio - phi9) / phi9
    assert error_phi9 < 0.001, \
        f"No converge a φ₉: promedio = {promedio:.6f}, φ₉ = {phi9:.6f}"

    # Debe estar LEJOS de φ euclidiano
    phi_euclidiano = PHI_EUCLIDIANO
    error_phi = abs(promedio - phi_euclidiano) / phi_euclidiano
    assert error_phi > 0.05, \
        (f"¡ALERTA! El promedio {promedio:.6f} se acerca a φ euclidiano "
         f"{phi_euclidiano:.6f}. ¡Se está mezclando Base 10!")


def test_diferencia_numerica_con_base10():
    """
    Compara numéricamente Base 9 vs Base 10 para demostrar
    que son sistemas DIFERENTES.
    """
    phi9 = float(PHI9)              # 1.7778
    phi_euclidiano = PHI_EUCLIDIANO  # 1.6180

    # La diferencia debe ser notable (> 0.15)
    diferencia = abs(phi9 - phi_euclidiano)
    assert diferencia > 0.15, \
        f"φ₉ y φ son demasiado similares: diferencia = {diferencia:.6f}"

    # Verificar valores exactos
    assert abs(phi9 - 1.777777778) < 1e-6
    assert abs(phi_euclidiano - 1.618033989) < 1e-6


# ============================================================
# TESTS DE LA FÓRMULA DE BINET (HELICOIDAL)
# ============================================================

def test_binet_helicoidal_es_exacto():
    """
    La fórmula de Binet helicoidal produce exactamente φ₉ⁿ.
    NO produce φⁿ euclidiano.
    """
    fib_potencias = fibonacci_helicoidal(15)
    fib_binet = fibonacci_helicoidal_binet(15)

    for i in range(15):
        assert fib_potencias[i] == fib_binet[i], \
            f"Binet({i}) = {fib_binet[i]}, potencias({i}) = {fib_potencias[i]}"


def test_psi9_es_racional_no_irracional():
    """
    ψ₉ = 3/16 es RACIONAL (sistema Base 9).
    ψ euclidiano = -0.618... es IRRACIONAL (sistema Base 10).
    """
    # ψ₉ es fracción exacta
    assert PSI9 == Fraction(3, 16)
    assert isinstance(PSI9, Fraction)

    # NO es el ψ euclidiano
    assert abs(float(PSI9) - PSI_EUCLIDIANO) > 0.5, \
        f"ψ₉ = {float(PSI9)} se parece a ψ euclidiano {PSI_EUCLIDIANO}"


# ============================================================
# TEST DE AISLAMIENTO DE SISTEMAS
# ============================================================

def test_sistema_base9_no_contiene_irracionales():
    """
    Verifica que NINGÚN valor de la sucesión contiene irracionales.
    Todos son fracciones exactas (racionales).
    """
    fib = fibonacci_helicoidal(20)

    for n, valor in enumerate(fib):
        assert isinstance(valor, Fraction), \
            f"F₉({n}) = {valor} no es Fraction (¿hay floats/irracionales?)"


def test_sistema_base9_es_exacto():
    """
    Los valores son EXACTOS, no aproximaciones decimales.
    """
    fib = fibonacci_helicoidal(10)

    # Verificar exactitud de fracciones
    assert fib[1] == Fraction(16, 9)
    assert fib[2] == Fraction(256, 81)
    assert fib[3] == Fraction(4096, 729)

    # Si fuera float, no sería exacto
    assert fib[1] != 1.7777777777777777  # float no exacto
    assert fib[1] == Fraction(16, 9)     # fracción exacta


# ============================================================
# TEST FINAL: DEMOSTRACIÓN COMPLETA
# ============================================================

def test_demostracion_base9_vs_base10(capsys):
    """
    Test demostrativo: imprime una tabla comparativa
    Base 9 vs Base 10 para visualizar la diferencia.
    """
    fib9 = fibonacci_helicoidal(8)

    # Fibonacci clásico Base 10 (referencia)
    fib10 = [0, 1, 1, 2, 3, 5, 8, 13]

    print("\n" + "=" * 70)
    print(" COMPARACIÓN: FIBONACCI BASE 9 vs BASE 10")
    print("=" * 70)
    print(f"{'n':>3} | {'F₉(n) = (16/9)ⁿ':>25} | {'F₁₀(n)':>10} | {'Ratio Base 9':>12} | {'Ratio Base 10':>14}")
    print("-" * 70)

    for n in range(8):
        f9 = fib9[n]
        f10 = fib10[n]

        ratio9 = float(fib9[n] / fib9[n-1]) if n > 0 else float('nan')
        ratio10 = float(fib10[n] / fib10[n-1]) if n > 0 and fib10[n-1] != 0 else float('nan')

        ratio9_str = f"{ratio9:.6f}" if n > 0 else "—"
        ratio10_str = f"{ratio10:.6f}" if n > 0 and fib10[n-1] != 0 else "—"

        print(f"{n:>3} | {str(f9):>25} | {f10:>10} | {ratio9_str:>12} | {ratio10_str:>14}")

    print("=" * 70)
    print(f" φ₉ (Base 9) = 16/9 = {float(PHI9):.6f}  (RACIONAL)")
    print(f" φ  (Base 10) = (1+√5)/2 ≈ {PHI_EUCLIDIANO:.6f}  (IRRACIONAL)")
    print("=" * 70)

    # Verificaciones
    assert float(PHI9) > PHI_EUCLIDIANO, \
        "φ₉ debe ser mayor que φ euclidiano"
    assert abs(float(PHI9) - PHI_EUCLIDIANO) > 0.15, \
        "Los sistemas deben ser claramente diferentes"

    # Capturar la salida para verificar que se imprimió
    captured = capsys.readouterr()
    assert "FIBONACCI BASE 9 vs BASE 10" in captured.out
    assert "RACIONAL" in captured.out
    assert "IRRACIONAL" in captured.out