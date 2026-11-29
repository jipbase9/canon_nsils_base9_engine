import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.EcuacionesParciales

def PHI9_Q : ℚ := 16 / 9
def PI9_Q : ℚ := 256 / 81

def factorHelicoidal (m : ℤ) : ℚ :=
  PHI9_Q ^ m

def razonDifusion (alpha dt dx : ℚ) : ℚ :=
  alpha * dt / (dx ^ 2)

def pasoCalorPunto (u_left u_curr u_right r factor : ℚ) : ℚ :=
  u_curr + r * (u_right - 2 * u_curr + u_left) * factor

def promedioLaplacePunto (u_up u_down u_right u_left : ℚ) : ℚ :=
  (1 / 4 : ℚ) * (u_up + u_down + u_right + u_left)

theorem factor_helicoidal_cero :
    factorHelicoidal 0 = 1 := by
  unfold factorHelicoidal
  simp

theorem factor_helicoidal_uno :
    factorHelicoidal 1 = 16 / 9 := by
  unfold factorHelicoidal PHI9_Q
  norm_num

theorem laplace_promedio_uniforme :
    promedioLaplacePunto 4 4 4 4 = 4 := by
  unfold promedioLaplacePunto
  norm_num

theorem calor_paso_estacionario :
    pasoCalorPunto 3 3 3 (1 / 2) (16 / 9) = 3 := by
  unfold pasoCalorPunto
  norm_num

end CanonBase9.EcuacionesParciales
