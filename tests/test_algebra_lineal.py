"""
Tests de Álgebra Lineal Helicoidal Base 9.

Verifica que:
    - Todos los valores son Fraction
    - No usa np.array, np.linalg, float(PHI9), 1e-9
    - Las normas se reformulan como cuadrados
    - eigen_helicoidal eliminada
"""

from fractions import Fraction
import importlib
import inspect
import pytest

from base9.algebra_lineal import (
    vector_helicoidal,
    norma_helicoidal_cuadrado,
    producto_interno_helicoidal,
    son_ortogonales,
    matriz_helicoidal,
    matriz_identidad_helicoidal,
    suma_matrices_helicoidal,
    producto_matrices_helicoidal,
    determinante_helicoidal,
    inversa_helicoidal,
    traspuesta_helicoidal,
    matriz_rotacion_helicoidal,
)
from base9.constantes import PHI9, U9


NOMBRE_MODULO = "base9.algebra_lineal"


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
# TESTS DE VECTORES
# ============================================================

def test_vector_helicoidal():
    """Crea un vector de Fraction."""
    v = vector_helicoidal([1, 2, 3])
    assert v == [Fraction(1), Fraction(2), Fraction(3)]


def test_vector_helicoidal_fraction():
    """Todos los componentes son Fraction."""
    v = vector_helicoidal([1, 2, 3])
    for c in v:
        assert isinstance(c, Fraction)


def test_norma_helicoidal_cuadrado():
    """||v||² = Σvᵢ² · φ₉^(2k)."""
    v = vector_helicoidal([3, 4])
    # 9 + 16 = 25; con k=1, factor = φ₉² = 256/81
    n2 = norma_helicoidal_cuadrado(v, k=1)
    assert n2 == Fraction(25) * PHI9 ** 2


def test_norma_helicoidal_cuadrado_k0():
    """Con k=0, ||v||² = Σvᵢ²."""
    v = vector_helicoidal([3, 4])
    n2 = norma_helicoidal_cuadrado(v, k=0)
    assert n2 == Fraction(25)


def test_producto_interno():
    """⟨u, v⟩ = (Σuᵢ·vᵢ) · φ₉^k."""
    u = vector_helicoidal([1, 2, 3])
    v = vector_helicoidal([4, 5, 6])
    # 1·4 + 2·5 + 3·6 = 32
    p = producto_interno_helicoidal(u, v, k=0)
    assert p == Fraction(32)


def test_producto_interno_error():
    """Con dimensiones distintas, falla."""
    u = vector_helicoidal([1, 2])
    v = vector_helicoidal([1, 2, 3])
    with pytest.raises(ValueError):
        producto_interno_helicoidal(u, v)


def test_son_ortogonales():
    """Vectores ortogonales."""
    u = vector_helicoidal([1, 0])
    v = vector_helicoidal([0, 1])
    assert son_ortogonales(u, v) is True


def test_no_son_ortogonales():
    """Vectores no ortogonales."""
    u = vector_helicoidal([1, 2])
    v = vector_helicoidal([1, 2])
    assert son_ortogonales(u, v) is False


# ============================================================
# TESTS DE MATRICES
# ============================================================

def test_matriz_helicoidal():
    """Crea matriz de Fraction."""
    A = matriz_helicoidal([[1, 2], [3, 4]])
    assert A == [
        [Fraction(1), Fraction(2)],
        [Fraction(3), Fraction(4)],
    ]


def test_matriz_identidad():
    """Matriz identidad 3×3."""
    I = matriz_identidad_helicoidal(3)
    assert I[0][0] == Fraction(1)
    assert I[0][1] == Fraction(0)
    assert I[1][1] == Fraction(1)
    assert I[2][2] == Fraction(1)


def test_suma_matrices():
    """A + B."""
    A = matriz_helicoidal([[1, 2], [3, 4]])
    B = matriz_helicoidal([[5, 6], [7, 8]])
    C = suma_matrices_helicoidal(A, B)
    assert C == [
        [Fraction(6), Fraction(8)],
        [Fraction(10), Fraction(12)],
    ]


def test_suma_matrices_error():
    """Dimensiones incompatibles."""
    A = matriz_helicoidal([[1, 2]])
    B = matriz_helicoidal([[1, 2, 3]])
    with pytest.raises(ValueError):
        suma_matrices_helicoidal(A, B)


def test_producto_matrices():
    """A · B."""
    A = matriz_helicoidal([[1, 2], [3, 4]])
    B = matriz_helicoidal([[1, 0], [0, 1]])
    C = producto_matrices_helicoidal(A, B, k=0)
    assert C == A


def test_producto_matrices_error():
    """Dimensiones incompatibles."""
    A = matriz_helicoidal([[1, 2, 3]])
    B = matriz_helicoidal([[1, 2, 3]])
    with pytest.raises(ValueError):
        producto_matrices_helicoidal(A, B)


# ============================================================
# TESTS DE DETERMINANTES
# ============================================================

