import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false

namespace CanonBase9.MilenioHodge

def PHI9_Q : ℚ := 16 / 9
def PI9_Q : ℚ := 256 / 81
def BASE_FREQ_Q : ℚ := 81 / 2
def U9_Q : ℚ := 36

def frecHodgeK (p q : ℚ) (k : Nat) : ℚ :=
  BASE_FREQ_Q * (p + q) * (PHI9_Q ^ k)

def frecHodgeK1 (p q : ℚ) : ℚ :=
  72 * (p + q)

theorem relacion_pi9_phi9_cuadrado :
    PI9_Q = PHI9_Q ^ 2 := by
  unfold PI9_Q PHI9_Q
  norm_num

theorem equivalencia_frec_hodge_k1 (p q : ℚ) :
    frecHodgeK p q 1 = frecHodgeK1 p q := by
  unfold frecHodgeK frecHodgeK1 BASE_FREQ_Q PHI9_Q
  ring

theorem tabla_clases_pp_k1 :
    frecHodgeK 1 1 1 = 144 ∧
    frecHodgeK 2 2 1 = 288 ∧
    frecHodgeK 3 3 1 = 432 ∧
    frecHodgeK 4 4 1 = 576 ∧
    frecHodgeK 5 5 1 = 720 := by
  unfold frecHodgeK BASE_FREQ_Q PHI9_Q
  norm_num

theorem multiplo_de_u9_en_clase_pp (m : ℤ) :
    ∃ k_u9 : ℤ, frecHodgeK1 (m : ℚ) (m : ℚ) = U9_Q * (k_u9 : ℚ) := by
  refine ⟨4 * m, ?_⟩
  unfold frecHodgeK1 U9_Q
  push_cast
  ring

end CanonBase9.MilenioHodge
