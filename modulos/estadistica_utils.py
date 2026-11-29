"""
Utilidades de presentación para el módulo de Estadística.

Contiene funciones que SOLO presentan resultados de `base9.estadistica`
usando Streamlit y Plotly.

IMPORTANTE: Este módulo NO calcula. Solo presenta.

Excepción canon documentada: la estadística numérica usa floats
(ver `base9/estadistica.py`).
"""
import streamlit as st
import plotly.graph_objects as go
import pandas as pd


def mostrar_metricas(resumen):
    """Muestra las métricas principales (media, mediana, moda)."""
    st.markdown("#### 📍 Tendencia central")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Media μ₉", f"{resumen['media']:.6f}")
    with col2:
        st.metric("Mediana", f"{resumen['mediana']:.6f}")
    with col3:
        moda = resumen['moda']
        if moda:
            moda_str = ", ".join(f"{m:.4f}" for m in moda[:3])
            if len(moda) > 3:
                moda_str += f" (+{len(moda)-3})"
        else:
            moda_str = "—"
        st.metric("Moda", moda_str)


def mostrar_dispersion(resumen):
    """Muestra las métricas de dispersión."""
    st.markdown("#### 📊 Dispersión")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Varianza σ²₉", f"{resumen['varianza']:.6f}")
    with col2:
        st.metric("Desv. estándar σ₉", f"{resumen['desviacion_estandar']:.6f}")
    with col3:
        st.metric("Rango", f"{resumen['rango']:.4f}")
    with col4:
        st.metric("CV", f"{resumen['coef_variacion']:.6f}")


def mostrar_cuartiles(resumen):
    """Muestra cuartiles, IQR, asimetría y curtosis."""
    st.markdown("#### 📦 Cuartiles y forma")
    q1, q2, q3 = resumen['cuartiles']
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Q1", f"{q1:.4f}")
    with col2:
        st.metric("Q2 (mediana)", f"{q2:.4f}")
    with col3:
        st.metric("Q3", f"{q3:.4f}")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("IQR", f"{resumen['iqr']:.4f}")
    with col2:
        st.metric("Asimetría", f"{resumen['asimetria']:.4f}")
    with col3:
        st.metric("Curtosis", f"{resumen['curtosis']:.4f}")


def mostrar_histograma(datos, color_texto):
    """Histograma de frecuencias."""
    if not datos:
        return
    fig = go.Figure()
    fig.add_trace(go.Histogram(
        x=datos,
        marker_color='#4ecdc4',
        name='Frecuencia',
    ))
    fig.update_layout(
        title="Distribución de frecuencias",
        xaxis_title="Valor",
        yaxis_title="Frecuencia",
        height=400,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color=color_texto),
    )
    st.plotly_chart(fig, use_container_width=True)


def mostrar_tabla_completa(resumen):
    """Tabla con todos los valores del resumen."""
    data = []
    for clave, valor in resumen.items():
        if clave == "cuartiles":
            valor_str = f"({valor[0]:.4f}, {valor[1]:.4f}, {valor[2]:.4f})"
        elif clave == "moda":
            if valor:
                valor_str = ", ".join(f"{m:.4f}" for m in valor[:3])
                if len(valor) > 3:
                    valor_str += f" (+{len(valor)-3} más)"
            else:
                valor_str = "—"
        elif isinstance(valor, (int, float)):
            valor_str = f"{valor:.6f}"
        else:
            valor_str = str(valor)
        data.append({"Medida": clave, "Valor": valor_str})

    st.markdown("#### 📋 Tabla completa")
    st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)