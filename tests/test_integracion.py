"""
Test de integración del motor Base 9 completo.

Verifica que todos los módulos del motor funcionan juntos
y respetan el canon.
"""

import pytest
import numpy as np
from fractions import Fraction

from base9.constantes import PHI9, PI9, E9, U9, THETA9, C9, T9
from base9.trigonometria import sin9, cos9


def test_importar_todos_los_modulos():
    """Todos los módulos se pueden importar."""
    from base9 import constantes
    from base9 import series
    from base9 import trigonometria
    from base9 import calculo
    from base9 import geometria
    from base9 import frecuencia
    from base9 import audio
    from base9 import fisica
    from base9 import mecanica_cuantica
    from base9 import electromagnetismo
    from base9 import termodinamica
    from base9 import relatividad
    from base9 import cosmologia
    from base9 import quimica
    from base9 import biologia
    from base9 import analisis_funcional
    from base9 import analisis_complejo
    from base9 import estadistica
    from base9 import probabilidad
    from base9 import optimizacion
    from base9 import topologia
    from base9 import grafos
    from base9 import teoria_numeros
    from base9 import criptografia
    from base9 import machine_learning
    from base9 import computacion_cuantica
    from base9 import control_automatico
    from base9 import robotica
    from base9 import electronica
    from base9 import telecomunicaciones
    from base9 import energia


def test_constantes_consistentes():
    """Las constantes fundamentales son consistentes."""
    # φ₉² = π₉
    assert PHI9 ** 2 == PI9

    # Θ₉ = 324
    assert THETA9 == 324

    # e₉ = 9
    assert E9 == 9

    # c₉ = 9
    assert C9 == 9

    # T₉ = 1/3
    assert T9 == Fraction(1, 3)


def test_fibonacci_desde_modulos():
    """Fibonacci es geométrica pura desde cualquier módulo."""
    from base9.series import fibonacci_helicoidal

    fib = fibonacci_helicoidal(10)
    for n in range(10):
        assert fib[n] == PHI9 ** n


def test_trigonometria_consistente():
    """cos₉(0) = 8/9 y sin₉(0) = 0."""
    assert cos9(0) == Fraction(8, 9)
    assert sin9(0) == Fraction(0)


def test_frecuencia_canonica():
    """MI octava 0 = 40.5 Hz."""
    from base9.frecuencia import frecuencia_canonica

    assert frecuencia_canonica(0, 0) == Fraction(81, 2)


def test_audio_sample_rate():
    """Sample rate canónico = 46656 Hz (9³ × 2⁶)."""
    from base9.audio import FS_CANON_9

    assert FS_CANON_9 == 46656


def test_audio_buffer():
    """Buffer de generación = 486 Hz (54 × 9)."""
    from base9.audio import BUFFER_9

    assert BUFFER_9 == 486


def test_audio_refresh():
    """Reloj de refresco = 54 Hz."""
    from base9.audio import F_REFRESH_9

    assert F_REFRESH_9 == 54


def test_fisica_constantes():
    """h₉ = 81/16, G₉ = 81/256."""
    from base9.fisica import H9, G9

    assert H9 == Fraction(81, 16)
    assert G9 == Fraction(81, 256)


def test_cuantica_hbar():
    """ℏ₉ = 81/16."""
    from base9.mecanica_cuantica import HBAR_9

    assert HBAR_9 == Fraction(81, 16)


def test_relatividad_c9():
    """c₉ = 9."""
    from base9.relatividad import C_9

    assert C_9 == Fraction(9)


def test_cosmologia_h0():
    """H₀,₉ = 1/9."""
    from base9.cosmologia import H0_9

    assert H0_9 == Fraction(1, 9)


def test_no_mezcla_base10():
    """El motor NO usa constantes euclidianas."""
    pi_euclidiano = 3.141592653589793
    phi_euclidiano = 1.618033988749895
    e_euclidiano = 2.718281828459045
    c_euclidiano = 299792458

    assert abs(float(PI9) - pi_euclidiano) > 0.01
    assert abs(float(PHI9) - phi_euclidiano) > 0.1
    assert abs(float(E9) - e_euclidiano) > 5
    assert abs(float(C9) - c_euclidiano) > 1


