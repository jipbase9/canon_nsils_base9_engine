# -*- coding: utf-8 -*-
"""
Módulo Streamlit: Catálogo de Conjeturas y Teoremas Base 9.

Filosofía v7.1:
    - Lógica de verificación: CANÓNICA (Fraction puro, cero float/math).
    - Renderizado: INTERFAZ (float() solo en la frontera de salida).
    - Gráficos: Delega al motor externo vía session_state.
"""
import json
import hashlib
from fractions import Fraction
from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px

# ============================================================
# 1. CARGA Y NORMALIZACIÓN (CANÓNICO)
# ============================================================

@st.cache_data(show_spinner=False)
def _cargar_datos():
    """Carga y normaliza ambos JSON. Usa hashlib para IDs estables."""
    raiz = Path(__file__).parent.parent
    
    # Buscar los archivos en las ubicaciones típicas
    posibles_rutas_conj = [
        raiz / "conjeturas_base9.json",
        raiz / "data" / "conjeturas_base9.json"
    ]
    posibles_rutas_teo = [
        raiz / "teoremas_promovidos_alto.json",
        raiz / "data" / "teoremas_promovidos_alto.json"
    ]
    
    ruta_conj = next((p for p in posibles_rutas_conj if p.exists()), None)
    ruta_teo = next((p for p in posibles_rutas_teo if p.exists()), None)
    
    if not ruta_conj and not ruta_teo:
        return []

    registros = []
    vistos = set()

    def _hash_id(texto):
        return hashlib.sha1(texto.strip().encode("utf-8")).hexdigest()[:12]

    # Procesar conjeturas
    if ruta_conj:
        with open(ruta_conj, "r", encoding="utf-8") as f:
            data = json.load(f)
            for item in data:
                enunciado = item.get("Enunciado", "").strip()
                if not enunciado: continue
                
                id_hash = _hash_id(enunciado)
                if id_hash in vistos: continue
                vistos.add(id_hash)
                
                registros.append({
                    "id": id_hash,
                    "tipo": "Conjetura",
                    "enunciado": enunciado,
                    "izq": item.get("Fracción izq", ""),
                    "der": item.get("Fracción der", ""),
                    "error": item.get("Error", "0"),
                    "estado": item.get("Estado", ""),
                    "estrategia": item.get("Estrategia", ""),
                    "categoria": item.get("Categoría", "Sin categoría"),
                    "timestamp": item.get("Timestamp", ""),
                    "pasos": []
                })

    # Procesar teoremas
    if ruta_teo:
        with open(ruta_teo, "r", encoding="utf-8") as f:
            data = json.load(f)
            for item in data:
                enunciado = item.get("enunciado", "").strip()
                if not enunciado: continue
                
                id_hash = _hash_id(enunciado)
                if id_hash in vistos: continue
                vistos.add(id_hash)
                
                registros.append({
                    "id": id_hash,
                    "tipo": "Teorema",
                    "enunciado": enunciado,
                    "izq": item.get("valor_izq", ""),
                    "der": item.get("valor_der", ""),
                    "error": "0",
                    "estado": "promovido",
                    "estrategia": item.get("origen", ""),
                    "categoria": item.get("categoria", "Sin categoría"),
                    "timestamp": item.get("timestamp", ""),
                    "pasos": item.get("pasos", [])
                })
                
    return registros


# ============================================================
# 2. VERIFICACIÓN DIDÁCTICA (CANÓNICO PURO)
# ============================================================

def _verificar_fracciones(izq_str, der_str):
    """
    Verifica igualdad usando Fraction. 
    Retorna (es_igual, mensaje_error, valor_fraction).
    Cero math, cero float.
    """
    try:
        f_izq = Fraction(izq_str)
        f_der = Fraction(der_str)
        return (f_izq == f_der, "OK", f_izq)
    except Exception as e:
        return (False, str(e), None)


# ============================================================
# 3. UI STREAMLIT (INTERFAZ)
# ============================================================

def _enviar_al_graficador(expr):
    """Emite la señal para el graficador existente."""
    st.session_state["graficador_seed"] = {
        "expr": expr,
        "tipo": "explicita",
        "origen": "conjetura"
    }
    st.success("✅ Expresión enviada al Graficador. Ve a la pestaña '📈 Graficador de Ecuaciones'.")

def _tab_panel(datos):
    st.subheader("📊 Resumen del Catálogo")
    
    if not datos:
        st.warning("No se encontraron datos. Asegúrate de que los JSON estén en la raíz o en /data/.")
        return

    # Métricas
    total = len(datos)
    conj = sum(1 for d in datos if d["tipo"] == "Conjetura")
    teo = sum(1 for d in datos if d["tipo"] == "Teorema")
    
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Entradas", total)
    c2.metric("Conjeturas", conj)
    c3.metric("Teoremas", teo)
    
    # Gráficos
    df = pd.DataFrame(datos)
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Por Categoría**")
        cat_counts = df["categoria"].value_counts().reset_index()
        cat_counts.columns = ["Categoría", "Cantidad"]
        fig_cat = px.bar(cat_counts, x="Categoría", y="Cantidad", color="Categoría")
        st.plotly_chart(fig_cat, use_container_width=True, theme=None)
        
    with col2:
        st.markdown("**Por Estrategia**")
        est_counts = df["estrategia"].value_counts().head(10).reset_index()
        est_counts.columns = ["Estrategia", "Cantidad"]
        fig_est = px.pie(est_counts, names="Estrategia", values="Cantidad", hole=0.3)
        st.plotly_chart(fig_est, use_container_width=True, theme=None)

