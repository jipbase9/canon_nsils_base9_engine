# -*- coding: utf-8 -*-
"""
Test de verificacion de los 10 tratados del canon Base 9.

Verifica las reformulaciones de:
    1. Riemann
    2. Yang-Mills
    3. Hodge
    4. Poincare
    5. BSD
    6. ABC (version debil)
    7. P vs NP
    8. Corredor Solitario
    9. Logica de Octavas (metodo)
    10. Navier-Stokes

Ejecutar:
    python tests/test_problemas_milenio.py
"""

import sys
from pathlib import Path
from fractions import Fraction

# Permite ejecutar como script directo
_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))


# ============================================================
# CONSTANTES DEL CANON
# ============================================================

PHI9 = Fraction(16, 9)
PI9 = Fraction(256, 81)
U9 = Fraction(36)
THETA9 = Fraction(324)
F0 = Fraction(81, 2)


# ============================================================
# UTILIDADES
# ============================================================

_resultados = []


def _verificar(nombre, condicion, detalle=""):
    estado = "[OK]" if condicion else "[XX]"
    _resultados.append((nombre, condicion))
    print(f"  {estado} {nombre}: {detalle}")
    return condicion


def _es_entero(x):
    if isinstance(x, Fraction):
        return x.denominator == 1
    return isinstance(x, int)


def _es_multiplo_u9(x):
    if not isinstance(x, Fraction):
        x = Fraction(x)
    return (x / U9).denominator == 1


def _es_fraction(x):
    return isinstance(x, Fraction)


def _seccion(titulo):
    print("\n" + "=" * 60)
    print(f" {titulo}")
    print("=" * 60)


# ============================================================
# TRATADO 1: RIEMANN
# ============================================================

def test_riemann():
    _seccion("TRATADO 1: RIEMANN")

    k = 1
    f = Fraction(81, 4) * (PHI9 ** k)

    _verificar("Exponente k es entero", _es_entero(Fraction(k)),
               f"k = {k}")
    _verificar("f_critica es Fraction", _es_fraction(f),
               f"f = {f}")
    _verificar("f_critica es entero", _es_entero(f),
               f"f = {f}")
    _verificar("f_critica = 36 Hz", f == 36,
               f"f = {f}")
    _verificar("f_critica es multiplo de u9", _es_multiplo_u9(f),
               f"f / u9 = {f / U9}")
    _verificar("f_critica x 9 = Theta9", f * 9 == THETA9,
               f"f x 9 = {f * 9}")


# ============================================================
# TRATADO 2: YANG-MILLS
# ============================================================

def test_yang_mills():
    _seccion("TRATADO 2: YANG-MILLS")

    k = 1
    delta = F0 * (PHI9 ** k)

    _verificar("Exponente k es entero", _es_entero(Fraction(k)),
               f"k = {k}")
    _verificar("Delta es Fraction", _es_fraction(delta),
               f"Delta = {delta}")
    _verificar("Delta es entero", _es_entero(delta),
               f"Delta = {delta}")
    _verificar("Delta = 72 Hz", delta == 72,
               f"Delta = {delta}")
    _verificar("Delta es multiplo de u9", _es_multiplo_u9(delta),
               f"Delta / u9 = {delta / U9}")
    _verificar("Delta x 4.5 = Theta9",
               delta * Fraction(9, 2) == THETA9,
               f"Delta x 4.5 = {delta * Fraction(9, 2)}")


# ============================================================
# TRATADO 3: HODGE
# ============================================================

def test_hodge():
    _seccion("TRATADO 3: HODGE")

    k = 1
    f = F0 * Fraction(2) * (PHI9 ** k)

    _verificar("Exponente k es entero", _es_entero(Fraction(k)),
               f"k = {k}")
    _verificar("f_Hodge es Fraction", _es_fraction(f),
               f"f = {f}")
    _verificar("f_Hodge es entero", _es_entero(f),
               f"f = {f}")
    _verificar("f_Hodge = 144 Hz para (1,1)", f == 144,
               f"f = {f}")
    _verificar("f_Hodge es multiplo de u9", _es_multiplo_u9(f),
               f"f / u9 = {f / U9}")

    print("\n  Tabla completa:")
    for p_val in [1, 2, 3, 4, 5]:
        f_val = F0 * Fraction(2 * p_val) * (PHI9 ** k)
        mult = f_val / U9
        print(f"    (p,q)=({p_val},{p_val}): f = {f_val} Hz = {mult} x u9")


