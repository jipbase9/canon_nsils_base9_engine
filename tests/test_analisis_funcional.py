"""
Tests del módulo de Análisis Funcional Helicoidal Base 9.

Verifica las funciones de `base9.analisis_funcional` contra el
Tratado de Análisis Funcional Helicoidal v2.0.

REGLA FUNDAMENTAL:
    - PERIODO_9 = 324
    - E9_AF = 9
    - Producto interno con conjugado: ⟨u,v⟩ = Σ uᵢ·v̄ᵢ
    - Base ortogonal: e₉^(i·k·x/9)
    - NO se usa π euclidiano
    - NO se usa e euclidiano
"""

import math
import pytest
import numpy as np
from fractions import Fraction

from base9.analisis_funcional import (
    # Constantes
    PERIODO_9, E9_AF,
    # Espacios
    EspacioBanach, EspacioHilbert,
    # Operadores
    OperadorLineal,
    operador_identidad, operador_adjunto,
    operador_autoadjunto, operador_unitario,
    # Espectro
    espectro_operador, radio_espectral, resolvente,
    # Teoremas
    teorema_hahn_banach, teorema_aplicacion_abierta,
    teorema_grafico_cerrado,
    # L^p
    norma_lp, norma_lp_helicoidal, norma_l_infinito,
    espacio_lp, espacio_l2_helicoidal,
    # Fourier
    base_ortogonal, proyeccion_ortogonal,
    coeficientes_fourier_helicoidales,
    reconstruir_fourier_helicoidal,
    # Laplace
    transformada_laplace_helicoidal,
    # Constantes
    constantes_analisis_funcional,
)
from base9.constantes import PHI9, PI9, E9


# ============================================================
# CONSTANTES
# ============================================================

def test_periodo_9():
    """PERIODO_9 = 324."""
    assert PERIODO_9 == Fraction(324)


def test_e9_af():
    """E9_AF = 9."""
    assert E9_AF == Fraction(9)


# ============================================================
# ESPACIO DE BANACH
# ============================================================

def test_banach_norma():
    """||(3,4,0)|| = 5."""
    B = EspacioBanach("R³", [1, 2, 3])
    assert B.norma([3, 4, 0]) == 5.0


def test_banach_norma_cero():
    """||0|| = 0."""
    B = EspacioBanach("R³", [1, 2, 3])
    assert B.norma([0, 0, 0]) == 0.0


def test_banach_distancia():
    """d((0,0),(3,4)) = 5."""
    B = EspacioBanach("R²", [[0, 0], [3, 4]])
    assert B.distancia([0, 0], [3, 4]) == 5.0


def test_banach_distancia_cero():
    """d(x,x) = 0."""
    B = EspacioBanach("R²", [[1, 2]])
    assert B.distancia([1, 2], [1, 2]) == 0.0


# ============================================================
# ESPACIO DE HILBERT
# ============================================================

def test_hilbert_producto_interno():
    """⟨(1,2),(3,4)⟩ = 11."""
    H = EspacioHilbert("C²", [1, 2])
    assert H.producto_interno([1, 2], [3, 4]) == 11


def test_hilbert_producto_conjugado():
    """⟨x,y⟩ = conj(⟨y,x⟩) para complejos."""
    H = EspacioHilbert("C²", [1, 1])
    x = [1 + 1j, 0]
    y = [0, 1 + 1j]
    p_xy = H.producto_interno(x, y)
    p_yx = H.producto_interno(y, x)
    assert abs(p_xy - np.conj(p_yx)) < 1e-9


def test_hilbert_ortogonal():
    """(1,0) y (0,1) son ortogonales."""
    H = EspacioHilbert("C²", [1, 2])
    assert H.es_ortogonal([1, 0], [0, 1])


def test_hilbert_no_ortogonal():
    """(1,1) y (1,0) NO son ortogonales."""
    H = EspacioHilbert("C²", [1, 2])
    assert not H.es_ortogonal([1, 1], [1, 0])


