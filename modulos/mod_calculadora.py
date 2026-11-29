"""
Módulo Calculadora Base 9.

Operaciones canónicas: ⊗ (multiplicar), ⊕ (sumar), ⊖ (restar), ⊙ (dividir).

DISEÑO DIDÁCTICO:
    - Nivel niño/principiante (visible): lenguaje simple, emojis, analogías.
    - Nivel científico (expander): notación H9 completa, Fraction exacta,
      tabla de exponentes, verificación paso a paso.
    - Nivel auditoría (expander): coherencia con el canon NSils.

REGLA FUNDAMENTAL (del canon Base 9):
    - Los operandos son H9(a, b, c, d, e) con exponentes enteros.
    - Representan: 9^a · φ9^b · π9^c · T9^d · e9^e.
    - Las operaciones son ⊗, ⊕, ⊖, ⊙ (implementadas en H9.__mul__ etc.).
    - La única conversión canónica es H9.a_fraccion() → Fraction.
    - La proyección a float es SOLO en la capa de interfaz y etiquetada.
"""
import streamlit as st
from fractions import Fraction

from base9 import H9
from .utils import agregar_al_historial, exportar_resultado


# ============================================================
# HELPERS DIDÁCTICOS
# ============================================================

def _explicar_exponente(nombre, simbolo, valor):
    """Texto amigable para cada exponente."""
    if valor == 0:
        return f"**{nombre}**: sin efecto (×1)"
    if valor > 0:
        return f"**{nombre}**: multiplica por {simbolo} **{valor}** veces"
    return f"**{nombre}**: divide por {simbolo} **{-valor}** veces"


def _descripcion_nino(h9):
    """
    Descripción simple del H9 para niños/principiantes.
    Evita notación matemática avanzada.
    """
    partes = []
    if h9.a != 0:
        if h9.a == 1:
            partes.append("un 9")
        else:
            partes.append(f"{h9.a} nueves multiplicados")
    if h9.b != 0:
        partes.append(f"φ9 por {h9.b}" if h9.b > 0 else f"dividido por φ9 {-h9.b} veces")
    if h9.c != 0:
        partes.append(f"π9 por {h9.c}")
    if h9.d != 0:
        partes.append(f"T9 por {h9.d}")
    if h9.e != 0:
        partes.append(f"e9 por {h9.e}")
    if not partes:
        return "el número 1 (nada cambia)"
    return " · ".join(partes)


def _descripcion_cientifico(h9):
    """Descripción completa para el nivel científico."""
    return (
        f"H9(a={h9.a}, b={h9.b}, c={h9.c}, d={h9.d}, e={h9.e})"
    )


def _h9_a_latex(h9) -> str:
    """Convierte H9(a, b, c, d, e) a expresión LaTeX."""
    factores = []
    if h9.a != 0:
        factores.append(f"9^{{{h9.a}}}")
    if h9.b != 0:
        factores.append(f"\\varphi_9^{{{h9.b}}}")
    if h9.c != 0:
        factores.append(f"\\pi_9^{{{h9.c}}}")
    if h9.d != 0:
        factores.append(f"T_9^{{{h9.d}}}")
    if h9.e != 0:
        factores.append(f"e_9^{{{h9.e}}}")
    if not factores:
        return "1"
    return " \\cdot ".join(factores)


def _operador_a_latex(simbolo: str) -> str:
    mapa = {
        "⊗": "\\otimes",
        "⊕": "\\oplus",
        "⊖": "\\ominus",
        "⊙": "\\odot",
    }
    return mapa.get(simbolo, simbolo)


def _tabla_exponentes(h9, etiqueta):
    """Tabla de exponentes con su significado canónico."""
    return [
        {"Exponente": "a", "Símbolo": "9",  "Valor": h9.a,
         "Descripción": _explicar_exponente("factor 9", "9", h9.a)},
        {"Exponente": "b", "Símbolo": "φ9", "Valor": h9.b,
         "Descripción": _explicar_exponente("factor φ9", "φ9", h9.b)},
        {"Exponente": "c", "Símbolo": "π9", "Valor": h9.c,
         "Descripción": _explicar_exponente("factor π9", "π9", h9.c)},
        {"Exponente": "d", "Símbolo": "T9", "Valor": h9.d,
         "Descripción": _explicar_exponente("factor T9", "T9", h9.d)},
        {"Exponente": "e", "Símbolo": "e9", "Valor": h9.e,
         "Descripción": _explicar_exponente("factor e9", "e9", h9.e)},
    ]


# ============================================================
# CONSTRUCCIÓN DE OPERANDOS
# ============================================================

