import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.DuplicacionCubo

def PHI9_Q : ℚ := 16 / 9

def ladoDuplicado (L1 : ℚ) : ℚ :=
  L1 * PHI9_Q

def volumenCubo (L : ℚ) : ℚ :=
  L ^ 3

def factorVolumenCubo (L1 : ℚ) : ℚ :=
  volumenCubo (ladoDuplicado L1) / volumenCubo L1

theorem volumen_duplicado_identidad (L1 : ℚ) :
    volumenCubo (ladoDuplicado L1) = volumenCubo L1 * (PHI9_Q ^ 3) := by
  unfold volumenCubo ladoDuplicado
  ring

theorem factor_volumen_es_phi9_cubo (L1 : ℚ) (hL1 : L1 ≠ 0) :
    factorVolumenCubo L1 = PHI9_Q ^ 3 := by
  unfold factorVolumenCubo volumenCubo ladoDuplicado PHI9_Q
  have hL13 : L1 ^ 3 ≠ 0 := pow_ne_zero 3 hL1
  field_simp [hL13]

theorem duplicacion_lado_nueve :
    ladoDuplicado 9 = 16 ∧ volumenCubo 9 = 729 ∧ volumenCubo (ladoDuplicado 9) = 4096 := by
  unfold ladoDuplicado volumenCubo PHI9_Q
  norm_num

end CanonBase9.DuplicacionCubo
