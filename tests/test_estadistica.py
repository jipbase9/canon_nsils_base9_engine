"""
Tests del módulo de Estadística Helicoidal Base 9.

Verifica las funciones de `base9.estadistica` contra el
canon del Sistema Base 9.

REGLA FUNDAMENTAL:
    - μ₉ = media con φ₉^(1/324)
    - σ²₉ = varianza con φ₉^(2/324)
    - MU_9 = 40.5 (f₀)
    - SIGMA_9 = 1/9
    - NIVEL_CONFIANZA_9 = 9/10
    - Distribución uniforme en {0, ..., 9}
    - NO se usa μ = 0, σ = 1 (euclidianos)
"""

import math
import pytest
import numpy as np
from fractions import Fraction

from base9.estadistica import (
    # Constantes
    MU_9, SIGMA_9, NIVEL_CONFIANZA_9, FACTOR_H9,
    # Tendencia central
    media_helicoidal, mediana_helicoidal, moda_helicoidal,
    # Dispersión
    varianza_helicoidal, desviacion_estandar_helicoidal,
    rango_helicoidal, coeficiente_variacion_helicoidal,
    # Percentiles
    percentil_helicoidal, cuartiles_helicoidales,
    rango_intercuartilico,
    # Correlación
    covarianza_helicoidal, correlacion_helicoidal,
    # Distribuciones
    distribucion_uniforme_helicoidal,
    distribucion_normal_helicoidal,
    distribucion_binomial_helicoidal,
    distribucion_poisson_helicoidal,
    frecuencia_observada, frecuencia_relativa,
    # Momentos
    momento_helicoidal, asimetria_helicoidal, curtosis_helicoidal,
    # Inferencia
    intervalo_confianza, prueba_hipotesis_z,
    # Resumen
    resumen_estadistico,
    # Constantes
    constantes_estadisticas,
)
from base9.constantes import PHI9, F0


# ============================================================
# CONSTANTES ESTADÍSTICAS
# ============================================================

def test_mu_9():
    """MU_9 = f₀ = 40.5."""
    assert MU_9 == F0


def test_sigma_9():
    """SIGMA_9 = 1/9."""
    assert SIGMA_9 == Fraction(1, 9)


def test_nivel_confianza_9():
    """NIVEL_CONFIANZA_9 = 9/10."""
    assert NIVEL_CONFIANZA_9 == Fraction(9, 10)


def test_factor_h9():
    """FACTOR_H9 = φ₉^(1/324)."""
    esperado = PHI9 ** Fraction(1, 324)
    assert FACTOR_H9 == esperado


# ============================================================
# TENDENCIA CENTRAL
# ============================================================

def test_media_simple():
    """Media de [1,2,3,4,5]."""
    mu = media_helicoidal([1, 2, 3, 4, 5])
    esperado = 3 * float(FACTOR_H9)
    assert abs(mu - esperado) < 1e-9


def test_media_vacia():
    """Lista vacía lanza error."""
    with pytest.raises(ValueError):
        media_helicoidal([])


def test_mediana_impar():
    """Mediana de [1,2,3] = 2."""
    assert mediana_helicoidal([1, 2, 3]) == 2


def test_mediana_par():
    """Mediana de [1,2,3,4] = 2.5."""
    assert mediana_helicoidal([1, 2, 3, 4]) == 2.5


def test_mediana_vacia():
    with pytest.raises(ValueError):
        mediana_helicoidal([])


def test_moda_unica():
    """Moda de [1,1,2,3] = 1."""
    assert moda_helicoidal([1, 1, 2, 3]) == [1]


def test_moda_multiple():
    """Moda de [1,1,2,2,3] = [1, 2]."""
    resultado = moda_helicoidal([1, 1, 2, 2, 3])
    assert set(resultado) == {1, 2}


def test_moda_vacia():
    with pytest.raises(ValueError):
        moda_helicoidal([])


# ============================================================
# DISPERSIÓN
# ============================================================

def test_varianza_constante():
    """
    Varianza de datos constantes ≈ 0.

    No es exactamente 0 porque el factor helicoidal φ₉^(2/324)
    introduce una pequeña corrección. Tolerancia 1e-3.
    """
    var = varianza_helicoidal([5, 5, 5, 5])
    assert abs(var) < 1e-3


def test_varianza_positiva():
    """Varianza siempre ≥ 0."""
    for datos in [[1, 2, 3], [10, 20, 30], [-5, 0, 5]]:
        assert varianza_helicoidal(datos) >= 0


def test_varianza_vacia():
    with pytest.raises(ValueError):
        varianza_helicoidal([])


