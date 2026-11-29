import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.Numero

def PHI9_Q : ℚ := 16 / 9
def PI9_Q : ℚ := 256 / 81
def T9_Q : ℚ := 1 / 3
def E9_Q : ℚ := 9

structure H9 where
  a : ℤ
  b : ℤ
  c : ℤ
  d : ℤ
  e : ℤ
  deriving Repr, DecidableEq

def uno : H9 := ⟨0, 0, 0, 0, 0⟩

def mulH9 (x y : H9) : H9 :=
  ⟨x.a + y.a, x.b + y.b, x.c + y.c, x.d + y.d, x.e + y.e⟩

def divH9 (x y : H9) : H9 :=
  ⟨x.a - y.a, x.b - y.b, x.c - y.c, x.d - y.d, x.e - y.e⟩

def powH9 (x : H9) (n : ℤ) : H9 :=
  ⟨x.a * n, x.b * n, x.c * n, x.d * n, x.e * n⟩

def aFraccion (x : H9) : ℚ :=
  ((9 : ℚ) ^ x.a) * (PHI9_Q ^ x.b) * (PI9_Q ^ x.c) * (T9_Q ^ x.d) * (E9_Q ^ x.e)

theorem mulH9_uno_derecho (x : H9) :
    mulH9 x uno = x := by
  cases x
  unfold mulH9 uno
  simp

theorem divH9_mismo (x : H9) :
    divH9 x x = uno := by
  cases x
  unfold divH9 uno
  simp

theorem aFraccion_uno :
    aFraccion uno = 1 := by
  unfold aFraccion uno PHI9_Q PI9_Q T9_Q E9_Q
  norm_num

theorem powH9_cero (x : H9) :
    powH9 x 0 = uno := by
  cases x
  unfold powH9 uno
  simp

end CanonBase9.Numero
