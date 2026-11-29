"""
Tests de la Matriz Frecuencial Base 9.

Verifica las funciones del módulo `base9.frecuencia` contra el
Código Fuente Base 9 v1.2, Cap. 2 (Matriz Frecuencial) y el
Tratado de Acústica Helicoidal Base 9 v4.0.

REGLA FUNDAMENTAL:
    - f₀ = 40.5 Hz (MI)
    - f(n,m) = [9·(72 + A(n))/16] · 2^m
    - NO se usa 440 Hz (La4 euclidiano)
    - NO se usa temperamento igual euclidiano
"""

import pytest
from fractions import Fraction

from base9.frecuencia import (
    NOTAS,
    A_SECUENCIA,
    F_CLOCK_9,
    FS_9,
    N_OCTAVAS,
    N_NOTAS,
    frecuencia_canonica,
    frecuencia_mi,
    matriz_completa,
    matriz_completa_float,
    frecuencia_desde_nota,
    notas_de_octava,
    octava_de_frecuencia,
    frecuencia_desplazada,
    rango_desplazado,
    verificar_matriz_canonica,
)
from base9.constantes import F0


# ============================================================
# CONSTANTES Y ESTRUCTURA
# ============================================================

def test_notas_cromaticas():
    """12 notas cromáticas desde MI."""
    assert len(NOTAS) == 12
    assert NOTAS[0] == "MI"
    assert NOTAS[11] == "RE#"


def test_secuencia_A():
    """A(n) correcta según canon."""
    esperado = [0, 4, 9, 14, 19, 24, 30, 36, 42, 49, 56, 64]
    assert A_SECUENCIA == esperado


def test_delta_A():
    """ΔA = [4, 5, 5, 5, 5, 6, 6, 6, 7, 7, 8]."""
    deltas = [A_SECUENCIA[i+1] - A_SECUENCIA[i] for i in range(11)]
    assert deltas == [4, 5, 5, 5, 5, 6, 6, 6, 7, 7, 8]


def test_reloj_sistema():
    """Reloj del sistema: 54 Hz (Tratado Acústica v4.0)."""
    assert F_CLOCK_9 == 54


def test_tasa_muestreo():
    """Tasa de muestreo: 486 Hz = 54 × 9."""
    assert FS_9 == 486


# ============================================================
# FRECUENCIA CANÓNICA (fórmula del canon)
# ============================================================

def test_frecuencia_mi_octava_0():
    """MI octava 0 = 40.5 Hz = 81/2."""
    assert frecuencia_canonica(0, 0) == Fraction(81, 2)


def test_frecuencia_mi_octava_5():
    """MI octava 5 = 1296 Hz."""
    assert frecuencia_canonica(0, 5) == Fraction(1296)


def test_frecuencia_mi_potencias_2():
    """MI sigue potencias de 2 × 40.5."""
    for m in range(6):
        esperado = Fraction(81, 2) * (2 ** m)
        assert frecuencia_mi(m) == esperado


def test_frecuencia_la_octava_0():
    """LA octava 0 = 54 Hz."""
    assert frecuencia_canonica(5, 0) == Fraction(54)


def test_frecuencia_re_sostenido_octava_0():
    """RE# octava 0 = 76.5 Hz."""
    assert frecuencia_canonica(11, 0) == Fraction(153, 2)


def test_frecuencia_canonica_octava_5():
    """RE# octava 5 = 2448 Hz."""
    assert frecuencia_canonica(11, 5) == Fraction(2448)


# ============================================================
# ERRORES DE ÍNDICE
# ============================================================

def test_frecuencia_canonica_n_invalido():
    """n debe estar entre 0 y 11."""
    with pytest.raises(ValueError):
        frecuencia_canonica(12, 0)
    with pytest.raises(ValueError):
        frecuencia_canonica(-1, 0)


def test_frecuencia_canonica_m_invalido():
    """m debe estar entre 0 y 5."""
    with pytest.raises(ValueError):
        frecuencia_canonica(0, 6)
    with pytest.raises(ValueError):
        frecuencia_canonica(0, -1)


# ============================================================
# MATRIZ COMPLETA
# ============================================================

def test_matriz_completa_shape():
    """Matriz 6×12."""
    m = matriz_completa()
    assert len(m) == 6
    assert all(len(fila) == 12 for fila in m)