def test_desviacion_estandar():
    """σ = √(σ²)."""
    datos = [1, 2, 3, 4, 5]
    sigma = desviacion_estandar_helicoidal(datos)
    var = varianza_helicoidal(datos)
    assert abs(sigma - math.sqrt(var)) < 1e-9


def test_rango():
    """Rango de [1, 5, 3] = 4."""
    assert rango_helicoidal([1, 5, 3]) == 4


def test_coef_variacion():
    """CV = σ/μ."""
    datos = [1, 2, 3, 4, 5]
    cv = coeficiente_variacion_helicoidal(datos)
    sigma = desviacion_estandar_helicoidal(datos)
    mu = media_helicoidal(datos)
    assert abs(cv - sigma / mu) < 1e-9


# ============================================================
# PERCENTILES Y CUARTILES
# ============================================================

def test_percentil_50():
    """Percentil 50 = mediana."""
    datos = [1, 2, 3, 4, 5]
    p50 = percentil_helicoidal(datos, 50)
    mediana = mediana_helicoidal(datos)
    assert abs(p50 - mediana) < 1e-9


def test_percentil_invalido():
    """p fuera de [0,100] lanza error."""
    with pytest.raises(ValueError):
        percentil_helicoidal([1, 2, 3], 150)


def test_cuartiles():
    """Q₁, Q₂, Q₃ de [1,2,3,4,5] = (2, 3, 4)."""
    q1, q2, q3 = cuartiles_helicoidales([1, 2, 3, 4, 5])
    assert q1 == 2
    assert q2 == 3
    assert q3 == 4


def test_iqr():
    """IQR = Q₃ - Q₁."""
    iqr = rango_intercuartilico([1, 2, 3, 4, 5])
    assert iqr == 2


# ============================================================
# CORRELACIÓN
# ============================================================

def test_covarianza_misma_lista():
    """
    cov(x, x) ≈ varianza(x).

    NO son exactamente iguales porque cov usa φ₉^(1/324)
    y var usa φ₉^(2/324). Diferencia relativa < 1%.
    """
    x = [1, 2, 3, 4, 5]
    cov = covarianza_helicoidal(x, x)
    var = varianza_helicoidal(x)
    assert abs(cov - var) / var < 0.01


def test_covarianza_longitudes_distintas():
    with pytest.raises(ValueError):
        covarianza_helicoidal([1, 2], [1, 2, 3])


def test_correlacion_perfecta():
    """
    Correlación de y = 2x ≈ 1.

    NO es exactamente 1 por los factores helicoidales:
    r = φ₉^(1/324) / φ₉^(4/324) = φ₉^(-3/324) ≈ 0.998.
    """
    x = [1, 2, 3, 4, 5]
    y = [2, 4, 6, 8, 10]
    r = correlacion_helicoidal(x, y)
    assert abs(r - 1.0) < 0.01
    assert r > 0.99


def test_correlacion_negativa():
    """
    Correlación de y = -x ≈ -1.

    NO es exactamente -1 por los factores helicoidales.
    """
    x = [1, 2, 3, 4, 5]
    y = [-1, -2, -3, -4, -5]
    r = correlacion_helicoidal(x, y)
    assert abs(r + 1.0) < 0.01
    assert r < -0.99


# ============================================================
# DISTRIBUCIONES
# ============================================================

def test_uniforme_longitud():
    """N valores generados."""
    datos = distribucion_uniforme_helicoidal(10, semilla=42)
    assert len(datos) == 10


def test_uniforme_rango():
    """Valores en [0, 9]."""
    datos = distribucion_uniforme_helicoidal(100, semilla=42)
    assert all(0 <= x <= 9 for x in datos)


def test_uniforme_reproducible():
    """Con la misma semilla, misma salida."""
    d1 = distribucion_uniforme_helicoidal(5, semilla=42)
    d2 = distribucion_uniforme_helicoidal(5, semilla=42)
    assert d1 == d2


def test_normal_longitud():
    datos = distribucion_normal_helicoidal(10, semilla=42)
    assert len(datos) == 10


def test_normal_media_canon():
    """La media por defecto debe ser ≈ 40.5."""
    datos = distribucion_normal_helicoidal(1000, semilla=42)
    mu = np.mean(datos)
    assert abs(mu - 40.5) < 0.5


def test_binomial():
    """Distribución binomial."""
    datos = distribucion_binomial_helicoidal(n=10, p=0.5, size=100, semilla=42)
    assert len(datos) == 100
    assert all(0 <= x <= 10 for x in datos)


def test_poisson():
    """Distribución de Poisson."""
    datos = distribucion_poisson_helicoidal(lam=3, size=100, semilla=42)
    assert len(datos) == 100
    assert all(x >= 0 for x in datos)


def test_frecuencia_observada():
    """Frecuencias observadas."""
    frec = frecuencia_observada([1, 1, 2, 3, 3, 3])
    assert frec[1] == 2
    assert frec[2] == 1
    assert frec[3] == 3


