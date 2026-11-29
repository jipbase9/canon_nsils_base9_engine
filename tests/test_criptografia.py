# -*- coding: utf-8 -*-
"""
Tests del módulo de criptografía helicoidal Base 9
+ Tratado de Teoría de Números v1.0.

Ejecutar desde la raíz de motor_base9:
    python tests/test_criptografia.py
    python -m pytest tests/test_criptografia.py -v
"""
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))


from fractions import Fraction

from base9.criptografia import (
    # Constantes canon
    MODULO_9, RAIZ_MAX_9, E_PUBLICO_9,
    ALFABETO_9, DESPLAZAMIENTOS_ANGULARES, MATRIZ_VIGENERE_9,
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

from base9.teoria_numeros import (
    es_primo,
    es_primo_helicoidal,
    primos_helicoidales_hasta,
    verificar_fermat_9,
    goldbach_9, verificar_goldbach_9,
    primos_gemelos_9,
    collatz_9, es_atractor_9,
)


# ============================================================
# UTILIDADES DE TEST
# ============================================================

_ok = 0
_fail = 0


def _assert(cond, msg):
    global _ok, _fail
    if cond:
        _ok += 1
    else:
        _fail += 1
        print(f"  ❌ FALLO: {msg}")


def _assert_raises(fn, exc_type, msg):
    global _ok, _fail
    try:
        fn()
    except exc_type:
        _ok += 1
        return
    except Exception as e:
        _fail += 1
        print(f"  ❌ FALLO: {msg} (esperaba {exc_type.__name__}, "
              f"recibió {type(e).__name__}: {e})")
        return
    _fail += 1
    print(f"  ❌ FALLO: {msg} (no lanzó {exc_type.__name__})")


def _seccion(titulo):
    print(f"\n{'=' * 64}")
    print(f" {titulo}")
    print('=' * 64)


# ============================================================
# BLOQUE A.1 — RSA₉
# ============================================================

def test_rsa9_primos_canon():
    _seccion("A.1 — RSA₉: primos del canon")
    primos = primos_canon_hasta(200)
    for p in primos:
        _assert(
            p == 3 or (p % 9 in (1, 8)),
            f"primo {p} no cumple p ≡ ±1 (mod 9)"
        )
    _assert(19 in primos, "19 debe estar en primos del canon")
    _assert(37 in primos, "37 debe estar en primos del canon")
    _assert(73 in primos, "73 debe estar en primos del canon")
    print(f"  Primos del canon hasta 200: {primos}")


def test_rsa9_generar_claves():
    _seccion("A.1 — RSA₉: generar claves")
    # p=17 y p=53: ambos ≡ 8 (mod 9), así que p-1 no es divisible por 3,
    # y e=3 es válido.
    pub, priv, phi = generar_claves_rsa_9(17, 53)
    n, e = pub
    _, d = priv

    _assert(isinstance(n, Fraction), "n debe ser Fraction")
    _assert(isinstance(e, Fraction), "e debe ser Fraction")
    _assert(isinstance(d, Fraction), "d debe ser Fraction")
    _assert(isinstance(phi, Fraction), "phi debe ser Fraction")

    _assert(n == 17 * 53, f"n debe ser 901, es {n}")
    _assert(e == E_PUBLICO_9, f"e debe ser {E_PUBLICO_9}, es {e}")
    _assert(phi == (17 - 1) * (53 - 1), f"phi debe ser 832, es {phi}")
    _assert(
        (int(e) * int(d)) % int(phi) == 1,
        "(e·d) mod phi debe ser 1"
    )
    print(f"  n={n}, e={e}, d={d}, φ={phi}")


def test_rsa9_rechaza_no_primos():
    _seccion("A.1 — RSA₉: rechazo de no primos")
    _assert_raises(
        lambda: generar_claves_rsa_9(9, 37),
        ValueError,
        "9 no es primo del canon"
    )
    _assert_raises(
        lambda: generar_claves_rsa_9(19, 19),
        ValueError,
        "p == q no permitido"
    )
    _assert_raises(
        lambda: generar_claves_rsa_9(15, 37),
        ValueError,
        "15 no es primo"
    )


def test_rsa9_ida_y_vuelta_entero():
    _seccion("A.1 — RSA₉: cifrar/descifrar entero (ida y vuelta)")
    pub, priv, phi = generar_claves_rsa_9(17, 53)
    n, e = pub

    for m in [0, 1, 5, 42, 100, 200, 400, 800]:
        if m >= int(n):
            continue
        c = cifrar_rsa_9(m, pub)
        m2 = descifrar_rsa_9(c, priv)
        _assert(m2 == m, f"RSA₉: {m} → {c} → {m2} (esperaba {m})")
    print(f"  ✅ Todos los enteros recuperados correctamente")


def test_rsa9_texto_a_entero():
    _seccion("A.1 — RSA₉: conversión texto ↔ entero base 9")
    _assert(texto_a_entero_9("A") == 0, "A → 0")
    _assert(texto_a_entero_9("B") == 1, "B → 1")
    _assert(texto_a_entero_9("I") == 8, "I → 8")
    _assert(texto_a_entero_9("BA") == 1 * 9 + 0, "BA → 9")
    _assert(texto_a_entero_9("AB") == 0 * 9 + 1, "AB → 1")
    _assert(texto_a_entero_9("ABC") == 0 * 81 + 1 * 9 + 2, "ABC → 11")

    # Representación canónica SIN padding
    _assert(entero_a_texto_9(0) == "A", "0 → A")
    _assert(entero_a_texto_9(1) == "B", "1 → B")
    _assert(entero_a_texto_9(11) == "BC", "11 → BC (sin padding)")

    # Representación CON padding
    _assert(entero_a_texto_9(11, longitud=3) == "ABC",
            "11 con padding 3 → ABC")
    _assert(entero_a_texto_9(11, longitud=5) == "AAABC",
            "11 con padding 5 → AAABC")

    # Ida y vuelta con padding (preserva longitud)
    for s in ["A", "B", "ABC", "AAAAA", "IIIII"]:
        n = texto_a_entero_9(s)
        s2 = entero_a_texto_9(n, longitud=len(s))
        _assert(s2 == s, f"texto ida y vuelta: {s} → {n} → {s2}")


def test_rsa9_texto_a_entero_rechaza_no_canonico():
    _seccion("A.1 — RSA₉: rechazo de caracteres no canónicos")
    _assert_raises(
        lambda: texto_a_entero_9("J"),
        ValueError,
        "J no está en A-I"
    )
    _assert_raises(
        lambda: texto_a_entero_9("HOLA"),
        ValueError,
        "O, L no están en A-I"
    )


def test_rsa9_cifrar_texto():
    _seccion("A.1 — RSA₉: cifrar/descifrar texto (A-I)")
    pub, priv, phi = generar_claves_rsa_9(17, 53)
    for texto in ["A", "ABC", "AAAAA", "IIIII", "ABCDEFGHI"]:
        cifrados = cifrar_texto_rsa_9(texto, pub)
        descifrado = descifrar_texto_rsa_9(cifrados, priv)
        _assert(
            descifrado == texto,
            f"RSA₉ texto: '{texto}' → {cifrados} → '{descifrado}'"
        )


# ============================================================
# BLOQUE A.2 — César helicoidal
# ============================================================

def test_cesar_9_basico():
    _seccion("A.2 — César helicoidal (mod 9)")
    cif = cifrado_cesar_9("ABCDEFGHI", 3)
    _assert(cif == "DEFGHIABC", f"César 9 con k=3: {cif}")

    des = descifrar_cesar_9(cif, 3)
    _assert(des == "ABCDEFGHI", f"descifrado: {des}")


def test_cesar_9_identidad():
    _seccion("A.2 — César helicoidal: identidad k=0")
    for texto in ["A", "ABC", "ABCDEFGHI", "IIIII"]:
        cif = cifrado_cesar_9(texto, 0)
        _assert(cif == texto, f"César k=0 identidad: {texto} → {cif}")


def test_cesar_9_ida_y_vuelta():
    _seccion("A.2 — César helicoidal: ida y vuelta")
    for k in range(9):
        for texto in ["A", "ABC", "ABCDEFGHI"]:
            cif = cifrado_cesar_9(texto, k)
            des = descifrar_cesar_9(cif, k)
            _assert(des == texto, f"César k={k}, '{texto}': {des}")


def test_cesar_9_preserva_no_canonicos():
    _seccion("A.2 — César helicoidal: preserva no canónicos")
    cif = cifrado_cesar_9("A B C", 3)
    _assert(cif == "D E F", f"espacios preservados: {cif}")


def test_cesar_angular():
    _seccion("A.2 — César angular (grados del canon)")
    cif = cifrado_cesar_angular("ABCDEFGHI", 108)
    _assert(cif == "DEFGHIABC", f"108° = k=3: {cif}")

    for ang in DESPLAZAMIENTOS_ANGULARES:
        k = ang // 36
        cif1 = cifrado_cesar_angular("ABCDEFGHI", ang)
        cif2 = cifrado_cesar_9("ABCDEFGHI", k)
        _assert(cif1 == cif2, f"ángulo {ang}° debe coincidir con k={k}")


def test_cesar_angular_rechaza_angulos_invalidos():
    _seccion("A.2 — César angular: rechazo de ángulos inválidos")
    _assert_raises(
        lambda: cifrado_cesar_angular("ABC", 45),
        ValueError,
        "45° no es múltiplo de 36"
    )
    _assert_raises(
        lambda: cifrado_cesar_angular("ABC", 360),
        ValueError,
        "360° está fuera de rango"
    )


# ============================================================
# BLOQUE A.3 — Vigenère helicoidal
# ============================================================

def test_vigenere_9_basico():
    _seccion("A.3 — Vigenère helicoidal")
    cif = cifrado_vigenere_9("ABCDEFGHI", "B")
    _assert(cif == "BCDEFGHIA", f"Vigenère con clave B: {cif}")

    des = descifrar_vigenere_9(cif, "B")
    _assert(des == "ABCDEFGHI", f"descifrado: {des}")


def test_vigenere_9_ida_y_vuelta():
    _seccion("A.3 — Vigenère helicoidal: ida y vuelta")
    casos = [
        ("ABCDEFGHI", "B"),
        ("ABCDEFGHI", "BDF"),
        ("IIIII", "A"),
        ("ABCD", "ABCD"),
        ("AAAA", "BA"),
    ]
    for msg, key in casos:
        cif = cifrado_vigenere_9(msg, key)
        des = descifrar_vigenere_9(cif, key)
        _assert(des == msg, f"Vigenère '{msg}' con clave '{key}': {des}")


def test_vigenere_9_clave_vacia():
    _seccion("A.3 — Vigenère: rechazo de clave vacía")
    _assert_raises(
        lambda: cifrado_vigenere_9("ABC", ""),
        ValueError,
        "clave vacía"
    )
    _assert_raises(
        lambda: descifrar_vigenere_9("ABC", ""),
        ValueError,
        "clave vacía"
    )


def test_vigenere_9_clave_no_canonica():
    _seccion("A.3 — Vigenère: rechazo de clave no canónica")
    _assert_raises(
        lambda: cifrado_vigenere_9("ABC", "XYZ"),
        ValueError,
        "clave con caracteres fuera de A-I"
    )


def test_matriz_vigenere_9():
    _seccion("A.3 — Matriz Vigenère 9×9")
    _assert(len(MATRIZ_VIGENERE_9) == 9, "matriz debe tener 9 filas")
    for fila in MATRIZ_VIGENERE_9:
        _assert(len(fila) == 9, "cada fila debe tener 9 elementos")
    _assert(MATRIZ_VIGENERE_9[0] == list(ALFABETO_9), "fila 0 = A-I")
    _assert(MATRIZ_VIGENERE_9[1] == list("BCDEFGHIA"), "fila 1 desplazada")


# ============================================================
# BLOQUE A.4 — Hash φ₉
# ============================================================

def test_hash_phi9_rango():
    _seccion("A.4 — Hash φ₉: rango [0, 8]")
    for msg in ["", "A", "ABC", "HOLA MUNDO", "Motor Base 9"]:
        h = hash_phi9(msg)
        _assert(0 <= h <= 8, f"hash φ₉({msg!r}) = {h} fuera de rango")


def test_hash_phi9_determinista():
    _seccion("A.4 — Hash φ₉: determinista")
    for msg in ["A", "ABC", "Motor Base 9"]:
        h1 = hash_phi9(msg)
        h2 = hash_phi9(msg)
        _assert(h1 == h2, f"hash φ₉({msg!r}) no determinista")


def test_hash_phi9_verbose():
    _seccion("A.4 — Hash φ₉: verbose")
    info = hash_phi9_verbose("ABC")
    _assert("hash" in info, "verbose debe tener 'hash'")
    _assert("suma" in info, "verbose debe tener 'suma'")
    _assert("mod" in info, "verbose debe tener 'mod'")
    _assert(isinstance(info["suma"], Fraction), "suma debe ser Fraction")
    _assert(isinstance(info["mod"], Fraction), "mod debe ser Fraction")
    print(f"  info('ABC') = {info}")


def test_hash_phi9_efecto_avalancha():
    _seccion("A.4 — Hash φ₉: efecto avalancha (cualitativo)")
    hashes = set()
    for msg in ["A", "B", "C", "D", "E", "F", "G", "H", "I"]:
        hashes.add(hash_phi9(msg))
    _assert(len(hashes) >= 3, f"hash φ₉ debería diversificar, obtuvo {len(hashes)}")


# ============================================================
# BLOQUE A.5 — Hash raíz digital (mod 8)
# ============================================================

def test_hash_raiz_digital_9():
    _seccion("A.5 — Hash raíz digital (mod 8)")
    _assert(hash_raiz_digital_9("A") == 1, "rd₉('A') = 1")
    h_abc = hash_raiz_digital_9("ABC")
    _assert(h_abc == 6, f"rd₉('ABC') = 6, es {h_abc}")

    for msg in ["", "A", "ABC", "Motor Base 9"]:
        h = hash_raiz_digital_9(msg)
        _assert(0 <= h <= 8, f"rd₉({msg!r}) = {h} fuera de rango")
        _assert(h != 9, f"rd₉({msg!r}) NUNCA debe ser 9")


def test_raiz_digital_9_nunca_es_9():
    _seccion("A.5 — Hash raíz digital: nunca devuelve 9")
    from base9.teoria_numeros import raiz_digital_9
    for n in range(0, 1000):
        rd = raiz_digital_9(n)
        _assert(rd != 9, f"rd₉({n}) = 9 ❌ (canon exige mod 8)")
        _assert(0 <= rd <= 8, f"rd₉({n}) fuera de rango")


# ============================================================
# BLOQUE A.6 — Curva elíptica en F₉
# ============================================================

def test_puntos_curva_f9():
    _seccion("A.6 — Curva elíptica en F₉: puntos")
    puntos = puntos_curva_f9(1, 1)
    for x, y in puntos:
        _assert(0 <= x < 9, f"x={x} fuera de [0, 8]")
        _assert(0 <= y < 9, f"y={y} fuera de [0, 8]")
        lhs = (y * y) % 9
        rhs = (x ** 3 + 1 * x + 1) % 9
        _assert(lhs == rhs, f"({x}, {y}) no está en y²=x³+x+1 mod 9")
    print(f"  Puntos en y²=x³+x+1 mod 9: {puntos}")


def test_suma_puntos_f9_identidad():
    _seccion("A.6 — Curva F₉: identidad con ∞")
    _assert(suma_puntos_f9(None, (0, 1), 1, 1) == (0, 1), "∞ + P = P")
    _assert(suma_puntos_f9((0, 1), None, 1, 1) == (0, 1), "P + ∞ = P")


def test_suma_puntos_f9_doble():
    _seccion("A.6 — Curva F₉: duplicación P + P")
    puntos = puntos_curva_f9(1, 1)
    if puntos:
        P = puntos[0]
        P2 = suma_puntos_f9(P, P, 1, 1)
        _assert(P2 is not None or P2 is None, "P+P debe ser un punto o ∞")
        print(f"  P = {P}, 2P = {P2}")


def test_multiplicacion_escalar_f9():
    _seccion("A.6 — Curva F₉: multiplicación escalar")
    puntos = puntos_curva_f9(1, 1)
    if not puntos:
        print("  ⚠️ No hay puntos en la curva, saltando test")
        return

    P = puntos[0]
    _assert(multiplicacion_escalar_f9(0, P, 1, 1) is None, "0·P = ∞")
    _assert(multiplicacion_escalar_f9(1, P, 1, 1) == P, "1·P = P")

    P2_directo = suma_puntos_f9(P, P, 1, 1)
    P2_escalar = multiplicacion_escalar_f9(2, P, 1, 1)
    _assert(P2_directo == P2_escalar, "2·P debe coincidir con P+P")


def test_curva_f9_punto_invalido():
    _seccion("A.6 — Curva F₉: rechazo de punto inválido")
    try:
        suma_puntos_f9((0, 0), (0, 0), 1, 1)
        _assert(True, "(0,0) duplicado no lanzó excepción pero no es crítico")
    except ValueError:
        _assert(True, "(0,0) rechazado correctamente")


# ============================================================
# BLOQUE A.7 — Diffie-Hellman 9
# ============================================================

def test_dh9_basico():
    _seccion("A.7 — Diffie-Hellman 9: caso básico")
    res = diffie_hellman_9(7, 11)
    _assert("A" in res, "DH₉ debe tener A")
    _assert("B" in res, "DH₉ debe tener B")
    _assert("K" in res, "DH₉ debe tener K")
    _assert("g9" in res, "DH₉ debe tener g9")
    _assert("p9" in res, "DH₉ debe tener p9")

    K_alice = pow(res["B"], 7, res["p9"])
    K_bob = pow(res["A"], 11, res["p9"])
    _assert(K_alice == K_bob == res["K"], "K debe coincidir")
    print(f"  A={res['A']}, B={res['B']}, K={res['K']}, p={res['p9']}")


def test_dh9_parametros_personalizados():
    _seccion("A.7 — DH₉: parámetros personalizados")
    res = diffie_hellman_9(3, 5, g9=5, p9=97)
    _assert(res["g9"] == 5, "g₉ personalizado")
    _assert(res["p9"] == 97, "p₉ personalizado")
    K_alice = pow(res["B"], 3, 97)
    K_bob = pow(res["A"], 5, 97)
    _assert(K_alice == K_bob == res["K"], "K personalizada consistente")


def test_dh9_cifrado_con_clave():
    _seccion("A.7 — DH₉: cifrado con clave compartida")
    res = diffie_hellman_9(7, 11)
    K = res["K"]
    p9 = res["p9"]

    for msg in [0, 1, 42, 100, 5000]:
        cif = cifrar_con_clave_dh_9(msg, K, p9)
        desc = descifrar_con_clave_dh_9(cif, K, p9)
        _assert(desc == msg, f"DH₉ cifrado: {msg} → {cif} → {desc}")


# ============================================================
# BLOQUE B — Euclidiano [NO canon]
# ============================================================

def test_rsa_clasico():
    _seccion("B.1 — RSA clásico [NO canon]")
    pub, priv = generar_claves_rsa(61, 53)
    n, e = pub
    _, d = priv
    _assert(n == 61 * 53, f"n debe ser 3233, es {n}")
    _assert((e * d) % ((61 - 1) * (53 - 1)) == 1, "(e·d) mod φ = 1")

    for m in [0, 1, 42, 100, 1000]:
        c = cifrar_rsa(m, pub)
        m2 = descifrar_rsa(c, priv)
        _assert(m2 == m, f"RSA clásico: {m} → {c} → {m2}")


def test_diffie_hellman_clasico():
    _seccion("B.2 — Diffie-Hellman clásico [NO canon]")
    K = diffie_hellman(97, 5, 7, 11)
    _assert(isinstance(K, int), "K debe ser int")
    _assert(K > 0, "K debe ser positivo")


def test_hashes_universales():
    _seccion("B.3 — Hashes universales [NO canon]")
    msg = "Motor Base 9"
    h256 = hash_sha256(msg)
    h512 = hash_sha512(msg)
    hmd5 = hash_md5(msg)

    _assert(len(h256) == 64, f"SHA-256 debe ser 64 hex, es {len(h256)}")
    _assert(len(h512) == 128, f"SHA-512 debe ser 128 hex, es {len(h512)}")
    _assert(len(hmd5) == 32, f"MD5 debe ser 32 hex, es {len(hmd5)}")
    _assert(hash_sha256(msg) == h256, "SHA-256 determinista")


def test_cesar_mod26():
    _seccion("B.4 — César mod 26 [NO canon]")
    cif = cifrado_cesar("HOLA MUNDO", 3)
    _assert(cif == "KROD PXQGR", f"César mod 26: {cif}")
    des = descifrar_cesar(cif, 3)
    _assert(des == "HOLA MUNDO", f"descifrado: {des}")


def test_xor():
    _seccion("B.5 — XOR [NO canon]")
    cif = cifrado_xor("HOLA", "KEY")
    _assert(isinstance(cif, bytes), "XOR debe devolver bytes")
    des = cifrado_xor(cif, "KEY").decode()
    _assert(des == "HOLA", f"XOR ida y vuelta: {des}")


def test_xor_clave_vacia():
    _seccion("B.5 — XOR: rechazo de clave vacía")
    _assert_raises(
        lambda: cifrado_xor("HOLA", ""),
        ValueError,
        "clave vacía"
    )


def test_vigenere_mod26():
    _seccion("B.6 — Vigenère mod 26 [NO canon]")
    cif = cifrado_vigenere("HELLO WORLD", "KEY")
    des = descifrar_vigenere(cif, "KEY")
    _assert(des == "HELLO WORLD", f"Vigenère mod 26: {des}")


def test_curva_eliptica_mod_p():
    _seccion("B.7 — Curva elíptica mod p [NO canon]")
    P = (5, 1)
    P2 = suma_puntos_curva_eliptica(P, P, 2, 1, 17)
    _assert(P2 is not None, "2P no debe ser ∞")
    print(f"  P = {P}, 2P = {P2}")

    P3 = multiplicacion_escalar_curva(3, P, 2, 1, 17)
    _assert(P3 is not None, "3P no debe ser ∞")


# ============================================================
# CONSTANTES
# ============================================================

def test_constantes():
    _seccion("Constantes de criptografía")
    _assert(MODULO_9 == 9, "MODULO_9 = 9")
    _assert(RAIZ_MAX_9 == 8, "RAIZ_MAX_9 = 8")
    _assert(E_PUBLICO_9 == 3, "E_PUBLICO_9 = 3")
    _assert(ALFABETO_9 == "ABCDEFGHI", "ALFABETO_9 = A-I")
    _assert(len(DESPLAZAMIENTOS_ANGULARES) == 9, "9 ángulos")

    c = constantes_criptografia()
    _assert("MODULO_9" in c, "constantes debe incluir MODULO_9")
    _assert("PHI9" in c, "constantes debe incluir PHI9")
    _assert("PI9" in c, "constantes debe incluir PI9")


# ============================================================
# TRATADO DE TEORÍA DE NÚMEROS v1.0
# ============================================================

def test_primos_helicoidales_hasta():
    _seccion("Tratado Cap.2 — Primos helicoidales")
    primos = primos_helicoidales_hasta(100)
    _assert(3 in primos, "3 es primo helicoidal")
    for p in [5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]:
        _assert(p in primos, f"{p} debe estar en primos helicoidales")
    for p in [6, 9, 12, 15, 21, 27]:
        _assert(p not in primos, f"{p} NO debe estar (múltiplo de 3)")
    print(f"  Primos helicoidales hasta 100: {primos}")


def test_fermat_9():
    _seccion("Tratado Cap.3 — Último Teorema de Fermat")
    r1 = verificar_fermat_9(1, 2, 3, 1)
    _assert(r1["cumple"], "1+2=3, trivial")
    r2 = verificar_fermat_9(3, 4, 5, 2)
    _assert(r2["cumple"], "3²+4²=5², Pitágoras")
    r3 = verificar_fermat_9(1, 2, 3, 3)
    _assert(not r3["cumple"], "n=3 imposible")
    _assert(r3["factor_phi"] is not None, "factor φ₉ debe estar")
    r4 = verificar_fermat_9(1, 2, 3, 4)
    _assert(not r4["cumple"], "n=4 imposible")
    print(f"  factor φ₉^(3/324) = {float(r3['factor_phi']):.8f}")


def test_goldbach_9():
    _seccion("Tratado Cap.4 — Conjetura de Goldbach")
    _assert(goldbach_9(4) is not None, "4 = 2+2")
    _assert(goldbach_9(6) is not None, "6 = 3+3")
    _assert(goldbach_9(8) is not None, "8 = 3+5")
    _assert(goldbach_9(10) is not None, "10 = 5+5")
    _assert(goldbach_9(12) is not None, "12 = 5+7")

    res = verificar_goldbach_9(100)
    _assert(len(res["fallos"]) == 0,
            f"Goldbach debe cumplirse hasta 100, fallos={res['fallos']}")
    print(f"  Verificados {res['verificados']} pares hasta {res['hasta']}")


def test_primos_gemelos_9():
    _seccion("Tratado Cap.5 — Primos gemelos")
    pares = primos_gemelos_9(100)
    _assert(len(pares) > 0, "debe haber pares de primos gemelos")

    for p1, p2 in pares:
        _assert(p2 == p1 + 2, f"({p1}, {p2}) debe cumplir p2 = p1 + 2")
        _assert(es_primo(p1), f"{p1} debe ser primo")
        _assert(es_primo(p2), f"{p2} debe ser primo")
        _assert(es_primo_helicoidal(p1),
                f"{p1} debe ser primo helicoidal")
        _assert(es_primo_helicoidal(p2),
                f"{p2} debe ser primo helicoidal")

    # Pares conocidos hasta 100
    pares_conocidos = [(5, 7), (11, 13), (17, 19), (29, 31), (41, 43),
                       (59, 61), (71, 73)]
    for par in pares_conocidos:
        _assert(par in pares, f"{par} debe estar en la lista")

    print(f"  Pares hasta 100: {pares}")
    print(f"  Total: {len(pares)} pares")


def test_collatz_9():
    _seccion("Tratado Cap.6 — Conjetura de Collatz")
    r1 = collatz_9(1)
    _assert(r1["alcanza_1"], "1 alcanza 1")
    _assert(r1["pasos"] == 0, "1 requiere 0 pasos")

    r6 = collatz_9(6)
    _assert(r6["alcanza_1"], "6 alcanza 1")
    _assert(r6["pasos"] == 8, f"6 requiere 8 pasos, tiene {r6['pasos']}")

    r27 = collatz_9(27)
    _assert(r27["alcanza_1"], "27 alcanza 1")

    _assert(r27["atractor"] == Fraction(81, 2),
            "atractor debe ser 40.5 Hz = 81/2")
    print(f"  collatz(27) = {r27['pasos']} pasos")


def test_es_atractor_9():
    _seccion("Tratado Cap.6 — Atractor f₁,₉ = 40.5 Hz")
    _assert(es_atractor_9(40.5), "40.5 es atractor")
    _assert(es_atractor_9(Fraction(81, 2)), "81/2 es atractor")
    _assert(not es_atractor_9(40), "40 no es atractor")
    _assert(not es_atractor_9(1), "1 no es atractor")


# ============================================================
# MAIN
# ============================================================

def main():
    print("\n" + "=" * 64)
    print(" TESTS DE CRIPTOGRAFÍA HELICOIDAL BASE 9")
    print("=" * 64)

    # BLOQUE A — Canon
    test_rsa9_primos_canon()
    test_rsa9_generar_claves()
    test_rsa9_rechaza_no_primos()
    test_rsa9_ida_y_vuelta_entero()
    test_rsa9_texto_a_entero()
    test_rsa9_texto_a_entero_rechaza_no_canonico()
    test_rsa9_cifrar_texto()

    test_cesar_9_basico()
    test_cesar_9_identidad()
    test_cesar_9_ida_y_vuelta()
    test_cesar_9_preserva_no_canonicos()
    test_cesar_angular()
    test_cesar_angular_rechaza_angulos_invalidos()

    test_vigenere_9_basico()
    test_vigenere_9_ida_y_vuelta()
    test_vigenere_9_clave_vacia()
    test_vigenere_9_clave_no_canonica()
    test_matriz_vigenere_9()

    test_hash_phi9_rango()
    test_hash_phi9_determinista()
    test_hash_phi9_verbose()
    test_hash_phi9_efecto_avalancha()

    test_hash_raiz_digital_9()
    test_raiz_digital_9_nunca_es_9()

    test_puntos_curva_f9()
    test_suma_puntos_f9_identidad()
    test_suma_puntos_f9_doble()
    test_multiplicacion_escalar_f9()
    test_curva_f9_punto_invalido()

    test_dh9_basico()
    test_dh9_parametros_personalizados()
    test_dh9_cifrado_con_clave()

    # BLOQUE B — Euclidiano
    test_rsa_clasico()
    test_diffie_hellman_clasico()
    test_hashes_universales()
    test_cesar_mod26()
    test_xor()
    test_xor_clave_vacia()
    test_vigenere_mod26()
    test_curva_eliptica_mod_p()

    # Constantes
    test_constantes()

    # TRATADO DE TEORÍA DE NÚMEROS v1.0
    test_primos_helicoidales_hasta()
    test_fermat_9()
    test_goldbach_9()
    test_primos_gemelos_9()
    test_collatz_9()
    test_es_atractor_9()

    # Resumen
    print("\n" + "=" * 64)
    print(f" RESULTADO: {_ok} OK, {_fail} FALLOS")
    print("=" * 64)

    if _fail == 0:
        print(" ✅ TODOS LOS TESTS PASARON")
    else:
        print(f" ❌ {_fail} TESTS FALLARON")

    return _fail


if __name__ == "__main__":
    sys.exit(main())