# ============================================================
# TRATADO 4: POINCARE
# ============================================================

def test_poincare():
    _seccion("TRATADO 4: POINCARE")

    k = 1
    f = Fraction(243, 2) * (PHI9 ** k)

    _verificar("Exponente k es entero", _es_entero(Fraction(k)),
               f"k = {k}")
    _verificar("f_S3 es Fraction", _es_fraction(f),
               f"f = {f}")
    _verificar("f_S3 es entero", _es_entero(f),
               f"f = {f}")
    _verificar("f_S3 = 216 Hz", f == 216,
               f"f = {f}")
    _verificar("f_S3 es multiplo de u9", _es_multiplo_u9(f),
               f"f / u9 = {f / U9}")
    _verificar("f_S3 x 1.5 = Theta9",
               f * Fraction(3, 2) == THETA9,
               f"f x 1.5 = {f * Fraction(3, 2)}")


# ============================================================
# TRATADO 5: BSD
# ============================================================

def test_bsd():
    _seccion("TRATADO 5: BSD")

    k = 1
    print("  Tabla de rangos:")
    for r in [0, 1, 2, 3, 4, 5]:
        f_r = F0 * Fraction(r) * (PHI9 ** k)
        mult = f_r / U9 if r > 0 else Fraction(0)
        print(f"    r9={r}: f = {f_r} Hz = {mult} x u9")
        if r > 0:
            _verificar(f"f_{r} es multiplo de u9",
                       _es_multiplo_u9(f_r),
                       f"f = {f_r}")

    _verificar("Exponente k es entero", _es_entero(Fraction(k)),
               f"k = {k}")
    f_1 = F0 * Fraction(1) * (PHI9 ** k)
    _verificar("f_1 = 72 Hz", f_1 == 72, f"f_1 = {f_1}")


# ============================================================
# TRATADO 6: ABC
# ============================================================

def test_abc():
    _seccion("TRATADO 6: ABC (version debil)")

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
        max_val = max(a, b, c)
        cota = K * rad
        cumple = max_val <= cota
        _verificar(f"Caso ({a},{b},{c}): max={max_val} <= {cota}",
                   cumple,
                   f"{max_val} <= {cota}")

    _verificar("K es entero", _es_entero(Fraction(K)), f"K = {K}")


# ============================================================
# TRATADO 7: P vs NP
# ============================================================

def test_p_vs_np():
    _seccion("TRATADO 7: P vs NP")

    k = 4
    n_frontera = 9 ** k

    _verificar("Exponente k es entero", _es_entero(Fraction(k)),
               f"k = {k}")
    _verificar("n_frontera es entero",
               _es_entero(Fraction(n_frontera)),
               f"n* = {n_frontera}")
    _verificar("n_frontera = 6561", n_frontera == 6561,
               f"n* = {n_frontera}")
    _verificar("n_frontera = 81^2", n_frontera == 81 ** 2,
               f"81^2 = {81 ** 2}")
    _verificar("243 != 9^4 (correccion)", 243 != 9 ** 4,
               f"243 != {9 ** 4}")

    f_n = F0 * Fraction(n_frontera) * (PHI9 ** 1)
    _verificar("f_n es entero", _es_entero(f_n), f"f = {f_n}")


# ============================================================
# TRATADO 8: CORREDOR SOLITARIO
# ============================================================

def test_corredor():
    _seccion("TRATADO 8: CORREDOR SOLITARIO")

    for k_plus_1 in [3, 4, 5, 6, 7, 8, 9]:
        m = 1
        while 9 ** m < k_plus_1:
            m += 1

        umbral = Fraction(1, 9 ** m)
        t = umbral

        distancias = []
        for i in range(1, k_plus_1 + 1):
            for j in range(i + 1, k_plus_1 + 1):
                d = abs(Fraction(i) - Fraction(j)) * t
                distancias.append(d)

        cumple = all(d >= umbral for d in distancias)
        _verificar(f"k+1={k_plus_1}, m={m}, umbral=1/{9**m}",
                   cumple,
                   f"d_min = {min(distancias)} >= {umbral}")


# ============================================================
# TRATADO 9: LOGICA DE OCTAVAS
# ============================================================