def _tab_explorar(datos):
    st.subheader("🔎 Explorar Entradas")
    
    if not datos:
        return

    df = pd.DataFrame(datos)
    
    # Filtros
    c1, c2, c3 = st.columns(3)
    with c1:
        busqueda = st.text_input("Buscar en el enunciado...", "")
    with c2:
        tipo_filter = st.selectbox("Tipo", ["Todos", "Conjetura", "Teorema"])
    with c3:
        categorias = ["Todas"] + sorted(df["categoria"].unique().tolist())
        cat_filter = st.selectbox("Categoría", categorias)

    # Aplicar filtros
    mask = pd.Series([True] * len(df))
    if busqueda:
        mask &= df["enunciado"].str.contains(busqueda, case=False, na=False)
    if tipo_filter != "Todos":
        mask &= df["tipo"] == tipo_filter
    if cat_filter != "Todas":
        mask &= df["categoria"] == cat_filter

    df_filtrado = df[mask]
    
    st.caption(f"Mostrando {len(df_filtrado)} de {len(df)} resultados.")
    
    if len(df_filtrado) == 0:
        st.info("No hay resultados para estos filtros.")
        return

    # Tabla
    st.dataframe(
        df_filtrado[["tipo", "enunciado", "categoria", "estrategia"]],
        use_container_width=True,
        hide_index=True
    )
    
    # Detalle (selección)
    st.markdown("---")
    st.markdown("### Detalle de la Entrada")
    opciones = df_filtrado["enunciado"].tolist()
    seleccion = st.selectbox("Selecciona una entrada para ver detalles:", opciones)
    
    if seleccion:
        row = df_filtrado[df_filtrado["enunciado"] == seleccion].iloc[0]
        
        st.info(f"**{row['tipo']}** | ID: `{row['id']}` | Estado: `{row['estado']}`")
        st.markdown(f"### {row['enunciado']}")
        
        c_i, c_d = st.columns(2)
        c_i.metric("Lado Izquierdo", row['izq'])
        c_d.metric("Lado Derecho", row['der'])
        
        if row['tipo'] == "Teorema" and row['pasos']:
            with st.expander("📝 Ver Pasos de Demostración"):
                for i, paso in enumerate(row['pasos'], 1):
                    st.markdown(f"{i}. {paso}")
        
        # Acciones
        st.markdown("#### Acciones")
        col_a, col_b, col_c = st.columns(3)
        
        with col_a:
            if st.button("⭐ Guardar en Favoritos"):
                if seleccion not in st.session_state.get("favoritos", []):
                    st.session_state.setdefault("favoritos", []).append(seleccion)
                    st.success("Añadido a favoritos.")
        
        with col_b:
            # Intenta extraer una expresión lógica para graficar (si aplica)
            if st.button("📈 Enviar al Graficador"):
                # Usamos el lado izquierdo como semilla
                _enviar_al_graficador(row['enunciado'].split('=')[0].strip())
        
        with col_c:
            # Verificación en vivo
            es_igual, err, _ = _verificar_fracciones(row['izq'], row['der'])
            if es_igual:
                st.success("✅ Verificado (Canon)")
            else:
                st.error(f"❌ Discrepancia: {err}")

def _tab_verificacion_didactica():
    st.subheader("🧮 Verificación Manual Didáctica")
    st.caption("Compara dos fracciones exactas. El sistema usa el núcleo canónico `Fraction`.")
    
    col1, col2 = st.columns(2)
    with col1:
        izq_input = st.text_input("Fracción Izquierda", placeholder="Ej: 16/9")
    with col2:
        der_input = st.text_input("Fracción Derecha", placeholder="Ej: 256/144")
    
    if st.button("Verificar Igualdad", type="primary"):
        if not izq_input or not der_input:
            st.warning("Ingresa ambas fracciones.")
            return
            
        es_igual, err, valor = _verificar_fracciones(izq_input, der_input)
        
        if err != "OK":
            st.error(f"Error de formato: {err}")
            return
            
        if es_igual:
            st.success(f"**SON IGUALES**. Ambas equivalen a `{valor}`.")
        else:
            st.error("**NO SON IGUALES**.")
            st.write(f"Izquierda: `{Fraction(izq_input)}`")
            st.write(f"Derecha: `{Fraction(der_input)}`")

def _tab_exportar(datos):
    st.subheader("⬇️ Exportar Datos")
    
    if not datos:
        return

    df = pd.DataFrame(datos)
    
    # Exportar todo
    st.markdown("### Exportar Catálogo Completo")
    col1, col2 = st.columns(2)
    
    csv_data = df.to_csv(index=False).encode('utf-8')
    json_data = df.to_json(orient="records", indent=2, force_ascii=False).encode('utf-8')
    
    with col1:
        st.download_button(
            label="📄 Descargar CSV",
            data=csv_data,
            file_name="conjeturas_teoremas_base9.csv",
            mime="text/csv"
        )
    with col2:
        st.download_button(
            label="📦 Descargar JSON",
            data=json_data,
            file_name="conjeturas_teoremas_base9.json",
            mime="application/json"
        )


# ============================================================
# RENDER PRINCIPAL
# ============================================================

def render(tema_actual="Oscuro"):
    st.header("📜 Conjeturas y Teoremas Base 9")
    
    # Cargar datos de forma segura
    datos = _cargar_datos()
    
    tabs = st.tabs([
        "📊 Panel", 
        "🔎 Explorar", 
        "🧮 Verificación Didáctica", 
        "⬇️ Exportar"
    ])
    
    with tabs[0]:
        _tab_panel(datos)
    with tabs[1]:
        _tab_explorar(datos)
    with tabs[2]:
        _tab_verificacion_didactica()
    with tabs[3]:
        _tab_exportar(datos)