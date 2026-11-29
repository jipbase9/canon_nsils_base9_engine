"""
Tests del módulo series.py bajo el canon Base 9.

REGLA FUNDAMENTAL:
    - TODO en base 9, cero euclidiano
    - Solo Fraction e int (sin floats)
    - Retícula de 36° (U9)
    - Constantes del canon: PHI9, PI9, T9, E9, F0, CS9

Verifica:
    - Fibonacci helicoidal como sucesión geométrica pura
    - Series auxiliares exactas (Fraction)
    - Series de Taylor marcadas como euclidianas (NO son sin9/cos9)
    - Fourier discreto sobre 9 puntos de la retícula
    - Criterios de convergencia
    - Ausencia de contaminación euclidiana (math, numpy, float)

NOTA WINDOWS:
    Lecturas de archivo con encoding="utf-8" explícito para evitar
    UnicodeDecodeError con caracteres del canon (φ₉, π₉, ψ₉).
"""

import re
from fractions import Fraction
from pathlib import Path

import pytest

from base9.series import (
    # Fibonacci
    fibonacci_helicoidal,
    fibonacci_helicoidal_binet,
    fibonacci_helicoidal_inversa,
    # Sucesiones
    sucesion_geometrica_helicoidal,
    sucesion_aritmetica_helicoidal,
    # Sumas
    suma_geometrica_helicoidal,
    suma_armonica_helicoidal,
    # Series en la retícula
    serie_exponencial_helicoidal,
    serie_seno_helicoidal,
    serie_coseno_helicoidal,
    # Fourier
    coeficientes_fourier_helicoidales,
    reconstruir_fourier_helicoidal,
    # Convergencia
    serie_converge,
    razon_convergencia,
)
from base9.constantes import PHI9, F0, THETA9, U9


# ============================================================
# UTILIDADES (UTF-8 forzado para Windows)
# ============================================================

RUTA_SERIES = Path(__file__).parent.parent / "base9" / "series.py"


def _leer_codigo_utf8(path):
    """Lee un archivo .py como UTF-8 con fallback a latin-1."""
    path = Path(path)
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="latin-1")


def _leer_codigo_sin_comentarios(path):
    """
    Lee un archivo .py removiendo docstrings y comentarios.

    Necesario para auditar código fuente sin falsos positivos
    (ej: comentarios que mencionan "math.pi" pero no lo usan).
    """
    contenido = _leer_codigo_utf8(path)

    # Remover docstrings triples
    contenido = re.sub(r'"""[\s\S]*?"""', "", contenido)
    contenido = re.sub(r"'''[\s\S]*?'''", "", contenido)

    # Remover comentarios de línea
    lineas_limpias = []
    for linea in contenido.split("\n"):
        if "#" in linea:
            idx = linea.index("#")
            antes = linea[:idx]
            if antes.count('"') % 2 == 0 and antes.count("'") % 2 == 0:
                linea = antes
        lineas_limpias.append(linea)

    return "\n".join(lineas_limpias)


# ============================================================
# 1. AUDITORÍA DE CÓDIGO FUENTE (prohibición euclidiana)
# ============================================================

def test_series_no_usa_math():
    """series.py no debe importar math."""
    codigo = _leer_codigo_sin_comentarios(RUTA_SERIES)
    assert "import math" not in codigo, \
        "series.py no puede importar math (euclidiano)"


def test_series_no_usa_numpy():
    """series.py no debe importar numpy."""
    codigo = _leer_codigo_sin_comentarios(RUTA_SERIES)
    assert "import numpy" not in codigo, \
        "series.py no puede importar numpy (euclidiano)"
    assert "import np" not in codigo, \
        "series.py no puede importar np (euclidiano)"


def test_series_no_usa_float():
    """series.py no debe usar float() sobre constantes del canon."""
    codigo = _leer_codigo_sin_comentarios(RUTA_SERIES)
    patron = re.compile(r"float\((PHI9|PI9|E9|T9|N09|CS9|F0)\)")
    match = patron.search(codigo)
    assert not match, \
        f"series.py no puede usar float() sobre constantes: {match.group()}"


def test_series_no_usa_np_funciones():
    """series.py no debe usar funciones de numpy."""
    codigo = _leer_codigo_sin_comentarios(RUTA_SERIES)
    prohibidas = [
        "np.cos", "np.sin", "np.tan",
        "np.linspace", "np.trapz", "np.trapezoid",
        "np.array", "np.sqrt", "np.log", "np.exp",
    ]
    for funcion in prohibidas:
        assert funcion not in codigo, \
            f"series.py no puede usar {funcion}"


