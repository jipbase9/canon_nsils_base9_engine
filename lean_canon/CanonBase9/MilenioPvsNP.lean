import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false

namespace CanonBase9.MilenioPvsNP

def PHI9_Q : ℚ := 16 / 9
def PI9_Q : ℚ := 256 / 81
def BASE_FREQ_Q : ℚ := 81 / 2
def N_STAR_Q : ℚ := 6561
def FREC_FRONTERA_Q : ℚ := 472392

def frecTamanoK1 (n9 : ℚ) : ℚ :=
  BASE_FREQ_Q * n9 * PHI9_Q

theorem relacion_pi9_phi9_cuadrado :
    PI9_Q = PHI9_Q ^ 2 := by
  unfold PI9_Q PHI9_Q
  norm_num

theorem identidades_frontera_n_star :
    N_STAR_Q = ((9 : ℚ) ^ 4) ∧
    N_STAR_Q = ((81 : ℚ) ^ 2) ∧
    N_STAR_Q = ((3 : ℚ) ^ 8) ∧
    ((9 : ℚ) ^ 4) ≠ 243 := by
  unfold N_STAR_Q
  norm_num

theorem frecuencia_frontera_k1 :
    frecTamanoK1 N_STAR_Q = FREC_FRONTERA_Q ∧
    FREC_FRONTERA_Q = 8 * 59049 ∧
    FREC_FRONTERA_Q = ((2 : ℚ) ^ 3) * ((3 : ℚ) ^ 10) := by
  unfold frecTamanoK1 N_STAR_Q FREC_FRONTERA_Q BASE_FREQ_Q PHI9_Q
  norm_num

theorem tabla_frecuencias_p_vs_np_k1 :
    frecTamanoK1 1 = 72 ∧
    frecTamanoK1 9 = 648 ∧
    frecTamanoK1 81 = 5832 ∧
    frecTamanoK1 729 = 52488 ∧
    frecTamanoK1 6561 = 472392 ∧
    frecTamanoK1 59049 = 4251528 := by
  unfold frecTamanoK1 BASE_FREQ_Q PHI9_Q
  norm_num

theorem transicion_por_frontera (n9 : ℚ) :
    (n9 ≤ N_STAR_Q) ∨ (N_STAR_Q < n9) := by
  exact le_or_gt n9 N_STAR_Q

end CanonBase9.MilenioPvsNP
