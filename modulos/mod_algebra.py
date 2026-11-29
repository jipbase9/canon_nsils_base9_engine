"""
Módulo Álgebra Lineal Helicoidal.
Vectores, matrices, determinantes e inversas en el canon Base 9.
"""
import streamlit as st
import pandas as pd
from fractions import Fraction

from base9.algebra_lineal import (
    vector_helicoidal,
    norma_helicoidal_cuadrado,
    producto_interno_helicoidal,
    son_ortogonales,
    matriz_helicoidal,
    matriz_identidad_helicoidal,
    suma_matrices_helicoidal,
    producto_matrices_helicoidal,
    determinante_helicoidal,
    inversa_helicoidal,
    traspuesta_helicoidal,
    matriz_rotacion_helicoidal,
)
from base9.constantes import PHI9
from .utils import agregar_al_historial


# ============================================================
# HELPERS DE PARSEO (la UI parsea, el canon calcula)
# ============================================================

def _parse_vector(texto):
    """Convierte '1, 2, 3' en list[Fraction]."""
    return [Fraction(c.strip()) for c in texto.split(",") if c.strip()]


def _parse_matriz(texto):
    """Convierte '1,2;3,4' en list[list[Fraction]]."""
    filas = []
    for fila in texto.split(";"):
        fila = fila.strip()
        if fila:
            filas.append([Fraction(c.strip()) for c in fila.split(",") if c.strip()])
    return filas


def _matriz_a_df(M):
    """Convierte matriz de Fraction a DataFrame legible."""
    return pd.DataFrame([[str(v) for v in fila] for fila in M])


def _vector_a_str(v):
    """Convierte vector de Fraction a string legible."""
    return "[" + ", ".join(str(x) for x in v) + "]"


# ============================================================
# RENDER
# ============================================================

