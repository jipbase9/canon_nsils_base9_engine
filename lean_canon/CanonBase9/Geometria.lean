import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.Geometria

def PHI9_Q : ℚ := 16 / 9
def PI9_Q : ℚ := 256 / 81
def T9_Q : ℚ := 1 / 3
def THETA9_Q : ℚ := 324
def U9_Q : ℚ := 36

def espiralLogaritmicaPaso (r0 : ℚ) (k : ℤ) : ℚ :=
  r0 * (PHI9_Q ^ k)

def distanciaHelicoidalCuadrado (r1 theta1 z1 r2 theta2 z2 : ℚ) : ℚ :=
  (r2 - r1) ^ 2 + (r2 * theta2 - r1 * theta1) ^ 2 + (z2 - z1) ^ 2

def cuadraturaCirculo (diametro : ℚ) : ℚ :=
  diametro * 8 / 9

def triseccionAngulo (L1 : ℚ) : ℚ :=
  L1 * T9_Q

def duplicacionCubo (L1 : ℚ) : ℚ :=
  L1 * PHI9_Q

def pitagorasHelicoidalCuadrado (a9 b9 : ℚ) (k : ℤ) : ℚ :=
  a9 ^ 2 + (b9 ^ 2) * (PHI9_Q ^ (2 * k))

def sumaAngulosTriangulo (cerrado : Bool) (k : ℤ) : ℚ :=
  (if cerrado then THETA9_Q else THETA9_Q / 2) * (PHI9_Q ^ k)

def areaCirculoHelicoidal (diametro : ℚ) : ℚ :=
  PI9_Q * ((diametro / 2) ^ 2)

theorem cuadratura_diametro_nueve :
    cuadraturaCirculo 9 = 8 := by
  unfold cuadraturaCirculo
  norm_num

theorem triseccion_por_tres (L1 : ℚ) :
    triseccionAngulo (3 * L1) = L1 := by
  unfold triseccionAngulo T9_Q
  ring

theorem espiral_paso_cero (r0 : ℚ) :
    espiralLogaritmicaPaso r0 (0 : ℤ) = r0 := by
  unfold espiralLogaritmicaPaso
  simp

theorem triangulo_cerrado_k_cero :
    sumaAngulosTriangulo true (0 : ℤ) = 324 := by
  unfold sumaAngulosTriangulo THETA9_Q
  simp

end CanonBase9.Geometria