def test_series_no_usa_math_funciones():
    """series.py no debe usar funciones de math."""
    codigo = _leer_codigo_sin_comentarios(RUTA_SERIES)
    prohibidas = [
        "math.cos", "math.sin", "math.tan",
        "math.sqrt", "math.log", "math.exp",
        "math.pi", "math.e", "math.tau",
    ]
    for funcion in prohibidas:
        assert funcion not in codigo, \
            f"series.py no puede usar {funcion}"


def test_series_no_usa_float_literal():
    """series.py no debe tener floats literales (0.5, 1.0, etc.)."""
    codigo = _leer_codigo_sin_comentarios(RUTA_SERIES)
    patron = re.compile(r"\b\d+\.\d+\b")
    matches = patron.findall(codigo)
    assert not matches, \
        f"series.py no puede usar floats literales: {matches}"


# ============================================================
# 2. FIBONACCI HELICOIDAL
# ============================================================

def test_fibonacci_es_geometrica_pura():
    """F₉(n) = φ₉ⁿ (sucesión geométrica pura del canon)."""
    fib = fibonacci_helicoidal(10)
    for n in range(10):
        assert fib[n] == PHI9 ** n


def test_fibonacci_devuelve_fraction():
    """Todos los términos son Fraction (canon puro)."""
    fib = fibonacci_helicoidal(10)
    for f in fib:
        assert isinstance(f, Fraction)


def test_fibonacci_binet_igual_directo():
    """Binet y directo son idénticos (sucesión geométrica pura)."""
    assert fibonacci_helicoidal_binet(10) == fibonacci_helicoidal(10)


def test_fibonacci_inversa():
    """F₉(-n) = F0 · φ₉⁻ⁿ con F0 = 81/2."""
    inv = fibonacci_helicoidal_inversa(5)
    for i, val in enumerate(inv):
        assert val == F0 * (PHI9 ** (-i))
        assert isinstance(val, Fraction)


def test_fibonacci_cero_terminos():
    """Fibonacci con n=0 devuelve lista vacía."""
    assert fibonacci_helicoidal(0) == []


def test_fibonacci_negativo():
    """Fibonacci con n<0 devuelve lista vacía."""
    assert fibonacci_helicoidal(-5) == []


# ============================================================
# 3. SUCESIONES AUXILIARES
# ============================================================

def test_sucesion_geometrica():
    """aₙ = a · rⁿ."""
    s = sucesion_geometrica_helicoidal(2, 3, 5)
    assert s == [
        Fraction(2), Fraction(6), Fraction(18),
        Fraction(54), Fraction(162),
    ]


def test_sucesion_geometrica_devuelve_fraction():
    """Todos los términos son Fraction."""
    s = sucesion_geometrica_helicoidal(1, Fraction(1, 2), 5)
    for val in s:
        assert isinstance(val, Fraction)


def test_sucesion_aritmetica():
    """aₙ = a + n·d."""
    s = sucesion_aritmetica_helicoidal(1, 2, 5)
    assert s == [
        Fraction(1), Fraction(3), Fraction(5),
        Fraction(7), Fraction(9),
    ]


def test_sucesion_aritmetica_devuelve_fraction():
    """Todos los términos son Fraction."""
    s = sucesion_aritmetica_helicoidal(1, Fraction(1, 2), 5)
    for val in s:
        assert isinstance(val, Fraction)


# ============================================================
# 4. SUMAS EXACTAS
# ============================================================

def test_suma_geometrica():
    """Sₙ = a · (1 - rⁿ) / (1 - r)."""
    s = suma_geometrica_helicoidal(1, Fraction(1, 2), 4)
    # 1 + 1/2 + 1/4 + 1/8 = 15/8
    assert s == Fraction(15, 8)


def test_suma_geometrica_r_igual_1():
    """Si r = 1, la suma es a·n."""
    assert suma_geometrica_helicoidal(3, 1, 5) == 15


def test_suma_geometrica_devuelve_fraction():
    """La suma es Fraction."""
    s = suma_geometrica_helicoidal(1, Fraction(2, 3), 5)
    assert isinstance(s, Fraction)


def test_suma_armonica():
    """H₄ = 1 + 1/2 + 1/3 + 1/4 = 25/12."""
    assert suma_armonica_helicoidal(4) == Fraction(25, 12)


