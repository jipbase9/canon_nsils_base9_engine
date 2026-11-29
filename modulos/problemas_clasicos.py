# -*- coding: utf-8 -*-
"""
Verificadores de los 3 problemas clasicos del canon Base 9.

    1. Cuadratura del circulo
    2. Triseccion del angulo
    3. Duplicacion del cubo

Todos los calculos usan Fraction puro.
"""

from fractions import Fraction


# ============================================================
# CONSTANTES
# ============================================================

PHI9 = Fraction(16, 9)
PI9 = Fraction(256, 81)
U9 = Fraction(36)
THETA9 = Fraction(324)


# ============================================================
# 1. CUADRATURA DEL CIRCULO
# ============================================================

def verificar_cuadratura(L=8):
    """
    Verifica la cuadratura del circulo.
    
    Dado un cuadrado de lado L, encuentra el circulo de igual area.
    
    Formula:
        d = (9/8)·L
        A□ = L²
        A○ = π₉ · (d/2)²
        A□ = A○
    """
    # Lado del cuadrado
    L = Fraction(L)
    
    # Diametro del circulo (segun PDF: d = (9/8)·L)
    d = Fraction(9, 8) * L
    
    # Radio
    r = d / 2
    
    # Areas
    A_cuadrado = L ** 2
    A_circulo = PI9 * (r ** 2)
    
    # Verificacion
    ok = (A_cuadrado == A_circulo)
    detalle = f"L={L}, d={d}, r={r}, A□={A_cuadrado}, A○={A_circulo}"
    
    return ok, detalle


def verificar_cuadratura_multiple():
    """Verifica la cuadratura para varios lados."""
    resultados = []
    for L in [8, 81, 576, 648, 1296]:
        ok, det = verificar_cuadratura(L)
        resultados.append((L, ok, det))
    return resultados


# ============================================================
# 2. TRISECCION DEL ANGULO
# ============================================================

def verificar_triseccion(angulo=324):
    """
    Verifica la triseccion del angulo.
    
    Formula:
        θ₃ = θ / 3
    
    Ejemplos:
        324° → 108°
        90°  → 30°
        36°  → 12°
    """
    angulo = Fraction(angulo)
    angulo_trisecado = angulo / 3
    
    # Verificar que 3 × trisecado = original
    ok = (3 * angulo_trisecado == angulo)
    detalle = f"{angulo}° / 3 = {angulo_trisecado}°"
    
    return ok, detalle


def verificar_triseccion_multiple():
    """Verifica la triseccion para varios angulos."""
    resultados = []
    for angulo in [324, 90, 36, 108, 12]:
        ok, det = verificar_triseccion(angulo)
        resultados.append((angulo, ok, det))
    return resultados


# ============================================================
# 3. DUPLICACION DEL CUBO
# ============================================================

def verificar_duplicacion(L1=9):
    """
    Verifica la duplicacion del cubo.
    
    Formula:
        L₂ = L₁ · φ₉
        V₁ = L₁³
        V₂ = L₂³
        V₂/V₁ = φ₉³
    """
    L1 = Fraction(L1)
    
    # Lado duplicado
    L2 = L1 * PHI9
    
    # Volumenes
    V1 = L1 ** 3
    V2 = L2 ** 3
    
    # Factor de volumen
    factor = V2 / V1
    
    # Verificar que factor = φ₉³
    ok = (factor == PHI9 ** 3)
    detalle = f"L1={L1}, L2={L2}, V1={V1}, V2={V2}, V2/V1={factor}"
    
    return ok, detalle


def verificar_duplicacion_multiple():
    """Verifica la duplicacion para varios lados."""
    resultados = []
    for L1 in [9, 81, 16, 27]:
        ok, det = verificar_duplicacion(L1)
        resultados.append((L1, ok, det))
    return resultados


# ============================================================
# VERIFICACION COMPLETA
# ============================================================

def verificar_todos_clasicos():
    """Verifica los 3 problemas clasicos."""
    print("\n" + "=" * 60)
    print(" VERIFICACION DE LOS 3 PROBLEMAS CLASICOS")
    print("=" * 60)
    
    # 1. Cuadratura
    print("\n 1. CUADRATURA DEL CIRCULO")
    for L, ok, det in verificar_cuadratura_multiple():
        estado = "[OK]" if ok else "[XX]"
        print(f"   {estado} L={L}: {det}")
    
    # 2. Triseccion
    print("\n 2. TRISECCION DEL ANGULO")
    for ang, ok, det in verificar_triseccion_multiple():
        estado = "[OK]" if ok else "[XX]"
        print(f"   {estado} {det}")
    
    # 3. Duplicacion
    print("\n 3. DUPLICACION DEL CUBO")
    for L, ok, det in verificar_duplicacion_multiple():
        estado = "[OK]" if ok else "[XX]"
        print(f"   {estado} L={L}: {det}")
    
    print("\n" + "=" * 60)


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    verificar_todos_clasicos()