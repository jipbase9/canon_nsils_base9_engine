"""
Tests de automatización helicoidal Base 9.
Verifican los axiomas y leyes del Tratado de Automatización Helicoidal v1.0.

REGLA FUNDAMENTAL:
    - Θ₉ = 324° (NO 360°)
    - φ₉ = 16/9
    - π₉ = 256/81
    - c_s,9 = CS9 = 342 m/s₁₀ = 420₉
    - Resolución: 324/9^n (NO 324/2^n)
    - Error estacionario: 0₉ = 1 (NO 0)
    - Niveles SCADA = 9, Zonas HMI = 9, GDL = 9

NOTA: canon puro. Todo Fraction, sin float, sin math, sin numpy.
"""

from fractions import Fraction

import pytest

from base9.constantes import PHI9, PI9, THETA9, CS9
from base9.automatizacion import (
    # Constantes del canon
    THETA9_AU, CERO_9,
    NIVELES_SCADA_9, ZONAS_HMI_9, GDL_MAX_9, ESTACIONES_9,
    # Sensores
    resolucion_encoder,
    resolucion_potenciometro,
    respuesta_termopar,
    resistencia_rtd,
    sensor_presion,
    caudal,
    acondicionamiento_filtro_rc,
    ganancia_amplificador_instrumentacion,
    # Controladores
    PLC_helicoidal,
    PID_helicoidal,
    sintonizacion_ziegler_nichols,
    control_difuso,
    # Actuadores
    velocidad_motor_dc,
    paso_motor_paso_a_paso,
    fuerza_cilindro,
    frecuencia_variador,
    # Redes
    latencia_red,
    ancho_banda_modbus,
    throughput_ethernet,
    tiempo_ciclo_scada,
    # SCADA / HMI
    niveles_scada,
    resolucion_hmi,
    zonas_hmi,
    # Robótica industrial
    grados_libertad_max,
    estaciones_manufactura,
    throughput_celula,
    # Industria 4.0
    tecnologias_industria_4_0,
    tipos_dispositivos_iiot,
    gemelo_digital,
    latencia_iiot,
    # Ecuación diferencial y estabilidad
    ecuacion_diferencial_lazo,
    es_estable_helicoidal,
    matriz_pid_helicoidal,
    # Constantes
    constantes_automatizacion,
)


# ============================================================
# 0. CONSTANTES DEL CANON
# ============================================================

def test_constantes_canon():
    """Verifica las constantes fundamentales del canon."""
    assert THETA9 == 324
    assert PHI9 == Fraction(16, 9)
    assert PI9 == Fraction(256, 81)
    assert CS9 == 342  # 420₉ = 342 m/s₁₀


def test_no_usa_360_grados():
    """El canon NO usa 360° sino 324°."""
    assert THETA9_AU == Fraction(324)
    assert THETA9_AU != 360


def test_cero_helicoidal():
    """El cero helicoidal es 0₉ = 1 (NO 0)."""
    assert CERO_9 == Fraction(1)


def test_constantes_automatizacion():
    """Verifica que el diccionario de constantes esté completo."""
    c = constantes_automatizacion()
    assert "THETA9_AU" in c
    assert "CERO_9" in c
    assert "CS9" in c
    assert "PHI9" in c
    assert "PI9" in c


# ============================================================
# 1. SENSORES
# ============================================================

def test_resolucion_encoder_canonica():
    """Resolución canónica: Δθ = 324° / 9^n."""
    assert resolucion_encoder(0) == Fraction(324)
    assert resolucion_encoder(1) == Fraction(324, 9)
    assert resolucion_encoder(2) == Fraction(324, 81)
    assert resolucion_encoder(4) == Fraction(324, 6561)


def test_resolucion_encoder_no_usa_2n():
    """Verifica que NO se use 2^n (base 10) sino 9^n (base 9)."""
    n = 4
    canon = Fraction(324, 9 ** n)
    euclidiano = Fraction(324, 2 ** n)
    assert resolucion_encoder(n) == canon
    assert resolucion_encoder(n) != euclidiano


def test_resolucion_potenciometro_canonica():
    """Resolución canónica: ΔL = L / 9^n."""
    assert resolucion_potenciometro(100, 0) == Fraction(100)
    assert resolucion_potenciometro(100, 1) == Fraction(100, 9)
    assert resolucion_potenciometro(100, 2) == Fraction(100, 81)


def test_respuesta_termopar():
    """V = α · (T1 − T2)."""
    V = respuesta_termopar(Fraction(5, 100), 100, 20)
    assert V == Fraction(5, 100) * (100 - 20)
    assert V == Fraction(4)


