import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.RaicesCanonicas

def PRECISION_DEFECTO : Nat := 9 ^ 6
def PRECISION_ALTA : Nat := 9 ^ 9
def PHI9_Q : ℚ := 16 / 9

def potenciaEntera (base : ℚ) (k : Nat) : ℚ :=
  base ^ k

def potenciaRacionalEntera (base : ℚ) (p : Nat) : ℚ :=
  base ^ p

theorem precision_defecto_valor :
    PRECISION_DEFECTO = 531441 := by
  unfold PRECISION_DEFECTO
  norm_num

theorem precision_alta_valor :
    PRECISION_ALTA = 387420489 := by
  unfold PRECISION_ALTA
  norm_num

theorem raiz_cuadrada_16_exacta :
    (4 : ℚ) ^ 2 = 16 := by
  norm_num

theorem raiz_cubica_27_exacta :
    (3 : ℚ) ^ 3 = 27 := by
  norm_num

theorem phi9_cuadrado_valor :
    potenciaEntera PHI9_Q 2 = 256 / 81 := by
  unfold potenciaEntera PHI9_Q
  norm_num

end CanonBase9.RaicesCanonicas
