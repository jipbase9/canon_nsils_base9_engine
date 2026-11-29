"""
Tests de Biología Helicoidal Base 9.

Verifica que:
    - Todos los valores son Fraction
    - No usa np.linspace, np.random, math.log, float(PHI9), float(E9)
    - Los logs se reformulan: solo potencias de 9
    - c_s,9 = 342 m/s₁₀ = 420₉ m/s (velocidad del sonido en tejido)
"""

from fractions import Fraction
import importlib
import inspect
import pytest

from base9.biologia import (
    F_CARDIACA_9, F_RESPIRATORIA_9, C_S9_TEJIDO, F_ADN_9, E9_BIO,
    estructura_adn,
    apareamiento_bases, complementario, transcripcion, traduccion_codones,
    energia_plegamiento, ecuacion_michaelis_menten,
    frecuencia_resonancia_proteina,
    frecuencia_alelica, ecuacion_crecimiento_logistico,
    tiempo_duplicacion_poblacion, ecuacion_gompertz,
    frecuencia_cardiaca_base9, frecuencia_respiratoria_base9,
    frecuencia_cardiaca_octava, ritmo_circadiano,
    fotosintesis, respiracion_celular, eficiencia_energetica,
    potencial_membrana, ecuacion_hodgkin_huxley, potencial_accion,
    velocidad_sonido_tejido, velocidad_sonido_agua,
    velocidad_sonido_hueso, impedancia_acustica_tejido,
    constantes_biologicas,
)
from base9.constantes import PHI9, THETA9, CS9


NOMBRE_MODULO = "base9.biologia"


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

def test_F_CARDIACA_9():
    assert F_CARDIACA_9 == Fraction(81)


def test_F_RESPIRATORIA_9():
    assert F_RESPIRATORIA_9 == Fraction(81, 2)


def test_C_S9_TEJIDO():
    """c_s,9 = 342 m/s₁₀ = 420₉."""
    assert C_S9_TEJIDO == Fraction(342)
    assert C_S9_TEJIDO == Fraction(CS9)


def test_E9_BIO():
    assert E9_BIO == Fraction(9)


# ============================================================
# TESTS DE ADN
# ============================================================

def test_estructura_adn():
    """La doble hélice tiene 9 puntos por defecto."""
    h1, h2 = estructura_adn()
    assert len(h1) == 9
    assert len(h2) == 9


def test_estructura_adn_fraction():
    """Todos los valores son Fraction."""
    h1, h2 = estructura_adn()
    for x, y, z in h1:
        assert isinstance(x, Fraction)
        assert isinstance(y, Fraction)
        assert isinstance(z, Fraction)


def test_apareamiento_bases():
    assert apareamiento_bases("A") == "T"
    assert apareamiento_bases("T") == "A"
    assert apareamiento_bases("G") == "C"
    assert apareamiento_bases("C") == "G"


def test_complementario():
    assert complementario("ATGC") == "TACG"


def test_transcripcion():
    assert transcripcion("ATGC") == "AUGC"


def test_traduccion_codones():
    """Traduce codones."""
    proteinas = traduccion_codones("AUGUUU")
    assert proteinas == ["Met", "Phe"]


def test_traduccion_stop():
    """Se detiene en STOP."""
    proteinas = traduccion_codones("AUGUAAUUU")
    assert proteinas == ["Met"]


# ============================================================
# TESTS DE PROTEÍNAS
# ============================================================

def test_energia_plegamiento():
    E = energia_plegamiento(1, 2, 3)
    assert E == Fraction(6)


def test_michaelis_menten():
    """v = Vmax·S/(Km+S)."""
    v = ecuacion_michaelis_menten(10, 2, 3)
    # 10·3/(2+3) = 30/5 = 6
    assert v == Fraction(6)


def test_frecuencia_resonancia_proteina():
    """f = f₀·n·φ₉."""
    f = frecuencia_resonancia_proteina(1)
    # (81/2) · 1 · (16/9) = 81·16/18 = 1296/18 = 72
    assert f == Fraction(72)


# ============================================================
# TESTS DE EVOLUCIÓN
# ============================================================

def test_frecuencia_alelica():
    """Hardy-Weinberg."""
    AA, Aa, aa = frecuencia_alelica(Fraction(1, 2), Fraction(1, 2))
    assert AA == Fraction(1, 4)
    assert Aa == Fraction(1, 2)
    assert aa == Fraction(1, 4)


def test_crecimiento_logistico():
    """dN/dt = r·N·(1-N/K)."""
    dN = ecuacion_crecimiento_logistico(2, 10, 5)
    # 2·5·(1-5/10) = 10·0.5 = 5
    assert dN == Fraction(5)


def test_tiempo_duplicacion():
    """t = log₉(2)/r ≈ (1/3)/r."""
    t = tiempo_duplicacion_poblacion(1)
    assert t == Fraction(1, 3)


def test_ecuacion_gompertz():
    """N(t) = a·9^(-b·9^(-c·t))."""
    # -c·t = -1 → factor interno = 1/9
    # -b/9 = -1/9 → no entero, falla
    with pytest.raises(ValueError):
        ecuacion_gompertz(1, 1, 1, 1)


# ============================================================
# TESTS DE SISTEMAS
# ============================================================

def test_frecuencia_cardiaca_base9():
    assert frecuencia_cardiaca_base9() == Fraction(81)


def test_frecuencia_respiratoria_base9():
    assert frecuencia_respiratoria_base9() == Fraction(81, 2)


