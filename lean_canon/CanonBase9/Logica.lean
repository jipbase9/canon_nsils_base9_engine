import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.Logica

def UMBRAL_DEFECTO : Nat := 4
def MAX_VALOR_V9 : Nat := 8
def CARDINALIDAD_V9 : ℤ := 9
def PESO_NEUTRO_Q : ℚ := 4 / 9

def neg9 (a : Nat) : Nat :=
  8 - a

def and9 (a b : Nat) : Nat :=
  min a b

def or9 (a b : Nat) : Nat :=
  max a b

def imp9 (a b : Nat) : Nat :=
  max (neg9 a) b

def iff9 (a b : Nat) : Nat :=
  min (imp9 a b) (imp9 b a)

def esVerdadero (a : Nat) (umbral : Nat := UMBRAL_DEFECTO) : Bool :=
  decide (umbral ≤ a)

theorem neg9_involutiva_en_v9 (a : Nat) (ha : a ≤ 8) :
    neg9 (neg9 a) = a := by
  unfold neg9
  omega

theorem and9_conmutativa (a b : Nat) :
    and9 a b = and9 b a := by
  unfold and9
  exact Nat.min_comm a b

theorem or9_conmutativa (a b : Nat) :
    or9 a b = or9 b a := by
  unfold or9
  exact Nat.max_comm a b

theorem imp9_desde_cero (b : Nat) (hb : b ≤ 8) :
    imp9 0 b = 8 := by
  unfold imp9 neg9
  omega

theorem verdad_umbral_cuatro :
    esVerdadero 4 = true ∧ esVerdadero 3 = false := by
  unfold esVerdadero UMBRAL_DEFECTO
  decide

end CanonBase9.Logica
