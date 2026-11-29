import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.TratadoAritmetica

def PI9_Q : ℚ := 256 / 81
def PHI9_Q : ℚ := 16 / 9
def T9_Q : ℚ := 1 / 3
def CS9_Q : ℚ := 342

def digitoValidoBase9 (d : ℤ) : Prop :=
  0 ≤ d ∧ d ≤ 8

def expandirBase9TresCifras (c2 c1 c0 : ℤ) : ℤ :=
  c2 * (9 ^ 2) + c1 * 9 + c0

def raizDigitalMod8 (a : ℤ) : ℤ :=
  a % 8

theorem expansion_123_base9_es_102 :
    expandirBase9TresCifras 1 2 3 = 102 := by
  unfold expandirBase9TresCifras
  norm_num

theorem suma_123_y_456_base9_en_base10 :
    expandirBase9TresCifras 1 2 3 + expandirBase9TresCifras 4 5 6 =
      expandirBase9TresCifras 5 8 0 := by
  unfold expandirBase9TresCifras
  norm_num

theorem resta_456_menos_123_base9 :
    expandirBase9TresCifras 4 5 6 - expandirBase9TresCifras 1 2 3 =
      expandirBase9TresCifras 3 3 3 := by
  unfold expandirBase9TresCifras
  norm_num

theorem cierre_y_distributividad_q (a b c : ℚ) :
    a * (b + c) = a * b + a * c ∧ a + b = b + a ∧ a - a = 0 := by
  refine ⟨?_, ?_, ?_⟩
  · ring
  · ring
  · ring

theorem inverso_multiplicativo_q (b : ℚ) (hb : b ≠ 0) :
    b * b⁻¹ = 1 := by
  field_simp [hb]

theorem unidad_cierre_9_y_cs9 :
    ((9 : ℚ) * 1 = 9) ∧ CS9_Q = 342 := by
  unfold CS9_Q
  norm_num

end CanonBase9.TratadoAritmetica
