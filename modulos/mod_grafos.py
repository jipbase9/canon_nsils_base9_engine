"""
Módulo Teoría de Grafos Helicoidal (v2.4).
Grafos, recorridos, caminos, coloración y MST en el canon Base 9.

Corrección v2.4:
    - Se actualizó el renderizado de todos los grafos para usar
      aristas curvas (Bézier) que se doblan hacia el centro,
      reflejando la geometría helicoidal del canon.
"""
import streamlit as st
import numpy as np
import plotly.graph_objects as go
import pandas as pd

from base9 import (
    GrafoHelicoidal,
    bfs_helicoidal,
    dfs_helicoidal,
    camino_mas_corto,
    es_arbol,
    colorear_helicoidal,
    numero_cromatico_aproximado,
    grafo_ciclo_helicoidal,
    grafo_completo_helicoidal,
    grafo_espiral_helicoidal,
    PHI9, THETA9,
)
from base9.grafos import (
    dijkstra_helicoidal,
    floyd_warshall_helicoidal,
    prim_mst_helicoidal,
    componentes_conexas,
    es_conexo_helicoidal,
    constantes_grafos,
    PESO_DEFECTO, N_COLORES_9, FACTOR_H9,
)
from .utils import agregar_al_historial


# ------------------------------------------------------------
# Helpers
# ------------------------------------------------------------
def layout_circular(nodos):
    """Posiciona nodos en un círculo visualmente equilibrado."""
    nodos = list(nodos)
    n = len(nodos)
    if n == 0:
        return {}
    posiciones = {}
    for i, nodo in enumerate(nodos):
        # Usamos 360 para que se vea simétrico, el hueco de 36° se distribuye
        angulo = (360.0 / n) * i - 90 # Empezar arriba
        rad = np.radians(angulo)
        posiciones[nodo] = (np.cos(rad), np.sin(rad))
    return posiciones


def obtener_arco_centrado(p1, p2, curvatura=0.2):
    """Calcula una curva de Bézier que se dobla hacia el centro del grafo."""
    mx = (p1[0] + p2[0]) / 2
    my = (p1[1] + p2[1]) / 2
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    
    # Vector perpendicular
    px = -dy
    py = dx
    
    # Verificar si el vector perpendicular apunta hacia el centro (0,0) o hacia afuera
    if (px * (0 - mx) + py * (0 - my)) < 0:
        # Si apunta hacia afuera, invertimos el vector para que vaya hacia adentro
        px = -px
        py = -py
    
    # Punto de control desplazado
    cx = mx + px * curvatura
    cy = my + py * curvatura
    
    t = np.linspace(0, 1, 30)
    x = (1-t)**2 * p1[0] + 2*(1-t)*t * cx + t**2 * p2[0]
    y = (1-t)**2 * p1[1] + 2*(1-t)*t * cy + t**2 * p2[1]
    return x, y


def construir_grafo_desde_aristas(texto, dirigido=False):
    """Parsea '0-1, 1-2, 2-3' y construye un GrafoHelicoidal."""
    g = GrafoHelicoidal(dirigido=dirigido)
    partes = [p.strip() for p in texto.split(",") if p.strip()]
    for p in partes:
        if "-" not in p:
            continue
        u_str, v_str = p.split("-", 1)
        u = int(u_str.strip())
        v = int(v_str.strip())
        g.agregar_arista(u, v)
    return g


