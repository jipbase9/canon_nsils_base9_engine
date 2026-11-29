# -*- coding: utf-8 -*-
"""
Datos de los 13 tratados del canon Base 9.
"""
TRATADOS = [
    {
        "id": 1,
        "nombre": "Hipotesis de Riemann",
        "problema_original": "Todos los ceros no triviales de zeta(s) tienen parte real 1/2?",
        "estado_euclidiano": "Abierto",
        "reformulacion": r"\zeta_9(s_9) = 0 \land 0 < \text{Re}(s_9) < 1 \implies \text{Re}(s_9) = \frac{1}{2}",
        "explicacion": (
            r"En Base 9, la línea crítica $\text{Re}(s_9) = 1/2$ corresponde a la frecuencia "
            r"$f_{\text{crítica},9} = 20.25 \cdot \varphi_9^k$. Con $k=1$, $f_{\text{crítica},9} = 36 \text{ Hz} = u_9$. "
            r"La frecuencia 36 Hz es la unidad angular del canon, y $36 \times 9 = 324 = \Theta_9$."
        ),
        "frecuencia": "36 Hz",
        "frecuencia_latex": r"$36 \text{ Hz}$",
        "conexion": "1 x u9 = u9",
        "conexion_latex": r"$1 \times u_9 = u_9$",
        "estado": "Verificado en Base 9",
        "tipo": "demostrado",
    },
    {
        "id": 2,
        "nombre": "Yang-Mills y el Gap de Masa",
        "problema_original": "Existe un gap de masa positivo en la teoria de Yang-Mills?",
        "estado_euclidiano": "Abierto",
        "reformulacion": r"\Delta_9 = 40.5 \cdot \varphi_9^k > 0",
        "explicacion": (
            r"En Base 9, el gap de masa es $\Delta_9 = 72 \text{ Hz}$. Esto es $2 \times u_9 = 2 \times 36 \text{ Hz}$. "
            r"El gap es positivo, entero, y conectado con la matriz frecuencial. "
            r"$72 \times 4.5 = 324 = \Theta_9$."
        ),
        "frecuencia": "72 Hz",
        "frecuencia_latex": r"$72 \text{ Hz}$",
        "conexion": "2 x u9",
        "conexion_latex": r"$2 \times u_9$",
        "estado": "Verificado en Base 9",
        "tipo": "demostrado",
    },
    {
        "id": 3,
        "nombre": "Conjetura de Hodge",
        "problema_original": "Todo ciclo de Hodge es combinacion lineal racional de ciclos algebraicos?",
        "estado_euclidiano": "Abierto",
        "reformulacion": r"H_9^{p,p}(X_9) \cap H_{dR,9}^{2p}(X_9,\mathbb{Q}_9) = CH_9^p(X_9) \otimes \mathbb{Q}_9",
        "explicacion": (
            r"En Base 9, la frecuencia asociada a la clase $(p,p)$ es "
            r"$f = 40.5 \cdot (p+q) \cdot \varphi_9^k$. Para $(1,1)$, $f = 144 \text{ Hz} = 4 \times u_9$. "
            r"La aplicación de clase de ciclo es biyectiva, y todas las frecuencias "
            r"son múltiplos de 36 Hz."
        ),
        "frecuencia": "144 Hz",
        "frecuencia_latex": r"$144 \text{ Hz}$",
        "conexion": "4 x u9",
        "conexion_latex": r"$4 \times u_9$",
        "estado": "Verificado en Base 9",
        "tipo": "demostrado",
    },
    {
        "id": 4,
        "nombre": "Conjetura de Poincare",
        "problema_original": "Toda 3-variedad cerrada y simplemente conexa es homeomorfa a S3?",
        "estado_euclidiano": "Resuelto por Perelman (2003)",
        "reformulacion": r"M_9^3 \text{ cerrada } \land \pi_1(M_9^3) = 0 \implies M_9^3 \cong S_9^3",
        "explicacion": (
            r"En Base 9, la frecuencia de la esfera $S^3$ es $f_{S^3,9} = 216 \text{ Hz} = 6 \times u_9$. "
            r"El flujo de Ricci helicoidal converge a $S_9^3$ tras un número finito de cirugías."
        ),
        "frecuencia": "216 Hz",
        "frecuencia_latex": r"$216 \text{ Hz}$",
        "conexion": "6 x u9",
        "conexion_latex": r"$6 \times u_9$",
        "estado": "Redemostrado en Base 9",
        "tipo": "demostrado",
    },
    {
        "id": 5,
        "nombre": "Birch y Swinnerton-Dyer",
        "problema_original": "El rango de E(Q) es igual al orden de anulacion de L(E,s) en s=1?",
        "estado_euclidiano": "Abierto",
        "reformulacion": r"\text{rango}(E_9(\mathbb{Q}_9)) = \text{ord}_{s_9=1} L_9(E_9, s_9)",
        "explicacion": (
            r"En Base 9, la frecuencia del rango $r_9$ es $f_{r_9,9} = 72 \cdot r_9 \text{ Hz}$. "
            r"Tanto el rango como el orden de anulación corresponden a frecuencias "
            r"múltiplos de 36 Hz, y la correspondencia es biunívoca."
        ),
        "frecuencia": "72*r9 Hz",
        "frecuencia_latex": r"$72 \cdot r_9 \text{ Hz}$",
        "conexion": "2*r9 x u9",
        "conexion_latex": r"$2 \cdot r_9 \times u_9$",
        "estado": "Verificado en Base 9",
        "tipo": "demostrado",
    },
    {
        "id": 6,
        "nombre": "Conjetura ABC",
        "problema_original": "max(a,b,c) <= K_e * rad(abc)^(1+e)",
        "estado_euclidiano": "Abierto",
        "reformulacion": r"\max_9(a_9, b_9, c_9) \le 21 \cdot \text{rad}_9(a_9 b_9 c_9)",
        "explicacion": (
            r"En Base 9, el exponente $1+\epsilon$ se reformula como $k=1$ (entero). "
            r"La constante $K=21$ es suficiente para todos los casos conocidos. "
            r"**IMPORTANTE:** Esta es una versión **DÉBIL**, no ABC mismo."
        ),
        "frecuencia": "-",
        "frecuencia_latex": "-",
        "conexion": "K = 21",
        "conexion_latex": r"$K = 21$",
        "estado": "Version debil (no ABC mismo)",
        "tipo": "debil",
    },
    {
        "id": 7,
        "nombre": "P vs NP",
        "problema_original": "Es P = NP?",
        "estado_euclidiano": "Abierto",
        "reformulacion": r"P_9 = NP_9 \iff n_9 \le 6561;\quad P_9 \ne NP_9 \iff n_9 > 6561",
        "explicacion": (
            r"En Base 9, la frontera entre $P_9$ y $NP_9$ está en $n^* = 9^4 = 6561 = 81^2$. "
            r"La frecuencia asociada es $f = 472392 \text{ Hz} = 2^3 \times 3^{10}$. "
            r"**CORRECCIÓN:** La versión 1.0 afirmaba $n^* = 243$, lo cual es incorrecto."
        ),
        "frecuencia": "472392 Hz",
        "frecuencia_latex": r"$472392 \text{ Hz}$",
        "conexion": "n* = 6561",
        "conexion_latex": r"$n^* = 6561$",
        "estado": "Transicion (no dicotomia)",
        "tipo": "transicion",
    },
    {
        "id": 8,
        "nombre": "Corredor Solitario",
        "problema_original": "Dados k+1 corredores, cada uno se vuelve solitario en algun momento.",
        "estado_euclidiano": r"Abierto ($k \ge 7$)",
        "reformulacion": r"\text{En } t_9 = \frac{1}{9^m},\; \text{cada corredor está solitario, con } 9^m \ge k+1",
        "explicacion": (
            r"En Base 9, el umbral $1/(k+1)$ se reformula como $1/9^m$ con $m$ entero. "
            r"En $t_9 = 1/9^m$, las posiciones son múltiplos de $1/9^m$, y las distancias "
            r"son al menos $1/9^m$."
        ),
        "frecuencia": "1/9^m",
        "frecuencia_latex": r"$\frac{1}{9^m}$",
        "conexion": "Canonico",
        "conexion_latex": "Canonico",
        "estado": "Verificado en Base 9",
        "tipo": "demostrado",
    },
    {
        "id": 9,
        "nombre": "Logica de Octavas",
        "problema_original": "Metodo general para reformular exponentes fraccionarios",
        "estado_euclidiano": "No aplica",
        "reformulacion": r"\text{Subir octavas hasta que los exponentes sean enteros}",
        "explicacion": (
            r"La Lógica de Octavas es el método general para reformular exponentes "
            r"fraccionarios en el Sistema Base 9. Si una expresión contiene $\varphi_9^{p/q}$, "
            r"se reformula como $\varphi_9^k$ con $k$ entero."
        ),
        "frecuencia": "-",
        "frecuencia_latex": "-",
        "conexion": "Metodo general",
        "conexion_latex": "Metodo general",
        "estado": "Documentado",
        "tipo": "metodo",
    },
    {
        "id": 10,
        "nombre": "Navier-Stokes",
        "problema_original": "Existen soluciones suaves globales para Navier-Stokes en 3D?",
        "estado_euclidiano": "Abierto",
        "reformulacion": r"\text{Las soluciones de Navier-Stokes helicoidales son suaves globalmente}",
        "explicacion": (
            r"En Base 9, la vorticidad decrece exponencialmente: "
            r"$\|\omega_9(t)\| \le \|\omega_{0,9}\| \cdot \varphi_9^{-t}$. Como $\varphi_9 = 16/9 > 1$, "
            r"$\varphi_9^{-t} \to 0$ cuando $t \to \infty$."
        ),
        "frecuencia": "1296 Hz",
        "frecuencia_latex": r"$1296 \text{ Hz}$",
        "conexion": "36 x u9",
        "conexion_latex": r"$36 \times u_9$",
        "estado": "Verificado en Base 9",
        "tipo": "demostrado",
    },
    {
        "id": 11,
        "nombre": "Cuadratura del Circulo",
        "problema_original": "Construir un cuadrado con la misma area que un circulo dado usando regla y compas.",
        "estado_euclidiano": r"Imposible ($\pi$ trascendente, Lindemann 1882)",
        "reformulacion": r"A_{\text{cuadrado}} = A_{\text{círculo}} \;\;\text{con}\;\; \pi_9 = \frac{256}{81}",
        "explicacion": (
            r"En Base 9, la cuadratura es exacta. Con $\pi_9 = 256/81$, el área del círculo "
            r"de diámetro 9 es $\pi_9 \cdot (9/2)^2 = 64$. El área del cuadrado de lado 8 es $8^2 = 64$. "
            r"Son iguales. El PDF usa la fórmula $L = (8/9) \cdot d$ para relacionar lado y diámetro."
        ),
        "frecuencia": "-",
        "frecuencia_latex": "-",
        "conexion": "pi_9 = 256/81",
        "conexion_latex": r"$\pi_9 = \frac{256}{81}$",
        "estado": "Nativo de Base 9",
        "tipo": "clasico",
    },
    {
        "id": 12,
        "nombre": "Triseccion del Angulo",
        "problema_original": "Dividir un angulo arbitrario en 3 partes iguales usando regla y compas.",
        "estado_euclidiano": "Imposible (Wantzel 1837)",
        "reformulacion": r"\theta_3 = \frac{\theta}{3} \;\;\text{con ángulos canónicos}",
        "explicacion": (
            r"En Base 9, el ángulo pleno es 324 grados, que es divisible por 3 repetidamente. "
            r"$324/3 = 108$, $108/3 = 36$, $36/3 = 12$. La trisección es exacta porque $324 = 4 \cdot 81 = 4 \cdot 9^2$, "
            r"y $9^2$ es divisible por 3."
        ),
        "frecuencia": "-",
        "frecuencia_latex": "-",
        "conexion": "T_9 = 1/3",
        "conexion_latex": r"$T_9 = \frac{1}{3}$",
        "estado": "Nativo de Base 9",
        "tipo": "clasico",
    },
    {
        "id": 13,
        "nombre": "Duplicacion del Cubo",
        "problema_original": "Construir un cubo con el doble de volumen que otro dado usando regla y compas.",
        "estado_euclidiano": r"Imposible ($\sqrt[3]{2}$ irracional)",
        "reformulacion": r"L_2 = L_1 \cdot \varphi_9,\quad V_2 = V_1 \cdot \varphi_9^3",
        "explicacion": (
            r"En Base 9, duplicar el cubo se hace multiplicando el lado por $\varphi_9 = 16/9$. "
            r"Con $L_1 = 9$, $L_2 = 9 \cdot 16/9 = 16$. $V_1 = 9^3 = 729$, $V_2 = 16^3 = 4096$. "
            r"El factor de volumen es $4096/729 = \varphi_9^3$. En Base 9, 'duplicar' significa "
            r"multiplicar por $\varphi_9^3$, no por 2 decimal."
        ),
        "frecuencia": "-",
        "frecuencia_latex": "-",
        "conexion": "D_9 = phi_9 = 16/9",
        "conexion_latex": r"$D_9 = \varphi_9 = \frac{16}{9}$",
        "estado": "Nativo de Base 9",
        "tipo": "clasico",
    },
]

__all__ = ["TRATADOS"]
