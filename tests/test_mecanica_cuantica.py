"""
Tests de Mecánica Cuántica Helicoidal Base 9.

Verifica que:
    - Todos los valores son Fraction
    - Los estados tienen 3 componentes (trisección)
    - La normalización es con T₉ = 1/3
    - T₉ = 1/3 es el "similar" de 1/√2 en base 9
    - No usa np.exp, np.linalg, np.random, float()

EXPLICACIÓN DEL "SIMILAR" DE 1/√2:

    En cuántica estándar, 1/√2 ≈ 0.7071 normaliza 2 componentes.
    En base 9, T₉ = 1/3 normaliza 3 componentes.

    Verificación:
        3 · (1/3)² = 3 · 1/9 = 1/3 = T₉ ✓

    La estructura es análoga, solo cambia el número de componentes
    (2 en cuántica, 3 en base 9) y el factor (1/√2 en cuántica,
    T₉ = 1/3 en base 9).
"""

from fractions import Fraction
import importlib
import inspect
import pytest

from base9.mecanica_cuantica import (
    HBAR_9, ALPHA_9, E9_Q, NORMALIZACION_9, NIVELES_CANON,
    qubit, qubit_0, qubit_1, qubit_2,
    qubit_mas, qubit_menos,
    estado_bell, estado_bell_psi_menos,
    operador_posicion, operador_momento,
    operador_pauli_x, operador_pauli_z,
    conmutador,
    puerta_x, puerta_z, puerta_h,
    producto_matrices, producto_tensor,
    niveles_energia_hidrogeno,
    transicion_energia, frecuencia_transicion,
    incertidumbre_heisenberg,
    espin_1_2, rotar_espin,
    es_entrelazado, fidelidad,
    schrodinger_1d_estado, densidad_probabilidad,
)
from base9.constantes import PHI9, PI9, T9, THETA9, U9


# ============================================================
# UTILIDADES
# ============================================================

NOMBRE_MODULO = "base9.mecanica_cuantica"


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

def test_HBAR_9():
    assert HBAR_9 == Fraction(81, 16)


def test_ALPHA_9():
    assert ALPHA_9 == Fraction(8, 121)


def test_E9_Q():
    assert E9_Q == Fraction(9)


def test_NORMALIZACION_9():
    """La constante de normalización es T₉ = 1/3."""
    assert NORMALIZACION_9 == Fraction(1, 3)


def test_NIVELES_CANON():
    assert NIVELES_CANON == [1, 2, 3, 4, 6, 8, 9, 12, 16, 18, 24, 27]


# ============================================================
# TESTS DEL "SIMILAR" DE 1/√2
# ============================================================

def test_normalizacion_3_componentes():
    """
    Con 3 componentes y factor T₉ = 1/3:
        3 · (1/3)² = 3 · 1/9 = 1/3 = T₉
    Verifica la analogía con 2 · (1/√2)² = 1.
    """
    resultado = 3 * (T9 ** 2)
    assert resultado == T9


def test_T9_no_es_1_sobre_raiz_2():
    """T₉ = 1/3 ≠ 1/√2 ≈ 0.7071."""
    assert T9 != Fraction(7071, 10000)  # 1/√2 aproximado
    assert T9 == Fraction(1, 3)


def test_T9_es_la_constante_correcta():
    """T₉ = 1/3 es la constante del sistema, no 1/√2."""
    assert isinstance(T9, Fraction)
    assert T9 == Fraction(1, 3)


# ============================================================
# TESTS DE ESTADOS
# ============================================================

def test_qubit_0():
    assert qubit_0() == (Fraction(1), Fraction(0), Fraction(0))


def test_qubit_1():
    assert qubit_1() == (Fraction(0), Fraction(1), Fraction(0))


def test_qubit_2():
    assert qubit_2() == (Fraction(0), Fraction(0), Fraction(1))


def test_qubit_3_componentes():
    """El qubit tiene 3 componentes (trisección)."""
    q = qubit_0()
    assert len(q) == 3


def test_qubit_mas():
    """|+₉⟩ = T₉(|0⟩ + |1⟩ + |2⟩)."""
    q = qubit_mas()
    assert q == (T9, T9, T9)


def test_qubit_menos():
    """|-₉⟩ = T₉(|0⟩ - |1⟩ + |2⟩)."""
    q = qubit_menos()
    assert q == (T9, -T9, T9)


def test_qubit_normalizado():
    """El qubit normalizado tiene 3 componentes Fraction."""
    q = qubit(1, 2, 3)
    assert len(q) == 3
    for componente in q:
        assert isinstance(componente, Fraction)


