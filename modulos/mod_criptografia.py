"""
Módulo Criptografía Helicoidal Base 9.
Dos pestañas: Canon (Fraction) y Euclidiano (compatibilidad).
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from base9.criptografia import (
    # Constantes
    MODULO_9, RAIZ_MAX_9, E_PUBLICO_9, ALFABETO_9,
    DESPLAZAMIENTOS_ANGULARES, MATRIZ_VIGENERE_9,
    # Canon — RSA₉
    primos_canon_hasta,
    generar_claves_rsa_9, cifrar_rsa_9, descifrar_rsa_9,
    texto_a_entero_9, entero_a_texto_9,
    cifrar_texto_rsa_9, descifrar_texto_rsa_9,
    # Canon — César
    cifrado_cesar_9, descifrar_cesar_9, cifrado_cesar_angular,
    # Canon — Vigenère
    cifrado_vigenere_9, descifrar_vigenere_9,
    # Canon — Hash
    hash_phi9, hash_phi9_verbose, hash_raiz_digital_9,
    # Canon — Curva
    suma_puntos_f9, multiplicacion_escalar_f9, puntos_curva_f9,
    # Canon — DH
    diffie_hellman_9, cifrar_con_clave_dh_9, descifrar_con_clave_dh_9,
    # Euclidiano
    generar_claves_rsa, cifrar_rsa, descifrar_rsa,
    diffie_hellman,
    hash_sha256, hash_sha512, hash_md5,
    cifrado_cesar, descifrar_cesar,
    cifrado_xor,
    cifrado_vigenere, descifrar_vigenere,
    suma_puntos_curva_eliptica, multiplicacion_escalar_curva,
    # Constantes
    constantes_criptografia,
)
from .utils import agregar_al_historial


def _color_texto(tema):
    return '#e0e0e0' if tema == "Oscuro" else '#1a1a2e'


def render(tema_actual):
    st.markdown("## 🔐 Criptografía Helicoidal Base 9")
    st.markdown(
        "Criptografía del canon (**Fraction puro**) y compatibilidad "
        "euclidiana (**[NO canon]**) en pestañas separadas."
    )

    color_texto = _color_texto(tema_actual)

    tab_canon, tab_euclideo, tab_constantes = st.tabs([
        "🔵 Canon (Fraction)",
        "⚪ Euclidiano [NO canon]",
        "📚 Constantes",
    ])

    # ============================================================
    # PESTAÑA CANON
    # ============================================================
    with tab_canon:
        _render_canon(tema_actual, color_texto)

    # ============================================================
    # PESTAÑA EUCLIDIANO
    # ============================================================
    with tab_euclideo:
        _render_euclideo(tema_actual, color_texto)

    # ============================================================
    # PESTAÑA CONSTANTES
    # ============================================================
    with tab_constantes:
        st.markdown("### 📚 Constantes de criptografía del canon")
        constantes = constantes_criptografia()
        data = [{"Constante": k, "Valor": v["valor"],
                 "Descripción": v["descripcion"]}
                for k, v in constantes.items()]
        st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

        st.markdown("---")
        st.markdown("### 🔢 Matriz Vigenère 9×9")
        st.dataframe(
            pd.DataFrame(MATRIZ_VIGENERE_9,
                         columns=list(ALFABETO_9),
                         index=list(ALFABETO_9)),
            use_container_width=True,
        )


# ============================================================
# RENDER CANON
# ============================================================

def _render_canon(tema_actual, color_texto):
    tipo = st.selectbox(
        "Operación del canon",
        [
            "🔑 RSA₉ — Generar claves",
            "🔒 RSA₉ — Cifrar entero",
            "🔓 RSA₉ — Descifrar entero",
            "📝 RSA₉ — Cifrar texto (A-I)",
            "🏛️ César helicoidal (mod 9)",
            "🏛️ César helicoidal (angular)",
            "🎼 Vigenère helicoidal (mod 9)",
            "🔢 Hash φ₉",
            "🔢 Hash raíz digital (mod 8)",
            "🤝 Diffie-Hellman 9 (DH₉)",
            "🌐 Curva elíptica en F₉",
        ],
        key="crip_canon_tipo",
    )

    st.markdown("---")

    # ---------- RSA₉: generar claves ----------
    if tipo == "🔑 RSA₉ — Generar claves":
        st.markdown("### 🔑 RSA₉ — Generar claves")
        st.markdown(
            "**Primos del canon:** $p \\equiv \\pm 1 \\pmod 9$ · "
            f"**$e_9$ = {E_PUBLICO_9}** · **$\\phi_9(n)$ = Fraction exacto**"
        )

        c1, c2 = st.columns(2)
        with c1:
            p = st.number_input("Primo p del canon", value=19, step=1, key="rsa9_p")
        with c2:
            q = st.number_input("Primo q del canon", value=37, step=1, key="rsa9_q")

        try:
            pub, priv, phi = generar_claves_rsa_9(int(p), int(q))
            n, e = pub
            _, d = priv
            c1, c2, c3 = st.columns(3)
            with c1: st.metric("n", str(n))
            with c2: st.metric("φ(n)", str(phi))
            with c3: st.metric("e₉", str(e))

            data = [
                {"Clave": "Pública", "Valor": f"({n}, {e})"},
                {"Clave": "Privada", "Valor": f"({n}, {d})"},
                {"Clave": "p", "Valor": str(p)},
                {"Clave": "q", "Valor": str(q)},
                {"Clave": "φ(n)", "Valor": str(phi)},
                {"Clave": "(e·d) mod φ", "Valor": str((int(e) * int(d)) % int(phi))},
            ]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
            st.success("✅ e·d ≡ 1 (mod φ(n))")
            agregar_al_historial("Cripto", "RSA₉ claves", f"n={n}")
        except Exception as ex:
            st.error(f"❌ {ex}")

        with st.expander("ℹ️ Primos del canon hasta 200"):
            st.code(str(primos_canon_hasta(200)))

    # ---------- RSA₉: cifrar entero ----------
    elif tipo == "🔒 RSA₉ — Cifrar entero":
        st.markdown("### 🔒 RSA₉ — Cifrar entero")

        c1, c2 = st.columns(2)
        with c1:
            p = st.number_input("p", value=19, step=1, key="rsa9c_p")
            q = st.number_input("q", value=37, step=1, key="rsa9c_q")
        with c2:
            m = st.number_input("Mensaje m (0 ≤ m < n)", value=5, step=1, key="rsa9c_m")

        try:
            pub, priv, phi = generar_claves_rsa_9(int(p), int(q))
            n, e = pub
            if m >= int(n):
                st.warning(f"⚠️ m debe ser < n = {n}")
            c = cifrar_rsa_9(int(m), pub)
            st.metric("c = m^e mod n", c)
            st.success(f"✅ {m} → {c}")
            agregar_al_historial("Cripto", "RSA₉ cifrar", f"{m} → {c}")
        except Exception as ex:
            st.error(f"❌ {ex}")

    # ---------- RSA₉: descifrar entero ----------
    elif tipo == "🔓 RSA₉ — Descifrar entero":
        st.markdown("### 🔓 RSA₉ — Descifrar entero")

        c1, c2 = st.columns(2)
        with c1:
            p = st.number_input("p", value=19, step=1, key="rsa9d_p")
            q = st.number_input("q", value=37, step=1, key="rsa9d_q")
        with c2:
            c = st.number_input("Cifrado c", value=100, step=1, key="rsa9d_c")

        try:
            pub, priv, phi = generar_claves_rsa_9(int(p), int(q))
            n, d = priv
            m = descifrar_rsa_9(int(c), priv)
            st.metric("m = c^d mod n", m)
            st.success(f"✅ {c} → {m}")
            agregar_al_historial("Cripto", "RSA₉ descifrar", f"{c} → {m}")
        except Exception as ex:
            st.error(f"❌ {ex}")

    # ---------- RSA₉: cifrar texto ----------
    elif tipo == "📝 RSA₉ — Cifrar texto (A-I)":
        st.markdown("### 📝 RSA₉ — Cifrar texto (A-I)")

        c1, c2 = st.columns(2)
        with c1:
            p = st.number_input("p", value=19, step=1, key="rsa9t_p")
            q = st.number_input("q", value=37, step=1, key="rsa9t_q")
        with c2:
            texto = st.text_input("Texto (A-I)", "ABC", key="rsa9t_msg")

        try:
            pub, priv, phi = generar_claves_rsa_9(int(p), int(q))
            cifrados = cifrar_texto_rsa_9(texto, pub)
            descifrado = descifrar_texto_rsa_9(cifrados, priv)
            c1, c2, c3 = st.columns(3)
            with c1: st.metric("Original", texto.upper())
            with c2: st.metric("Cifrados", str(cifrados))
            with c3: st.metric("Descifrado", descifrado)
            st.success(f"✅ Verificación: {descifrado == texto.upper()}")
            agregar_al_historial("Cripto", "RSA₉ texto", f"'{texto}'")
        except Exception as ex:
            st.error(f"❌ {ex}")

    # ---------- César 9 ----------
    elif tipo == "🏛️ César helicoidal (mod 9)":
        st.markdown("### 🏛️ César helicoidal (mod 9)")
        st.markdown(f"**Alfabeto:** `{ALFABETO_9}` · **Módulo:** 9")

        c1, c2 = st.columns(2)
        with c1:
            mensaje = st.text_input("Mensaje (A-I)", "ABCDEFGHI", key="c9_msg")
        with c2:
            k = st.slider("Desplazamiento k", 0, 8, 3, key="c9_k")

        try:
            cifrado = cifrado_cesar_9(mensaje, k)
            descifrado = descifrar_cesar_9(cifrado, k)
            c1, c2, c3 = st.columns(3)
            with c1: st.metric("Original", mensaje.upper())
            with c2: st.metric("Cifrado", cifrado)
            with c3: st.metric("Descifrado", descifrado)
            st.success(f"✅ {descifrado == mensaje.upper()}")

            data = [{"Original": c, "Índice": i,
                     "Cifrado": ALFABETO_9[(i + k) % 9]}
                    for i, c in enumerate(ALFABETO_9)]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
            agregar_al_historial("Cripto", "César 9", f"k={k}")
        except Exception as ex:
            st.error(f"❌ {ex}")

    # ---------- César angular ----------
    elif tipo == "🏛️ César helicoidal (angular)":
        st.markdown("### 🏛️ César helicoidal (angular)")
        st.markdown(
            f"**Desplazamiento en grados del canon:** "
            f"`{DESPLAZAMIENTOS_ANGULARES}`"
        )

        c1, c2 = st.columns(2)
        with c1:
            mensaje = st.text_input("Mensaje (A-I)", "ABCDEFGHI", key="cang_msg")
        with c2:
            angulo = st.selectbox("Ángulo", DESPLAZAMIENTOS_ANGULARES, index=3,
                                  key="cang_ang")

        try:
            cifrado = cifrado_cesar_angular(mensaje, angulo)
            k = angulo // 36
            descifrado = descifrar_cesar_9(cifrado, k)
            c1, c2, c3 = st.columns(3)
            with c1: st.metric("Original", mensaje.upper())
            with c2: st.metric("Cifrado", cifrado)
            with c3: st.metric("Descifrado", descifrado)
            st.caption(f"Ángulo {angulo}° = k = {k} (u₉ = 36°)")
            agregar_al_historial("Cripto", "César angular", f"ang={angulo}°")
        except Exception as ex:
            st.error(f"❌ {ex}")

    # ---------- Vigenère 9 ----------
    elif tipo == "🎼 Vigenère helicoidal (mod 9)":
        st.markdown("### 🎼 Vigenère helicoidal (mod 9)")
        st.markdown(f"**Alfabeto:** `{ALFABETO_9}`")

        c1, c2 = st.columns(2)
        with c1:
            mensaje = st.text_input("Mensaje (A-I)", "ABCDEFGHI", key="v9_msg")
        with c2:
            clave = st.text_input("Clave (A-I)", "BDF", key="v9_key")

        try:
            cifrado = cifrado_vigenere_9(mensaje, clave)
            descifrado = descifrar_vigenere_9(cifrado, clave)
            c1, c2, c3 = st.columns(3)
            with c1: st.metric("Original", mensaje.upper())
            with c2: st.metric("Cifrado", cifrado)
            with c3: st.metric("Descifrado", descifrado)
            st.success(f"✅ {descifrado == mensaje.upper()}")
            agregar_al_historial("Cripto", "Vigenère 9", f"clave={clave}")
        except Exception as ex:
            st.error(f"❌ {ex}")

    # ---------- Hash φ₉ ----------
    elif tipo == "🔢 Hash φ₉":
        st.markdown("### 🔢 Hash φ₉")
        st.markdown(
            "**Fórmula:** $h_9(m) = \\left(\\sum_{c} \\text{ord}(c) \\cdot \\varphi_9\\right) \\bmod \\pi_9 \\cdot 9$"
        )

        mensaje = st.text_area("Mensaje", "Motor Base 9", key="hphi_msg")

        try:
            info = hash_phi9_verbose(mensaje)
            c1, c2, c3 = st.columns(3)
            with c1: st.metric("Hash h₉", info["hash"])
            with c2: st.metric("Σ ord(c) · φ₉", str(info["suma"]))
            with c3: st.metric("mod (π₉ · 9)", str(info["mod"]))
            agregar_al_historial("Cripto", "Hash φ₉", f"h={info['hash']}")
        except Exception as ex:
            st.error(f"❌ {ex}")

    # ---------- Hash raíz digital ----------
    elif tipo == "🔢 Hash raíz digital (mod 8)":
        st.markdown("### 🔢 Hash raíz digital")
        st.markdown("**Fórmula:** $h_9(m) = \\text{rd}_9(\\sum \\text{ord}(c)) = \\sum \\text{ord}(c) \\bmod 8$")

        mensaje = st.text_area("Mensaje", "ABCDEFGHI", key="hrd_msg")

        try:
            h = hash_raiz_digital_9(mensaje)
            suma = sum(mensaje.encode()) if mensaje else 0
            c1, c2, c3 = st.columns(3)
            with c1: st.metric("Hash rd₉", h)
            with c2: st.metric("Suma ASCII", suma)
            with c3: st.metric("Suma mod 8", suma % 8)
            agregar_al_historial("Cripto", "Hash rd₉", f"h={h}")
        except Exception as ex:
            st.error(f"❌ {ex}")

    # ---------- DH₉ ----------
    elif tipo == "🤝 Diffie-Hellman 9 (DH₉)":
        st.markdown("### 🤝 Diffie-Hellman 9 (DH₉)")
        st.markdown(
            "**Base por defecto:** $g_9 = 9$ · "
            "**Módulo por defecto:** $p_9 = 3^9 = 19683$"
        )

        c1, c2 = st.columns(2)
        with c1:
            a = st.number_input("Clave privada Alice", value=7, step=1, key="dh9_a")
            g9 = st.number_input("g₉", value=9, step=1, key="dh9_g")
        with c2:
            b = st.number_input("Clave privada Bob", value=11, step=1, key="dh9_b")
            p9 = st.number_input("p₉", value=3**9, step=1, key="dh9_p")

        try:
            res = diffie_hellman_9(int(a), int(b), int(g9), int(p9))
            data = [
                {"Paso": "g₉, p₉", "Valor": f"{res['g9']}, {res['p9']}"},
                {"Paso": "A = g^a mod p", "Valor": str(res["A"])},
                {"Paso": "B = g^b mod p", "Valor": str(res["B"])},
                {"Paso": "K compartida", "Valor": str(res["K"])},
            ]
            st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
            st.success(f"✅ Clave compartida K = {res['K']}")

            st.markdown("**Cifrar un entero con K:**")
            c1, c2 = st.columns(2)
            with c1:
                msg_int = st.number_input("Entero a cifrar", value=12345, step=1, key="dh9_msg")
            with c2:
                p9_c = int(res["p9"])
                cif = cifrar_con_clave_dh_9(int(msg_int), res["K"], p9_c)
                desc = descifrar_con_clave_dh_9(cif, res["K"], p9_c)
                st.metric("Cifrado", cif)
                st.metric("Descifrado", desc)
            agregar_al_historial("Cripto", "DH₉", f"K={res['K']}")
        except Exception as ex:
            st.error(f"❌ {ex}")

    # ---------- Curva en F₉ ----------
    elif tipo == "🌐 Curva elíptica en F₉":
        st.markdown("### 🌐 Curva elíptica en $\\mathbb{F}_9$")
        st.markdown("**Curva:** $y^2 = x^3 + ax + b \\pmod 9$")

        c1, c2, c3 = st.columns(3)
        with c1:
            a = st.number_input("a", value=1, step=1, key="f9_a")
            b = st.number_input("b", value=1, step=1, key="f9_b")
        with c2:
            Px = st.number_input("P → x", value=0, step=1, key="f9_px")
            Py = st.number_input("P → y", value=1, step=1, key="f9_py")
        with c3:
            k = st.number_input("Escalar k", value=2, step=1, key="f9_k")

        try:
            puntos = puntos_curva_f9(int(a), int(b))
            P = (int(Px), int(Py))

            # Verificar P
            if P not in puntos:
                st.warning(f"⚠️ P={P} no está en la curva. Puntos: {puntos[:10]}...")

            kP = multiplicacion_escalar_f9(int(k), P, int(a), int(b))

            c1, c2, c3 = st.columns(3)
            with c1: st.metric("Puntos en la curva", len(puntos))
            with c2: st.metric("P", str(P))
            with c3: st.metric(f"{k}·P", str(kP) if kP else "∞")

            # Visualización
            if puntos:
                xs = [p[0] for p in puntos]
                ys = [p[1] for p in puntos]
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=xs, y=ys, mode='markers',
                    marker=dict(size=14, color='#4ecdc4'),
                    name='Puntos de la curva'
                ))
                if P in puntos:
                    fig.add_trace(go.Scatter(
                        x=[P[0]], y=[P[1]], mode='markers+text',
                        marker=dict(size=20, color='#ffd700'),
                        text=['P'], textposition='top center', name='P'
                    ))
                if kP:
                    fig.add_trace(go.Scatter(
                        x=[kP[0]], y=[kP[1]], mode='markers+text',
                        marker=dict(size=20, color='#ff6b6b'),
                        text=[f'{k}P'], textposition='top center', name=f'{k}P'
                    ))
                fig.update_layout(
                    title=f"y² = x³ + {a}x + {b} (mod 9)",
                    xaxis_title="x", yaxis_title="y",
                    height=450,
                    yaxis=dict(scaleanchor="x", scaleratio=1),
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color=color_texto),
                )
                st.plotly_chart(fig, use_container_width=True)
            agregar_al_historial("Cripto", "Curva F₉", f"{k}P")
        except Exception as ex:
            st.error(f"❌ {ex}")


# ============================================================
# RENDER EUCLIDIANO
# ============================================================

def _render_euclideo(tema_actual, color_texto):
    st.warning(
        "⚠️ **Bloque euclidiano [NO canon]** — Compatibilidad con "
        "estándares universales. Usa mod 26, hashes SHA/MD5, "
        "curvas elípticas mod p (euclidianas)."
    )

    tipo = st.selectbox(
        "Operación euclidiana",
        [
            "🔑 RSA clásico",
            "🤝 Diffie-Hellman clásico",
            "📝 Hash SHA-256 / SHA-512 / MD5",
            "🏛️ César (mod 26)",
            "⊕ XOR",
            "🎼 Vigenère (mod 26)",
            "🌐 Curva elíptica mod p",
        ],
        key="crip_eu_tipo",
    )

    st.markdown("---")

    if tipo == "🔑 RSA clásico":
        c1, c2 = st.columns(2)
        with c1:
            p = st.number_input("p", value=61, step=1, key="rsae_p")
            q = st.number_input("q", value=53, step=1, key="rsae_q")
        with c2:
            m = st.number_input("m", value=65, step=1, key="rsae_m")
        try:
            pub, priv = generar_claves_rsa(int(p), int(q))
            n, e = pub
            _, d = priv
            c = cifrar_rsa(int(m), pub)
            m2 = descifrar_rsa(c, priv)
            c1, c2, c3 = st.columns(3)
            with c1: st.metric("n", n)
            with c2: st.metric("c", c)
            with c3: st.metric("m descifrado", m2)
            st.success(f"✅ {m} → {c} → {m2}")
        except Exception as ex:
            st.error(f"❌ {ex}")

    elif tipo == "🤝 Diffie-Hellman clásico":
        c1, c2 = st.columns(2)
        with c1:
            p = st.number_input("p", value=97, step=1, key="dhe_p")
            g = st.number_input("g", value=5, step=1, key="dhe_g")
        with c2:
            a = st.number_input("a", value=7, step=1, key="dhe_a")
            b = st.number_input("b", value=11, step=1, key="dhe_b")
        try:
            K = diffie_hellman(int(p), int(g), int(a), int(b))
            st.metric("K", K)
        except Exception as ex:
            st.error(f"❌ {ex}")

    elif tipo == "📝 Hash SHA-256 / SHA-512 / MD5":
        mensaje = st.text_area("Mensaje", "Motor Base 9", key="he_msg")
        try:
            c1, c2, c3 = st.columns(3)
            with c1: st.code(f"SHA-256:\n{hash_sha256(mensaje)}")
            with c2: st.code(f"SHA-512:\n{hash_sha512(mensaje)}")
            with c3: st.code(f"MD5:\n{hash_md5(mensaje)}")
            st.warning("⚠️ MD5 está obsoleto (colisiones conocidas).")
        except Exception as ex:
            st.error(f"❌ {ex}")

    elif tipo == "🏛️ César (mod 26)":
        c1, c2 = st.columns(2)
        with c1: msg = st.text_input("Mensaje", "HOLA MUNDO", key="ce_msg")
        with c2: k = st.slider("k", 1, 25, 3, key="ce_k")
        try:
            cif = cifrado_cesar(msg, k)
            des = descifrar_cesar(cif, k)
            c1, c2, c3 = st.columns(3)
            with c1: st.metric("Original", msg)
            with c2: st.metric("Cifrado", cif)
            with c3: st.metric("Descifrado", des)
        except Exception as ex:
            st.error(f"❌ {ex}")

    elif tipo == "⊕ XOR":
        c1, c2 = st.columns(2)
        with c1: msg = st.text_input("Mensaje", "HOLA", key="xe_msg")
        with c2: key = st.text_input("Clave", "KEY", key="xe_key")
        try:
            cif = cifrado_xor(msg, key)
            des = cifrado_xor(cif, key).decode(errors='ignore')
            c1, c2, c3 = st.columns(3)
            with c1: st.metric("Original", msg)
            with c2: st.metric("Cifrado (hex)", cif.hex())
            with c3: st.metric("Descifrado", des)
        except Exception as ex:
            st.error(f"❌ {ex}")

    elif tipo == "🎼 Vigenère (mod 26)":
        c1, c2 = st.columns(2)
        with c1: msg = st.text_input("Mensaje", "HELLO WORLD", key="ve_msg")
        with c2: key = st.text_input("Clave", "KEY", key="ve_key")
        try:
            cif = cifrado_vigenere(msg, key)
            des = descifrar_vigenere(cif, key)
            c1, c2, c3 = st.columns(3)
            with c1: st.metric("Original", msg)
            with c2: st.metric("Cifrado", cif)
            with c3: st.metric("Descifrado", des)
        except Exception as ex:
            st.error(f"❌ {ex}")

    else:  # Curva elíptica mod p
        c1, c2, c3 = st.columns(3)
        with c1:
            a = st.number_input("a", value=2, step=1, key="ece_a")
            b = st.number_input("b", value=1, step=1, key="ece_b")
            p = st.number_input("p", value=17, step=1, key="ece_p")
        with c2:
            Px = st.number_input("Px", value=5, step=1, key="ece_px")
            Py = st.number_input("Py", value=1, step=1, key="ece_py")
        with c3:
            k = st.number_input("k", value=2, step=1, key="ece_k")
        try:
            P = (int(Px), int(Py))
            kP = multiplicacion_escalar_curva(int(k), P, int(a), int(b), int(p))
            c1, c2 = st.columns(2)
            with c1: st.metric("P", str(P))
            with c2: st.metric(f"{k}·P", str(kP) if kP else "∞")
        except Exception as ex:
            st.error(f"❌ {ex}")


__all__ = ["render"]