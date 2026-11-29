import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.OsciladorHelicoidal

def PERIODO_ANGULAR_9 : ℚ := 324
def PASO_ANGULAR_9 : ℚ := 36
def N_PASOS_POR_CICLO : Nat := 9
def OMEGA_9 : ℚ := 2
def PHI9_Q : ℚ := 16 / 9

def energiaRadialEscalar (r : ℚ) : ℚ :=
  r ^ 2

def energiaCineticaEscalar (v : ℚ) : ℚ :=
  (1 / 2) * (v ^ 2)

def energiaTotalEscalar (r v : ℚ) : ℚ :=
  energiaCineticaEscalar v + energiaRadialEscalar r

def momentoAngularEscalar (r : ℚ) : ℚ :=
  (r ^ 2) * PASO_ANGULAR_9

def frecuenciaHelicoidal : ℚ :=
  1 / PERIODO_ANGULAR_9

theorem ciclos_por_periodo :
    N_PASOS_POR_CICLO * PASO_ANGULAR_9 = PERIODO_ANGULAR_9 := by
  unfold N_PASOS_POR_CICLO PASO_ANGULAR_9 PERIODO_ANGULAR_9
  norm_num

theorem energia_total_en_reposo (r : ℚ) :
    energiaTotalEscalar r 0 = r ^ 2 := by
  unfold energiaTotalEscalar energiaCineticaEscalar energiaRadialEscalar
  ring

theorem momento_angular_en_cero :
    momentoAngularEscalar 0 = 0 := by
  unfold momentoAngularEscalar
  ring

theorem frecuencia_por_periodo :
    frecuenciaHelicoidal * PERIODO_ANGULAR_9 = 1 := by
  unfold frecuenciaHelicoidal PERIODO_ANGULAR_9
  norm_num

end CanonBase9.OsciladorHelicoidal