def test_criptografia_rsa_integracion():
    """RSA funciona con teoría de números."""
    from base9.criptografia import (
        generar_claves_rsa, cifrar_rsa, descifrar_rsa
    )
    from base9.teoria_numeros import es_primo

    # Verificar que p y q son primos
    assert es_primo(61)
    assert es_primo(53)

    # Generar claves y cifrar
    pub, priv = generar_claves_rsa(61, 53)
    msg = 42
    cifrado = cifrar_rsa(msg, pub)
    assert descifrar_rsa(cifrado, priv) == msg


def test_control_robotica_integracion():
    """Control y robótica usan PID (cada uno con su implementación)."""
    from base9.control_automatico import PID
    from base9.robotica import PID_robot

    pid1 = PID(Kp=1, Ki=0.1, Kd=0.01)
    pid2 = PID_robot(Kp=1, Ki=0.1, Kd=0.01)

    salida1 = pid1.calcular(1, 0, 36)
    salida2 = pid2.calcular(1, 0, 36)

    assert salida1 == salida2


def test_machine_learning_sigmoide():
    """Sigmoide usa e₉ = 9."""
    from base9.machine_learning import sigmoide

    # σ₉(1) = 1/(1 + 1/9) = 0.9
    assert abs(sigmoide(1) - 0.9) < 1e-9


def test_computacion_cuantica_bell():
    """Estado de Bell entrelazado."""
    from base9.computacion_cuantica import (
        estado_bell, es_entrelazado
    )

    assert es_entrelazado(estado_bell())


def test_electronica_telecom_integracion():
    """Electrónica y telecom usan π₉."""
    from base9.electronica import filtro_rc_pasa_bajos

    f_c = filtro_rc_pasa_bajos(R=1, C=1)
    esperado = Fraction(1) / (2 * PI9)
    assert f_c == esperado


def test_energia_nuclear():
    """Fisión usa c₉ = 9."""
    from base9.energia import energia_fision

    E = energia_fision(masa=1)
    assert E == 81


def test_analisis_funcional_fourier():
    """Coeficientes de Fourier usan π₉."""
    from base9.analisis_funcional import coeficientes_fourier_helicoidales

    f = lambda x: 1.0
    a, b = coeficientes_fourier_helicoidales(f, n_coef=3)
    assert abs(a[0] - 1.0) < 0.05


def test_estadistica_media():
    """Media helicoidal usa φ₉."""
    from base9.estadistica import media_helicoidal

    mu = media_helicoidal([1, 2, 3])
    esperado = 2 * float(PHI9) ** (1/324)
    assert abs(mu - esperado) < 1e-9


def test_probabilidad_cadena_markov():
    """Cadena de Markov reproducible."""
    from base9.probabilidad import cadena_markov_helicoidal

    matriz = {0: [0.5, 0.5], 1: [0.3, 0.7]}
    e1 = cadena_markov_helicoidal(0, matriz, 10, semilla=42)
    e2 = cadena_markov_helicoidal(0, matriz, 10, semilla=42)
    assert e1 == e2


def test_topologia_continuidad():
    """Continuidad en la retícula de 36°."""
    from base9.topologia import funcion_continua_helicoidal

    f = lambda x: Fraction(5)
    assert funcion_continua_helicoidal(f, 36)


def test_topologia_distancia_cuadrado():
    """Distancia topológica al cuadrado en la retícula."""
    from base9.topologia import distancia_topologica_cuadrado

    p1 = (Fraction(1), Fraction(0))
    p2 = (Fraction(2), Fraction(36))
    d2 = distancia_topologica_cuadrado(p1, p2)
    assert isinstance(d2, Fraction)


def test_topologia_espiral():
    """La espiral topológica usa la retícula."""
    from base9.topologia import puntos_espiral_topologica

    puntos = puntos_espiral_topologica()
    assert len(puntos) == 9
    for r, theta in puntos:
        assert isinstance(r, Fraction)
        assert isinstance(theta, Fraction)


def test_grafos_bfs():
    """BFS funciona."""
    from base9.grafos import GrafoHelicoidal, bfs_helicoidal

    g = GrafoHelicoidal()
    g.agregar_arista(0, 1)
    g.agregar_arista(1, 2)
    orden = bfs_helicoidal(g, 0)
    assert len(orden) == 3


def test_optimizacion_newton():
    """Newton encuentra raíz de x² - 4 = 2."""
    from base9.optimizacion import newton_helicoidal

    x = newton_helicoidal(lambda x: x**2 - 4, lambda x: 2*x, 1.0)
    assert abs(x - 2.0) < 1e-6


