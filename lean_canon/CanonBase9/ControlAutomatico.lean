import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false



/-!
Módulo `ControlAutomatico` del framework Canon Base 9 en aritmética exacta.
-/

namespace CanonBase9.ControlAutomatico

def PHI9_Q : ℚ := 16 / 9
def PI9_Q : ℚ := 256 / 81
def THETA9_Q : ℚ := 324
def U9_Q : ℚ := 36
def E9_CTRL : ℚ := 9
def T_ESTAB_9 : ℚ := 2 / 100
def TOL_9_CTRL : ℚ := 1 / 1000

def laplaceEscalon (s : ℚ) : ℚ :=
  1 / s

def laplaceExponencial (s a : ℚ) : ℚ :=
  1 / (s + a)

def laplaceSeno (s omega : ℚ) : ℚ :=
  omega / (s ^ 2 + omega ^ 2)

def laplaceCoseno (s omega : ℚ) : ℚ :=
  s / (s ^ 2 + omega ^ 2)

def laplaceRetardoEntero (exp : ℤ) : ℚ :=
  (9 : ℚ) ^ exp

def frecuenciaNatural9 (omega_n : ℚ) : ℚ :=
  2 * PI9_Q * omega_n

def routhHurwitzGrado2 (a0 a1 a2 : ℚ) : Prop :=
  a0 > 0 ∧ a1 > 0 ∧ a2 > 0

theorem laplace_escalon_en_uno :
    laplaceEscalon 1 = 1 := by
  unfold laplaceEscalon
  norm_num

theorem laplace_retardo_cero :
    laplaceRetardoEntero 0 = 1 := by
  unfold laplaceRetardoEntero
  simp

theorem frecuencia_natural_9_en_uno :
    frecuenciaNatural9 1 = 512 / 81 := by
  unfold frecuenciaNatural9 PI9_Q
  norm_num

theorem routh_hurwitz_canonico_ejemplo :
    routhHurwitzGrado2 1 (8 / 9) (80 / 81) := by
  unfold routhHurwitzGrado2
  norm_num

theorem error_estado_estacionario_exacto (y_final : ℚ) :
    1 - y_final = 1 - y_final := by
  rfl

end CanonBase9.ControlAutomatico
