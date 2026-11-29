"""
Tests de lógica LH9.
"""

import pytest
from base9.logica import (
    neg9, and9, or9, imp9, iff9,
    es_verdadero, V9,
)


# ============================================================
# CONJUNTO DE VALORES DE VERDAD
# ============================================================

def test_v9():
    assert V9 == set(range(9))
    assert len(V9) == 9


# ============================================================
# NEGACIÓN HELICOIDAL ¬9(a) = 8 ⊖ a
# ============================================================

def test_neg9():
    assert neg9(0) == 8
    assert neg9(4) == 4
    assert neg9(8) == 0


def test_neg9_todos_los_valores():
    """¬9(a) = 8 - a para todo a en V9."""
    for a in V9:
        assert neg9(a) == 8 - a


def test_neg9_involutiva():
    """¬9(¬9(a)) = a."""
    for a in V9:
        assert neg9(neg9(a)) == a


# ============================================================
# CONJUNCIÓN HELICOIDAL a ∧9 b = min(a, b)
# ============================================================

def test_and9():
    assert and9(4, 6) == 4
    assert and9(8, 8) == 8
    assert and9(0, 5) == 0


def test_and9_conmutativa():
    for a in V9:
        for b in V9:
            assert and9(a, b) == and9(b, a)


def test_and9_asociativa():
    for a in [0, 2, 4, 6, 8]:
        for b in [1, 3, 5, 7]:
            for c in [0, 4, 8]:
                assert and9(and9(a, b), c) == and9(a, and9(b, c))


# ============================================================
# DISYUNCIÓN HELICOIDAL a ∨9 b = max(a, b)
# ============================================================

def test_or9():
    assert or9(4, 6) == 6
    assert or9(0, 0) == 0
    assert or9(8, 3) == 8


def test_or9_conmutativa():
    for a in V9:
        for b in V9:
            assert or9(a, b) == or9(b, a)


# ============================================================
# IMPLICACIÓN HELICOIDAL a →9 b = max(¬9(a), b)
# ============================================================

def test_imp9():
    assert imp9(4, 6) == 6
    assert imp9(8, 0) == 0
    assert imp9(0, 0) == 8


def test_imp9_casos_notables():
    """Casos clave de la implicación helicoidal."""
    # a=0: ¬9(0)=8, entonces max(8, b) = 8 siempre
    assert imp9(0, 0) == 8
    assert imp9(0, 4) == 8
    assert imp9(0, 8) == 8
    # a=8: ¬9(8)=0, entonces max(0, b) = b
    assert imp9(8, 0) == 0
    assert imp9(8, 4) == 4
    assert imp9(8, 8) == 8
    # a=4: ¬9(4)=4, entonces max(4, b)
    assert imp9(4, 0) == 4
    assert imp9(4, 4) == 4
    assert imp9(4, 8) == 8


# ============================================================
# BICONDICIONAL HELICOIDAL a ↔9 b = (a →9 b) ∧9 (b →9 a)
# ============================================================

def test_iff9():
    """
    Bicondicional helicoidal.
    
    iff9(a, b) = and9(imp9(a, b), imp9(b, a))
    
    Casos:
    - a = 4 (punto medio): iff9(4, 4) = 4
    - a = 0: iff9(0, 0) = 8
    - a = 8: iff9(8, 8) = 8
    - a ≠ b: valores intermedios
    """
    # Punto medio: verdad intermedia
    assert iff9(4, 4) == 4
    
    # Extremos: verdad total
    assert iff9(0, 0) == 8
    assert iff9(8, 8) == 8
    
    # Casos cruzados
    assert iff9(0, 8) == 0
    assert iff9(4, 6) == 4


def test_iff9_conmutativa():
    """a ↔9 b = b ↔9 a."""
    for a in [0, 2, 4, 6, 8]:
        for b in [1, 3, 5, 7]:
            assert iff9(a, b) == iff9(b, a)


# ============================================================
# ES_VERDADERO
# ============================================================

def test_es_verdadero():
    assert es_verdadero(8)
    assert es_verdadero(4)
    assert not es_verdadero(3)
    assert not es_verdadero(0)


def test_es_verdadero_umbral_personalizado():
    assert es_verdadero(6, umbral=5)
    assert not es_verdadero(4, umbral=5)


# ============================================================
# VALIDACIÓN
# ============================================================

def test_validacion():
    with pytest.raises(ValueError):
        neg9(9)
    with pytest.raises(ValueError):
        neg9(-1)


# ============================================================
# TEOREMAS DEL CANON
# ============================================================

def test_no_contradiccion():
    """
    Teorema de No Contradicción Helicoidal:
    ¬9(a ∧9 ¬9a) ≥ 4
    """
    for a in V9:
        val = neg9(and9(a, neg9(a)))
        assert val >= 4, f"Falla en a={a}: ¬9(a ∧9 ¬9a) = {val}"


def test_tercero_excluido():
    """
    Teorema del Tercero Excluido Helicoidal:
    a ∨9 ¬9a ≥ 4
    """
    for a in V9:
        val = or9(a, neg9(a))
        assert val >= 4, f"Falla en a={a}: a ∨9 ¬9a = {val}"


def test_consistencia():
    """
    Teorema de Consistencia Helicoidal:
    No existe a tal que a ∧9 ¬9a = 8
    """
    for a in V9:
        val = and9(a, neg9(a))
        assert val != 8, f"Contradicción absoluta en a={a}"


def test_leyes_de_morgan_helicoidales():
    """
    Leyes de De Morgan helicoidales:
    ¬9(a ∧9 b) = ¬9(a) ∨9 ¬9(b)
    ¬9(a ∨9 b) = ¬9(a) ∧9 ¬9(b)
    """
    for a in [0, 2, 4, 6, 8]:
        for b in [1, 3, 5, 7]:
            # Primera ley
            assert neg9(and9(a, b)) == or9(neg9(a), neg9(b))
            # Segunda ley
            assert neg9(or9(a, b)) == and9(neg9(a), neg9(b))