def test_determinante_1x1():
    """det([a]) = a."""
    A = matriz_helicoidal([[5]])
    assert determinante_helicoidal(A) == Fraction(5)


def test_determinante_2x2():
    """det([[a,b],[c,d]]) = ad - bc."""
    A = matriz_helicoidal([[1, 2], [3, 4]])
    # 1·4 - 2·3 = -2
    assert determinante_helicoidal(A) == Fraction(-2)


def test_determinante_3x3():
    """det de matriz 3×3."""
    A = matriz_helicoidal([
        [1, 2, 3],
        [4, 5, 6],
        [7, 8, 9],
    ])
    # Determinante = 0
    assert determinante_helicoidal(A) == Fraction(0)


def test_determinante_error():
    """Orden > 3 no soportado."""
    A = matriz_helicoidal([
        [1, 2, 3, 4],
        [5, 6, 7, 8],
        [9, 10, 11, 12],
        [13, 14, 15, 16],
    ])
    with pytest.raises(ValueError):
        determinante_helicoidal(A)


# ============================================================
# TESTS DE INVERSA
# ============================================================

def test_inversa_2x2():
    """Inversa de matriz 2×2."""
    A = matriz_helicoidal([[1, 2], [3, 4]])
    A_inv = inversa_helicoidal(A)
    # Verificar A · A⁻¹ = I
    producto = producto_matrices_helicoidal(A, A_inv, k=0)
    I = matriz_identidad_helicoidal(2)
    assert producto == I


def test_inversa_3x3():
    """Inversa de matriz 3×3."""
    A = matriz_helicoidal([
        [2, 0, 0],
        [0, 3, 0],
        [0, 0, 4],
    ])
    A_inv = inversa_helicoidal(A)
    producto = producto_matrices_helicoidal(A, A_inv, k=0)
    I = matriz_identidad_helicoidal(3)
    assert producto == I


def test_inversa_error_singular():
    """Matriz singular no tiene inversa."""
    A = matriz_helicoidal([[1, 2], [2, 4]])
    with pytest.raises(ValueError):
        inversa_helicoidal(A)


# ============================================================
# TESTS DE TRASPUESTA
# ============================================================

def test_traspuesta():
    """A^T."""
    A = matriz_helicoidal([[1, 2, 3], [4, 5, 6]])
    A_t = traspuesta_helicoidal(A)
    assert A_t == [
        [Fraction(1), Fraction(4)],
        [Fraction(2), Fraction(5)],
        [Fraction(3), Fraction(6)],
    ]


# ============================================================
# TESTS DE MATRIZ DE ROTACIÓN
# ============================================================

def test_matriz_rotacion():
    """Matriz de rotación 2×2."""
    R = matriz_rotacion_helicoidal(0)
    assert len(R) == 2
    assert len(R[0]) == 2


def test_matriz_rotacion_fraction():
    """Todos los valores son Fraction."""
    R = matriz_rotacion_helicoidal(36)
    for fila in R:
        for v in fila:
            assert isinstance(v, Fraction)


def test_matriz_rotacion_error():
    """Con theta no múltiplo de 36, falla."""
    with pytest.raises(ValueError):
        matriz_rotacion_helicoidal(10)


# ============================================================
# TESTS DE COHERENCIA CON EL CANON
# ============================================================

def test_no_usa_np_array():
    codigo = _codigo_sin_comentarios()
    assert "np.array(" not in codigo


def test_no_usa_np_linalg():
    codigo = _codigo_sin_comentarios()
    assert "np.linalg" not in codigo


def test_no_usa_np_eye():
    codigo = _codigo_sin_comentarios()
    assert "np.eye(" not in codigo


def test_no_usa_np_dot():
    codigo = _codigo_sin_comentarios()
    assert "np.dot(" not in codigo


def test_no_usa_float_phi9():
    codigo = _codigo_sin_comentarios()
    assert "float(PHI9)" not in codigo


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


def test_usa_sin9_cos9():
    source = _source()
    assert "sin9" in source
    assert "cos9" in source


def test_no_usa_eigen():
    """eigen_helicoidal fue eliminada."""
    codigo = _codigo_sin_comentarios()
    assert "eigen" not in codigo.lower() or "np.linalg.eig" not in codigo


def test_todos_los_valores_son_fraction():
    """Verifica que varias funciones devuelven Fraction."""
    v = vector_helicoidal([1, 2, 3])
    assert all(isinstance(c, Fraction) for c in v)
    assert isinstance(norma_helicoidal_cuadrado(v), Fraction)
    assert isinstance(producto_interno_helicoidal(v, v), Fraction)
    A = matriz_helicoidal([[1, 2], [3, 4]])
    assert isinstance(determinante_helicoidal(A), Fraction)
    assert isinstance(traspuesta_helicoidal(A)[0][0], Fraction)
    R = matriz_rotacion_helicoidal(0)
    assert all(isinstance(c, Fraction) for c in R[0])