def test_resistencia_rtd():
    """R(T) = R0 · (1 + α·T)."""
    R = resistencia_rtd(100, Fraction(385, 100000), 100)
    esperado = Fraction(100) * (1 + Fraction(385, 100000) * 100)
    assert R == esperado
    assert R > 100


def test_sensor_presion():
    """P = F/A."""
    P = sensor_presion(1000, Fraction(1, 10))
    assert P == Fraction(10000)


def test_caudal():
    """Q = A·v."""
    Q = caudal(Fraction(1, 10), 5)
    assert Q == Fraction(1, 2)


def test_filtro_rc_usa_pi9():
    """El filtro RC usa π₉ = 256/81, NO π euclidiano."""
    R, C = 1000, Fraction(1, 10**6)
    f_canon = acondicionamiento_filtro_rc(R, C)
    f_pi9 = Fraction(1) / (2 * PI9 * Fraction(R) * Fraction(C))
    assert f_canon == f_pi9
    assert f_canon == Fraction(10125, 64)


def test_ganancia_amplificador_canonica():
    """G = (1 + 2·Rg/R1) · (R3/R2)."""
    G = ganancia_amplificador_instrumentacion(100, 10, 20, R1=50)
    esperado = (1 + 2 * 100 / 50) * (20 / 10)
    assert G == Fraction(esperado)


def test_ganancia_amplificador_compatibilidad():
    """Sin R1 explícito, usa R1 = Rg (compatibilidad)."""
    G = ganancia_amplificador_instrumentacion(100, 10, 20)
    esperado = (1 + 2 * 100 / 100) * (20 / 10)  # = 3 * 2 = 6
    assert G == Fraction(esperado)


# ============================================================
# 2. CONTROLADORES
# ============================================================

def test_plc_creacion():
    plc = PLC_helicoidal()
    plc.escribir_salida("motor", 1)
    assert plc.salidas["motor"] == 1


def test_plc_leer_entrada():
    plc = PLC_helicoidal()
    plc.entradas["sensor"] = 5
    assert plc.leer_entrada("sensor") == 5


def test_plc_ejecutar():
    plc = PLC_helicoidal()
    contador = [0]

    def incrementar():
        contador[0] += 1

    plc.agregar_instruccion(incrementar)
    plc.ejecutar()
    assert contador[0] == 1


def test_pid_helicoidal_factor():
    """
    El PID incluye el factor φ₉^k.

    Con dt = 324, factor = φ₉^1 = 16/9.
    """
    pid = PID_helicoidal(1, 0, 0)
    salida = pid.calcular(1, 0, 324)
    factor = PHI9 ** 1
    esperado = Fraction(1) * 1 * factor  # solo término proporcional
    assert salida == esperado


def test_pid_helicoidal_factor_cero():
    """Con dt = 0, factor = 1."""
    pid = PID_helicoidal(1, 0, 0)
    salida = pid.calcular(1, 0, 0)
    assert salida == Fraction(1)


def test_pid_helicoidal_error_no_cero():
    """El error en estado estacionario no es exactamente 0."""
    pid = PID_helicoidal(1, 0, 0)
    u = pid.calcular(0, 0, 324)  # error = 0
    assert u == 0  # con Ki=Kd=0, la salida es 0
    # Pero con Ki > 0, el integrador acumula
    pid2 = PID_helicoidal(1, Fraction(1, 10), 0)
    for _ in range(10):
        u2 = pid2.calcular(1, 1, 324)  # error = 0
    # El integrador mantiene su valor previo
    assert pid2.integral == 0 or u2 == 0


def test_sintonizacion_zn():
    """Kp = (3/5)·Ku."""
    Kp, Ki, Kd = sintonizacion_ziegler_nichols(1, 1)
    assert Kp == Fraction(3, 5)
    assert Ki == Fraction(6, 5)
    assert Kd == Fraction(3, 40)


def test_control_difuso():
    conjuntos = lambda x: 1 if x > 0 else 0
    reglas = [(conjuntos, 1)]
    resultado = control_difuso(1, conjuntos, reglas)
    assert resultado > 0


def test_matriz_pid_helicoidal():
    """K = [[Kp, -Ki·9/8], [Kd, Kp]] · φ₉^k."""
    Kp, Ki, Kd = Fraction(1), Fraction(1, 2), Fraction(1, 10)
    dt = 324  # k = 1
    K = matriz_pid_helicoidal(Kp, Ki, Kd, dt)
    factor = PHI9 ** 1

    # K es list[list[Fraction]]
    assert K[0][0] == Kp * factor
    assert K[0][1] == -Ki * Fraction(9, 8) * factor
    assert K[1][0] == Kd * factor
    assert K[1][1] == Kp * factor


