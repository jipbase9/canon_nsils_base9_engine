import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false

namespace CanonBase9.MilenioYangMills

def PHI9_Q : ℚ := 16 / 9
def PI9_Q : ℚ := 256 / 81
def THETA9_Q : ℚ := 324
def U9_Q : ℚ := 36
def BASE_FREQ_Q : ℚ := 81 / 2

def gapMasaK (k : Nat) : ℚ :=
  BASE_FREQ_Q * (PHI9_Q ^ k)

def tensionCuerdaK (k : Nat) : ℚ :=
  9 * (PHI9_Q ^ k)

theorem relacion_pi9_phi9_cuadrado :
    PI9_Q = PHI9_Q ^ 2 := by
  unfold PI9_Q PHI9_Q
  norm_num

theorem gap_masa_k1_es_72_y_positivo :
    gapMasaK 1 = 72 ∧ 0 < gapMasaK 1 := by
  unfold gapMasaK BASE_FREQ_Q PHI9_Q
  norm_num

theorem conexiones_gap_masa_k1 :
    gapMasaK 1 = 2 * U9_Q ∧
    gapMasaK 1 * 9 = 648 ∧
    gapMasaK 1 * (9 / 2) = THETA9_Q := by
  unfold gapMasaK BASE_FREQ_Q PHI9_Q U9_Q THETA9_Q
  norm_num

theorem tension_cuerda_k1_es_16 :
    tensionCuerdaK 1 = 16 := by
  unfold tensionCuerdaK PHI9_Q
  norm_num

theorem multiplo_de_u9_en_gap (m : ℤ) :
    ∃ k_u9 : ℤ, gapMasaK 1 * (m : ℚ) = U9_Q * (k_u9 : ℚ) := by
  refine ⟨2 * m, ?_⟩
  have h72 : gapMasaK 1 = 72 := by
    unfold gapMasaK BASE_FREQ_Q PHI9_Q
    norm_num
  rw [h72]
  unfold U9_Q
  push_cast
  ring

end CanonBase9.MilenioYangMills