def test_frecuencia_cardiaca_octava():
    """f(m) = 81·2^m."""
    f = frecuencia_cardiaca_octava(1)
    assert f == Fraction(162)


def test_ritmo_circadiano():
    """T = 324·φ₉ = 324·16/9 = 576."""
    T = ritmo_circadiano()
    assert T == Fraction(576)


# ============================================================
# TESTS DE FOTOSÍNTESIS
# ============================================================

def test_fotosintesis():
    """6CO₂ + 6H₂O → C₆H₁₂O₆ + 6O₂."""
    r = fotosintesis(6, 6, 1)
    assert r["glucosa"] == Fraction(1)
    assert r["O2"] == Fraction(6)


def test_respiracion_celular():
    """C₆H₁₂O₆ + 6O₂ → 36 ATP."""
    r = respiracion_celular(1, 6)
    assert r["ATP"] == Fraction(36)


def test_eficiencia_energetica():
    """η = (ATP/energía)·(1/3)."""
    eta = eficiencia_energetica(36, 108)
    # (36/108)·(1/3) = (1/3)·(1/3) = 1/9
    assert eta == Fraction(1, 9)


# ============================================================
# TESTS DE BIOFÍSICA
# ============================================================

def test_potencial_membrana():
    """V = (R·T/F)·log₉(K_ext/K_int)."""
    # K_ext/K_int = 9 → log₉(9) = 1
    V = potencial_membrana(1, 1, 1, 9, 1)
    assert V == Fraction(1)


def test_potencial_membrana_error():
    """Si K_ext/K_int no es potencia de 9, falla."""
    with pytest.raises(ValueError):
        potencial_membrana(1, 1, 1, 10, 1)


def test_hodgkin_huxley():
    """Cm·dV/dt = I_ion + I_ext."""
    r = ecuacion_hodgkin_huxley(1, 2, 3, 4)
    # 1·2 - 3 - 4 = -5
    assert r == Fraction(-5)


def test_potencial_accion():
    """V(t) = V_rest + amplitud·9^(-t/tau)."""
    # -t/tau = -1
    V = potencial_accion(0, 100, 1, 1)
    # 0 + 100/9
    assert V == Fraction(100, 9)


def test_potencial_accion_error():
    """Si -t/tau no es entero, falla."""
    with pytest.raises(ValueError):
        potencial_accion(0, 100, 1, 2)


# ============================================================
# TESTS DE VELOCIDAD DEL SONIDO (c_s,9 = 342 m/s₁₀ = 420₉)
# ============================================================

def test_velocidad_sonido_tejido():
    """c_s,9 = 342 m/s₁₀ = 420₉ m/s."""
    c = velocidad_sonido_tejido(1)
    assert c == Fraction(342)
    assert c == Fraction(CS9)


def test_velocidad_sonido_agua():
    """c_s,9 = 342 m/s₁₀ = 420₉ m/s."""
    assert velocidad_sonido_agua() == Fraction(342)


def test_velocidad_sonido_hueso():
    """c_s,9 = 342 m/s₁₀ = 420₉ m/s."""
    assert velocidad_sonido_hueso() == Fraction(342)


def test_impedancia_acustica_tejido():
    """Z = ρ·c con c = 342 m/s."""
    Z = impedancia_acustica_tejido(1, 342)
    assert Z == Fraction(342)


# ============================================================
# TESTS DE CONSTANTES
# ============================================================

def test_constantes_biologicas():
    c = constantes_biologicas()
    assert c["F_CARDIACA_9"]["valor"] == "81"
    assert c["E9_BIO"]["valor"] == "9"
    # C_S9_TEJIDO debe ser 342
    assert c["C_S9_TEJIDO"]["valor"] == "342"


# ============================================================
# TESTS DE COHERENCIA CON EL CANON
# ============================================================

def test_no_usa_math_log():
    codigo = _codigo_sin_comentarios()
    assert "math.log(" not in codigo


def test_no_usa_math_sqrt():
    codigo = _codigo_sin_comentarios()
    assert "math.sqrt(" not in codigo


def test_no_usa_np_linspace():
    codigo = _codigo_sin_comentarios()
    assert "np.linspace(" not in codigo


def test_no_usa_np_random():
    codigo = _codigo_sin_comentarios()
    assert "np.random" not in codigo


def test_no_usa_float_phi9():
    codigo = _codigo_sin_comentarios()
    assert "float(PHI9)" not in codigo


def test_no_usa_float_e9():
    codigo = _codigo_sin_comentarios()
    assert "float(E9_BIO)" not in codigo


def test_no_usa_360():
    codigo = _codigo_sin_comentarios()
    assert "360" not in codigo


def test_no_usa_pi_euclidiano():
    codigo = _codigo_sin_comentarios()
    assert "3.14" not in codigo


def test_usa_fraction():
    source = _source()
    assert "Fraction" in source


def test_usa_log9_exacto():
    source = _source()
    assert "log9_exacto" in source


def test_todos_los_valores_son_fraction():
    assert isinstance(energia_plegamiento(1, 2, 3), Fraction)
    assert isinstance(ecuacion_michaelis_menten(10, 2, 3), Fraction)
    assert isinstance(frecuencia_resonancia_proteina(1), Fraction)
    assert isinstance(ritmo_circadiano(), Fraction)
    assert isinstance(velocidad_sonido_agua(), Fraction)
