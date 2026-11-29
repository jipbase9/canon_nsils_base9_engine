import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false



/-!
Módulo `AlgebraAbstracta` del framework Canon Base 9 en aritmética exacta.
-/

namespace CanonBase9.AlgebraAbstracta

def PHI9_Q : ℚ := 16 / 9

def sumaMod (n a b : Nat) : Nat :=
  (a + b) % n

def mulMod (n a b : Nat) : Nat :=
  (a * b) % n

def esCoprimoMod9 (a : Nat) : Bool :=
  Nat.gcd a 9 == 1

def esHomomorfismoAditivoMod9 (f : Nat → Nat) (a b : Nat) : Prop :=
  f (sumaMod 9 a b) = sumaMod 9 (f a) (f b)

theorem suma_mod9_conmutativa (a b : Nat) :
    sumaMod 9 a b = sumaMod 9 b a := by
  unfold sumaMod
  rw [Nat.add_comm]

theorem suma_mod9_asociativa (a b c : Nat) :
    sumaMod 9 (sumaMod 9 a b) c = sumaMod 9 a (sumaMod 9 b c) := by
  unfold sumaMod
  omega

theorem suma_mod9_neutro_derecha (a : Nat) :
    sumaMod 9 a 0 = a % 9 := by
  unfold sumaMod
  simp

theorem mul_mod9_conmutativa (a b : Nat) :
    mulMod 9 a b = mulMod 9 b a := by
  unfold mulMod
  rw [Nat.mul_comm]

theorem mul_mod9_neutro_derecha (a : Nat) :
    mulMod 9 a 1 = a % 9 := by
  unfold mulMod
  simp

theorem coprimo_mod9_dos :
    esCoprimoMod9 2 = true := by
  unfold esCoprimoMod9
  decide

theorem no_coprimo_mod9_tres :
    esCoprimoMod9 3 = false := by
  unfold esCoprimoMod9
  decide

theorem resto_dos_a_la_nueve_mod9 :
    (2 ^ 9) % 9 = 8 := by
  norm_num

theorem phi9_no_nulo :
    PHI9_Q ≠ 0 := by
  unfold PHI9_Q
  norm_num

end CanonBase9.AlgebraAbstracta
