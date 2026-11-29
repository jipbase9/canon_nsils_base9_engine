import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.EcuacionesDiferenciales

def PHI9_Q : ℚ := 16 / 9
def E9_Q : ℚ := 9
def PASO_9_Z : ℤ := 36
def THETA9_Z : ℤ := 324

def factorRadial (k : ℤ) : ℚ :=
  PHI9_Q ^ k

def factorAngular (m : ℤ) : ℚ :=
  PHI9_Q ^ m

def pasoEuler (y dy factor : ℚ) (h : ℚ := 36) : ℚ :=
  y + h * dy * factor

def solucionBasica (y0 : ℚ) (exponente9 : ℤ) : ℚ :=
  y0 * (E9_Q ^ exponente9)

theorem factor_radial_cero :
    factorRadial 0 = 1 := by
  unfold factorRadial
  simp

theorem factor_radial_uno :
    factorRadial 1 = 16 / 9 := by
  unfold factorRadial PHI9_Q
  norm_num

theorem factor_angular_dos :
    factorAngular 2 = 256 / 81 := by
  unfold factorAngular PHI9_Q
  norm_num

theorem paso_euler_canon_ejemplo :
    pasoEuler 1 1 (factorRadial 1) 1 = 25 / 9 := by
  unfold pasoEuler factorRadial PHI9_Q
  norm_num

theorem solucion_basica_un_paso_nueve :
    solucionBasica 2 1 = 18 := by
  unfold solucionBasica E9_Q
  norm_num

end CanonBase9.EcuacionesDiferenciales