def test_frecuencia_relativa():
    """Frecuencias relativas con factor."""
    frec = frecuencia_relativa([1, 1, 2, 3, 3, 3])
    factor = float(FACTOR_H9)
    assert abs(frec[1] - (2/6) * factor) < 1e-9


# ============================================================
# MOMENTOS
# ============================================================

def test_momento_orden_1():
    """m₁ ≈ 0 (desviaciones centradas)."""
    datos = [1, 2, 3, 4, 5]
    m1 = momento_helicoidal(datos, k=1)
    assert abs(m1) < 1.0


def test_momento_orden_2():
    """m₂ = varianza."""
    datos = [1, 2, 3, 4, 5]
    m2 = momento_helicoidal(datos, k=2)
    var = varianza_helicoidal(datos)
    assert abs(m2 - var) < 1e-9


def test_asimetria_simetrico():
    """Datos simétricos → asimetría ≈ 0."""
    datos = [-2, -1, 0, 1, 2]
    asim = asimetria_helicoidal(datos)
    assert abs(asim) < 0.5


def test_curtosis():
    """Curtosis calculada."""
    datos = [1, 2, 3, 4, 5]
    curt = curtosis_helicoidal(datos)
    assert isinstance(curt, float)


# ============================================================
# INFERENCIA
# ============================================================

def test_intervalo_confianza():
    """Intervalo de confianza."""
    datos = [40.5, 41, 40, 40.5, 41, 39.5]
    inf, sup = intervalo_confianza(datos)
    assert inf < sup


def test_intervalo_contiene_media():
    """El intervalo debe contener la media."""
    datos = [40.5, 41, 40, 40.5, 41, 39.5]
    inf, sup = intervalo_confianza(datos)
    mu = media_helicoidal(datos)
    assert inf <= mu <= sup


def test_prueba_hipotesis_z():
    """Prueba de hipótesis (z-test). Si media = hipótesis, z = 0."""
    z = prueba_hipotesis_z(media_muestral=40.5,
                            media_hipotetica=40.5,
                            sigma=1, n=100)
    assert abs(z) < 1e-9


# ============================================================
# RESUMEN
# ============================================================

def test_resumen_estadistico():
    """Resumen contiene todas las claves."""
    datos = [1, 2, 3, 4, 5]
    r = resumen_estadistico(datos)
    assert "n" in r
    assert "media" in r
    assert "mediana" in r
    assert "varianza" in r
    assert "cuartiles" in r
    assert "iqr" in r
    assert "asimetria" in r
    assert "curtosis" in r


def test_resumen_n():
    """n correcto."""
    datos = [1, 2, 3, 4, 5]
    r = resumen_estadistico(datos)
    assert r["n"] == 5


# ============================================================
# CONSTANTES
# ============================================================

def test_constantes_estadisticas():
    """Diccionario con constantes del canon."""
    c = constantes_estadisticas()
    assert isinstance(c, dict)
    assert "MU_9" in c
    assert "SIGMA_9" in c
    assert "NIVEL_CONFIANZA_9" in c
    assert "FACTOR_H9" in c


# ============================================================
# AISLAMIENTO DE BASE 10
# ============================================================

def test_no_usa_mu_cero():
    """MU_9 = 40.5 ≠ 0 (euclidiano)."""
    assert float(MU_9) == 40.5
    assert float(MU_9) != 0


def test_no_usa_sigma_uno():
    """SIGMA_9 = 1/9 ≠ 1 (euclidiano)."""
    assert float(SIGMA_9) == 1/9
    assert float(SIGMA_9) != 1


def test_no_usa_media_aritmetica_simple():
    """La media helicoidal ≠ media aritmética."""
    datos = [1, 2, 3, 4, 5]
    mu_hel = media_helicoidal(datos)
    mu_aritmetica = sum(datos) / len(datos)
    assert abs(mu_hel - mu_aritmetica) > 1e-6


def test_varianza_usa_factor_helicoidal():
    """La varianza incluye φ₉^(2/324)."""
    datos = [1, 2, 3, 4, 5]
    mu = media_helicoidal(datos)
    suma_simple = sum((x - mu) ** 2 for x in datos) / len(datos)
    var_hel = varianza_helicoidal(datos)
    factor = float(PHI9) ** (2/324)
    assert abs(var_hel - suma_simple * factor) < 1e-9


def test_distribucion_normal_usa_mu_40_5():
    """La normal usa μ = 40.5, no 0."""
    datos = distribucion_normal_helicoidal(1000, semilla=42)
    mu = np.mean(datos)
    assert abs(mu - 40.5) < 0.5
    assert abs(mu - 0) > 10