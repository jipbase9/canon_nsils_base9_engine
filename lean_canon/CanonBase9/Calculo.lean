import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false



/-!
Módulo `Calculo` del framework Canon Base 9 en aritmética exacta.
-/

namespace CanonBase9.Calculo

def PHI9_Q : ℚ := 16 / 9
def THETA9_Q : ℚ := 324
def CERO9 : ℚ := 1
def E9_CALC : ℚ := 9
def FACTOR_TRIG : ℚ := 9 / 8
def PASO_9 : ℤ := 36
def H_9 : ℚ := 36

def factorRadial (k : ℤ) : ℚ := PHI9_Q ^ k

def factorAngular (m : ℤ) : ℚ := PHI9_Q ^ m

def reglaCadenaHelicoidal (df_du dg_dtheta : ℚ) (k : ℤ) : ℚ :=
  df_du * dg_dtheta * factorRadial k

def ecuacionDiferencialBasica (C : ℚ) (exp : ℤ) : ℚ :=
  C * (E9_CALC ^ exp)

theorem factor_radial_cero :
    factorRadial 0 = 1 := by
  unfold factorRadial
  simp

theorem factor_radial_uno :
    factorRadial 1 = 16 / 9 := by
  unfold factorRadial PHI9_Q
  norm_num

theorem relacion_radial_angular (m : ℤ) :
    factorRadial (9 * m) = (factorAngular m) ^ 9 := by
  unfold factorRadial factorAngular
  rw [zpow_mul, zpow_comm]
  rfl

theorem regla_cadena_k0 (df_du dg_dtheta : ℚ) :
    reglaCadenaHelicoidal df_du dg_dtheta 0 = df_du * dg_dtheta := by
  unfold reglaCadenaHelicoidal factorRadial
  simp

theorem edo_exp_cero (C : ℚ) :
    ecuacionDiferencialBasica C 0 = C := by
  unfold ecuacionDiferencialBasica
  simp

end CanonBase9.Calculo
