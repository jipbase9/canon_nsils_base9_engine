import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false

namespace CanonBase9.MilenioRiemann

def PHI9_Q : ℚ := 16 / 9
def PI9_Q : ℚ := 256 / 81
def THETA9_Q : ℚ := 324
def U9_Q : ℚ := 36
def CRIT_BASE_Q : ℚ := 81 / 4
def ZETA_BASE_Q : ℚ := 81 / 2

def frecCriticaK (k : Nat) : ℚ :=
  CRIT_BASE_Q * (PHI9_Q ^ k)

def frecCeroK1 (t9 : ℚ) : ℚ :=
  ZETA_BASE_Q * t9 * PHI9_Q

theorem relacion_pi9_phi9_cuadrado :
    PI9_Q = PHI9_Q ^ 2 := by
  unfold PI9_Q PHI9_Q
  norm_num

theorem frecuencia_critica_k1_es_u9 :
    frecCriticaK 1 = 36 ∧ frecCriticaK 1 = U9_Q := by
  unfold frecCriticaK CRIT_BASE_Q PHI9_Q U9_Q
  norm_num

theorem conexiones_frecuencia_critica :
    frecCriticaK 1 * 9 = THETA9_Q ∧
    frecCriticaK 1 * 2 = 72 := by
  unfold frecCriticaK CRIT_BASE_Q PHI9_Q THETA9_Q
  norm_num

theorem ceros_primeros_k1 :
    frecCeroK1 1 = 72 ∧
    frecCeroK1 2 = 144 ∧
    frecCeroK1 3 = 216 ∧
    frecCeroK1 4 = 288 := by
  unfold frecCeroK1 ZETA_BASE_Q PHI9_Q
  norm_num

theorem multiplo_de_u9_en_cero (t9 : ℤ) :
    ∃ m : ℤ, frecCeroK1 (t9 : ℚ) = U9_Q * (m : ℚ) := by
  refine ⟨2 * t9, ?_⟩
  unfold frecCeroK1 ZETA_BASE_Q PHI9_Q U9_Q
  push_cast
  ring

end CanonBase9.MilenioRiemann
