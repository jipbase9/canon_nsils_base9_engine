"""
Tests de teoría de categorías helicoidal.
"""

import pytest
from base9 import (
    CategoriaHelicoidal,
    FunctorHelicoidal,
    categoria_conjuntos,
    functor_identidad,
    producto_categorico,
    coproducto_categorico,
)


def test_categoria_creacion():
    c = CategoriaHelicoidal("Set", ["A", "B"], {})
    assert len(c.objetos) == 2
    assert c.nombre == "Set"


def test_categoria_agregar_morfismo():
    c = CategoriaHelicoidal("Set", ["A", "B"], {})
    c.agregar_morfismo("A", "B", "f")
    assert c.morfismos_entre("A", "B") == ["f"]


def test_categoria_identidad():
    c = CategoriaHelicoidal("Set", ["A"], {})
    c.agregar_identidad("A", "id_A")
    assert c.identidades["A"] == "id_A"


def test_categoria_conjuntos():
    c = categoria_conjuntos()
    assert c.nombre == "Set"
    assert "A" in c.objetos


def test_functor_identidad():
    c = categoria_conjuntos()
    F = functor_identidad(c)
    assert F.nombre == "Id"
    assert F.aplicar_objeto("A") == "A"
    assert F.aplicar_morfismo("f") == "f"


def test_functor_personalizado():
    c = categoria_conjuntos()
    F = FunctorHelicoidal(
        "Doble",
        c, c,
        mapeo_objetos=lambda x: x + "2",
        mapeo_morfismos=lambda f: f + "_doble"
    )
    assert F.aplicar_objeto("A") == "A2"


def test_producto_categorico():
    p = producto_categorico("A", "B")
    assert p == ("A", "B")


def test_coproducto_categorico():
    c = coproducto_categorico("A", "B")
    assert c == ("A", "B")