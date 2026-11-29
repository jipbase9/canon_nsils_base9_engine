import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false



/-!
Módulo `Egipto` (Matemática Egipcia Helicoidal MEH9) del framework Canon Base 9
en aritmética exacta sobre `ℚ`.
Formaliza los problemas de los papiros Rhind, Moscú, Berlín, Kahun, Turín y Reisner.
-/

namespace CanonBase9.Egipto

def PHI9_Q : ℚ := 16 / 9
def PI9_Q : ℚ := 256 / 81
def THETA9_Q : ℚ := 324
def U9_Q : ℚ := 36

-- ============================================================
-- 1. PAPIRO RHIND
-- ============================================================

/-- Rhind 50: lado tras reducción en 1/9 del diámetro. -/
def ladoRhind50 (diametro : ℚ) : ℚ :=
  diametro * (8 / 9)

/-- Rhind 50: área por cuadratura egipcia (8/9 * d)^2. -/
def areaCuadraturaRhind50 (diametro : ℚ) : ℚ :=
  (ladoRhind50 diametro) ^ 2

/-- Rhind 50: área circular exacta en Base 9 usando π₉ = 256/81. -/
def areaCirculoBase9 (diametro : ℚ) : ℚ :=
  PI9_Q * ((diametro / 2) ^ 2)

/-- Rhind 41: volumen de granero cilíndrico. -/
def volumenGraneroRhind41 (diametro altura : ℚ) : ℚ :=
  areaCuadraturaRhind50 diametro * altura

/-- Rhind 48: relación entre área del círculo y área del cuadrado de lado igual al diámetro. -/
def relacionCirculoCuadradoRhind48 (diametro ladoCuadrado : ℚ) : ℚ :=
  areaCirculoBase9 diametro / (ladoCuadrado ^ 2)

/-- Rhind 31-34: factor de la ecuación 'Aha' (1 + 2/3 + 1/2 + 1/7). -/
def factorAhaRhind31 : ℚ :=
  1 + (2 / 3) + (1 / 2) + (1 / 7)

/-- Rhind 31-34: solución exacta x = total / factor. -/
def solucionAhaRhind31 (total : ℚ) : ℚ :=
  total / factorAhaRhind31

/-- Rhind 40: término inicial a y diferencia d para repartir `total` panes entre 5 hombres. -/
def primerTerminoRhind40 (total : ℚ) : ℚ :=
  total / 60

def diferenciaRhind40 (total : ℚ) : ℚ :=
  (11 / 2) * primerTerminoRhind40 total

def parteRhind40 (total : ℚ) (i : ℕ) : ℚ :=
  primerTerminoRhind40 total + (i : ℚ) * diferenciaRhind40 total

/-- Rhind 79: suma de los 5 primeros términos de la progresión geométrica de razón 7. -/
def sumaGeometricaRhind79 : ℚ :=
  1 + 7 + 49 + 343 + 2401

-- ============================================================
-- 2. PAPIRO DE MOSCÚ
-- ============================================================

/-- Moscú 14: volumen de un tronco de pirámide de bases a, b y altura h. -/
def volumenTroncoMoscu14 (a b h : ℚ) : ℚ :=
  (h / 3) * (a ^ 2 + a * b + b ^ 2)

/-- Moscú 10: área de cesta usando π₉ / 2 = 128/81. -/
def areaCestaMoscu10 (diametro : ℚ) : ℚ :=
  (PI9_Q / 2) * (diametro ^ 2)

-- ============================================================
-- 3. PAPIRO DE BERLÍN
-- ============================================================

/-- Berlín (Dos Cuadrados): solución x = 6, y = 8 para x = (3/4)y y x^2 + y^2 = 100. -/
def sumaCuadradosBerlin (x y : ℚ) : ℚ :=
  x ^ 2 + y ^ 2

-- ============================================================
-- 4. PAPIROS DE KAHUN, TURÍN Y REISNER
-- ============================================================

/-- Kahun 1: área de un triángulo de base b y altura h. -/
def areaTrianguloKahun (b h : ℚ) : ℚ :=
  (1 / 2) * b * h

