"""
Tests del módulo de Machine Learning Helicoidal Base 9.

Verifica las funciones de `base9.machine_learning` contra el
canon del Sistema Base 9.

REGLA FUNDAMENTAL:
    - LR_9_ML = 1/100
    - N_ITER_9 = 1000
    - SEMILLA_9 = 42
    - E9_ML = 9
    - Sigmoide usa e₉ = 9
    - NO se usa e euclidiano
"""

import math
import pytest
import numpy as np
from fractions import Fraction

from base9.machine_learning import (
    # Constantes
    LR_9_ML, N_ITER_9, SEMILLA_9, E9_ML,
    # Regresión
    regresion_lineal_helicoidal, predecir_lineal,
    regresion_logistica_helicoidal, predecir_logistica,
    sigmoide,
    # Red neuronal
    RedNeuronalHelicoidal,
    # Clustering
    k_means_helicoidal,
    # Normalización
    normalizar_datos, validacion_cruzada,
    # Métricas
    mse, rmse, precision, recall, f1_score,
    matriz_confusion,
    # Constantes
    constantes_ml,
)
from base9.constantes import PHI9, E9


# ============================================================
# CONSTANTES
# ============================================================

def test_lr_9_ml():
    """LR_9_ML = 1/100."""
    assert LR_9_ML == Fraction(1, 100)


def test_n_iter_9():
    """N_ITER_9 = 1000."""
    assert N_ITER_9 == 1000


def test_semilla_9():
    """SEMILLA_9 = 42."""
    assert SEMILLA_9 == 42


def test_e9_ml():
    """E9_ML = 9."""
    assert E9_ML == Fraction(9)


# ============================================================
# REGRESIÓN LINEAL
# ============================================================

def test_regresion_lineal_simple():
    """Regresión lineal con datos lineales exactos."""
    np.random.seed(42)
    X = np.random.randn(50, 2)
    y = 2 * X[:, 0] + 3 * X[:, 1] + 1

    w, b, hist = regresion_lineal_helicoidal(X, y, n_iter=2000)

    # El MSE debe ser muy pequeño
    assert hist[-1] < 0.1


def test_regresion_lineal_historial():
    """Historial decrece."""
    np.random.seed(42)
    X = np.random.randn(50, 2)
    y = X[:, 0] + X[:, 1]

    w, b, hist = regresion_lineal_helicoidal(X, y, n_iter=500)

    # El historial debe decrecer
    assert hist[-1] <= hist[0]


def test_predecir_lineal():
    """Predicción lineal."""
    X = np.array([[1, 2], [3, 4]])
    w = np.array([1, 1])
    b = 0
    y_pred = predecir_lineal(X, w, b)
    assert np.allclose(y_pred, [3, 7])


# ============================================================
# SIGMOIDE
# ============================================================

def test_sigmoide_cero():
    """σ₉(0) = 0.5."""
    assert abs(sigmoide(0) - 0.5) < 1e-9


def test_sigmoide_uno():
    """σ₉(1) = 1/(1 + 1/9) = 0.9."""
    valor = sigmoide(1)
    assert abs(valor - 0.9) < 1e-9


def test_sigmoide_negativo():
    """σ₉(-1) = 1/(1 + 9) = 0.1."""
    valor = sigmoide(-1)
    assert abs(valor - 0.1) < 1e-9


def test_sigmoide_usa_e9():
    """La sigmoide usa e₉ = 9, no e ≈ 2.718."""
    valor = sigmoide(1)
    # Con e₉ = 9: σ = 1/(1+1/9) = 0.9
    # Con e: σ = 1/(1+e^(-1)) ≈ 0.731
    assert abs(valor - 0.9) < 1e-9
    assert abs(valor - 0.731) > 0.1


# ============================================================
# REGRESIÓN LOGÍSTICA
# ============================================================

def test_regresion_logistica_simple():
    """Regresión logística en datos separables."""
    np.random.seed(42)
    X = np.random.randn(100, 2)
    y = (X[:, 0] + X[:, 1] > 0).astype(int)

    w, b, hist = regresion_logistica_helicoidal(X, y, n_iter=1000)

    # La precisión debe ser alta
    y_pred = predecir_logistica(X, w, b)
    precision_val = np.mean(y_pred == y)
    assert precision_val > 0.8


def test_predecir_logistica():
    """Predicciones binarias."""
    X = np.array([[10, 10], [-10, -10]])
    w = np.array([1, 1])
    b = 0
    y_pred = predecir_logistica(X, w, b)
    assert y_pred[0] == 1
    assert y_pred[1] == 0


# ============================================================
# RED NEURONAL
# ============================================================

def test_red_neuronal_creacion():
    """Crear red neuronal."""
    red = RedNeuronalHelicoidal(2, 4, 1, semilla=42)
    assert red.W1.shape == (2, 4)
    assert red.W2.shape == (4, 1)


def test_red_neuronal_forward():
    """Forward sin errores."""
    red = RedNeuronalHelicoidal(2, 4, 1, semilla=42)
    X = np.random.randn(10, 2)
    y_pred = red.forward(X)
    assert y_pred.shape == (10, 1)


def test_red_neuronal_entrenar():
    """Entrenar sin errores de dimensiones."""
    red = RedNeuronalHelicoidal(2, 4, 1, semilla=42)
    X = np.random.randn(50, 2)
    y = (X[:, 0] > 0).astype(int)
    hist = red.entrenar(X, y, n_iter=50)
    assert len(hist) == 50


def test_red_neuronal_reproducible():
    """Misma semilla → misma red."""
    red1 = RedNeuronalHelicoidal(2, 4, 1, semilla=42)
    red2 = RedNeuronalHelicoidal(2, 4, 1, semilla=42)
    assert np.allclose(red1.W1, red2.W1)
    assert np.allclose(red1.W2, red2.W2)