def test_matriz_completa_total_72():
    """Total 72 valores."""
    m = matriz_completa()
    assert sum(len(fila) for fila in m) == 72


def test_matriz_completa_tipos():
    """Todos son Fraction."""
    m = matriz_completa()
    for fila in m:
        for valor in fila:
            assert isinstance(valor, Fraction)


def test_matriz_completa_float():
    """Matriz en float."""
    m = matriz_completa_float()
    assert isinstance(m[0][0], float)
    assert abs(m[0][0] - 40.5) < 1e-9


def test_matriz_completa_creciente():
    """Valores crecientes en cada octava."""
    m = matriz_completa()
    for fila in m:
        for i in range(11):
            assert fila[i] < fila[i+1]


# ============================================================
# VERIFICACIÓN CONTRA EL CANON (valores exactos)
# ============================================================

def test_matriz_octava_1_canon():
    """Octava 1 coincide exactamente con el Código Fuente v1.2."""
    esperados = [
        Fraction(81, 2),    # MI
        Fraction(171, 4),   # FA
        Fraction(729, 16),  # FA#
        Fraction(387, 8),   # SOL
        Fraction(819, 16),  # SOL#
        Fraction(54),       # LA
        Fraction(459, 8),   # LA#
        Fraction(243, 4),   # SI
        Fraction(513, 8),   # DO
        Fraction(1089, 16), # DO#
        Fraction(72),       # RE
        Fraction(153, 2),   # RE#
    ]
    m = matriz_completa()
    for n in range(12):
        assert m[0][n] == esperados[n], \
            f"Octava 1, n={n}: {m[0][n]} ≠ {esperados[n]}"


def test_matriz_octava_6_canon():
    """Octava 6 = octava 1 × 2^5 = 32."""
    m = matriz_completa()
    for n in range(12):
        esperado = m[0][n] * 32
        assert m[5][n] == esperado, \
            f"Octava 6, n={n}: {m[5][n]} ≠ {esperado}"


def test_matriz_todos_valores_pdf():
    """Verificar los 72 valores contra el PDF."""
    pdf = [
        # Octava 1
        [Fraction(81, 2), Fraction(171, 4), Fraction(729, 16),
         Fraction(387, 8), Fraction(819, 16), Fraction(54),
         Fraction(459, 8), Fraction(243, 4), Fraction(513, 8),
         Fraction(1089, 16), Fraction(72), Fraction(153, 2)],
        # Octava 2
        [Fraction(81), Fraction(171, 2), Fraction(729, 8),
         Fraction(387, 4), Fraction(819, 8), Fraction(108),
         Fraction(459, 4), Fraction(243, 2), Fraction(513, 4),
         Fraction(1089, 8), Fraction(144), Fraction(153)],
        # Octava 3
        [Fraction(162), Fraction(171), Fraction(729, 4),
         Fraction(387, 2), Fraction(819, 4), Fraction(216),
         Fraction(459, 2), Fraction(243), Fraction(513, 2),
         Fraction(1089, 4), Fraction(288), Fraction(306)],
        # Octava 4
        [Fraction(324), Fraction(342), Fraction(729, 2),
         Fraction(387), Fraction(819, 2), Fraction(432),
         Fraction(459), Fraction(486), Fraction(513),
         Fraction(1089, 2), Fraction(576), Fraction(612)],
        # Octava 5
        [Fraction(648), Fraction(684), Fraction(729),
         Fraction(774), Fraction(819), Fraction(864),
         Fraction(918), Fraction(972), Fraction(1026),
         Fraction(1089), Fraction(1152), Fraction(1224)],
        # Octava 6
        [Fraction(1296), Fraction(1368), Fraction(1458),
         Fraction(1548), Fraction(1638), Fraction(1728),
         Fraction(1836), Fraction(1944), Fraction(2052),
         Fraction(2178), Fraction(2304), Fraction(2448)],
    ]
    m = matriz_completa()
    for octava in range(6):
        for n in range(12):
            assert m[octava][n] == pdf[octava][n], \
                f"Octava {octava+1}, n={n}: {m[octava][n]} ≠ {pdf[octava][n]}"


# ============================================================
# CONSULTAS POR NOMBRE
# ============================================================

