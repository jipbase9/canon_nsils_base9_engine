# 🔢 Motor Base 9 — Canon NSils

**Sistema Helicoidal Matemático + Motor IA**

[![Python](https://img.shields.io/badge/Python-3.10+-blue)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.30+-red)](https://streamlit.io/)
[![Tests](https://img.shields.io/badge/Tests-2400%2B-brightgreen)]()
[![Canon](https://img.shields.io/badge/Canon-Fraction%20puro-gold)]()

---

## 📖 Tabla de Contenidos

1. [Introducción](#introducción)
2. [Características](#características)
3. [Instalación](#instalación)
4. [Inicio Rápido](#inicio-rápido)
5. [Estructura del Proyecto](#estructura-del-proyecto)
6. [El Canon Base 9](#el-canon-base-9)
7. [Motor IA](#motor-ia)
8. [Tests](#tests)
9. [Documentación](#documentación)
10. [Filosofía del Canon](#filosofía-del-canon)
11. [Licencia](#licencia)
12. [Autor](#autor)

---

## 🌟 Introducción

El **Motor Base 9** es una implementación completa del **Canon NSils**:
un sistema matemático alternativo al euclidiano basado en:

- **Base numérica 9** (no 10)
- **Círculo pleno de 324°** (no 360°)
- **Constantes exactas** (Fraction puro, cero float)
- **Operadores helicoidales** (⊕⊖⊗⊙)
- **Números H₉** (potencias de 9, φ₉, π₉, T₉)

El proyecto incluye **dos componentes principales**:

| Componente | Descripción |
|---|---|
| **`base9/`** | Núcleo matemático del canon (64 módulos) |
| **`motor_base9_ia/`** | Motor de razonamiento matemático que aprende |

---

## ✨ Características

### 🧮 Núcleo Matemático (`base9/`)
- **64 módulos** con todo el canon implementado
- **Fraction puro** en toda la lógica interna
- **Cero float** (solo en capa de presentación)
- **Cero math/numpy** (funciones del canon propias)
- **Todas las constantes exactas**: φ₉ = 16/9, π₉ = 256/81, T₉ = 1/3
- **Identidad pitagórica del canon**: sin₉² + cos₉² = 80/81 (NO 1)


### 🧠 Motor IA (`motor_base9_ia/`)
- **Verificador** multi-estrategia (4 modos)
- **Demostrador** paso a paso con justificación
- **Descubridor** de patrones (449 conjeturas encontradas)
- **Curador** de interés (alto/medio/bajo/trivial)
- **Promotor** de conjeturas a teoremas
- **Aprendizaje persistente** (JSON)
- **REPL** interactivo
- **Streamlit UI** con 7 pestañas
- **Núcleo en Fraction puro** (cero float)

---

## 🚀 Instalación

### Requisitos
- **Python 3.10+**
- **pip**

### Instalación de dependencias

```bash
pip install streamlit plotly numpy pillow imageio imageio-ffmpeg pytest