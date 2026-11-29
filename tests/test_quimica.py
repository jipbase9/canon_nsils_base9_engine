"""
Tests de Química Helicoidal Base 9.

Verifica:
    - Niveles de energía atómicos (hidrogenoides)
    - Enlaces (Coulomb, covalente)
    - Reacciones (Arrhenius, Kc, Gibbs)
    - Termoquímica (ΔH, ΔS, ΔG)
    - Ácidos y bases (pH, pOH, buffer)
    - Cinética (vida media)
    - Canon puro: sin math, sin numpy, sin float operativos
"""

import re
from fractions import Fraction
from pathlib import Path

import pytest

from base9.quimica import (
    # Constantes
    R_9, K_B_9, N_A_9, E_9_Q, E_ION_H_9,
    NIVELES_CANON, PH_NEUTRO_9,
    # Estructura atómica
    numero_atomico_helicoidal,
    niveles_energia_atomico,
    configuracion_electronica,
    # Enlaces
    energia_enlace_coulomb_cuadrado,
    energia_enlace_covalente_cuadrado,
    longitud_enlace,
    angulo_enlace_helicoidal,
    # Reacciones
    velocidad_reaccion,
    ecuacion_arrhenius,
    equilibrio_kc,
    constante_equilibrio_gibbs,
    ley_henry,
    ley_raoult,
    # Termoquímica
    entalpia_reaccion,
    entropia_reaccion,
    energia_libre_gibbs,
    espontaneidad,
    # Ácidos y bases
    ph_desde_concentracion,
    poh_desde_concentracion,
    ph_desde_poh,
    constante_acidez_desde_Ka,
    buffer_hasselbalch,
    ph_neutro,
    # Cinética
    vida_media_primer_orden,
    vida_media_segundo_orden,
    # Constantes
    constantes_quimicas,
)


# ============================================================
# 1. AUDITORÍA DE CÓDIGO FUENTE
# ============================================================

RUTA_QUIMICA = Path(__file__).parent.parent / "base9" / "quimica.py"


def _leer_sin_comentarios():
    """Lee el archivo sin comentarios ni docstrings."""
    contenido = RUTA_QUIMICA.read_text(encoding="utf-8")
    contenido = re.sub(r'"""[\s\S]*?"""', "", contenido)
    contenido = re.sub(r"'''[\s\S]*?'''", "", contenido)
    lineas = []
    for linea in contenido.split("\n"):
        if "#" in linea:
            idx = linea.index("#")
            antes = linea[:idx]
            if antes.count('"') % 2 == 0 and antes.count("'") % 2 == 0:
                linea = antes
        lineas.append(linea)
    return "\n".join(lineas)


def test_no_usa_math():
    codigo = _leer_sin_comentarios()
    assert "import math" not in codigo
    assert "math." not in codigo


def test_no_usa_numpy():
    codigo = _leer_sin_comentarios()
    assert "import numpy" not in codigo
    assert "np." not in codigo


def test_no_usa_float():
    codigo = _leer_sin_comentarios()
    assert "float(" not in codigo


# ============================================================
# 2. CONSTANTES
# ============================================================

def test_R_9():
    assert R_9 == Fraction(81, 16)


def test_K_B_9():
    assert K_B_9 == Fraction(81, 16)


def test_N_A_9():
    assert N_A_9 == Fraction(81)


def test_E_9_Q():
    assert E_9_Q == Fraction(9)


def test_E_ION_H_9():
    assert E_ION_H_9 == Fraction(68, 5) * Fraction(81, 256)


def test_NIVELES_CANON():
    assert NIVELES_CANON == [1, 2, 3, 4, 6, 8, 9, 12, 16, 18, 24, 27]


def test_PH_NEUTRO_9():
    assert PH_NEUTRO_9 == Fraction(9, 2)


# ============================================================
# 3. ESTRUCTURA ATÓMICA
# ============================================================

def test_numero_atomico_helicoidal():
    nums = numero_atomico_helicoidal()
    assert nums == NIVELES_CANON
    assert len(nums) == 12


def test_niveles_energia_atomico_hidrogeno():
    """E_1 = -1377/320 ≈ -4.30 eV para Z=1."""
    E1 = niveles_energia_atomico(1, Z=1)
    assert E1 == Fraction(-1377, 320)


def test_niveles_energia_atomico_n_invalido():
    with pytest.raises(ValueError):
        niveles_energia_atomico(5)  # 5 no está en NIVELES_CANON


def test_niveles_energia_atomico_Z():
    E1_H = niveles_energia_atomico(1, Z=1)
    E1_He = niveles_energia_atomico(1, Z=2)
    assert E1_He == E1_H * 4  # Z² = 4


def test_configuracion_electronica():
    config = configuracion_electronica(6)  # Carbono
    assert config[0] == ("1s", 2)
    assert config[1] == ("2s", 2)
    assert config[2] == ("2p", 2)


def test_configuracion_electronica_vacia():
    assert configuracion_electronica(0) == []


# ============================================================
# 4. ENLACES
# ============================================================

def test_energia_enlace_coulomb_cuadrado():
    E2 = energia_enlace_coulomb_cuadrado(1, 1, 36)
    assert isinstance(E2, Fraction)
    assert E2 > 0


def test_energia_enlace_coulomb_r_cero():
    with pytest.raises(ValueError):
        energia_enlace_coulomb_cuadrado(1, 1, 0)


def test_energia_enlace_covalente_cuadrado():
    """E² = E_A · E_B."""
    E2 = energia_enlace_covalente_cuadrado(3, 4)
    assert E2 == Fraction(12)