/-- Kahun / Turín: descomposición unitaria de 2/9 = 1/6 + 1/18. -/
def sumaDosNovenosEgipcia : ℚ :=
  (1 / 6) + (1 / 18)

/-- Reisner 1: descomposición egipcia de 39/10 = 3 + 1/2 + 1/3 + 1/15. -/
def sumaReisner39Sobre10 : ℚ :=
  3 + (1 / 2) + (1 / 3) + (1 / 15)


-- ============================================================
-- TEOREMAS FORMALIZADOS Y VERIFICADOS
-- ============================================================

theorem pi9_es_phi9_cuadrado :
    PI9_Q = PHI9_Q ^ 2 := by
  unfold PI9_Q PHI9_Q
  norm_num

theorem rhind_50_cuadratura_exacta (d : ℚ) :
    areaCuadraturaRhind50 d = areaCirculoBase9 d := by
  unfold areaCuadraturaRhind50 ladoRhind50 areaCirculoBase9 PI9_Q
  ring

theorem rhind_50_diametro_9 :
    areaCuadraturaRhind50 9 = 64 ∧ areaCirculoBase9 9 = 64 := by
  unfold areaCuadraturaRhind50 ladoRhind50 areaCirculoBase9 PI9_Q
  norm_num

theorem rhind_41_granero_9_10 :
    volumenGraneroRhind41 9 10 = 640 := by
  unfold volumenGraneroRhind41 areaCuadraturaRhind50 ladoRhind50
  norm_num

theorem rhind_48_relacion_9 :
    relacionCirculoCuadradoRhind48 9 9 = 64 / 81 := by
  unfold relacionCirculoCuadradoRhind48 areaCirculoBase9 PI9_Q
  norm_num

theorem rhind_31_34_factor_y_solucion :
    factorAhaRhind31 = 97 / 42 ∧ solucionAhaRhind31 33 = 1386 / 97 := by
  unfold solucionAhaRhind31 factorAhaRhind31
  norm_num

theorem rhind_31_34_verificacion (total : ℚ) :
    solucionAhaRhind31 total * factorAhaRhind31 = total := by
  unfold solucionAhaRhind31 factorAhaRhind31
  norm_num

theorem rhind_40_parametros_100 :
    primerTerminoRhind40 100 = 5 / 3 ∧ diferenciaRhind40 100 = 55 / 6 := by
  unfold diferenciaRhind40 primerTerminoRhind40
  norm_num

theorem rhind_40_suma_y_razon_100 :
    (parteRhind40 100 0 + parteRhind40 100 1 + parteRhind40 100 2 +
      parteRhind40 100 3 + parteRhind40 100 4 = 100) ∧
    (parteRhind40 100 2 + parteRhind40 100 3 + parteRhind40 100 4 =
      7 * (parteRhind40 100 0 + parteRhind40 100 1)) := by
  unfold parteRhind40 diferenciaRhind40 primerTerminoRhind40
  norm_num

theorem rhind_79_suma_2801 :
    sumaGeometricaRhind79 = 2801 := by
  unfold sumaGeometricaRhind79
  norm_num

theorem moscu_14_volumen_56 :
    volumenTroncoMoscu14 4 2 6 = 56 := by
  unfold volumenTroncoMoscu14
  norm_num

theorem moscu_10_cesta_32 :
    PI9_Q / 2 = 128 / 81 ∧ areaCestaMoscu10 (9 / 2) = 32 := by
  unfold areaCestaMoscu10 PI9_Q
  norm_num

theorem berlin_dos_cuadrados_6_8 :
    (6 : ℚ) = (3 / 4) * 8 ∧ sumaCuadradosBerlin 6 8 = 100 := by
  unfold sumaCuadradosBerlin
  norm_num

theorem kahun_triangulo_9_9 :
    areaTrianguloKahun 9 9 = 81 / 2 := by
  unfold areaTrianguloKahun
  norm_num

theorem kahun_turin_dos_novenos :
    sumaDosNovenosEgipcia = 2 / 9 := by
  unfold sumaDosNovenosEgipcia
  norm_num

theorem reisner_division_39_10 :
    sumaReisner39Sobre10 = 39 / 10 := by
  unfold sumaReisner39Sobre10
  norm_num

end CanonBase9.Egipto