def dibujar_grafo(grafo, color_texto, colores_nodos=None, titulo="Grafo"):
    """Dibuja un grafo en plotly con aristas curvas."""
    pos = layout_circular(sorted(grafo.nodos))
    fig = go.Figure()

    # Aristas curvas
    for u in grafo.aristas:
        for v, peso in grafo.aristas[u]:
            if u in pos and v in pos and u <= v: # Evitar duplicar en no dirigidos
                x_arco, y_arco = obtener_arco_centrado(pos[u], pos[v], curvatura=0.15)
                fig.add_trace(go.Scatter(
                    x=x_arco, y=y_arco,
                    mode='lines',
                    line=dict(color='#4ecdc4', width=2),
                    hoverinfo='none',
                    showlegend=False,
                ))

    # Nodos
    palette = ['#ffd700', '#ff6b6b', '#4ecdc4', '#a29bfe',
               '#55efc4', '#fab1a0', '#74b9ff', '#fd79a8', '#e17055']
    if colores_nodos:
        node_colors = [palette[colores_nodos[n] % len(palette)]
                       for n in sorted(grafo.nodos)]
    else:
        node_colors = ['#ffd700'] * len(grafo.nodos)

    fig.add_trace(go.Scatter(
        x=[pos[n][0] for n in sorted(grafo.nodos)],
        y=[pos[n][1] for n in sorted(grafo.nodos)],
        mode='markers+text',
        marker=dict(size=30, color=node_colors,
                    line=dict(color='#fff', width=2)),
        text=[str(n) for n in sorted(grafo.nodos)],
        textposition='middle center',
        textfont=dict(color='#1a1a2e', size=12, family='Arial Black'),
        showlegend=False,
        hovertext=[f"nodo {n}" for n in sorted(grafo.nodos)],
    ))

    fig.update_layout(
        title=titulo,
        height=600,
        xaxis=dict(showgrid=False, zeroline=False, visible=False),
        yaxis=dict(showgrid=False, zeroline=False, visible=False,
                   scaleanchor="x", scaleratio=1),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color=color_texto),
    )
    return fig


