# -*- coding: utf-8 -*-
"""
Módulo Matriz Frecuencial Base 9 (v3.2).

72 valores (6 octavas × 12 notas) según Código Fuente.
Valores EXACTOS en Fraction. Cero float. Cero redondeo.
Visualización 3D de la espiral usando PHI9 exacto.

Fórmula generativa:
    f(n, m) = 9 · (72 + A(n)) / 16 · 2^m   Hz

Con A(n) = [0, 4, 9, 14, 19, 24, 30, 36, 42, 49, 56, 64]
"""
import streamlit as st
import plotly.graph_objects as go
import numpy as np
import math
from fractions import Fraction

from base9.frecuencia import matriz_completa, NOTAS, N_OCTAVAS, N_NOTAS
from base9.constantes import THETA9, PHI9
from .utils import agregar_al_historial, exportar_resultado


# ============================================================
# FORMATO EXACTO DE FRACCIONES
# ============================================================

def _formato_exacto(f: Fraction) -> str:
    """Convierte un Fraction a string decimal EXACTO, sin redondeo."""
    if f.denominator == 1:
        return str(f.numerator)

    num = f.numerator
    den = f.denominator
    es_pot_2 = (den & (den - 1)) == 0
    if not es_pot_2:
        return f"{num}/{den}"

    signo = "-" if num < 0 else ""
    num = abs(num)

    decimales = 0
    d = den
    while d > 1:
        d //= 2
        decimales += 1

    factor = 10 ** decimales
    decimal_entero = (num * factor) // den

    parte_entera = decimal_entero // factor
    parte_frac = decimal_entero % factor

    if parte_frac == 0:
        return f"{signo}{parte_entera}"

    parte_frac_str = f"{parte_frac:0{decimales}d}".rstrip("0")
    if not parte_frac_str:
        return f"{signo}{parte_entera}"

    return f"{signo}{parte_entera}.{parte_frac_str}"


def _formato_fraccion(f: Fraction) -> str:
    """Devuelve '648/16' o '40' si denominador es 1."""
    if f.denominator == 1:
        return str(f.numerator)
    return f"{f.numerator}/{f.denominator}"


# ============================================================
# GRÁFICO 3D: ESPIRAL HELICOIDAL
# ============================================================

def _construir_figura_espiral(matriz, tema_actual):
    """Genera la figura 3D de la espiral logarítmica para la matriz."""
    
    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'
    colores_octava = ["#FF3366", "#FF9933", "#FFCC00", "#33CC99", "#3399FF", "#9933FF"]
    
    # 1. CÁLCULO DE COORDENADAS EXACTAS
    vueltas = N_OCTAVAS
    theta_max = Fraction(vueltas) * THETA9
    factor_radio = float(PHI9) ** (1.0 / 324.0) # Crecimiento por cada grado
    
    xs, ys, zs = [], [], []
    textos, colores = [], []
    
    for idx in range(72):
        # Ángulo exacto (0 a 6*324)
        theta = Fraction(idx, 71) * theta_max
        theta_float = float(theta)
        
        # Radio basado en PHI9
        radio = 1.0 * (factor_radio ** theta_float)
        
        # Coordenadas cartesianas
        x = radio * math.cos(math.radians(theta_float))
        y = radio * math.sin(math.radians(theta_float))
        
        # Altura Z proporcional al ángulo
        z = (theta_float / float(theta_max)) * 100.0
        
        xs.append(x)
        ys.append(y)
        zs.append(z)
        
        # Etiqueta
        i = idx // 12
        j = idx % 12
        val = matriz[i][j]
        f_frac = _formato_fraccion(val)
        f_dec = _formato_exacto(val)
        
        textos.append(
            f"<b>{NOTAS[j]}</b> (Oct {i+1})<br>"
            f"Fracción: {f_frac}<br>"
            f"Decimal: {f_dec} Hz"
        )
        colores.append(colores_octava[i])

    # 2. RENDERIZADO
    fig = go.Figure()

    # Línea de la espiral (más suave y clara)
    fig.add_trace(go.Scatter3d(
        x=xs, y=ys, z=zs,
        mode="lines",
        line=dict(color="#4ecdc4", width=4), 
        name="Espiral Frecuencial (φ₉)",
        hoverinfo="skip"
    ))

    # Nodos de la matriz
    fig.add_trace(go.Scatter3d(
        x=xs, y=ys, z=zs,
        mode="markers",
        marker=dict(size=6, color=colores, line=dict(width=1, color='white')),
        text=textos,
        hoverinfo="text",
        name="Matriz (72 Notas)"
    ))

    # Ajuste de cámara para ver la espiral correctamente
    fig.update_layout(
        title="Matriz Frecuencial en Espiral Áurea Base 9",
        scene=dict(
            xaxis_title="Eje X",
            yaxis_title="Eje Y",
            zaxis_title="Evolución Z (Frecuencia)",
            aspectmode="manual",
            aspectratio=dict(x=1, y=1, z=2), # Caja más alta para apreciar la hélice
            camera=dict(
                eye=dict(x=1.5, y=1.5, z=1.2), # Vista isométrica
                center=dict(x=0, y=0, z=0),
                up=dict(x=0, y=0, z=1)
            ),
            bgcolor="rgba(0,0,0,0)",
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            zaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.1)")
        ),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color=color_texto),
        height=700,
        margin=dict(l=0, r=0, b=0, t=40),
        legend=dict(x=0.9, y=0.9)
    )
    
    return fig