def test_red_neuronal_predecir():
    """Predicción binaria."""
    red = RedNeuronalHelicoidal(2, 4, 1, semilla=42)
    X = np.random.randn(10, 2)
    y_pred = red.predecir(X)
    assert y_pred.shape == (10, 1)
    assert set(np.unique(y_pred)).issubset({0, 1})


# ============================================================
# K-MEANS
# ============================================================

def test_k_means_shape():
    """K-means devuelve centroides y etiquetas."""
    np.random.seed(42)
    X = np.random.randn(100, 2)
    centroides, etiquetas = k_means_helicoidal(X, k=3, semilla=42)
    assert centroides.shape == (3, 2)
    assert len(etiquetas) == 100


def test_k_means_reproducible():
    """Misma semilla → mismo resultado."""
    np.random.seed(42)
    X = np.random.randn(100, 2)
    c1, e1 = k_means_helicoidal(X, k=3, semilla=42)
    c2, e2 = k_means_helicoidal(X, k=3, semilla=42)
    assert np.allclose(c1, c2)


# ============================================================
# NORMALIZACIÓN
# ============================================================

def test_normalizar_datos():
    """Normalizar datos."""
    X = np.array([[1, 2], [3, 4], [5, 6]])
    X_norm, media, std = normalizar_datos(X)
    # Media de X_norm ≈ 0
    assert np.allclose(X_norm.mean(axis=0), 0, atol=1e-9)


def test_normalizar_datos_std():
    """Std de datos normalizados ≈ 1."""
    X = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
    X_norm, _, _ = normalizar_datos(X)
    assert np.allclose(X_norm.std(axis=0), 1, atol=1e-9)


def test_validacion_cruzada():
    """Validación cruzada produce k splits."""
    X = np.random.randn(100, 2)
    y = np.random.randint(0, 2, 100)
    splits = validacion_cruzada(X, y, k=5, semilla=42)
    assert len(splits) == 5


def test_validacion_cruzada_sin_overlap():
    """Train y test no se solapan."""
    X = np.random.randn(100, 2)
    y = np.random.randint(0, 2, 100)
    splits = validacion_cruzada(X, y, k=5, semilla=42)
    for train, test in splits:
        assert len(set(train) & set(test)) == 0


# ============================================================
# MÉTRICAS
# ============================================================

def test_mse_perfecto():
    """MSE de predicción perfecta = 0."""
    y = np.array([1, 2, 3])
    assert mse(y, y) == 0


def test_mse():
    """MSE simple."""
    y_real = np.array([1, 2, 3])
    y_pred = np.array([1, 2, 4])
    assert mse(y_real, y_pred) == 1/3


def test_rmse():
    """RMSE = √MSE."""
    y_real = np.array([1, 2, 3])
    y_pred = np.array([1, 2, 4])
    mse_val = mse(y_real, y_pred)
    assert abs(rmse(y_real, y_pred) - math.sqrt(mse_val)) < 1e-9


def test_precision_metric():
    """Precisión (accuracy)."""
    y_real = np.array([1, 0, 1, 1, 0])
    y_pred = np.array([1, 0, 1, 0, 0])
    assert abs(precision(y_real, y_pred) - 0.8) < 1e-9


def test_recall_metric():
    """Recall."""
    y_real = np.array([1, 0, 1, 1, 0])
    y_pred = np.array([1, 0, 1, 0, 0])
    # TP=2, FN=1 → recall = 2/3
    assert abs(recall(y_real, y_pred) - 2/3) < 1e-9


def test_f1_score():
    """F1-score."""
    y_real = np.array([1, 0, 1, 1, 0])
    y_pred = np.array([1, 0, 1, 0, 0])
    # TP=2, FP=0, FN=1 → P=1, R=2/3 → F1=0.8
    assert abs(f1_score(y_real, y_pred) - 0.8) < 1e-9


def test_matriz_confusion():
    """Matriz de confusión."""
    y_real = np.array([1, 0, 1, 1, 0])
    y_pred = np.array([1, 0, 1, 0, 0])
    conf = matriz_confusion(y_real, y_pred)
    assert conf["TP"] == 2
    assert conf["TN"] == 2
    assert conf["FP"] == 0
    assert conf["FN"] == 1


# ============================================================
# CONSTANTES
# ============================================================

def test_constantes_ml():
    """Diccionario con constantes del canon."""
    c = constantes_ml()
    assert isinstance(c, dict)
    assert "LR_9_ML" in c
    assert "N_ITER_9" in c
    assert "SEMILLA_9" in c
    assert "E9_ML" in c


def test_constantes_estructura():
    """Cada constante tiene valor y descripción."""
    for nombre, info in constantes_ml().items():
        assert "valor" in info
        assert "descripcion" in info


# ============================================================
# AISLAMIENTO DE BASE 10
# ============================================================

def test_sigmoide_no_usa_e_euclidiano():
    """La sigmoide usa e₉ = 9, no e ≈ 2.718."""
    # σ₉(1) con e₉ = 9 → 0.9
    # σ(1) con e ≈ 2.718 → 0.731
    valor = sigmoide(1)
    assert abs(valor - 0.9) < 1e-9
    assert abs(valor - 0.731) > 0.1


def test_lr_no_es_estandar():
    """LR_9_ML = 0.01."""
    assert float(LR_9_ML) == 0.01


def test_e9_ml_no_es_e():
    """E9_ML = 9 ≠ e ≈ 2.718."""
    assert float(E9_ML) == 9
    assert float(E9_ML) != math.e


def test_semilla_por_defecto():
    """La semilla por defecto es 42."""
    assert SEMILLA_9 == 42