def test_hilbert_norma_desde_producto():
    """||(3,4)|| = √⟨x,x⟩ = 5."""
    H = EspacioHilbert("C²", [1, 2])
    assert abs(H.norma_desde_producto([3, 4]) - 5.0) < 1e-9


# ============================================================
# OPERADOR LINEAL
# ============================================================

def test_operador_identidad():
    """I·x = x."""
    I = operador_identidad(3)
    x = [1, 2, 3]
    resultado = I.aplicar(x)
    assert np.allclose(resultado, x)


def test_operador_norma():
    """||diag(1,2)|| = 2."""
    T = OperadorLineal("T", [[1, 0], [0, 2]])
    assert abs(T.norma_operador() - 2.0) < 1e-9


def test_operador_es_acotado():
    """Todo operador con matriz finita es acotado."""
    T = OperadorLineal("T", [[1, 2], [3, 4]])
    assert T.es_acotado()


def test_operador_es_compacto():
    """Matriz <100 → compacto."""
    T = OperadorLineal("T", [[1, 0], [0, 1]])
    assert T.es_compacto()


def test_operador_aplicar():
    """T·x = y."""
    T = OperadorLineal("T", [[1, 2], [3, 4]])
    resultado = T.aplicar([1, 1])
    assert np.allclose(resultado, [3, 7])


# ============================================================
# ADJUNTO, AUTOADJUNTO, UNITARIO
# ============================================================

def test_operador_adjunto():
    """T* = conj(T).T."""
    T = OperadorLineal("T", [[1, 2j], [3, 4]])
    T_adj = operador_adjunto(T)
    assert np.allclose(T_adj.matriz, T.matriz.conj().T)


def test_operador_autoadjunto():
    """diag(1,2) es autoadjunto."""
    T = OperadorLineal("T", [[1, 0], [0, 2]])
    assert operador_autoadjunto(T)


def test_operador_no_autoadjunto():
    """[[1,2],[3,4]] NO es autoadjunto."""
    T = OperadorLineal("T", [[1, 2], [3, 4]])
    assert not operador_autoadjunto(T)


def test_operador_unitario():
    """Identidad es unitaria."""
    I = operador_identidad(3)
    assert operador_unitario(I)


def test_operador_no_unitario():
    """diag(2,3) NO es unitario."""
    T = OperadorLineal("T", [[2, 0], [0, 3]])
    assert not operador_unitario(T)


# ============================================================
# ESPECTRO
# ============================================================

def test_espectro_diagonal():
    """Espectro de diag(1,2) = {1, 2}."""
    T = OperadorLineal("T", [[1, 0], [0, 2]])
    valores = espectro_operador(T)
    assert sorted(np.abs(valores)) == [1, 2]


def test_radio_espectral():
    """Radio espectral de diag(1,2) = 2."""
    T = OperadorLineal("T", [[1, 0], [0, 2]])
    assert abs(radio_espectral(T) - 2.0) < 1e-9


def test_resolvente():
    """(T - λI)⁻¹ para T = diag(1,2), λ = 0.5."""
    T = OperadorLineal("T", [[1, 0], [0, 2]])
    R = resolvente(T, 0.5)
    esperado = np.diag([1/0.5, 1/1.5])
    assert np.allclose(R, esperado)


# ============================================================
# TEOREMAS
# ============================================================

def test_hahn_banach():
    """Extensión conceptual."""
    resultado = teorema_hahn_banach("f", "F")
    assert resultado["funcional"] == "f"
    assert resultado["extension"] == "F"


def test_aplicacion_abierta():
    """Operador acotado → aplicación abierta."""
    T = OperadorLineal("T", [[1, 0], [0, 1]])
    assert teorema_aplicacion_abierta(T)


def test_grafico_cerrado():
    """Operador acotado → gráfico cerrado."""
    T = OperadorLineal("T", [[1, 0], [0, 1]])
    assert teorema_grafico_cerrado(T)


# ============================================================
# NORMAS L^p
# ============================================================

def test_norma_lp_2():
    """||(3,4)||₂ = 5."""
    assert abs(norma_lp([3, 4], 2) - 5.0) < 1e-9


