import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false



/-!
Módulo `TeoriaNumeros` del framework Canon Base 9 en aritmética exacta.
-/

namespace CanonBase9.TeoriaNumeros

def base9 : ℤ := 9
def raizMax9 : ℤ := 8
def divisores9 : List ℤ := [1, 3, 9, 27, 81]
def atractor9 : ℚ := 81 / 2

def raizDigital9 (n : ℤ) : ℤ := n % 8

def esDivisiblePor3 (n : ℤ) : Bool := n % 3 == 0

def esDivisiblePor9 (n : ℤ) : Bool := n % 9 == 0

def esPrimoHelicoidal (n : ℤ) : Prop :=
  n = 3 ∨ (n ≥ 2 ∧ n % 3 ≠ 0 ∧ Nat.Prime n.toNat)

theorem raiz_digital_ocho :
    raizDigital9 8 = 0 := by
  unfold raizDigital9
  norm_num

theorem raiz_digital_nueve :
    raizDigital9 9 = 1 := by
  unfold raizDigital9
  norm_num

theorem tres_es_primo_helicoidal :
    esPrimoHelicoidal 3 := by
  unfold esPrimoHelicoidal
  left
  rfl

theorem cinco_es_primo_helicoidal :
    esPrimoHelicoidal 5 := by
  unfold esPrimoHelicoidal
  right
  refine ⟨by norm_num, by norm_num, by decide⟩

theorem nueve_no_divisible_por_3_falso :
    esDivisiblePor9 9 = true := by
  unfold esDivisiblePor9
  decide

theorem atractor_es_81_medios :
    atractor9 = 81 / 2 := by
  unfold atractor9
  rfl

end CanonBase9.TeoriaNumeros