def test_quimica_ph():
    """pH usa log₉ (solo potencias de 9)."""
    from base9.quimica import ph_desde_concentracion

    # [H+] = 9^(-1) = 1/9 → log₉(1/9) = -1 → pH = 1
    pH = ph_desde_concentracion(Fraction(1, 9))
    assert pH == Fraction(1)


def test_biologia_adn():
    """Complementario de ADN."""
    from base9.biologia import complementario

    assert complementario("ATGC") == "TACG"


def test_geometria_diferencial_integracion():
    """La geometría diferencial usa Fraction."""
    from base9.geometria_diferencial import curva_espiral

    puntos = curva_espiral()
    for t, x, y, z in puntos:
        assert isinstance(t, Fraction)
        assert isinstance(x, Fraction)
        assert isinstance(y, Fraction)
        assert isinstance(z, Fraction)


def test_geometria_algebraica_integracion():
    """La geometría algebraica usa Fraction."""
    from base9.geometria_algebraica import polinomio_homogeneo

    p = polinomio_homogeneo([1, 2, 3])
    assert all(isinstance(c, Fraction) for c in p)


def test_termodinamica_integracion():
    """La termodinámica usa Fraction."""
    from base9.termodinamica import primera_ley

    assert isinstance(primera_ley(10, 3), Fraction)


def test_relatividad_integracion():
    """La relatividad usa Fraction."""
    from base9.relatividad import gamma_cuadrado

    assert isinstance(gamma_cuadrado(3), Fraction)


def test_cosmologia_integracion():
    """La cosmología usa Fraction."""
    from base9.cosmologia import constante_hubble

    assert isinstance(constante_hubble(), Fraction)


def test_mecanica_cuantica_integracion():
    """La cuántica usa Fraction."""
    from base9.mecanica_cuantica import qubit_0

    q = qubit_0()
    assert all(isinstance(x, Fraction) for x in q)


def test_ecuaciones_diferenciales_integracion():
    """Las EDOs usan Fraction."""
    from base9.ecuaciones_diferenciales import euler_helicoidal

    f = lambda x, y: Fraction(1)
    resultados = euler_helicoidal(f, Fraction(1), 9)
    for x, y in resultados:
        assert isinstance(x, Fraction)
        assert isinstance(y, Fraction)


def test_oscilador_helicoidal_integracion():
    """El oscilador usa Fraction."""
    from base9.oscilador_helicoidal import oscilador_helicoidal

    resultados = oscilador_helicoidal(1, 9)
    for theta, r, x, y in resultados:
        assert isinstance(r, Fraction)
        assert isinstance(x, Fraction)
        assert isinstance(y, Fraction)


def test_calculo_integracion():
    """El cálculo usa Fraction."""
    from base9.calculo import factor_radial

    assert isinstance(factor_radial(36), Fraction)
    assert isinstance(factor_radial(0), Fraction)


def test_fisica_integracion():
    """La física usa Fraction."""
    from base9.fisica import onda_helicoidal

    resultado = onda_helicoidal(1, 1, 1, 36, 0)
    assert isinstance(resultado, Fraction)


def test_geometria_integracion():
    """La geometría usa Fraction."""
    from base9.geometria import espiral_logaritmica

    puntos = espiral_logaritmica()
    for r, theta in puntos:
        assert isinstance(r, Fraction)
        assert isinstance(theta, Fraction)


def test_algebra_lineal_integracion():
    """El álgebra lineal usa Fraction."""
    from base9.algebra_lineal import vector_helicoidal

    v = vector_helicoidal([1, 2, 3])
    assert all(isinstance(c, Fraction) for c in v)


def test_electronica_integracion():
    """La electrónica usa Fraction."""
    from base9.electronica import ley_ohm

    V = ley_ohm(I=2, R=3)
    assert isinstance(V, Fraction)


def test_telecomunicaciones_integracion():
    """Las telecomunicaciones usan Fraction."""
    from base9.telecomunicaciones import ancho_banda_am

    bw = ancho_banda_am(5)
    assert isinstance(bw, Fraction)


def test_energia_integracion():
    """La energía usa Fraction."""
    from base9.energia import potencia_solar

    P = potencia_solar(100, 1)
    assert isinstance(P, Fraction)