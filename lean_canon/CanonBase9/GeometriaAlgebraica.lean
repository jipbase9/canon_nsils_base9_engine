import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.GeometriaAlgebraica

def PHI9_Q : ℚ := 16 / 9
def PI9_Q : ℚ := 256 / 81
def T9_Q : ℚ := 1 / 3
def U9_Q : ℚ := 36
def THETA9_Q : ℚ := 324

def curvaElipticaCuadrado (x a b : ℚ) : ℚ :=
  x ^ 3 + a * x + b

def parabolaHelicoidal (a x : ℚ) : ℚ :=
  a * (x ^ 2)

def hiperbolaHelicoidalCuadrado (a b x : ℚ) : ℚ :=
  (b ^ 2) * ((x ^ 2) / (a ^ 2) - 1)

def interseccionRectas (a1 b1 c1 a2 b2 c2 : ℚ) : ℚ × ℚ × ℚ :=
  (b1 * c2 - c1 * b2, c1 * a2 - a1 * c2, a1 * b2 - b1 * a2)

theorem curva_eliptica_origen (a b : ℚ) :
    curvaElipticaCuadrado 0 a b = b := by
  unfold curvaElipticaCuadrado
  ring

theorem parabola_en_origen (a : ℚ) :
    parabolaHelicoidal a 0 = 0 := by
  unfold parabolaHelicoidal
  ring

theorem interseccion_rectas_ejemplo :
    interseccionRectas 1 0 0 0 1 0 = (0, 0, 1) := by
  unfold interseccionRectas
  norm_num

theorem hiperbola_en_vertice (a b : ℚ) (ha : a ≠ 0) :
    hiperbolaHelicoidalCuadrado a b a = 0 := by
  unfold hiperbolaHelicoidalCuadrado
  field_simp [ha]
  ring

end CanonBase9.GeometriaAlgebraica