def test_estado_bell():
    """El estado de Bell tiene 9 componentes (3 qubits × 3 componentes)."""
    e = estado_bell()
    assert len(e) == 9


def test_estado_bell_valores():
    """|Φ⁺₉⟩ = T₉(|00⟩ + |11⟩ + |22⟩)."""
    e = estado_bell()
    assert e == (T9, 0, 0, 0, T9, 0, 0, 0, T9)


def test_estado_bell_3_componentes_diagonales():
    """El estado de Bell tiene 3 componentes no nulos (diagonales)."""
    e = estado_bell()
    no_nulos = sum(1 for x in e if x != 0)
    assert no_nulos == 3


def test_estado_bell_psi_menos():
    """|Ψ⁻₉⟩ = T₉(|01⟩ - |10⟩ + |20⟩)."""
    e = estado_bell_psi_menos()
    assert e == (0, T9, 0, -T9, 0, 0, T9, 0, 0)


# ============================================================
# TESTS DE OPERADORES
# ============================================================

def test_operador_posicion():
    """El operador posición es 3×3."""
    P = operador_posicion()
    assert len(P) == 3
    assert len(P[0]) == 3


def test_operador_posicion_permutacion():
    """El operador posición es permutación cíclica."""
    P = operador_posicion()
    assert P[0][1] == Fraction(1)
    assert P[1][2] == Fraction(1)
    assert P[2][0] == Fraction(1)


def test_operador_momento():
    """El operador momento es la permutación inversa."""
    P = operador_momento()
    assert P[0][2] == Fraction(1)
    assert P[1][0] == Fraction(1)
    assert P[2][1] == Fraction(1)


def test_puerta_x():
    """Puerta X = permutación cíclica."""
    X = puerta_x()
    assert X[0][1] == Fraction(1)


def test_puerta_z():
    """Puerta Z usa φ₉ en la diagonal."""
    Z = puerta_z()
    assert Z[1][1] == PHI9
    assert Z[2][2] == PHI9 ** 2


def test_puerta_h_usa_T9():
    """
    La puerta H₉ usa T₉ = 1/3 como factor.

    H₉ = T₉ · [[1, 1, 1], [1, -1, 1], [1, 1, -1]]
    """
    H = puerta_h()
    assert H[0][0] == T9
    assert H[1][1] == -T9
    assert H[2][2] == -T9


def test_puerta_h_estructura():
    """La puerta H₉ es 3×3 con estructura de Hadamard."""
    H = puerta_h()
    assert len(H) == 3
    assert len(H[0]) == 3
    # Diagonal: T₉, -T₉, -T₉
    assert H[0][0] == T9
    assert H[1][1] == -T9
    assert H[2][2] == -T9
    # Off-diagonal: T₉
    assert H[0][1] == T9
    assert H[0][2] == T9
    assert H[1][0] == T9
    assert H[1][2] == T9
    assert H[2][0] == T9
    assert H[2][1] == T9


def test_producto_matrices():
    """Producto de matrices con Fraction."""
    A = [[Fraction(1), Fraction(2)], [Fraction(3), Fraction(4)]]
    B = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)]]
    C = producto_matrices(A, B)
    assert C == A


def test_producto_matrices_identidad():
    """A · I = A."""
    A = [[Fraction(1), Fraction(2)], [Fraction(3), Fraction(4)]]
    I = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)]]
    C = producto_matrices(A, I)
    assert C == A


def test_producto_tensor():
    """Producto tensorial con Fraction."""
    A = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)]]
    B = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)]]
    C = producto_tensor(A, B)
    assert len(C) == 4
    assert len(C[0]) == 4
    assert C[0][0] == Fraction(1)
    assert C[3][3] == Fraction(1)


def test_conmutador_mismo_operador():
    """El conmutador de un operador consigo mismo es cero."""
    P = operador_posicion()
    c = conmutador(P, P)
    for fila in c:
        for v in fila:
            assert v == Fraction(0)


# ============================================================
# TESTS DE HIDRÓGENO
# ============================================================

def test_niveles_energia_hidrogeno():
    """Los niveles de energía son Fraction."""
    niveles = niveles_energia_hidrogeno()
    for n, E in niveles.items():
        assert isinstance(E, Fraction)


def test_nivel_n1():
    """E₁ = -1377/320 eV."""
    niveles = niveles_energia_hidrogeno()
    assert niveles[1] == Fraction(-1377, 320)


def test_transicion_energia():
    """ΔE(3→2) = -1377/320 · (1/9 - 1/4)."""
    dE = transicion_energia(3, 2)
    esperado = Fraction(-1377, 320) * (Fraction(1, 9) - Fraction(1, 4))
    assert dE == esperado