def test_suma_armonica_cero():
    """H₀ = 0."""
    assert suma_armonica_helicoidal(0) == Fraction(0)


def test_suma_armonica_devuelve_fraction():
    """La suma armónica es Fraction."""
    assert isinstance(suma_armonica_helicoidal(10), Fraction)


# ============================================================
# 5. SERIES EN LA RETÍCULA (exactas)
# ============================================================

def test_serie_exponencial_en_cero():
    """E₉(0) = 1."""
    assert serie_exponencial_helicoidal(0) == Fraction(1)


def test_serie_exponencial_en_reticula():
    """E₉(36) es exacto (Fraction)."""
    resultado = serie_exponencial_helicoidal(36)
    assert isinstance(resultado, Fraction)


def test_serie_exponencial_fuera_de_reticula_falla():
    """x = 20 no es múltiplo de 36, debe fallar."""
    with pytest.raises(ValueError):
        serie_exponencial_helicoidal(20)


def test_serie_exponencial_devuelve_fraction():
    """Todos los valores en la retícula dan Fraction."""
    for x in [0, 36, 72, 108, 144]:
        resultado = serie_exponencial_helicoidal(x)
        assert isinstance(resultado, Fraction), \
            f"E₉({x}) debe ser Fraction, no {type(resultado)}"


def test_serie_seno_en_cero():
    """sin₉(0) = 0 (serie truncada, coincide con el canon en 0)."""
    resultado = serie_seno_helicoidal(0)
    assert resultado == Fraction(0)


def test_serie_coseno_en_cero():
    """cos₉(0) = 1 por serie de Taylor euclidiana (NO es el cos₉ del canon)."""
    resultado = serie_coseno_helicoidal(0, n_terminos=9)
    assert resultado == Fraction(1)


def test_serie_seno_en_reticula():
    """serie_seno(36) debe ser Fraction."""
    resultado = serie_seno_helicoidal(36)
    assert isinstance(resultado, Fraction)


def test_serie_coseno_en_reticula():
    """serie_coseno(36) debe ser Fraction."""
    resultado = serie_coseno_helicoidal(36)
    assert isinstance(resultado, Fraction)


def test_serie_seno_fuera_de_reticula_falla():
    """x = 20 no es múltiplo de 36."""
    with pytest.raises(ValueError):
        serie_seno_helicoidal(20)


def test_serie_coseno_fuera_de_reticula_falla():
    """x = 20 no es múltiplo de 36."""
    with pytest.raises(ValueError):
        serie_coseno_helicoidal(20)


# ============================================================
# 6. FOURIER DISCRETO (9 puntos de la retícula)
# ============================================================

def test_fourier_funcion_constante():
    """
    Fourier de f(x) = 1₉ en la retícula.

    En x = 0:
        - a[0] = 8/9 (coherente con cos₉(0) = 8/9 del canon)
        - b contiene valores del canon (NO son todos cero, porque
          la base de Fourier discreta del canon no es ortogonal
          de la forma euclidiana)
    """
    f = lambda x: Fraction(1)
    a, b = coeficientes_fourier_helicoidales(f, n_coef=3)
    # a[0] = 8/9 (no 1) porque cos₉(0) = 8/9 en el canon
    assert a[0] == Fraction(8, 9), \
        f"a[0] = {a[0]}, esperado 8/9 (por cos₉(0) = 8/9)"
    # b NO es todo cero: el canon usa cos₉(0) = 8/9, no 1
    # Verificamos que TODOS los coeficientes son Fraction (canon puro)
    for coef in a + b:
        assert isinstance(coef, Fraction), \
            f"Coeficiente {coef} debe ser Fraction"

def test_fourier_devuelve_fraction():
    """Todos los coeficientes son Fraction."""
    f = lambda x: Fraction(x)
    a, b = coeficientes_fourier_helicoidales(f, n_coef=3)
    for coef in a + b:
        assert isinstance(coef, Fraction), \
            f"Coeficiente {coef} debe ser Fraction, no {type(coef)}"


def test_fourier_longitud_coeficientes():
    """La cantidad de coeficientes debe ser n_coef."""
    f = lambda x: Fraction(1)
    a, b = coeficientes_fourier_helicoidales(f, n_coef=5)
    assert len(a) == 5
    assert len(b) == 5


