import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.Fibonacci

def PHI9_Q : ℚ := 16 / 9
def PI9_Q : ℚ := 256 / 81
def F0_Q : ℚ := 81 / 2

def fibonacciHelicoidal (n : Nat) : ℚ :=
  PHI9_Q ^ n

def fibonacciBinet (n : Nat) : ℚ :=
  PHI9_Q ^ n

def fibonacciInversa (n : Nat) : ℚ :=
  F0_Q * (PHI9_Q ^ n)⁻¹

theorem fibonacci_cero :
    fibonacciHelicoidal 0 = 1 := by
  unfold fibonacciHelicoidal
  simp

theorem fibonacci_uno :
    fibonacciHelicoidal 1 = 16 / 9 := by
  unfold fibonacciHelicoidal PHI9_Q
  norm_num

theorem fibonacci_dos_es_pi9 :
    fibonacciHelicoidal 2 = PI9_Q := by
  unfold fibonacciHelicoidal PHI9_Q PI9_Q
  norm_num

theorem fibonacci_binet_equivale (n : Nat) :
    fibonacciBinet n = fibonacciHelicoidal n := by
  rfl

theorem fibonacci_multiplicativa (m n : Nat) :
    fibonacciHelicoidal (m + n) = fibonacciHelicoidal m * fibonacciHelicoidal n := by
  unfold fibonacciHelicoidal
  exact pow_add PHI9_Q m n

theorem fibonacci_inversa_cero :
    fibonacciInversa 0 = 81 / 2 := by
  unfold fibonacciInversa F0_Q
  norm_num

end CanonBase9.Fibonacci