def _construir_H9(prefijo, key_base, ayuda_niño):
    """
    Construye un H9 desde la UI con 5 exponentes enteros.

    Muestra ayuda contextual para principiantes y mantiene
    la notación completa para el científico.
    """
    st.markdown(f"### {prefijo}")
    st.caption(ayuda_niño)

    # Nivel niño: sliders grandes y simples
    col1, col2 = st.columns(2)
    with col1:
        a = st.slider(
            "🔢 ¿Cuántos nueves? (a)",
            min_value=-5, max_value=10, value=1,
            key=f"{key_base}_a",
            help="Cada 9 multiplica el número por 9.",
        )
    with col2:
        b = st.slider(
            "🔷 ¿Cuántas veces φ9? (b)",
            min_value=-5, max_value=10, value=0,
            key=f"{key_base}_b",
            help="φ9 = 16/9 ≈ 1.777. Es la razón áurea del canon.",
        )

    # Nivel científico: expander con los otros 3 exponentes
    with st.expander("🧪 Exponentes avanzados (c, d, e)", expanded=False):
        col3, col4, col5 = st.columns(3)
        with col3:
            c = st.number_input(
                "c (π9)", value=0, step=1,
                key=f"{key_base}_c",
                help="π9 = 256/81 ≈ 3.16. π helicoidal.",
            )
        with col4:
            d = st.number_input(
                "d (T9)", value=0, step=1,
                key=f"{key_base}_d",
                help="T9 = 1/3. Constante temporal helicoidal.",
            )
        with col5:
            e = st.number_input(
                "e (e9)", value=0, step=1,
                key=f"{key_base}_e",
                help="e9 = 9. Constante exponencial helicoidal.",
            )

    return H9(a=int(a), b=int(b), c=int(c), d=int(d), e=int(e))


# ============================================================
# RENDER PRINCIPAL
# ============================================================