def test_reconstruir_fourier_funcion_constante():
    """
    Reconstruir f(x) = 1₉ da 640/729 en x = 0.

    Coherente con la lógica del canon:
        640/729 = (8/9) · (80/81)
    """
    f = lambda x: Fraction(1)
    a, b = coeficientes_fourier_helicoidales(f, n_coef=3)
    resultado = reconstruir_fourier_helicoidal(a, b, 0)
    assert resultado == Fraction(640, 729), \
        f"Reconstrucción da {resultado}, esperado 640/729"


def test_reconstruir_fourier_devuelve_fraction():
    """La reconstrucción es Fraction."""
    f = lambda x: Fraction(x)
    a, b = coeficientes_fourier_helicoidales(f, n_coef=3)
    for x in [0, 36, 72]:
        resultado = reconstruir_fourier_helicoidal(a, b, x)
        assert isinstance(resultado, Fraction)


# ============================================================
# 7. CONVERGENCIA
# ============================================================

def test_serie_converge_con_terminos_iguales():
    """Si los últimos términos son iguales, converge."""
    assert serie_converge([Fraction(1), Fraction(1), Fraction(1)])


def test_serie_no_converge_con_terminos_distintos():
    """Si los últimos términos difieren mucho, no converge."""
    assert not serie_converge([Fraction(1), Fraction(100)])


def test_serie_converge_pocos_terminos():
    """Con menos de 2 términos, no se puede determinar convergencia."""
    assert not serie_converge([Fraction(1)])
    assert not serie_converge([])


def test_razon_convergencia():
    """Razones de [1, 1/2, 1/4] = [1/2, 1/2]."""
    r = razon_convergencia([Fraction(1), Fraction(1, 2), Fraction(1, 4)])
    assert r == [Fraction(1, 2), Fraction(1, 2)]


def test_razon_convergencia_devuelve_fraction():
    """Las razones son Fraction."""
    r = razon_convergencia([
        Fraction(1), Fraction(1, 2), Fraction(1, 4), Fraction(1, 8),
    ])
    for razon in r:
        assert isinstance(razon, Fraction)


def test_razon_convergencia_con_ceros():
    """Si hay ceros, se omiten esas razones."""
    r = razon_convergencia([Fraction(1), Fraction(0), Fraction(1)])
    assert len(r) == 1


# ============================================================
# 8. COHERENCIA CON EL CANON
# ============================================================

def test_serie_taylor_coseno_no_es_cos9():
    """
    La serie de Taylor euclidiana NO representa cos₉ del canon.

    El canon define cos₉ por tabla discreta (Tratado de Trigonometría),
    NO por serie de Taylor. Son objetos matemáticos distintos.

    En x = 0:
        - serie de Taylor: 1 (euclidiana)
        - cos₉(0) del canon: 8/9
    """
    from base9.trigonometria import cos9
    valor_serie = serie_coseno_helicoidal(0, n_terminos=9)
    valor_canon = cos9(0)
    assert valor_canon == Fraction(8, 9), \
        "cos₉(0) del canon debe ser 8/9"
    assert valor_serie != valor_canon, \
        "La serie de Taylor y cos₉ del canon deben ser distintos"


def test_serie_taylor_seno_no_es_sin9():
    """
    La serie de Taylor euclidiana NO representa sin₉ del canon.

    En x = 0: ambas dan 0 (coincidencia trivial).
    En x = 36: la serie de Taylor diverge, sin₉(36) = 4/9 exacto.
    """
    from base9.trigonometria import sin9
    assert serie_seno_helicoidal(0, n_terminos=9) == Fraction(0)
    assert sin9(36) == Fraction(4, 9), \
        "sin₉(36) del canon debe ser 4/9"
    assert serie_seno_helicoidal(36, n_terminos=9) != Fraction(4, 9), \
        "La serie de Taylor y sin₉ del canon deben divergir en 36°"


def test_phi9_es_fraction_en_toda_la_serie():
    """φ₉ⁿ siempre es Fraction en toda la serie de Fibonacci."""
    fib = fibonacci_helicoidal(20)
    for i, val in enumerate(fib):
        assert isinstance(val, Fraction), \
            f"F₉({i}) = {val} no es Fraction"


def test_serie_exponencial_es_fraction_en_toda_la_reticula():
    """E₉(x) es Fraction para todo x en la retícula de 36°."""
    for k in range(10):
        x = k * U9
        resultado = serie_exponencial_helicoidal(x)
        assert isinstance(resultado, Fraction), \
            f"E₉({x}) no es Fraction"