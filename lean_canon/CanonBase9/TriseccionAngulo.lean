import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.TriseccionAngulo

def THETA9_Q : ℚ := 324
def U9_Q : ℚ := 36

def trisecarAngulo (angulo : ℚ) : ℚ :=
  angulo / 3

theorem reconstruir_angulo (angulo : ℚ) :
    3 * trisecarAngulo angulo = angulo := by
  unfold trisecarAngulo
  ring

theorem triseccion_324 :
    trisecarAngulo THETA9_Q = 108 := by
  unfold trisecarAngulo THETA9_Q
  norm_num

theorem triseccion_90 :
    trisecarAngulo 90 = 30 := by
  unfold trisecarAngulo
  norm_num

theorem triseccion_36 :
    trisecarAngulo U9_Q = 12 := by
  unfold trisecarAngulo U9_Q
  norm_num

end CanonBase9.TriseccionAngulo