def test_frecuencia_desde_nota():
    """Consulta por nombre."""
    assert frecuencia_desde_nota("MI", 0) == Fraction(81, 2)
    assert frecuencia_desde_nota("LA", 0) == Fraction(54)
    assert frecuencia_desde_nota("RE#", 5) == Fraction(2448)


def test_frecuencia_desde_nota_invalida():
    """Nota desconocida lanza error."""
    with pytest.raises(ValueError):
        frecuencia_desde_nota("XYZ", 0)


def test_notas_de_octava():
    """Diccionario de notas de una octava."""
    octava = notas_de_octava(0)
    assert len(octava) == 12
    assert octava["MI"] == Fraction(81, 2)
    assert octava["LA"] == Fraction(54)


def test_octava_de_frecuencia():
    """
    Determina la octava de una frecuencia.

    Importante: los rangos son:
    - Octava 1 (m=0): 40.5 a 76.5 Hz
    - Octava 2 (m=1): 81 a 153 Hz
    - Octava 3 (m=2): 162 a 306 Hz
    - Octava 4 (m=3): 324 a 612 Hz
    - Octava 5 (m=4): 648 a 1224 Hz
    - Octava 6 (m=5): 1296 a 2448 Hz
    """
    # Octava 1 (m=0)
    assert octava_de_frecuencia(40.5) == 0
    assert octava_de_frecuencia(54) == 0
    assert octava_de_frecuencia(76.5) == 0

    # Octava 2 (m=1)
    assert octava_de_frecuencia(81) == 1
    assert octava_de_frecuencia(108) == 1
    assert octava_de_frecuencia(153) == 1

    # Octava 3 (m=2)
    assert octava_de_frecuencia(162) == 2
    assert octava_de_frecuencia(306) == 2

    # Octava 6 (m=5)
    assert octava_de_frecuencia(1296) == 5
    assert octava_de_frecuencia(2448) == 5


# ============================================================
# MATRIZ MÓVIL
# ============================================================

def test_frecuencia_desplazada():
    """Desplazamiento por octavas."""
    f = frecuencia_desplazada(0, 0, 0)
    assert f == Fraction(81, 2)
    f_suba = frecuencia_desplazada(0, 0, 1)
    assert f_suba == Fraction(81)
    f_baja = frecuencia_desplazada(0, 0, -1)
    assert f_baja == Fraction(81, 4)


def test_rango_desplazado():
    """Rango audible desplazado k octavas."""
    f_min, f_max = rango_desplazado(0)
    assert f_min == Fraction(81, 2)    # 40.5
    assert f_max == Fraction(2448)     # 2448


# ============================================================
# VERIFICACIONES DEL CANON
# ============================================================

def test_verificar_matriz_canonica():
    """Todas las verificaciones del canon deben pasar."""
    v = verificar_matriz_canonica()
    for clave, valor in v.items():
        assert valor, f"Verificación fallida: {clave}"


# ============================================================
# AISLAMIENTO DE BASE 10
# ============================================================

def test_no_usa_440_hz():
    """NO se usa 440 Hz (La4 euclidiano)."""
    m = matriz_completa()
    for fila in m:
        for valor in fila:
            assert valor != Fraction(440)


def test_no_usa_temperamento_igual():
    """NO se usa 2^(1/12) como ratio."""
    # Ratio euclidiano entre semitonos: 2^(1/12) ≈ 1.0595
    # Ratio canónico MI→FA: 42.75 / 40.5 = 1.0556
    f_mi = float(frecuencia_canonica(0, 0))
    f_fa = float(frecuencia_canonica(1, 0))
    ratio_real = f_fa / f_mi
    ratio_temperado = 2 ** (1/12)
    # Deben ser diferentes (aunque cercanos)
    assert abs(ratio_real - ratio_temperado) > 0.001


def test_no_usa_pi_euclidiano():
    """La frecuencia NO depende de π euclidiano."""
    from base9.constantes import PI9, THETA9
    # Verificar que π₉ ≠ π euclidiano
    pi_euclidiano = 3.141592653589793
    assert abs(float(PI9) - pi_euclidiano) > 0.01
    # Verificar que Θ₉ = 324, no 360
    assert THETA9 == 324


def test_frecuencia_fundamental_canon():
    """F0 = 40.5 Hz, no 440."""
    assert F0 == Fraction(81, 2)
    assert float(F0) == 40.5