# ============================================================
# RENDER PRINCIPAL
# ============================================================

def render(tema_actual):
    st.markdown("## 📊 Matriz Frecuencial Base 9")
    st.markdown("**6 octavas × 12 notas = 72 valores exactos**")
    
    st.info("""
    💡 **Propiedad de la Matriz Móvil:** 
    La matriz es cerrada bajo desplazamiento por octavas. Los 40.5 Hz (Octava 1) representan el límite audible grave. 
    Si desplazamos la matriz hacia **k < 0**, ingresa al **infrasonido** (por debajo de 20 Hz). 
    Si la desplazamos hacia **k > 5**, ingresa al **ultrasonido** (por encima de 2448 Hz). 
    En esta vista 3D, la matriz se expande en espiral desde el núcleo (MI) hacia las frecuencias superiores.
    """)

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    # --------------------------------------------------------
    # OBTENER MATRIZ
    # --------------------------------------------------------
    try:
        matriz = matriz_completa()
    except Exception as e:
        st.error(f"❌ Error al generar matriz: {e}")
        return

    # --------------------------------------------------------
    # PESTAÑAS: TABLA vs ESPIRAL 3D
    # --------------------------------------------------------
    tab_tabla, tab_espiral = st.tabs(["📋 Tabla de Valores", "🌀 Visualización 3D (Espiral)"])

    with tab_tabla:
        st.markdown("### 📋 Tabla completa (Hz, exactos)")
        encabezado = "| Octava | " + " | ".join(NOTAS) + " |"
        separador = "|--------|" + "|".join(["-------:"] * N_NOTAS) + "|"

        filas = [encabezado, separador]
        for i in range(N_OCTAVAS):
            celdas = [f"**Oct {i+1}**"]
            for j in range(N_NOTAS):
                val = matriz[i][j]
                if isinstance(val, Fraction):
                    celdas.append(_formato_exacto(val))
                else:
                    celdas.append(str(val))
            filas.append("| " + " | ".join(celdas) + " |")

        st.markdown("\n".join(filas))
        
        st.markdown("---")
        with st.expander("🔬 Ver valores exactos (fracción + decimal)", expanded=False):
            for i in range(N_OCTAVAS):
                st.markdown(f"**Octava {i+1}** (m = {i})")
                filas_frac = ["| n | Nota | Fracción | Decimal exacto |"]
                filas_frac.append("|---|------|----------|----------------|")
                for j in range(N_NOTAS):
                    val = matriz[i][j]
                    frac_str = _formato_fraccion(val) if isinstance(val, Fraction) else "—"
                    dec_str = _formato_exacto(val) if isinstance(val, Fraction) else str(val)
                    filas_frac.append(f"| {j} | {NOTAS[j]} | `{frac_str}` | {dec_str} |")
                st.markdown("\n".join(filas_frac))
                st.markdown("")

    with tab_espiral:
        st.markdown("### 🌀 Espiral Logarítmica (Proporción φ₉ = 16/9)")
        st.caption("Haz clic y arrastra para rotar. Pasa el mouse sobre un nodo para ver su nota, fracción base 9 y valor en Hz.")
        
        fig_3d = _construir_figura_espiral(matriz, tema_actual)
        st.plotly_chart(fig_3d, use_container_width=True, theme=None)

    # --------------------------------------------------------
    # VERIFICACIÓN CONTRA CÓDIGO FUENTE
    # --------------------------------------------------------
    st.markdown("---")
    st.markdown("### ✅ Verificación contra Código Fuente")

    A_N = [0, 4, 9, 14, 19, 24, 30, 36, 42, 49, 56, 64]
    
    def f_canonica(n: int, m: int) -> Fraction:
        return Fraction(9 * (72 + A_N[n]), 16) * (Fraction(2) ** m)

    ok = True
    for i in range(N_OCTAVAS):
        for j in range(N_NOTAS):
            esperado = f_canonica(j, i)
            actual = matriz[i][j]
            if isinstance(actual, Fraction):
                if actual != esperado:
                    ok = False
                    st.error(f"⚠️ Oct {i+1} {NOTAS[j]}: esperado {esperado}, actual {actual}")

    if ok:
        st.success("✅ Los 72 valores coinciden exactamente con el Código Fuente")
        st.caption("Fórmula verificada: f(n, m) = 9 · (72 + A(n)) / 16 · 2^m")

    # --------------------------------------------------------
    # NOTAS MI (EJE)
    # --------------------------------------------------------
    st.markdown("---")
    st.markdown("### 🎯 Nota MI (eje de la matriz)")

    col1, col2, col3, col4, col5, col6 = st.columns(6)
    for i, col in enumerate([col1, col2, col3, col4, col5, col6]):
        with col:
            mi_val = matriz[i][0]
            if isinstance(mi_val, Fraction):
                st.metric(f"Oct {i+1}", f"{_formato_exacto(mi_val)} Hz")
            else:
                st.metric(f"Oct {i+1}", f"{mi_val} Hz")

    # AQUÍ ESTÁ LA CORRECCIÓN CLAVE:
    st.markdown("La nota MI sigue la fórmula:")
    st.latex(r"f_{MI}(m) = 40.5 \cdot 2^m = \frac{81}{2} \cdot 2^m")
    st.write("Valores: 40.5, 81, 162, 324, 648, 1296 Hz (todos exactos).")

    # --------------------------------------------------------
    # GRÁFICO DE FRECUENCIAS (2D)
    # --------------------------------------------------------
    st.markdown("---")
    st.markdown("### 📈 Frecuencias por nota")

    fig2d = go.Figure()
    for i, nota in enumerate(NOTAS):
        ys = [float(matriz[o][i]) for o in range(N_OCTAVAS)]
        fig2d.add_trace(go.Scatter(
            x=list(range(1, N_OCTAVAS + 1)),
            y=ys,
            mode='lines+markers',
            name=nota,
            marker=dict(size=8),
        ))

    fig2d.update_layout(
        title="Frecuencias por nota y octava",
        xaxis_title="Octava",
        yaxis_title="Frecuencia (Hz)",
        yaxis_type="log",
        height=500,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color=color_texto),
        legend=dict(x=1, y=1),
    )
    st.plotly_chart(fig2d, use_container_width=True)

    # --------------------------------------------------------
    # EXPORTAR
    # --------------------------------------------------------
    st.markdown("---")
    st.markdown("### 📥 Exportar matriz")

    col1, col2 = st.columns(2)
    with col1:
        lineas = ["Octava," + ",".join(NOTAS)]
        for i in range(N_OCTAVAS):
            celdas = [f"Octava {i+1}"]
            for j in range(N_NOTAS):
                val = matriz[i][j]
                if isinstance(val, Fraction):
                    celdas.append(_formato_exacto(val))
                else:
                    celdas.append(str(val))
            lineas.append(",".join(celdas))
        csv = "\n".join(lineas)

        st.download_button(
            label="📥 Descargar CSV (exacto)",
            data=csv,
            file_name="matriz_frecuencial_base9_exacta.csv",
            mime="text/csv",
            key="matriz_csv_exacto",
        )

    with col2:
        matriz_json = []
        for i in range(N_OCTAVAS):
            fila = []
            for j in range(N_NOTAS):
                val = matriz[i][j]
                if isinstance(val, Fraction):
                    fila.append(_formato_fraccion(val))
                else:
                    fila.append(str(val))
            matriz_json.append(fila)

        exportar_resultado(
            {"matriz_fracciones": matriz_json},
            "matriz_frecuencial_exacta",
        )

    agregar_al_historial("Matriz", "Consulta", "72 valores exactos")

    # --------------------------------------------------------
    # INFO EXTRA (CORREGIDO CON LATEX PURO)
    # --------------------------------------------------------
    with st.expander("ℹ️ Sobre la matriz frecuencial"):
        st.markdown("### Estructura")
        st.write("- **6 octavas cromáticas**")
        st.write("- **12 notas** por octava")
        st.write("- **Total: 72 valores**")

        st.markdown("### Notas cromáticas")
        st.code("MI, FA, FA#, SOL, SOL#, LA, LA#, SI, DO, DO#, RE, RE#")

        st.markdown("### Fórmula generativa (Código Fuente, ecuación 4)")
        st.latex(r"f(n, m) = \frac{9 \cdot (72 + A(n))}{16} \cdot 2^m \quad \text{Hz}")
        
        st.markdown("Con:")
        st.latex(r"A(n) = [0, 4, 9, 14, 19, 24, 30, 36, 42, 49, 56, 64]")
        
        st.markdown("### Secuencia de diferencias")
        st.latex(r"\Delta A = [4, 5, 5, 5, 5, 6, 6, 6, 7, 7, 8]")
        
        st.markdown("### Nota MI (eje)")
        st.latex(r"f_{MI}(m) = \frac{81}{2} \cdot 2^m = 40.5 \cdot 2^m")
        
        st.markdown("Valores: 40.5, 81, 162, 324, 648, 1296 Hz")
        
        st.markdown("### Relación con las constantes")
        st.markdown("""
        | Constante | Valor | Origen |
        |-----------|-------|--------|
        | f₀ | 40.5 Hz | MI fundamental |
        | π₉ | 256/81 | (16/9)² |
        | φ₉ | 16/9 | Reducción 9 → 1/9 |
        | Θ₉ | 324° | 360 × 0.9 |
        """)