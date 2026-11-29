import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false



/-!
Módulo `AlgebraLineal` del framework Canon Base 9 en aritmética exacta.
-/

namespace CanonBase9.AlgebraLineal

def PHI9_Q : ℚ := 16 / 9
def U9_Q : ℚ := 36
def THETA9_Q : ℚ := 324
def FACTOR_ROT_9 : ℚ := 9 / 8

def normaHelicoidalCuadrado2 (u1 u2 : ℚ) (k : ℤ) : ℚ :=
  (u1 ^ 2 + u2 ^ 2) * (PHI9_Q ^ (2 * k))

def productoInternoHelicoidal2 (u1 u2 v1 v2 : ℚ) (k : ℤ) : ℚ :=
  (u1 * v1 + u2 * v2) * (PHI9_Q ^ k)

def determinante2x2 (a11 a12 a21 a22 : ℚ) : ℚ :=
  a11 * a22 - a12 * a21

def determinante3x3
    (a11 a12 a13 a21 a22 a23 a31 a32 a33 : ℚ) : ℚ :=
  a11 * (a22 * a33 - a23 * a32)
  - a12 * (a21 * a33 - a23 * a31)
  + a13 * (a21 * a32 - a22 * a31)

theorem determinante_identidad_2x2 :
    determinante2x2 1 0 0 1 = 1 := by
  unfold determinante2x2
  norm_num

theorem determinante_identidad_3x3 :
    determinante3x3 1 0 0 0 1 0 0 0 1 = 1 := by
  unfold determinante3x3
  norm_num

theorem producto_interno_ortogonal_k0 :
    productoInternoHelicoidal2 1 0 0 1 0 = 0 := by
  unfold productoInternoHelicoidal2
  norm_num

theorem norma_cuadrado_k0 (u1 u2 : ℚ) :
    normaHelicoidalCuadrado2 u1 u2 0 = u1 ^ 2 + u2 ^ 2 := by
  unfold normaHelicoidalCuadrado2
  simp

theorem producto_interno_simetrico (u1 u2 v1 v2 : ℚ) (k : ℤ) :
    productoInternoHelicoidal2 u1 u2 v1 v2 k =
      productoInternoHelicoidal2 v1 v2 u1 u2 k := by
  unfold productoInternoHelicoidal2
  ring

end CanonBase9.AlgebraLineal