def render(tema_actual):
    st.markdown("## 📈 Álgebra Lineal Helicoidal")
    st.markdown("Vectores, matrices, determinantes e inversas en Base 9.")

    tipo = st.selectbox(
        "Selecciona una operación",
        [
            "🔹 Vector helicoidal",
            "📏 Norma al cuadrado",
            "🤝 Producto interno",
            "⊥ Ortogonalidad",
            "➕ Suma de matrices",
            "✖️ Producto de matrices",
            "🔢 Determinante",
            "🔄 Inversa",
            "↔️ Traspuesta",
            "🌀 Matriz de rotación",
        ],
        key="alg_tipo",
    )

    st.markdown("---")

    # --------------------------------------------------------
    # 1. VECTOR HELICOIDAL
    # --------------------------------------------------------
    if tipo == "🔹 Vector helicoidal":
        st.markdown("### 🔹 Vector Helicoidal")
        st.caption("Componentes separadas por coma. Formato Fraction: `1/2`, `3`, `-5/4`")

        texto = st.text_input("Componentes", "1, 2, 3", key="alg_vec")
        try:
            v = vector_helicoidal(_parse_vector(texto))
            st.success(f"**Vector:** {_vector_a_str(v)}")
            st.markdown("**Componentes (exactos):**")
            data = [{"índice": i, "valor": str(x)} for i, x in enumerate(v)]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
            agregar_al_historial("Álgebra", "Vector", _vector_a_str(v))
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 2. NORMA AL CUADRADO
    # --------------------------------------------------------
    elif tipo == "📏 Norma al cuadrado":
        st.markdown("### 📏 Norma Helicoidal al Cuadrado")
        st.markdown(r"$\|v\|_9^2 = (\sum v_i^2) \cdot \phi_9^{2k}$")
        st.caption("El canon reformula las raíces como cuadrados.")

        col1, col2 = st.columns([3, 1])
        with col1:
            texto = st.text_input("Componentes", "1, 2, 3", key="alg_norma_v")
        with col2:
            k = st.number_input("k", value=1, step=1, key="alg_norma_k")

        try:
            v = _parse_vector(texto)
            r = norma_helicoidal_cuadrado(v, k)
            col1, col2 = st.columns(2)
            with col1:
                st.metric("‖v‖₉²", str(r))
            with col2:
                st.metric("Decimal aprox.", f"{float(r):.6f}")
            agregar_al_historial("Álgebra", "Norma²", str(r))
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre la norma helicoidal"):
            st.markdown(r"""
            En el canon, la norma se expresa **siempre al cuadrado**:

            $$\|v\|_9^2 = \left(\sum_{i=1}^{n} v_i^2\right) \cdot \phi_9^{2k}$$

            No se calcula la raíz cuadrada: se mantiene el cuadrado
            exacto como `Fraction`.
            """)

    # --------------------------------------------------------
    # 3. PRODUCTO INTERNO
    # --------------------------------------------------------
    elif tipo == "🤝 Producto interno":
        st.markdown("### 🤝 Producto Interno Helicoidal")
        st.markdown(r"$\langle u, v \rangle_9 = (\sum u_i v_i) \cdot \phi_9^k$")

        col1, col2 = st.columns(2)
        with col1:
            texto_u = st.text_input("Vector u", "1, 2, 3", key="alg_pi_u")
        with col2:
            texto_v = st.text_input("Vector v", "4, 5, 6", key="alg_pi_v")
        k = st.number_input("k", value=1, step=1, key="alg_pi_k")

        try:
            u = _parse_vector(texto_u)
            v = _parse_vector(texto_v)
            r = producto_interno_helicoidal(u, v, k)
            col1, col2 = st.columns(2)
            with col1:
                st.metric("⟨u, v⟩₉", str(r))
            with col2:
                st.metric("Decimal", f"{float(r):.6f}")
            agregar_al_historial("Álgebra", "Producto interno", str(r))
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 4. ORTOGONALIDAD
    # --------------------------------------------------------
    elif tipo == "⊥ Ortogonalidad":
        st.markdown("### ⊥ Ortogonalidad")
        st.caption("⟨u, v⟩₉ = 0 → ortogonales")

        col1, col2 = st.columns(2)
        with col1:
            texto_u = st.text_input("Vector u", "1, 0", key="alg_ort_u")
        with col2:
            texto_v = st.text_input("Vector v", "0, 1", key="alg_ort_v")

        try:
            u = _parse_vector(texto_u)
            v = _parse_vector(texto_v)
            r = son_ortogonales(u, v)
            if r:
                st.success("✅ Los vectores SON ortogonales")
            else:
                st.warning("❌ Los vectores NO son ortogonales")
            agregar_al_historial("Álgebra", "Ortogonalidad", str(r))
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 5. SUMA DE MATRICES
    # --------------------------------------------------------
    elif tipo == "➕ Suma de matrices":
        st.markdown("### ➕ Suma de Matrices")
        st.caption("Formato: filas separadas por `;`, elementos por `,`")

        col1, col2 = st.columns(2)
        with col1:
            texto_a = st.text_input("Matriz A", "1,2;3,4", key="alg_sum_a")
        with col2:
            texto_b = st.text_input("Matriz B", "5,6;7,8", key="alg_sum_b")

        try:
            A = _parse_matriz(texto_a)
            B = _parse_matriz(texto_b)
            C = suma_matrices_helicoidal(A, B)
            st.markdown("**Resultado A + B:**")
            st.dataframe(_matriz_a_df(C), use_container_width=True, hide_index=True)
            agregar_al_historial("Álgebra", "Suma", str(C))
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 6. PRODUCTO DE MATRICES
    # --------------------------------------------------------
    elif tipo == "✖️ Producto de matrices":
        st.markdown("### ✖️ Producto de Matrices")
        st.markdown(r"$A \otimes_9 B = (A \cdot B) \cdot \phi_9^k$")

        col1, col2, col3 = st.columns([2, 2, 1])
        with col1:
            texto_a = st.text_input("Matriz A", "1,2;3,4", key="alg_prod_a")
        with col2:
            texto_b = st.text_input("Matriz B", "5,6;7,8", key="alg_prod_b")
        with col3:
            k = st.number_input("k", value=0, step=1, key="alg_prod_k")

        try:
            A = _parse_matriz(texto_a)
            B = _parse_matriz(texto_b)
            C = producto_matrices_helicoidal(A, B, k)
            st.markdown("**Resultado A ⊗₉ B:**")
            st.dataframe(_matriz_a_df(C), use_container_width=True, hide_index=True)
            agregar_al_historial("Álgebra", "Producto", str(C))
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 7. DETERMINANTE
    # --------------------------------------------------------
    elif tipo == "🔢 Determinante":
        st.markdown("### 🔢 Determinante Helicoidal")
        st.caption("Soporta matrices 1×1, 2×2 y 3×3")

        texto = st.text_input("Matriz", "1,2;3,4", key="alg_det")
        try:
            A = _parse_matriz(texto)
            det = determinante_helicoidal(A)
            col1, col2 = st.columns(2)
            with col1:
                st.metric("det(A)", str(det))
            with col2:
                st.metric("Decimal", f"{float(det):.6f}")
            agregar_al_historial("Álgebra", "Determinante", str(det))
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre el determinante"):
            st.markdown(r"""
            El determinante se calcula **manualmente** en el canon
            (sin `numpy`), soportando órdenes 1, 2 y 3:

            **2×2:**
            $$\det\begin{pmatrix} a & b \\ c & d \end{pmatrix} = ad - bc$$

            **3×3:** regla de Sarrus.
            """)

    # --------------------------------------------------------
    # 8. INVERSA
    # --------------------------------------------------------
    elif tipo == "🔄 Inversa":
        st.markdown("### 🔄 Inversa Helicoidal")
        st.caption("Soporta matrices 2×2 y 3×3")

        texto = st.text_input("Matriz", "1,2;3,4", key="alg_inv")
        try:
            A = _parse_matriz(texto)
            A_inv = inversa_helicoidal(A)
            st.markdown("**Matriz inversa:**")
            st.dataframe(_matriz_a_df(A_inv), use_container_width=True, hide_index=True)

            # Verificación: A · A⁻¹ = I
            I = producto_matrices_helicoidal(A, A_inv, 0)
            st.markdown("**Verificación A · A⁻¹ = I:**")
            st.dataframe(_matriz_a_df(I), use_container_width=True, hide_index=True)

            agregar_al_historial("Álgebra", "Inversa", str(A_inv))
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 9. TRASPUESTA
    # --------------------------------------------------------
    elif tipo == "↔️ Traspuesta":
        st.markdown("### ↔️ Traspuesta Helicoidal")

        texto = st.text_input("Matriz", "1,2,3;4,5,6", key="alg_t")
        try:
            A = _parse_matriz(texto)
            T = traspuesta_helicoidal(A)
            st.markdown("**Matriz original:**")
            st.dataframe(_matriz_a_df(A), use_container_width=True, hide_index=True)
            st.markdown("**Matriz traspuesta:**")
            st.dataframe(_matriz_a_df(T), use_container_width=True, hide_index=True)
            agregar_al_historial("Álgebra", "Traspuesta", str(T))
        except Exception as e:
            st.error(f"❌ Error: {e}")

    # --------------------------------------------------------
    # 10. ROTACIÓN
    # --------------------------------------------------------
    else:
        st.markdown("### 🌀 Matriz de Rotación Helicoidal")
        st.markdown(r"$R_9(\theta) = \begin{pmatrix} \cos_9\theta & -\sin_9\theta \cdot \frac{9}{8} \\ \sin_9\theta & \cos_9\theta \end{pmatrix} \cdot \phi_9^k$")

        theta = st.number_input("θ (°) — múltiplo de 36", value=36, step=36, key="alg_rot_theta")
        try:
            R = matriz_rotacion_helicoidal(theta)
            st.markdown("**Matriz de rotación:**")
            st.dataframe(_matriz_a_df(R), use_container_width=True, hide_index=True)

            det = determinante_helicoidal(R)
            st.metric("det(R)", str(det))
            agregar_al_historial("Álgebra", "Rotación", f"θ={theta}°")
        except Exception as e:
            st.error(f"❌ Error: {e}")

        with st.expander("ℹ️ Sobre rotaciones"):
            st.markdown(r"""
            La rotación helicoidal incluye el factor $-\sin_9\theta \cdot \frac{9}{8}$
            que refleja la distorsión angular del canon.
            """)

    st.markdown("---")
    st.caption("📈 Álgebra Lineal — v2.3.0 — Canon NSils")