def test_norma_lp_1():
    """||(3,4)||₁ = 7."""
    assert abs(norma_lp([3, 4], 1) - 7.0) < 1e-9


def test_norma_lp_infinito():
    """||(3,-4,5)||∞ = 5."""
    assert norma_l_infinito([3, -4, 5]) == 5


def test_norma_lp_helicoidal():
    """norma_lp_helicoidal = norma_lp."""
    assert norma_lp_helicoidal([3, 4], 2) == norma_lp([3, 4], 2)


def test_espacio_lp():
    """espacio_lp(2) devuelve dict."""
    e = espacio_lp(2)
    assert e["p"] == 2
    assert "L^2" in e["nombre"]


def test_espacio_l2_helicoidal():
    """Espacio L² helicoidal."""
    H = espacio_l2_helicoidal(3)
    assert isinstance(H, EspacioHilbert)


# ============================================================
# FOURIER HELICOIDAL
# ============================================================

def test_base_ortogonal():
    """Base con exponenciales e₉."""
    base = base_ortogonal(1)
    assert len(base) == 3  # -1, 0, 1
    assert any("e₉" in b for b in base)


def test_coeficientes_fourier_constante():
    """Coeficientes de f(x)=1 → a₀=2 (aprox)."""
    f = lambda x: 1.0
    a, b = coeficientes_fourier_helicoidales(f, n_coef=5)
    # a₀ = (1/324)·∫₀³²⁴ 1 dx = 1
    assert abs(a[0] - 1.0) < 0.01


def test_reconstruir_fourier_constante():
    """Reconstruir f(x)=1 con coeficientes de f(x)=1."""
    f = lambda x: 1.0
    a, b = coeficientes_fourier_helicoidales(f, n_coef=5)
    # Reconstruir en x=0
    valor = reconstruir_fourier_helicoidal(a, b, x=0)
    assert abs(valor - 1.0) < 0.1


# ============================================================
# LAPLACE HELICOIDAL
# ============================================================

def test_laplace_constante():
    """ℒ₉{1}(s) = ∫₀^∞ e₉^(-st/9) dt."""
    f = lambda t: 1.0
    resultado = transformada_laplace_helicoidal(f, s=1.0, t_max=100)
    assert resultado > 0


def test_laplace_decrece():
    """ℒ₉{f}(s) decrece con s para f positiva."""
    f = lambda t: 1.0
    r1 = transformada_laplace_helicoidal(f, s=1.0)
    r2 = transformada_laplace_helicoidal(f, s=10.0)
    assert r2 < r1


# ============================================================
# CONSTANTES
# ============================================================

def test_constantes_analisis_funcional():
    """Diccionario con constantes del canon."""
    c = constantes_analisis_funcional()
    assert isinstance(c, dict)
    assert "PERIODO_9" in c
    assert "E9_AF" in c
    assert "PHI9" in c
    assert "PI9" in c


# ============================================================
# AISLAMIENTO DE BASE 10
# ============================================================

def test_no_usa_pi_euclidiano():
    """π₉ = 256/81 ≠ π euclidiano."""
    pi_euclidiano = 3.141592653589793
    assert abs(float(PI9) - pi_euclidiano) > 0.01


def test_no_usa_e_euclidiano():
    """e₉ = 9 ≠ e ≈ 2.718."""
    assert float(E9_AF) == 9
    assert float(E9_AF) != math.e


def test_periodo_no_es_2pi():
    """PERIODO_9 = 324 ≠ 2π."""
    assert PERIODO_9 == 324
    assert PERIODO_9 != 2 * math.pi


def test_producto_interno_usa_conjugado():
    """⟨x, y⟩ = Σ xᵢ·v̄ᵢ con complejos."""
    H = EspacioHilbert("C²", [1, 2])
    x = [1j, 0]
    y = [1j, 0]
    p = H.producto_interno(x, y)
    # 1j · conj(1j) = 1j · (-1j) = 1
    assert abs(p - 1.0) < 1e-9


def test_base_ortogonal_usa_e9():
    """Base ortogonal usa e₉ en el canon."""
    base = base_ortogonal(2)
    assert all("e₉" in b for b in base)