def render(tema_actual):
    st.markdown("## 🕸️ Teoría de Grafos Helicoidal")
    st.markdown("Recorridos, caminos, coloración y MST en el canon Base 9.")

    color_texto = '#e0e0e0' if tema_actual == "Oscuro" else '#1a1a2e'

    tipo = st.selectbox(
        "Selecciona una operación",
        [
            "🕸️ Grafo personalizado",
            "🔵 BFS",
            "🟣 DFS",
            "🛣️ Camino más corto",
            "🌲 ¿Es árbol?",
            "🔗 Componentes conexas",
            "🎨 Colorear grafo",
            "⚖️ Dijkstra",
            "🌐 Floyd-Warshall",
            "🪜 Prim MST",
        ],
        key="graf_tipo"
    )

    st.markdown("---")

    # --------------------------------------------------------
    # 1. GRAFO PERSONALIZADO
    # --------------------------------------------------------
    if tipo == "🕸️ Grafo personalizado":
        st.markdown("### 🕸️ Grafo Personalizado")
        st.markdown("**Formato:** `u-v, v-w, ...` (ej. `0-1, 1-2, 2-3, 3-0`)")

        texto = st.text_input(
            "Aristas", "0-1, 1-2, 2-3, 3-0, 0-2", key="graf_pers_aristas"
        )
        dirigido = st.checkbox("Dirigido", value=False, key="graf_pers_dir")

        try:
            g = construir_grafo_desde_aristas(texto, dirigido=dirigido)
            st.write(g)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Nodos", len(g.nodos))
            with col2:
                n_aristas = sum(len(a) for a in g.aristas.values())
                if not dirigido:
                    n_aristas //= 2
                st.metric("Aristas", n_aristas)

            fig = dibujar_grafo(g, color_texto, titulo="Grafo personalizado")
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Grafos", "Personalizado",
                f"{len(g.nodos)} nodos, {n_aristas} aristas"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre los grafos helicoidales"):
            st.markdown("""
            Un **grafo helicoidal** es un grafo donde los pesos de las aristas
            pueden incluir el factor φ₉^(1/324), reflejando la curvatura del
            espacio Base 9.

            ### Tipos
            - **Dirigido**: aristas con dirección
            - **No dirigido**: aristas sin dirección

            ### Layout
            Los nodos se distribuyen en un círculo de 360° en pantalla.
            Las aristas se curvan hacia el centro (Bézier) para reflejar el espacio.
            """)

    # --------------------------------------------------------
    # 2. BFS
    # --------------------------------------------------------
    elif tipo == "🔵 BFS":
        st.markdown("### 🔵 Búsqueda en Anchura (BFS)")

        texto = st.text_input(
            "Aristas", "0-1, 1-2, 2-3, 3-0, 0-2, 1-3", key="graf_bfs_a"
        )
        inicio = st.number_input("Nodo inicio", value=0, step=1, key="graf_bfs_i")

        try:
            g = construir_grafo_desde_aristas(texto)
            orden = bfs_helicoidal(g, int(inicio))

            st.metric("Orden de visita", " → ".join(map(str, orden)))
            st.metric("Nodos visitados", len(orden))

            fig = dibujar_grafo(g, color_texto, titulo=f"BFS desde {inicio}")
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Grafos", "BFS", f"orden={orden}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre BFS"):
            st.markdown("""
            **BFS** (Breadth-First Search) explora el grafo por niveles:

            - Usa una **cola** (FIFO)
            - Complejidad: O(V + E)
            - Encuentra el camino más corto en grafos sin pesos
            """)

    # --------------------------------------------------------
    # 3. DFS
    # --------------------------------------------------------
    elif tipo == "🟣 DFS":
        st.markdown("### 🟣 Búsqueda en Profundidad (DFS)")

        texto = st.text_input(
            "Aristas", "0-1, 1-2, 2-3, 3-0, 0-2, 1-3", key="graf_dfs_a"
        )
        inicio = st.number_input("Nodo inicio", value=0, step=1, key="graf_dfs_i")

        try:
            g = construir_grafo_desde_aristas(texto)
            orden = dfs_helicoidal(g, int(inicio))

            st.metric("Orden de visita", " → ".join(map(str, orden)))
            st.metric("Nodos visitados", len(orden))

            fig = dibujar_grafo(g, color_texto, titulo=f"DFS desde {inicio}")
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Grafos", "DFS", f"orden={orden}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre DFS"):
            st.markdown("""
            **DFS** (Depth-First Search) explora en profundidad:

            - Usa una **pila** (LIFO) o recursión
            - Complejidad: O(V + E)
            - Útil para detección de ciclos y ordenamiento topológico
            """)

    # --------------------------------------------------------
    # 4. CAMINO MÁS CORTO
    # --------------------------------------------------------
    elif tipo == "🛣️ Camino más corto":
        st.markdown("### 🛣️ Camino Más Corto (BFS)")
        st.markdown("**Método:** BFS sin pesos")

        texto = st.text_input(
            "Aristas", "0-1, 1-2, 2-3, 3-4, 0-4, 1-3", key="graf_cmc_a"
        )
        col1, col2 = st.columns(2)
        with col1:
            inicio = st.number_input("Inicio", value=0, step=1, key="graf_cmc_i")
        with col2:
            fin = st.number_input("Fin", value=4, step=1, key="graf_cmc_f")

        try:
            g = construir_grafo_desde_aristas(texto)
            camino = camino_mas_corto(g, int(inicio), int(fin))

            if camino:
                st.success(f"✅ Camino: {' → '.join(map(str, camino))}")
                st.metric("Longitud", len(camino) - 1)

                # Dibujar con camino resaltado
                pos = layout_circular(sorted(g.nodos))
                fig = go.Figure()

                # Aristas normales (curvas)
                for u in g.aristas:
                    for v, _ in g.aristas[u]:
                        if u in pos and v in pos and u <= v:
                            x_arco, y_arco = obtener_arco_centrado(pos[u], pos[v], curvatura=0.15)
                            fig.add_trace(go.Scatter(
                                x=x_arco, y=y_arco,
                                mode='lines',
                                line=dict(color='#4ecdc4', width=2),
                                showlegend=False, hoverinfo='none',
                            ))

                # Camino resaltado (curvo)
                for i in range(len(camino) - 1):
                    u, v = camino[i], camino[i + 1]
                    if u in pos and v in pos:
                        x_arco, y_arco = obtener_arco_centrado(pos[u], pos[v], curvatura=0.15)
                        fig.add_trace(go.Scatter(
                            x=x_arco, y=y_arco,
                            mode='lines',
                            line=dict(color='#ffd700', width=5),
                            showlegend=False, hoverinfo='none',
                        ))

                # Nodos
                palette = ['#ffd700' if n in camino else '#4ecdc4'
                           for n in sorted(g.nodos)]
                fig.add_trace(go.Scatter(
                    x=[pos[n][0] for n in sorted(g.nodos)],
                    y=[pos[n][1] for n in sorted(g.nodos)],
                    mode='markers+text',
                    marker=dict(size=30, color=palette,
                                line=dict(color='#fff', width=2)),
                    text=[str(n) for n in sorted(g.nodos)],
                    textposition='middle center',
                    textfont=dict(color='#1a1a2e', size=12, family='Arial Black'),
                    showlegend=False,
                ))
                fig.update_layout(
                    title=f"Camino más corto: {' → '.join(map(str, camino))}",
                    height=600,
                    xaxis=dict(visible=False),
                    yaxis=dict(visible=False, scaleanchor="x", scaleratio=1),
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color=color_texto),
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.warning("⚠️ No existe camino entre los nodos indicados.")

            agregar_al_historial(
                "Grafos", "Camino corto",
                f"{inicio}→{fin}: {camino if camino else 'sin camino'}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre el camino más corto"):
            st.markdown("""
            En grafos **sin pesos**, BFS garantiza el camino más corto:

            - Explora por niveles
            - Primer camino encontrado es el mínimo
            - Complejidad: O(V + E)
            """)

    # --------------------------------------------------------
    # 5. ¿ES ÁRBOL?
    # --------------------------------------------------------
    elif tipo == "🌲 ¿Es árbol?":
        st.markdown("### 🌲 Verificar si es Árbol")
        st.markdown("**Criterio:** conexo y con |V| − 1 aristas")

        texto = st.text_input(
            "Aristas", "0-1, 1-2, 2-3, 3-4", key="graf_arb_a"
        )

        try:
            g = construir_grafo_desde_aristas(texto)
            resultado = es_arbol(g)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Nodos", len(g.nodos))
            with col2:
                n_aristas = sum(len(a) for a in g.aristas.values()) // 2
                st.metric("Aristas", n_aristas)
            with col3:
                st.metric("¿Es árbol?", "✅ Sí" if resultado else "❌ No")

            fig = dibujar_grafo(g, color_texto, titulo="Grafo")
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Grafos", "Árbol", f"resultado={resultado}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre los árboles"):
            st.markdown("""
            Un **árbol** es un grafo:

            - **Conexo**: todos los nodos alcanzables
            - **Acíclico**: sin ciclos
            - Con exactamente **|V| − 1** aristas
            """)

    # --------------------------------------------------------
    # 6. COMPONENTES CONEXAS
    # --------------------------------------------------------
    elif tipo == "🔗 Componentes conexas":
        st.markdown("### 🔗 Componentes Conexas")

        texto = st.text_input(
            "Aristas", "0-1, 1-2, 3-4, 5-6, 6-7", key="graf_cc_a"
        )

        try:
            g = construir_grafo_desde_aristas(texto)
            comps = componentes_conexas(g)
            es_conexo = es_conexo_helicoidal(g)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Componentes", len(comps))
            with col2:
                st.metric("¿Conexo?", "✅ Sí" if es_conexo else "❌ No")

            data = [{"Componente": i + 1, "Nodos": str(sorted(c)),
                     "Tamaño": len(c)}
                    for i, c in enumerate(comps)]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            fig = dibujar_grafo(g, color_texto, titulo=f"{len(comps)} componentes")
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Grafos", "Componentes", f"{len(comps)} componentes"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre las componentes conexas"):
            st.markdown("""
            Una **componente conexa** es un subconjunto maximal de nodos
            donde cada par está conectado por un camino.

            Un grafo es **conexo** si tiene una sola componente.
            """)

    # --------------------------------------------------------
    # 7. COLOREAR
    # --------------------------------------------------------
    elif tipo == "🎨 Colorear grafo":
        st.markdown("### 🎨 Colorear Grafo")
        st.markdown("**Algoritmo:** greedy (orden de nodos)")

        texto = st.text_input(
            "Aristas", "0-1, 1-2, 2-3, 3-0, 0-2, 1-3, 2-4", key="graf_col_a"
        )

        try:
            g = construir_grafo_desde_aristas(texto)
            colores = colorear_helicoidal(g)
            n_crom = numero_cromatico_aproximado(g)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Número cromático", n_crom)
            with col2:
                st.metric("Nodos", len(g.nodos))

            data = [{"Nodo": n, "Color": c, "Grupo": f"Color {c}"}
                    for n, c in sorted(colores.items())]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            fig = dibujar_grafo(
                g, color_texto,
                colores_nodos=colores,
                titulo=f"Coloración con {n_crom} colores"
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Grafos", "Colorear", f"{n_crom} colores"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la coloración"):
            st.markdown("""
            Una **coloración** asigna colores a los nodos de forma que
            nodos adyacentes tengan colores distintos.

            - **Algoritmo greedy**: recorre nodos y asigna el menor color no usado
            - **Número cromático** χ(G): mínimo número de colores necesarios
            - El greedy no siempre da el óptimo

            ### Teorema de los 4 colores (Base 10)
            Todo grafo plano se colorea con 4 colores.

            ### Canon Base 9
            El máximo por defecto es **N_COLORES₉ = 9**.
            """)

    # --------------------------------------------------------
    # 8. DIJKSTRA
    # --------------------------------------------------------
    elif tipo == "⚖️ Dijkstra":
        st.markdown("### ⚖️ Dijkstra Helicoidal")
        st.markdown("**Método:** caminos mínimos con pesos")

        texto = st.text_input(
            "Aristas con peso (u-v:w)", "0-1:1, 1-2:2, 0-2:5, 2-3:1",
            key="graf_dij_a"
        )
        inicio = st.number_input("Nodo inicio", value=0, step=1, key="graf_dij_i")

        try:
            g = GrafoHelicoidal()
            for p in texto.split(","):
                p = p.strip()
                if not p:
                    continue
                arista, peso_str = p.split(":")
                u_str, v_str = arista.split("-")
                g.agregar_arista(int(u_str), int(v_str), float(peso_str))

            distancias = dijkstra_helicoidal(g, int(inicio))

            data = [{"Nodo": n, "Distancia": f"{d:.4f}" if d != float('inf') else "∞"}
                    for n, d in sorted(distancias.items())]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            fig = dibujar_grafo(g, color_texto, titulo=f"Dijkstra desde {inicio}")
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Grafos", "Dijkstra",
                f"desde {inicio}, {len(distancias)} nodos"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre Dijkstra"):
            st.markdown("""
            **Dijkstra** encuentra los caminos mínimos desde un nodo origen:

            - Usa una **cola de prioridad** (heap)
            - Complejidad: O((V + E) log V)
            - No funciona con pesos negativos
            """)

    # --------------------------------------------------------
    # 9. FLOYD-WARSHALL
    # --------------------------------------------------------
    elif tipo == "🌐 Floyd-Warshall":
        st.markdown("### 🌐 Floyd-Warshall Helicoidal")
        st.markdown("**Método:** todos los pares de caminos mínimos")

        texto = st.text_input(
            "Aristas con peso", "0-1:1, 1-2:2, 0-2:5, 2-3:1",
            key="graf_fw_a"
        )

        try:
            g = GrafoHelicoidal()
            for p in texto.split(","):
                p = p.strip()
                if not p:
                    continue
                arista, peso_str = p.split(":")
                u_str, v_str = arista.split("-")
                g.agregar_arista(int(u_str), int(v_str), float(peso_str))

            distancias = floyd_warshall_helicoidal(g)

            nodos = sorted(g.nodos)
            data = []
            for u in nodos:
                fila = {"Nodo": u}
                for v in nodos:
                    d = distancias[(u, v)]
                    fila[str(v)] = f"{d:.2f}" if d != float('inf') else "∞"
                data.append(fila)
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            fig = dibujar_grafo(g, color_texto, titulo="Floyd-Warshall")
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Grafos", "Floyd-Warshall",
                f"{len(nodos)} nodos"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre Floyd-Warshall"):
            st.markdown("""
            **Floyd-Warshall** calcula los caminos mínimos entre **todos**
            los pares de nodos:

            $$d_{ij} = \\min(d_{ij}, d_{ik} + d_{kj})$$

            - Complejidad: O(V³)
            - Funciona con pesos negativos (sin ciclos negativos)
            """)

    # --------------------------------------------------------
    # 10. PRIM MST
    # --------------------------------------------------------
    else:
        st.markdown("### 🪜 Prim — Árbol de Expansión Mínima")
        st.markdown("**Método:** conecta todos los nodos con peso total mínimo")

        texto = st.text_input(
            "Aristas con peso", "0-1:1, 1-2:2, 0-2:5, 2-3:1, 1-3:3",
            key="graf_prim_a"
        )

        try:
            g = GrafoHelicoidal()
            for p in texto.split(","):
                p = p.strip()
                if not p:
                    continue
                arista, peso_str = p.split(":")
                u_str, v_str = arista.split("-")
                g.agregar_arista(int(u_str), int(v_str), float(peso_str))

            mst = prim_mst_helicoidal(g)
            peso_total = sum(p for _, _, p in mst)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Aristas en MST", len(mst))
            with col2:
                st.metric("Peso total", f"{peso_total:.4f}")

            data = [{"u": u, "v": v, "peso": f"{p:.4f}"} for u, v, p in mst]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

            # Dibujar MST resaltado
            pos = layout_circular(sorted(g.nodos))
            fig = go.Figure()

            # Aristas normales (gris, curvas)
            for u in g.aristas:
                for v, _ in g.aristas[u]:
                    if u in pos and v in pos and u < v:
                        x_arco, y_arco = obtener_arco_centrado(pos[u], pos[v], curvatura=0.15)
                        fig.add_trace(go.Scatter(
                            x=x_arco, y=y_arco,
                            mode='lines',
                            line=dict(color='#555', width=1),
                            showlegend=False, hoverinfo='none',
                        ))

            # Aristas del MST (doradas, curvas)
            for u, v, _ in mst:
                if u in pos and v in pos:
                    x_arco, y_arco = obtener_arco_centrado(pos[u], pos[v], curvatura=0.15)
                    fig.add_trace(go.Scatter(
                        x=x_arco, y=y_arco,
                        mode='lines',
                        line=dict(color='#ffd700', width=5),
                        showlegend=False, hoverinfo='none',
                    ))

            # Nodos
            fig.add_trace(go.Scatter(
                x=[pos[n][0] for n in sorted(g.nodos)],
                y=[pos[n][1] for n in sorted(g.nodos)],
                mode='markers+text',
                marker=dict(size=30, color='#4ecdc4',
                            line=dict(color='#fff', width=2)),
                text=[str(n) for n in sorted(g.nodos)],
                textposition='middle center',
                textfont=dict(color='#1a1a2e', size=12, family='Arial Black'),
                showlegend=False,
            ))
            fig.update_layout(
                title=f"MST — peso total {peso_total:.4f}",
                height=600,
                xaxis=dict(visible=False),
                yaxis=dict(visible=False, scaleanchor="x", scaleratio=1),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=color_texto),
            )
            st.plotly_chart(fig, use_container_width=True)

            agregar_al_historial(
                "Grafos", "Prim MST",
                f"peso={peso_total:.4f}"
            )
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre Prim"):
            st.markdown("""
            **Prim** construye el MST (Minimum Spanning Tree) desde un nodo:

            - Empieza en un nodo cualquiera
            - En cada paso, añade la arista de menor peso que conecte con un nodo nuevo
            - Complejidad: O(E log V) con heap

            ### Constantes del canon
            - `PESO_DEFECTO = 1`
            - `FACTOR_H9 = φ₉^(1/324)`
            """)

    # --------------------------------------------------------
    # CONSTANTES DEL CANON
    # --------------------------------------------------------
    st.markdown("---")
    with st.expander("📚 Constantes de grafos del canon"):
        try:
            constantes = constantes_grafos()
            data = [{"Constante": k, "Valor": v["valor"],
                     "Descripción": v["descripcion"]}
                    for k, v in constantes.items()]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
        except Exception:
            st.markdown(f"""
            | Constante | Valor | Descripción |
            |-----------|-------|-------------|
            | PESO_DEFECTO | 1 | Peso por defecto |
            | N_COLORES₉ | 9 | Número cromático máximo |
            | φ₉ | 16/9 | Razón áurea helicoidal |
            | Θ₉ | {THETA9}° | Círculo pleno |
            """)

    st.markdown("---")
    st.caption("🕸️ Grafos — v2.4.0 — Canon NSils")