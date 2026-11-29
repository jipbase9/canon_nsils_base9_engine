import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.ConjeturaABC

def PHI9_Q : ℚ := 16 / 9
def PI9_Q : ℚ := 256 / 81
def U9_Q : ℚ := 36
def THETA9_Q : ℚ := 324

def sumaCanonABC (a b : ℚ) : ℚ :=
  a + b

def cotaDebilABC (radFactor : ℚ) : ℚ :=
  PHI9_Q * radFactor

theorem suma_abc_conmutativa (a b : ℚ) :
    sumaCanonABC a b = sumaCanonABC b a := by
  unfold sumaCanonABC
  ring

theorem cota_debil_base9_ejemplo :
    cotaDebilABC 81 = 144 := by
  unfold cotaDebilABC PHI9_Q
  norm_num

theorem relacion_c_igual_a_mas_b (a b c : ℚ) (h : a + b = c) :
    sumaCanonABC a b = c := by
  unfold sumaCanonABC
  exact h

end CanonBase9.ConjeturaABC
