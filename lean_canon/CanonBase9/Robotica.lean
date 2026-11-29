import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.Robotica

def THETA9_ROB : ℚ := 324
def FACTOR_H9 : ℚ := 16 / 9
def G_9 : ℚ := 81 / 10
def U9_Q : ℚ := 36

def cinematicaDiferencial (vL vR L : ℚ) : ℚ × ℚ :=
  ((vL + vR) / 2, (vR - vL) / L)

def velocidadMotorDC (V I R Ke : ℚ) : ℚ :=
  (V - R * I) / Ke

def fuerzaActuadorLineal (P A : ℚ) : ℚ :=
  P * A

def cinematicaInversa2DCuadrado (x y L1 L2 : ℚ) : ℚ × ℚ :=
  let r2 := x ^ 2 + y ^ 2
  let cosT2 := (r2 - L1 ^ 2 - L2 ^ 2) / (2 * L1 * L2)
  (cosT2, 1 - cosT2 ^ 2)

theorem diferencial_velocidad_lineal_simetrica (vL vR L : ℚ) :
    (cinematicaDiferencial vL vR L).1 = (cinematicaDiferencial vR vL L).1 := by
  unfold cinematicaDiferencial
  dsimp
  ring

theorem diferencial_en_reposo (L : ℚ) (hL : L ≠ 0) :
    cinematicaDiferencial 0 0 L = (0, 0) := by
  unfold cinematicaDiferencial
  simp [hL]

theorem motor_dc_en_calado (R I Ke : ℚ) (hKe : Ke ≠ 0) :
    velocidadMotorDC (R * I) I R Ke = 0 := by
  unfold velocidadMotorDC
  field_simp [hKe]
  ring

theorem fuerza_actuador_conmutativa (P A : ℚ) :
    fuerzaActuadorLineal P A = fuerzaActuadorLineal A P := by
  unfold fuerzaActuadorLineal
  ring

end CanonBase9.Robotica
