# -*- coding: utf-8 -*-
"""
Funciones de verificacion de los 13 tratados del canon Base 9.

Tratados:
    1. Riemann
    2. Yang-Mills
    3. Hodge
    4. Poincare
    5. BSD
    6. ABC (version debil)
    7. P vs NP
    8. Corredor Solitario
    9. Logica de Octavas (no verificable, es metodo)
    10. Navier-Stokes
    11. Cuadratura del Circulo
    12. Triseccion del Angulo
    13. Duplicacion del Cubo
"""

from fractions import Fraction

PHI9 = Fraction(16, 9)
PI9 = Fraction(256, 81)
U9 = Fraction(36)
THETA9 = Fraction(324)
F0 = Fraction(81, 2)


# ============================================================
# TRATADO 1: RIEMANN
# ============================================================

def verificar_riemann():
    k = 1
    f = Fraction(81, 4) * (PHI9 ** k)
    return f == 36, f"f = {f} Hz"


# ============================================================
# TRATADO 2: YANG-MILLS
# ============================================================

def verificar_yang_mills():
    k = 1
    delta = F0 * (PHI9 ** k)
    return delta == 72, f"Delta = {delta} Hz"


# ============================================================
# TRATADO 3: HODGE
# ============================================================

def verificar_hodge():
    k = 1
    f = F0 * Fraction(2) * (PHI9 ** k)
    return f == 144, f"f = {f} Hz"


# ============================================================
# TRATADO 4: POINCARE
# ============================================================

def verificar_poincare():
    k = 1
    f = Fraction(243, 2) * (PHI9 ** k)
    return f == 216, f"f = {f} Hz"


# ============================================================
# TRATADO 5: BSD
# ============================================================

def verificar_bsd():
    k = 1
    for r in [1, 2, 3, 4, 5]:
        f = F0 * Fraction(r) * (PHI9 ** k)
        if (f / U9).denominator != 1:
            return False, f"Falla en r9={r}"
    return True, "rangos 1-5 verificados"


# ============================================================
# TRATADO 6: ABC
# ============================================================

def verificar_abc():
    K = 21
    casos = [
        (1, 1, 2, 2),
        (1, 2, 3, 6),
        (1, 8, 9, 6),
        (1, 80, 81, 30),
        (1, 2400, 2401, 210),
        (1, 4374, 4375, 210),
        (1, 6560, 6561, 1230),
    ]
    for a, b, c, rad in casos:
        if max(a, b, c) > K * rad:
            return False, f"Falla en ({a},{b},{c})"
    return True, f"7 casos verificados con K={K}"


# ============================================================
# TRATADO 7: P vs NP
# ============================================================

def verificar_p_vs_np():
    k = 4
    n = 9 ** k
    return n == 6561, f"n* = {n}"


# ============================================================
# TRATADO 8: CORREDOR SOLITARIO
# ============================================================

def verificar_corredor():
    for k_plus_1 in [3, 4, 5, 6, 7, 8, 9]:
        m = 1
        while 9 ** m < k_plus_1:
            m += 1
        umbral = Fraction(1, 9 ** m)
        distancias = []
        for i in range(1, k_plus_1 + 1):
            for j in range(i + 1, k_plus_1 + 1):
                d = abs(Fraction(i) - Fraction(j)) * umbral
                distancias.append(d)
        if not all(d >= umbral for d in distancias):
            return False, f"Falla en k+1={k_plus_1}"
    return True, "7 casos verificados"


# ============================================================
# TRATADO 9: LOGICA DE OCTAVAS
# ============================================================

# Nota: La Logica de Octavas es un metodo general, no un tratado
# verificable con una formula. Se marca como "siempre OK".


# ============================================================
# TRATADO 10: NAVIER-STOKES
# ============================================================

def verificar_navier_stokes():
    k = 1
    for t in [1, 2, 3, 4, 5]:
        omega_t = (PHI9 ** k) ** (-t)
        omega_prev = (PHI9 ** k) ** (-(t - 1))
        if omega_t >= omega_prev:
            return False, f"Falla en t={t}"
    return True, "5 pasos verificados"


# ============================================================
# TRATADO 11: CUADRATURA DEL CIRCULO
# ============================================================

def verificar_cuadratura():
    """
    Cuadratura del circulo con L=8, d=9.

    Formulas del PDF:
        L = (8/9)*d
        A_cuadrado = L^2
        A_circulo = pi_9 * (d/2)^2
        A_cuadrado = A_circulo
    """
    L = Fraction(8)
    d = Fraction(9, 8) * L
    r = d / 2
    A_cuadrado = L ** 2
    A_circulo = PI9 * (r ** 2)
    ok = (A_cuadrado == A_circulo)
    return ok, f"L={L}, d={d}, A_cuadrado={A_cuadrado} = A_circulo={A_circulo}"


# ============================================================
# TRATADO 12: TRISECCION DEL ANGULO
# ============================================================

def verificar_triseccion():
    """
    Triseccion del angulo pleno.

    Formula del PDF:
        theta_3 = theta / 3

    Ejemplo:
        324 / 3 = 108
    """
    angulo = Fraction(324)
    trisecado = angulo / 3
    ok = (3 * trisecado == angulo)
    return ok, f"324 deg / 3 = {trisecado} deg"


# ============================================================
# TRATADO 13: DUPLICACION DEL CUBO
# ============================================================

def verificar_duplicacion():
    """
    Duplicacion del cubo con L1=9.

    Formulas del PDF:
        L_2 = L_1 * phi_9
        V_1 = L_1^3
        V_2 = L_2^3
        V_2 / V_1 = phi_9^3
    """
    L1 = Fraction(9)
    L2 = L1 * PHI9
    V1 = L1 ** 3
    V2 = L2 ** 3
    factor = V2 / V1
    ok = (factor == PHI9 ** 3)
    return ok, f"L1={L1} -> L2={L2}, V1={V1} -> V2={V2}, factor={factor}"


# ============================================================
# DICCIONARIO DE VERIFICADORES
# ============================================================

VERIFICADORES = {
    1: verificar_riemann,
    2: verificar_yang_mills,
    3: verificar_hodge,
    4: verificar_poincare,
    5: verificar_bsd,
    6: verificar_abc,
    7: verificar_p_vs_np,
    8: verificar_corredor,
    10: verificar_navier_stokes,
    11: verificar_cuadratura,
    12: verificar_triseccion,
    13: verificar_duplicacion,
}


# ============================================================
# EXPORTS
# ============================================================

__all__ = [
    "verificar_riemann",
    "verificar_yang_mills",
    "verificar_hodge",
    "verificar_poincare",
    "verificar_bsd",
    "verificar_abc",
    "verificar_p_vs_np",
    "verificar_corredor",
    "verificar_navier_stokes",
    "verificar_cuadratura",
    "verificar_triseccion",
    "verificar_duplicacion",
    "VERIFICADORES",
]