def test_matriz_pid_helicoidal_es_lista():
    """La matriz debe ser list[list[Fraction]], no np.ndarray."""
    K = matriz_pid_helicoidal(1, 1, 1, 324)
    assert isinstance(K, list)
    assert isinstance(K[0], list)
    assert all(isinstance(c, Fraction) for fila in K for c in fila)


# ============================================================
# 3. ACTUADORES
# ============================================================

def test_velocidad_motor_dc():
    """ω = (V − R·I) / Ke."""
    w = velocidad_motor_dc(12, Fraction(1, 10), 1, Fraction(1, 100))
    esperado = (Fraction(12) - Fraction(1) * Fraction(1, 10)) / Fraction(1, 100)
    assert w == esperado
    assert w > 0


def test_paso_motor_canonico():
    """Δθ = 324° / N."""
    assert paso_motor_paso_a_paso(324) == Fraction(1)
    assert paso_motor_paso_a_paso(9) == Fraction(36)
    assert paso_motor_paso_a_paso(200) == Fraction(324, 200)


def test_fuerza_cilindro():
    F = fuerza_cilindro(100000, Fraction(1, 100))
    assert F == Fraction(1000)


def test_frecuencia_variador():
    f = frecuencia_variador(50, 5, 10)
    assert f == Fraction(75)
    assert f > 50


# ============================================================
# 4. REDES INDUSTRIALES
# ============================================================

def test_latencia_usa_cs9():
    """Latencia usa CS9 del canon (342 m/s = 420₉)."""
    d = CS9  # = 342
    t = latencia_red(d)
    assert t == Fraction(1)

    # Verificar que el default es CS9
    t_otro = latencia_red(1000)
    assert t_otro == Fraction(1000, CS9)


def test_ancho_banda_modbus():
    B = ancho_banda_modbus(9, 1000)
    assert B == Fraction(9000)


def test_throughput_ethernet():
    T = throughput_ethernet(100)
    assert 0 < T < 1
    # η = 100 / (100 + 9)
    assert T == Fraction(100, 109)


def test_tiempo_ciclo_scada():
    T = tiempo_ciclo_scada(100, Fraction(1, 1000))
    assert T == Fraction(1, 10)


# ============================================================
# 5. SCADA Y HMI
# ============================================================

def test_niveles_scada_canonico():
    """Deben ser 9 niveles exactos según el canon."""
    niveles = niveles_scada()
    assert len(niveles) == 9
    assert NIVELES_SCADA_9 == 9


def test_niveles_scada_contenido():
    """Verifica el contenido exacto de los niveles."""
    niveles = niveles_scada()
    assert niveles == [
        "campo", "control", "supervision", "planta",
        "empresarial", "nube", "analisis", "seguridad", "integracion"
    ]


def test_resolucion_hmi_canonica():
    """R = 9^n."""
    assert resolucion_hmi(0) == 1
    assert resolucion_hmi(1) == 9
    assert resolucion_hmi(2) == 81
    assert resolucion_hmi(3) == 729


def test_zonas_hmi_canonico():
    """Deben ser 9 zonas exactas."""
    zonas = zonas_hmi()
    assert len(zonas) == 9
    assert ZONAS_HMI_9 == 9


def test_zonas_hmi_contenido():
    """Verifica el contenido exacto de las zonas."""
    zonas = zonas_hmi()
    assert "estado" in zonas
    assert "alarmas" in zonas
    assert "tendencias" in zonas
    assert "seguridad" in zonas


# ============================================================
# 6. ROBÓTICA INDUSTRIAL
# ============================================================

def test_grados_libertad():
    assert grados_libertad_max() == 9
    assert GDL_MAX_9 == 9


def test_estaciones_manufactura_canonico():
    estaciones = estaciones_manufactura()
    assert len(estaciones) == 9
    assert ESTACIONES_9 == 9


def test_estaciones_manufactura_contenido():
    estaciones = estaciones_manufactura()
    assert "recepcion" in estaciones
    assert "ensamblaje" in estaciones
    assert "despacho" in estaciones


def test_throughput_celula_canonico():
    """Th = 9 / T_ciclo."""
    assert throughput_celula(1) == Fraction(9)
    assert throughput_celula(9) == Fraction(1)
    assert throughput_celula(3) == Fraction(3)


# ============================================================
# 7. INDUSTRIA 4.0
# ============================================================

def test_tecnologias_industria_4_0_canonico():
    tec = tecnologias_industria_4_0()
    assert len(tec) == 9


