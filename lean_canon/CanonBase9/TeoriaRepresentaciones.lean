import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.TeoriaRepresentaciones

def PI9_Q : ℚ := 256 / 81

def dimensionSU2 (j : ℚ) : ℚ :=
  2 * j + 1

def trazaDiagonal2 (a d : ℚ) : ℚ :=
  a + d

def escalarDiagonal2 (c a d : ℚ) : ℚ :=
  c * a + c * d

theorem dimension_su2_espin_cero :
    dimensionSU2 0 = 1 := by
  unfold dimensionSU2
  norm_num

theorem dimension_su2_espin_medio :
    dimensionSU2 (1 / 2) = 2 := by
  unfold dimensionSU2
  norm_num

theorem traza_diagonal_conmutativa (a d : ℚ) :
    trazaDiagonal2 a d = trazaDiagonal2 d a := by
  unfold trazaDiagonal2
  ring

theorem escalar_traza_factorizable (c a d : ℚ) :
    escalarDiagonal2 c a d = c * trazaDiagonal2 a d := by
  unfold escalarDiagonal2 trazaDiagonal2
  ring

end CanonBase9.TeoriaRepresentaciones
