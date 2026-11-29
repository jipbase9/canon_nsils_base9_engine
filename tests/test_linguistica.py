"""
Tests de Linguistica Helicoidal Base 9.

Verifica:
    - Conteo de sílabas y fonemas
    - Clasificación de palabras (aguda, género, plural)
    - Análisis morfológico y sintáctico
    - Similitud Jaccard
    - Frecuencia de palabras
    - Índice de legibilidad
    - Diversidad léxica
    - Entropía de Shannon
    - Código Morse

NOTA: linguistica.py es un módulo AUXILIAR (no canónico).
Puede usar math.log2 (entropía en bits) y constantes empíricas.
"""

import pytest

from base9.linguistica import (
    contar_silabas,
    contar_fonemas,
    es_aguda,
    plural_es,
    genero_es,
    analizar_morfologia,
    analizar_oracion,
    es_pregunta,
    es_exclamacion,
    similitud_jaccard,
    frecuencia_palabras,
    palabras_mas_frecuentes,
    longitud_media_palabras,
    indice_legibilidad,
    diversidad_lexica,
    entropia_texto,
    alfabeto_morse,
    texto_a_morse,
)


# ============================================================
# 1. SÍLABAS Y FONEMAS
# ============================================================

def test_contar_silabas_monosilabo():
    assert contar_silabas("sol") == 1


def test_contar_silabas_bisilabo():
    assert contar_silabas("casa") == 2


def test_contar_silabas_trisilabo():
    assert contar_silabas("computadora") >= 3


def test_contar_silabas_palabra_vacia():
    assert contar_silabas("") == 1


def test_contar_fonemas():
    assert contar_fonemas("sol") == 3
    assert contar_fonemas("") == 0


# ============================================================
# 2. CLASIFICACIÓN DE PALABRAS
# ============================================================

def test_es_aguda():
    """
    es_aguda es una APROXIMACIÓN: verifica si la última letra
    es vocal o 'n'/'s'. NO determina la sílaba tónica real.

    Ejemplos:
        - "sofá" → termina en vocal acentuada → True
        - "casa" → termina en vocal → True (aunque no sea aguda real)
        - "sol" → termina en consonante → False
        - "cancion" → termina en 'n' → True
    """
    assert es_aguda("sofá") is True
    assert es_aguda("casa") is True    # aproximación
    assert es_aguda("cancion") is True
    assert es_aguda("sol") is False
    assert es_aguda("arbol") is False


def test_es_aguda_vacia():
    assert es_aguda("") is False


def test_plural_es_vocal():
    assert plural_es("casa") == "casas"


def test_plural_es_consonante():
    assert plural_es("sol") == "soles"


def test_genero_es_femenino():
    assert genero_es("casa") == "femenino"


def test_genero_es_masculino():
    assert genero_es("libro") == "masculino"


def test_genero_es_indeterminado():
    assert genero_es("sol") == "indeterminado"


# ============================================================
# 3. ANÁLISIS MORFOLÓGICO Y SINTÁCTICO
# ============================================================

def test_analizar_morfologia():
    m = analizar_morfologia("casa")
    assert m["palabra"] == "casa"
    assert m["genero"] == "femenino"


def test_analizar_morfologia_corta():
    m = analizar_morfologia("a")
    assert m["palabra"] == "a"


def test_analizar_oracion():
    o = analizar_oracion("el gato duerme")
    assert o["num_palabras"] == 3
    assert o["palabras"][0] == "el"


def test_analizar_oracion_vacia():
    o = analizar_oracion("")
    assert o["num_palabras"] == 0


def test_es_pregunta():
    assert es_pregunta("¿Cómo estás?") is True
    assert es_pregunta("Hola") is False


def test_es_exclamacion():
    assert es_exclamacion("¡Hola!") is True
    assert es_exclamacion("Hola") is False


# ============================================================
# 4. SIMILITUD Y FRECUENCIA
# ============================================================

def test_similitud_jaccard_iguales():
    assert similitud_jaccard("hola mundo", "hola mundo") == 1.0


def test_similitud_jaccard_disjuntos():
    assert similitud_jaccard("hola", "adios") == 0


def test_similitud_jaccard_parcial():
    s = similitud_jaccard("hola mundo", "hola")
    assert 0 < s < 1


def test_similitud_jaccard_vacios():
    assert similitud_jaccard("", "") == 0


def test_frecuencia_palabras():
    f = frecuencia_palabras("hola hola mundo")
    assert f["hola"] == 2
    assert f["mundo"] == 1


def test_palabras_mas_frecuentes():
    top = palabras_mas_frecuentes("hola hola mundo mundo mundo", n=2)
    assert top[0] == ("mundo", 3)
    assert top[1] == ("hola", 2)


def test_longitud_media_palabras():
    l = longitud_media_palabras("sol luna estrella")
    assert l == (3 + 4 + 8) / 3


def test_longitud_media_vacia():
    assert longitud_media_palabras("") == 0


# ============================================================
# 5. LEGIBILIDAD Y DIVERSIDAD
# ============================================================

def test_indice_legibilidad():
    i = indice_legibilidad("hola mundo. adios mundo.")
    assert isinstance(i, float)


def test_indice_legibilidad_vacio():
    assert indice_legibilidad("") == 0


def test_diversidad_lexica():
    d = diversidad_lexica("hola mundo")
    assert d == 1.0


def test_diversidad_lexica_repetida():
    d = diversidad_lexica("hola hola hola")
    assert d == 1 / 3


def test_diversidad_lexica_vacia():
    assert diversidad_lexica("") == 0


# ============================================================
# 6. ENTROPÍA
# ============================================================

def test_entropia_texto_uniforme():
    """Una sola palabra repetida → entropía 0."""
    H = entropia_texto("hola hola hola")
    assert H == 0


def test_entropia_texto_variado():
    """Dos palabras igual frecuencia → entropía 1 bit."""
    H = entropia_texto("hola mundo")
    assert H == 1.0


def test_entropia_texto_vacio():
    assert entropia_texto("") == 0


# ============================================================
# 7. CÓDIGO MORSE
# ============================================================

def test_alfabeto_morse():
    morse = alfabeto_morse()
    assert morse["A"] == ".-"
    assert morse["Z"] == "--.."
    assert len(morse) == 26


def test_texto_a_morse():
    resultado = texto_a_morse("SOS")
    assert resultado == "... --- ..."


def test_texto_a_morse_espacio():
    resultado = texto_a_morse("A B")
    assert ".-" in resultado