def test_frecuencia_transicion():
    """ν = ΔE / ℏ₉."""
    nu = frecuencia_transicion(3, 2)
    dE = transicion_energia(3, 2)
    assert nu == dE / HBAR_9
    assert isinstance(nu, Fraction)


# ============================================================
# TESTS DE INCERTIDUMBRE
# ============================================================

def test_incertidumbre_heisenberg():
    """Δx·Δp ≥ ℏ₉/2 · φ₉^k."""
    dp = incertidumbre_heisenberg(1, 36)
    assert dp == HBAR_9 / 2 * PHI9


def test_incertidumbre_fraction():
    dp = incertidumbre_heisenberg(1, 36)
    assert isinstance(dp, Fraction)


def test_incertidumbre_theta_0():
    """Con theta = 0, factor = 1."""
    dp = incertidumbre_heisenberg(1, 0)
    assert dp == HBAR_9 / 2


# ============================================================
# TESTS DE ESPÍN
# ============================================================

def test_espin_1_2():
    """El espín tiene 3 estados."""
    s = espin_1_2()
    assert len(s) == 3
    assert "arriba" in s
    assert "abajo" in s
    assert "lateral" in s


def test_rotar_espin():
    """La rotación devuelve (cos₉, sin₉, T₉)."""
    r = rotar_espin(36)
    assert len(r) == 3
    for componente in r:
        assert isinstance(componente, Fraction)


# ============================================================
# TESTS DE ENTRELAZAMIENTO
# ============================================================

def test_es_entrelazado():
    """El estado de Bell está entrelazado."""
    e = estado_bell()
    assert es_entrelazado(e)


def test_fidelidad():
    """Fidelidad de un estado consigo mismo."""
    e = estado_bell()
    f = fidelidad(e, e)
    assert isinstance(f, Fraction)


# ============================================================
# TESTS DE SCHRÖDINGER
# ============================================================

def test_schrodinger_1d():
    """La función de onda usa sin₉."""
    psi = schrodinger_1d_estado(1, 36)
    assert isinstance(psi, Fraction)


def test_densidad_probabilidad():
    """|ψ|² es Fraction."""
    rho = densidad_probabilidad(Fraction(4, 9))
    assert rho == Fraction(16, 81)


# ============================================================
# TESTS DE COHERENCIA CON EL CANON
# ============================================================

def test_no_usa_np_exp():
    codigo = _codigo_sin_comentarios()
    assert "np.exp(" not in codigo


def test_no_usa_np_linalg():
    codigo = _codigo_sin_comentarios()
    assert "np.linalg" not in codigo


def test_no_usa_np_random():
    codigo = _codigo_sin_comentarios()
    assert "np.random" not in codigo


def test_no_usa_np_sin():
    codigo = _codigo_sin_comentarios()
    assert "np.sin(" not in codigo
    assert "np.cos(" not in codigo


def test_no_usa_np_linspace():
    codigo = _codigo_sin_comentarios()
    assert "np.linspace(" not in codigo


def test_no_usa_float():
    codigo = _codigo_sin_comentarios()
    lineas = codigo.split("\n")
    for linea in lineas:
        if "float(" in linea:
            assert False, f"Encontrado float( en: {linea}"


def test_no_usa_sqrt():
    """No usa √2 ni sqrt."""
    codigo = _codigo_sin_comentarios()
    assert "sqrt(" not in codigo
    assert "** 0.5" not in codigo
    assert "** 1/2" not in codigo


def test_no_usa_pi_euclidiano():
    codigo = _codigo_sin_comentarios()
    assert "3.14" not in codigo
    assert "3.14159" not in codigo


def test_no_usa_360():
    codigo = _codigo_sin_comentarios()
    assert "360" not in codigo


def test_usa_T9():
    """El módulo debe usar T₉ = 1/3."""
    source = _source()
    assert "T9" in source


def test_usa_PHI9():
    """El módulo debe usar φ₉."""
    source = _source()
    assert "PHI9" in source


def test_usa_factor_radial():
    """El módulo debe usar factor_radial."""
    source = _source()
    assert "factor_radial" in source


def test_todos_los_valores_son_fraction():
    """Todos los valores de las funciones principales son Fraction."""
    assert all(isinstance(x, Fraction) for x in qubit_0())
    assert all(isinstance(x, Fraction) for x in qubit_mas())
    assert all(isinstance(x, Fraction) for x in estado_bell())
    assert isinstance(transicion_energia(3, 2), Fraction)
    assert isinstance(frecuencia_transicion(3, 2), Fraction)
    assert isinstance(incertidumbre_heisenberg(1, 36), Fraction)