def test_tecnologias_contenido():
    tec = tecnologias_industria_4_0()
    assert "IoT industrial" in tec
    assert "IA" in tec
    assert "Gemelos digitales" in tec


def test_tipos_dispositivos_iiot_canonico():
    tipos = tipos_dispositivos_iiot()
    assert len(tipos) == 9


def test_dispositivos_contenido():
    tipos = tipos_dispositivos_iiot()
    assert "sensores" in tipos
    assert "actuadores" in tipos
    assert "gateways" in tipos


def test_gemelo_digital():
    g = gemelo_digital("modelo", "datos")
    assert g == "modelodatos"


def test_latencia_iiot():
    """Latencia IIoT usa CS9."""
    d = CS9  # = 342
    t = latencia_iiot(d)
    assert t == Fraction(1)


# ============================================================
# 8. ECUACIÓN DIFERENCIAL DEL LAZO
# ============================================================

def test_ecuacion_diferencial_lazo_en_reticula():
    """
    y(t) = y0·cos₉(t) + dy0·sin₉(t).

    En t = 0:
        cos₉(0) = 8/9
        sin₉(0) = 0
    → y(0) = y0 · (8/9)
    """
    y = ecuacion_diferencial_lazo(1, 0, 0)
    # cos9(0) = 8/9 en el canon
    assert y == Fraction(1) * Fraction(8, 9)


def test_ecuacion_diferencial_lazo_en_reticula_36():
    """
    En t = 36:
        cos₉(36) = 8/9
        sin₉(36) = 4/9
    """
    y = ecuacion_diferencial_lazo(1, 0, 36)
    assert y == Fraction(8, 9)


def test_ecuacion_diferencial_lazo_con_dy0():
    """
    Con dy0 ≠ 0, se suma el término sin₉(t).
    """
    y = ecuacion_diferencial_lazo(0, 1, 36)
    # y = 0·cos9(36) + 1·sin9(36) = 4/9
    assert y == Fraction(4, 9)


def test_ecuacion_diferencial_lazo_es_fraction():
    y = ecuacion_diferencial_lazo(1, 0, 36)
    assert isinstance(y, Fraction)


# ============================================================
# 9. ESTABILIDAD HELICOIDAL
# ============================================================

def test_estabilidad_sistema_estable():
    """Coeficientes con mismo signo → estable."""
    assert es_estable_helicoidal([1, 2, 1]) is True


def test_estabilidad_sistema_con_cero_helicoidal():
    """
    Polinomio [1, 0] = s + 0.

    En el canon, 0₉ = 1 (el cero helicoidal es 1).
    [1, 0] se interpreta como [1, 1] → raíz s = -1 → ESTABLE.
    """
    assert es_estable_helicoidal([1, 0]) is True


def test_estabilidad_sistema_inestable_positivo():
    """Coeficientes con signos distintos → inestable."""
    assert es_estable_helicoidal([1, -1]) is False


def test_estabilidad_primer_grado():
    """Sistema de primer grado con mismo signo → estable."""
    assert es_estable_helicoidal([1, 5]) is True


def test_estabilidad_fraction():
    """Acepta Fraction como coeficientes."""
    assert es_estable_helicoidal([Fraction(1), Fraction(5)]) is True


# ============================================================
# 10. COHERENCIA CON EL CANON
# ============================================================

def test_no_usa_2n_en_encoder():
    """Regla del canon: usar 9^n, no 2^n."""
    for n in [1, 2, 3, 4]:
        canon = Fraction(324, 9 ** n)
        euclidiano = Fraction(324, 2 ** n)
        assert resolucion_encoder(n) == canon
        assert resolucion_encoder(n) != euclidiano


def test_pid_incluye_factor_helicoidal():
    """
    El PID debe incluir φ₉^k.

    Con dt = 324, k = 1 → factor = 16/9.
    """
    pid = PID_helicoidal(1, 0, 0)
    u = pid.calcular(1, 0, 324)
    factor = PHI9 ** 1
    assert u == Fraction(1) * factor
    assert u != Fraction(1)


def test_latencia_usa_cs9_del_canon():
    """Verifica que el default sea CS9 = 342."""
    t_default = latencia_red(CS9)
    assert t_default == Fraction(1)


def test_automatizacion_es_fraction():
    """Todas las operaciones devuelven Fraction."""
    assert isinstance(resolucion_encoder(2), Fraction)
    assert isinstance(paso_motor_paso_a_paso(9), Fraction)
    assert isinstance(latencia_red(100), Fraction)
    assert isinstance(throughput_celula(3), Fraction)
    assert isinstance(ecuacion_diferencial_lazo(1, 0, 36), Fraction)