def test_longitud_enlace_k_0():
    r = longitud_enlace(5, k=0)
    assert r == Fraction(5)


def test_longitud_enlace_k_1():
    r = longitud_enlace(9, k=1)
    assert r == Fraction(9) * Fraction(16, 9)


def test_angulo_enlace_helicoidal():
    assert angulo_enlace_helicoidal(2) == Fraction(162)
    assert angulo_enlace_helicoidal(3) == Fraction(108)
    assert angulo_enlace_helicoidal(4) == Fraction(81)


# ============================================================
# 5. REACCIONES
# ============================================================

def test_velocidad_reaccion_primer_orden():
    v = velocidad_reaccion(2, [3], [1])
    assert v == Fraction(6)


def test_velocidad_reaccion_segundo_orden():
    v = velocidad_reaccion(2, [3], [2])
    assert v == Fraction(18)


def test_ecuacion_arrhenius():
    """k = A / 9^(Ea/(R·T)) con Ea/(R·T) entero."""
    # Ea/(R·T) = 1 cuando Ea = R·T
    k = ecuacion_arrhenius(A=100, Ea=Fraction(81, 16), T=1)
    assert k == Fraction(100, 9)


def test_ecuacion_arrhenius_exponente_no_entero():
    with pytest.raises(ValueError):
        ecuacion_arrhenius(A=100, Ea=Fraction(1, 2), T=1)


def test_equilibrio_kc():
    Kc = equilibrio_kc([2, 3], [4])
    assert Kc == Fraction(6, 4)


def test_equilibrio_kc_reactivos_cero():
    with pytest.raises(ValueError):
        equilibrio_kc([1], [0])


def test_constante_equilibrio_gibbs():
    """K = 9^(-ΔG/(R·T))."""
    # ΔG/(R·T) = -1 cuando ΔG = -R·T
    K = constante_equilibrio_gibbs(delta_G=Fraction(-81, 16), T=1)
    assert K == Fraction(9)


def test_constante_equilibrio_gibbs_exponente_no_entero():
    with pytest.raises(ValueError):
        constante_equilibrio_gibbs(delta_G=Fraction(1, 2), T=1)


def test_ley_henry():
    C = ley_henry(k_H=2, presion=3)
    assert C == Fraction(6)


def test_ley_raoult():
    P = ley_raoult(x_soluto=Fraction(1, 2), P_puro=10)
    assert P == Fraction(5)


# ============================================================
# 6. TERMOQUÍMICA
# ============================================================

def test_entalpia_reaccion():
    dH = entalpia_reaccion([10, 20], [5, 8])
    assert dH == Fraction(17)


def test_entropia_reaccion():
    dS = entropia_reaccion([10], [5])
    assert dS == Fraction(5)


def test_energia_libre_gibbs():
    dG = energia_libre_gibbs(H=10, T=2, S=3)
    assert dG == Fraction(10) - Fraction(2) * Fraction(3)
    assert dG == Fraction(4)


def test_espontaneidad_negativa():
    assert espontaneidad(-1) == "espontánea"


def test_espontaneidad_cero():
    assert espontaneidad(0) == "equilibrio"


def test_espontaneidad_positiva():
    assert espontaneidad(1) == "no espontánea"


# ============================================================
# 7. ÁCIDOS Y BASES
# ============================================================

def test_ph_desde_concentracion():
    """[H+] = 1/9 → pH = 1."""
    pH = ph_desde_concentracion(Fraction(1, 9))
    assert pH == Fraction(1)


def test_ph_desde_concentracion_cero():
    with pytest.raises(ValueError):
        ph_desde_concentracion(0)


def test_poh_desde_concentracion():
    """[OH-] = 1/9 → pOH = 1."""
    pOH = poh_desde_concentracion(Fraction(1, 9))
    assert pOH == Fraction(1)


def test_ph_desde_poh():
    """pH + pOH = 9."""
    assert ph_desde_poh(1) == Fraction(8)
    assert ph_desde_poh(4) == Fraction(5)


def test_ph_neutro():
    """pH neutro = 4.5 = 9/2."""
    assert ph_neutro() == Fraction(9, 2)


def test_constante_acidez_desde_Ka():
    """Ka = 1/9 → pKa = 1."""
    pKa = constante_acidez_desde_Ka(Fraction(1, 9))
    assert pKa == Fraction(1)


def test_buffer_hasselbalch():
    """pH = pKa + log₉([A-]/[HA])."""
    # ratio = 9 → log₉(9) = 1
    pH = buffer_hasselbalch(pKa=4, A_concentracion=9, HA_concentracion=1)
    assert pH == Fraction(5)


# ============================================================
# 8. CINÉTICA
# ============================================================

def test_vida_media_primer_orden():
    """t_1/2 = (1/3)/k."""
    t = vida_media_primer_orden(Fraction(1, 3))
    assert t == Fraction(1)


def test_vida_media_primer_orden_cero():
    with pytest.raises(ValueError):
        vida_media_primer_orden(0)


def test_vida_media_segundo_orden():
    """t_1/2 = 1/(k·A0)."""
    t = vida_media_segundo_orden(k=2, A0=3)
    assert t == Fraction(1, 6)


def test_vida_media_segundo_orden_cero():
    with pytest.raises(ValueError):
        vida_media_segundo_orden(k=0, A0=1)
    with pytest.raises(ValueError):
        vida_media_segundo_orden(k=1, A0=0)


# ============================================================
# 9. CONSTANTES
# ============================================================

def test_constantes_quimicas():
    c = constantes_quimicas()
    assert "R_9" in c
    assert "K_B_9" in c
    assert "N_A_9" in c
    assert "PH_NEUTRO_9" in c