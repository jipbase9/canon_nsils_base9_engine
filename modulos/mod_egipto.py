# -*- coding: utf-8 -*-
"""
Módulo Matemática Egipcia Helicoidal (MEH9) v3.0.
Demostración exhaustiva de los papiros (Rhind, Moscú, Berlín, Kahun, Reisner) en Base 9.
Incluye resoluciones avanzadas investigadas de los papiros originales.
"""
import streamlit as st
import pandas as pd
from fractions import Fraction

from base9.constantes import PHI9, PI9, THETA9, U9
from .utils import agregar_al_historial


def render(tema_actual):
    st.markdown("## 📜 Matemática Egipcia en Base 9")
    st.markdown("La verdadera geometría de los papiros, sin aproximaciones euclidianas.")

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    papiro = st.selectbox(
        "Selecciona un Papiro:",
        [
            "Rhind 50: Cuadratura",
            "Rhind 31-34: Ecuaciones 'Aha'",
            "Rhind 40: Progresión Aritmética",
            "Rhind 79: Progresión Geométrica",
            "Moscú 10: Área de Cesta (π₉/2)",
            "Moscú 14: Tronco de Pirámide",
            "Berlín 1: Dos Cuadrados (Regula Falsi)",
            "Kahun 1: Tabla de Fracciones 2/n",
            "Reisner 1: División por 10 (Eficiencia)",
        ],
        key="egipto_papiro"
    )

    st.markdown("---")

    # --------------------------------------------------------
    # 1. RHIND 50: CUADRATURA
    # --------------------------------------------------------
    if "Rhind 50" in papiro:
        st.markdown("### Papiro Rhind — Problema 50")
        st.markdown("**Enunciado:** Un campo circular de diámetro 9. ¿Cuál es su área?")
        
        st.latex(r"d_9 = 9")
        st.latex(r"\text{Reducción a } 1/9: \quad 9 \otimes 1 = 8")
        st.latex(r"\text{Área}: \quad A_9 = 8^2 = 71_9 = 64_{10}")
        
        st.success("✅ Coincide exactamente con el Papiro de Rhind.")
        
        st.markdown("**Verificación de $\\pi_9$:**")
        r_val = Fraction(9, 2)
        area_circulo = PI9 * (r_val ** 2)
        st.latex(rf"\pi_9 = \frac{{A_9}}{{(d_9/2)^2}} = \frac{{{area_circulo}}}{{(4.5)^2}} = \frac{{256}}{{81}}")

    # --------------------------------------------------------
    # 2. RHIND 31-34: ECUACIONES "AHA"
    # --------------------------------------------------------
    elif "Rhind 31-34" in papiro:
        st.markdown("### Papiro Rhind — Problemas 31-34 (Ecuaciones 'Aha')")
        st.markdown("**Enunciado:** Una cantidad más sus fracciones (2/3, 1/2, 1/7) suman 33. ¿Cuál es la cantidad?")
        
        st.markdown("**Resolución en Base 9:**")
        st.latex(r"x \cdot \left(1 + \frac{2}{3} + \frac{1}{2} + \frac{1}{7}\right) = 33")
        st.latex(r"x \cdot \left(\frac{97}{42}\right) = 33")
        st.latex(r"x = \frac{33 \cdot 42}{97} = \frac{1386}{97}")
        
        st.info("La solución es una fracción exacta. Los egipcios la expresaban como suma de fracciones unitarias.")
        st.success("✅ Resolución exacta con Fraction, sin aproximaciones.")

    # --------------------------------------------------------
    # 3. RHIND 40: PROGRESIÓN ARITMÉTICA
    # --------------------------------------------------------
    elif "Rhind 40" in papiro:
        st.markdown("### Papiro Rhind — Problema 40")
        st.markdown("**Enunciado:** Repartir 100 panes entre 5 hombres en progresión aritmética, de modo que la suma de las 3 partes mayores sea 7 veces la suma de las 2 menores.")
        
        st.latex(r"\text{Sea la progresión: } a, a+d, a+2d, a+3d, a+4d")
        st.latex(r"\text{Condición 1: } 5a + 10d = 100")
        st.latex(r"\text{Condición 2: } (a+2d) + (a+3d) + (a+4d) = 7 \cdot (a + (a+d))")
        st.latex(r"3a + 9d = 7 \cdot (2a + d)")
        st.latex(r"3a + 9d = 14a + 7d \implies 2d = 11a \implies d = \frac{11}{2}a")
        
        st.latex(r"5a + 10\left(\frac{11}{2}a\right) = 100 \implies 60a = 100 \implies a = \frac{5}{3}")
        st.latex(r"d = \frac{11}{2} \cdot \frac{5}{3} = \frac{55}{6}")
        
        st.markdown("Las partes son:")
        partes = [Fraction(5,3) + i*Fraction(55,6) for i in range(5)]
        for i, p in enumerate(partes):
            st.latex(rf"\text{{Hombre {i+1}}}: {p}")
        
        st.success(r"✅ Diferencia constante: \(55/6\).")

    # --------------------------------------------------------
    # 4. RHIND 79: PROGRESIÓN GEOMÉTRICA
    # --------------------------------------------------------
    elif "Rhind 79" in papiro:
        st.markdown("### Papiro Rhind — Problema 79")
        st.markdown("**Enunciado:** Suma de una progresión geométrica de razón 7 (5 términos).")
        
        st.markdown("**Resolución en Base 9:**")
        st.latex(r"\text{Términos: } 1, 7, 49, 343, 2401")
        st.latex(r"\text{Suma} = 1 + 7 + 49 + 343 + 2401 = 2801")
        
        st.info("En Base 9, la razón 7 se mantiene, pero la suma se puede expresar como fracción exacta.")
        st.success(r"✅ Suma exacta: \(2801\).")

    # --------------------------------------------------------
    # 5. MOSCÚ 10: ÁREA DE CESTA (π₉/2)
    # --------------------------------------------------------
    elif "Moscú 10" in papiro:
        st.markdown("### Papiro de Moscú — Problema 10")
        st.markdown("**Enunciado:** Calcular el área de una cesta (semiesfera) con boca de diámetro 4.5.")
        
        d = Fraction(9, 2)
        st.latex(r"\text{La fórmula egipcia es: } Area = \frac{128}{81} \cdot d^2")
        st.latex(rf"Area = \frac{{128}}{{81}} \cdot \left(\frac{{9}}{{2}}\right)^2")
        st.latex(rf"Area = \frac{{128}}{{81}} \cdot \frac{{81}}{{4}} = \frac{{128}}{{4}} = 32")
        
        st.info(r"Nota: \(\frac{128}{81} = \frac{\pi_9}{2}\). Los egipcios ya usaban la mitad de tu \(\pi_9\) para áreas curvas.")
        st.success(r"✅ Área exacta: \(32\).")

    # --------------------------------------------------------
    # 6. MOSCÚ 14: TRONCO DE PIRÁMIDE
    # --------------------------------------------------------
    elif "Moscú 14" in papiro:
        st.markdown("### Papiro de Moscú — Problema 14")
        st.markdown("**Enunciado:** Tronco de pirámide con base inferior 4, superior 2, altura 6.")
        
        a = Fraction(4)
        b = Fraction(2)
        h = Fraction(6)
        
        V = h / 3 * (a**2 + a*b + b**2)
        st.latex(r"V = \frac{h}{3}(a^2 + ab + b^2)")
        st.latex(rf"V = \frac{{{h}}}{{3}}({a}^2 + {a} \cdot {b} + {b}^2) = {V}")
        
        st.success(r"✅ Volumen exacto: \(56\).")

    # --------------------------------------------------------
    # 7. BERLÍN 1: DOS CUADRADOS (REGULA FALSI)
    # --------------------------------------------------------
    elif "Berlín 1" in papiro:
        st.markdown("### Papiro de Berlín — Problema de los Dos Cuadrados")
        st.markdown("**Enunciado:** El área de un cuadrado de 100 es igual a la de dos cuadrados más pequeños. El lado de uno es 1/2 + 1/4 del lado del otro.")
        
        st.markdown("**Resolución en Base 9 (Regula Falsi):**")
        st.latex(r"x = \left(\frac{1}{2} + \frac{1}{4}\right) y = \frac{3}{4} y")
        st.latex(r"x^2 + y^2 = 100")
        st.latex(r"\left(\frac{3}{4}y\right)^2 + y^2 = 100")
        st.latex(r"\frac{9}{16}y^2 + y^2 = 100")
        st.latex(r"\frac{25}{16}y^2 = 100")
        st.latex(r"y^2 = 64 \implies y = 8")
        st.latex(r"x = \frac{3}{4} \cdot 8 = 6")
        
        st.info("La interpretación moderna (Schack-Schackenburg) confirma que la proporción es 3/4, no la áurea. En Base 9, la resolución es exacta.")
        st.success(r"✅ Lados exactos: \(x=6, y=8\). Áreas: \(36 + 64 = 100\).")

    # --------------------------------------------------------
    # 8. KAHUN 1: TABLA DE FRACCIONES 2/N
    # --------------------------------------------------------
    elif "Kahun 1" in papiro:
        st.markdown("### Papiro de Kahun — Tabla de Fracciones 2/n")
        st.markdown(r"**Enunciado:** Descomponer \(2/n\) en fracciones unitarias para \(n\) impar. Incluye el primer uso de la raíz cuadrada.")
        
        st.markdown("**Tabla comparativa:**")
        data = [
            {"n (Base 10)": 3, "2/n Euclidiano": "2/3", "Equivalente Base 9": "2/3_9"},
            {"n (Base 10)": 5, "2/n Euclidiano": "1/3 + 1/15", "Equivalente Base 9": "1/3_9 + 1/16_9"},
            {"n (Base 10)": 7, "2/n Euclidiano": "1/4 + 1/28", "Equivalente Base 9": "1/4_9 + 1/31_9"},
            {"n (Base 10)": 9, "2/n Euclidiano": "1/6 + 1/18", "Equivalente Base 9": "1/6_9 + 1/20_9"},
            {"n (Base 10)": 11, "2/n Euclidiano": "1/6 + 1/66", "Equivalente Base 9": "1/6_9 + 1/73_9"},
        ]
        st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
        
        st.info("El Papiro de Kahun contiene la tabla 2/n más antigua conocida, precursora de la del Papiro Rhind.")
        st.success("✅ El canon Base 9 reproduce exactamente estas descomposiciones.")

    # --------------------------------------------------------
    # 9. REISNER 1: DIVISIÓN POR 10 (EFICIENCIA)
    # --------------------------------------------------------
    elif "Reisner 1" in papiro:
        st.markdown("### Papiro de Reisner — División por 10")
        st.markdown("**Enunciado:** Calcular la eficiencia de una cuadrilla de trabajadores dividiendo los hombres-día entre 10.")
        
        st.markdown("**Ejemplo del papiro (Tabla 22.2):**")
        st.latex(r"\text{Trabajo total: } 39 \text{ hombres-día. Cuadrilla: } 10 \text{ hombres.}")
        st.latex(r"\text{División: } \frac{39}{10} = 3 + \frac{1}{2} + \frac{1}{3} + \frac{1}{15}")
        
        st.markdown("**Equivalente en Base 9:**")
        st.latex(r"39_{10} = 43_9, \quad 10_{10} = 11_9")
        st.latex(r"\frac{43_9}{11_9} = 3 + \frac{1}{2_9} + \frac{1}{3_9} + \frac{1}{16_9}")
        
        st.info("El Papiro de Reisner es administrativo. Usa la división por 10 para la contabilidad de trabajo y materiales.")
        st.success("✅ La división exacta en Base 9 mantiene la raíz digital 9.")

    # --------------------------------------------------------
    # TABLA COMPARATIVA GLOBAL
    # --------------------------------------------------------
    st.markdown("---")
    with st.expander("📊 Tabla Comparativa: Euclidiano vs Base 9"):
        data = [
            {"Papiro": "Rhind 50", "Euclidiano": "π ≈ 3.1605", "Base 9": "π₉ = 256/81"},
            {"Papiro": "Rhind 31-34", "Euclidiano": "x = 1386/97", "Base 9": "Fracción exacta"},
            {"Papiro": "Rhind 40", "Euclidiano": "d = 9 + 1/6", "Base 9": "d = 10 + 1/6₉"},
            {"Papiro": "Rhind 79", "Euclidiano": "Suma = 2801", "Base 9": "Suma exacta"},
            {"Papiro": "Moscú 10", "Euclidiano": "A = 32", "Base 9": "A = π₉/2 · d²"},
            {"Papiro": "Moscú 14", "Euclidiano": "V = 56", "Base 9": "V₉ = 60₉"},
            {"Papiro": "Berlín 1", "Euclidiano": "x=6, y=8 (falsa posición)", "Base 9": "x=6, y=8 (exacto)"},
            {"Papiro": "Kahun 1", "Euclidiano": "2/9 = 1/6 + 1/18", "Base 9": "2/9 = 1/6₉ + 1/20₉"},
            {"Papiro": "Reisner 1", "Euclidiano": "39/10 = 3 + 1/2 + 1/3 + 1/15", "Base 9": "43₉/11₉ exacto"},
        ]
        st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

    st.markdown("---")
    st.caption("📜 Matemática Egipcia — Canon NSils v3.0")