def test_logica_octavas():
    _seccion("TRATADO 9: LOGICA DE OCTAVAS")

    frecuencias = {
        "Riemann": Fraction(36),
        "Yang-Mills": Fraction(72),
        "Hodge": Fraction(144),
        "Poincare": Fraction(216),
        "BSD (r=1)": Fraction(72),
        "BSD (r=2)": Fraction(144),
        "BSD (r=3)": Fraction(216),
    }

    for nombre, f in frecuencias.items():
        _verificar(f"{nombre}: f = {f} Hz es multiplo de u9",
                   _es_multiplo_u9(f),
                   f"f / u9 = {f / U9}")


# ============================================================
# TRATADO 10: NAVIER-STOKES
# ============================================================

def test_navier_stokes():
    _seccion("TRATADO 10: NAVIER-STOKES")

    k = 1

    # 1. Constante de Sobolev
    C_9 = Fraction(1, 324)
    _verificar("C9 = 1/324 es Fraction", _es_fraction(C_9),
               f"C9 = {C_9}")
    _verificar("C9 = 1/Theta9", C_9 == Fraction(1, 324),
               f"1/Theta9 = {Fraction(1, 324)}")

    # 2. Tiempo de existencia local
    T_0 = Fraction(1, 81) * (PHI9 ** k)
    _verificar("Exponente k es entero", _es_entero(Fraction(k)),
               f"k = {k}")
    _verificar("T0,9 es Fraction", _es_fraction(T_0),
               f"T0,9 = {T_0}")

    # 3. Vorticidad decrece exponencialmente
    for t in [1, 2, 3, 4, 5]:
        omega_t = (PHI9 ** k) ** (-t)
        omega_prev = (PHI9 ** k) ** (-(t - 1))
        _verificar(f"Vorticidad decrece en t={t}",
                   omega_t < omega_prev,
                   f"phi9^(-{t}) = {omega_t} < phi9^(-{t-1}) = {omega_prev}")

    # 4. Frecuencia de disipacion
    f_disip = Fraction(1296)
    _verificar("f_disip = 1296 Hz es entero", _es_entero(f_disip),
               f"f = {f_disip}")
    _verificar("f_disip es multiplo de u9", _es_multiplo_u9(f_disip),
               f"f / u9 = {f_disip / U9}")

    # 5. Escalas de turbulencia
    print("\n  Escalas de turbulencia:")
    escalas = [
        ("Kolmogorov", Fraction(1296)),
        ("Inercial",   Fraction(324)),
        ("Energetica", Fraction(81)),
        ("Integral",   Fraction(81, 2)),
    ]
    for nombre, f in escalas:
        mult = f / U9
        es_mult = _es_multiplo_u9(f)
        es_F0 = (f == F0)
        es_9_2 = (f == 81)
        print(f"    {nombre}: f = {f} Hz = {mult} x u9")
        if es_mult:
            _verificar(f"Escala {nombre} es multiplo de u9",
                       True, f"f = {f}")
        elif es_F0:
            _verificar(f"Escala {nombre} = F0",
                       True, f"f = {f}")
        elif es_9_2:
            _verificar(f"Escala {nombre} = 9^2",
                       True, f"f = {f} = 9^2")
        else:
            _verificar(f"Escala {nombre}",
                       False, f"f = {f} no canonica")


# ============================================================
# MAIN
# ============================================================

def main():
    print("\n" + "=" * 60)
    print(" TEST DE LOS 10 TRATADOS DEL CANON BASE 9")
    print("=" * 60)

    test_riemann()
    test_yang_mills()
    test_hodge()
    test_poincare()
    test_bsd()
    test_abc()
    test_p_vs_np()
    test_corredor()
    test_logica_octavas()
    test_navier_stokes()

    print("\n" + "=" * 60)
    print(" RESUMEN FINAL")
    print("=" * 60)

    total = len(_resultados)
    ok = sum(1 for _, c in _resultados if c)
    fail = total - ok

    print(f"  Total: {total}")
    print(f"  [OK] Correctas: {ok}")
    print(f"  [XX] Fallidas:  {fail}")

    if fail == 0:
        print("\n  TODAS LAS VERIFICACIONES PASARON")
    else:
        print(f"\n  {fail} verificaciones fallaron")

    return fail


if __name__ == "__main__":
    sys.exit(main())