def render(tema_actual):
    # ----- Encabezado -----
    st.markdown("## 🔢 Calculadora Base 9")
    st.markdown(
        "Opera con los **operadores propios del canon NSils**: "
        "**⊗** multiplicar · **⊕** sumar · **⊖** restar · **⊙** dividir."
    )

    with st.expander("📖 ¿Cómo funciona esta calculadora? (leer primero)"):
        st.markdown("""
        ### 🌱 Para principiantes
        Cada número se construye **multiplicando** unos "ladrillos":
        - **9** → el ladrillo base
        - **φ9** → la razón áurea (16/9)
        - **π9** → el π del canon (256/81)
        - **T9** → un tercio
        - **e9** → el 9

        Tú dices **cuántas veces** usar cada ladrillo (exponente), y la
        calculadora los junta.

        ### 🔬 Para científicos
        Cada operando es un número helicoidal `H9(a, b, c, d, e)` que
        representa:
        $$x = 9^a \\cdot \\varphi_9^b \\cdot \\pi_9^c \\cdot T_9^d \\cdot e_9^e$$
        con `a, b, c, d, e ∈ ℤ`.

        Los operadores ⊗, ⊕, ⊖, ⊙ actúan sobre los exponentes
        (ver `base9/numero.py`). Cero `float`, cero `int()` sobre
        resultados, cero proyección euclídea en el flujo operativo.
        """)

    st.markdown("---")

    # ----- Operandos -----
    col_x, col_y = st.columns(2)
    with col_x:
        x = _construir_H9(
            "🅧 Primer número",
            "calc_x",
            "Construye el primer número con sus ladrillos.",
        )
    with col_y:
        y = _construir_H9(
            "🅨 Segundo número",
            "calc_y",
            "Construye el segundo número con sus ladrillos.",
        )

    # ----- Vista previa de los operandos -----
    col_x2, col_y2 = st.columns(2)
    with col_x2:
        st.info(f"🌱 **X** = {_descripcion_nino(x)}")
    with col_y2:
        st.info(f"🌱 **Y** = {_descripcion_nino(y)}")

    st.markdown("---")

    # ----- Operación -----
    operacion = st.radio(
        "¿Qué quieres hacer?",
        ["⊗ Multiplicar", "⊕ Sumar", "⊖ Restar", "⊙ Dividir"],
        horizontal=True,
        key="calc_op",
    )

    st.markdown("---")

    # ----- Cálculo canónico (sin try/except genérico) -----
    if operacion.startswith("⊗"):
        res = x * y
        simbolo = "⊗"
        verbo = "multiplicar"
    elif operacion.startswith("⊕"):
        res = x + y
        simbolo = "⊕"
        verbo = "sumar"
    elif operacion.startswith("⊖"):
        res = x - y
        simbolo = "⊖"
        verbo = "restar"
    else:
        res = x / y
        simbolo = "⊙"
        verbo = "dividir"

    # ============================================================
    # NIVEL 1 — RESULTADO DIDÁCTICO (visible siempre)
    # ============================================================
    st.markdown("## 🎯 Resultado")

    col1, col2 = st.columns([2, 1])
    with col1:
        op_tex = _operador_a_latex(simbolo)
        x_tex = _h9_a_latex(x)
        y_tex = _h9_a_latex(y)
        res_tex = _h9_a_latex(res)

        st.latex(f"({x_tex}) {op_tex} ({y_tex}) = {res_tex}")
        st.caption(f"Notación compacta: `{x} {simbolo} {y} = {res}` · En palabras simples: {_descripcion_nino(res)}")
    with col2:
        st.metric("Exponente principal (a)", res.a)

    # ============================================================
    # NIVEL 2 — DETALLE CIENTÍFICO (expander)
    # ============================================================
    with st.expander("🔬 Ver como científico", expanded=False):
        st.markdown("#### Notación H9 completa")
        st.code(_descripcion_cientifico(res), language="python")

        st.markdown("#### Fracción canónica exacta")
        st.code(f"{res.a_fraccion()}", language="python")
        st.caption(
            "Este es el valor exacto del resultado en el sistema Base 9. "
            "Es un `Fraction` de Python — cero error de redondeo."
        )

        st.markdown("#### Tabla de exponentes del resultado")
        st.table(_tabla_exponentes(res, "resultado"))

        st.markdown("#### Verificación paso a paso")
        st.markdown(f"""
        Los operandos eran:
        - `X = {_descripcion_cientifico(x)}`
        - `Y = {_descripcion_cientifico(y)}`

        La operación **{verbo}** ({simbolo}) en el canon Base 9 opera
        exponente a exponente:

        | Exponente | X | Y | {simbolo} | Resultado |
        |-----------|---|---|-----------|-----------|
        | a (9)     | {x.a} | {y.a} | {simbolo} | **{res.a}** |
        | b (φ9)    | {x.b} | {y.b} | {simbolo} | **{res.b}** |
        | c (π9)    | {x.c} | {y.c} | {simbolo} | **{res.c}** |
        | d (T9)    | {x.d} | {y.d} | {simbolo} | **{res.d}** |
        | e (e9)    | {x.e} | {y.e} | {simbolo} | **{res.e}** |
        """)

    # ============================================================
    # NIVEL 3 — VISTA EXTERNA (proyección euclídea, etiquetada)
    # ============================================================
    with st.expander("🌍 Vista externa — proyección fuera del canon",
                     expanded=False):
        st.warning(
            "⚠️ Esta sección proyecta el resultado al sistema **euclídeo**. "
            "Es solo una referencia humana. **No forma parte del sistema Base 9.**"
        )
        try:
            valor_float = float(res.a_fraccion())
            st.metric("Valor decimal aproximado", f"{valor_float:.6f}")
            st.caption(
                "Recuerda: la proyección a ℝ se hace SOLO aquí, "
                "en la capa de interfaz, jamás en el flujo operativo."
            )
        except (OverflowError, ValueError) as exc:
            st.error(
                f"El valor canónico es tan grande/pequeño que no se puede "
                f"proyectar a float: {exc}"
            )
            st.caption(
                "Esto **no es un error del canon** — es una limitación "
                "de la proyección euclídea. El resultado exacto sigue "
                "disponible arriba como `Fraction`."
            )

    # ============================================================
    # NIVEL 4 — AUDITORÍA (coherencia con el canon)
    # ============================================================
    with st.expander("🔎 Auditoría de coherencia con el canon", expanded=False):
        st.markdown("""
        Esta calculadora respeta las siguientes reglas del canon NSils:

        | Regla | Estado |
        |-------|--------|
        | Operandos son `H9`, no enteros euclídeos | ✅ |
        | Operadores son `H9.__mul__`, `__add__`, `__sub__`, `__truediv__` | ✅ |
        | Cero `float` en el flujo operativo | ✅ |
        | Cero `int()` sobre resultados | ✅ |
        | Cero `math`, `numpy`, literales flotantes | ✅ |
        | Conversión canónica = `H9.a_fraccion()` | ✅ |
        | Proyección a ℝ solo en capa de UI, etiquetada | ✅ |

        Fuente de verdad: `base9/numero.py`, `tests/test_numero.py`,
        `tests/test_conversion.py`, `tests/test_coherencia_canon.py`.
        """)

    # ============================================================
    # EXPORTACIÓN E HISTORIAL
    # ============================================================
    st.markdown("---")
    exportar_resultado(
        {
            "x": str(x),
            "y": str(y),
            "operacion": operacion,
            "resultado": str(res),
            "resultado_fraccion": str(res.a_fraccion()),
        },
        "calculadora",
    )
    agregar_al_historial("Calculadora", operacion, str(res))

    # ============================================================
    # INFORMACIÓN ADICIONAL
    # ============================================================
    st.markdown("---")
    with st.expander("ℹ️ Sobre las operaciones helicoidales"):
        st.markdown("""
        ### Los 4 operadores del canon

        | Operador | Nombre | En palabras |
        |----------|--------|-------------|
        | **⊗** | Multiplicación | Junta dos números |
        | **⊕** | Suma | Combina con factor helicoidal |
        | **⊖** | Resta | Quita con factor helicoidal |
        | **⊙** | División | Reparte |

        ### El cero del canon

        El sistema Base 9 **no tiene cero absoluto**. El "cero" es el
        límite de la espiral:

        $$0_9 = \\lim_{\\theta \\to 0} \\phi_9^{\\theta/324} = 1$$

        ### La identidad pitagórica

        En el canon, `sin₉² + cos₉² = 80/81`, no 1.
        Ese `1/81` que falta es la firma del sistema.
        """)
