import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false



/-!
Módulo `Algoritmos` del framework Canon Base 9 en aritmética exacta.
-/

namespace CanonBase9.Algoritmos

def PHI9_Q : ℚ := 16 / 9

def fibonacciDP : Nat → Nat
  | 0 => 0
  | 1 => 1
  | n + 2 => fibonacciDP n + fibonacciDP (n + 1)

def busquedaLinealAux (xs : List ℚ) (objetivo : ℚ) (idx : Int) : Int :=
  match xs with
  | [] => -1
  | x :: rest =>
      if x = objetivo then idx
      else busquedaLinealAux rest objetivo (idx + 1)

def busquedaLineal (xs : List ℚ) (objetivo : ℚ) : Int :=
  busquedaLinealAux xs objetivo 0

def ordenamientoHelicoidal (xs : List ℚ) : List ℚ :=
  xs.mergeSort (fun a b => decide (a ≤ b))

theorem fibonacci_dp_cero :
    fibonacciDP 0 = 0 := by
  rfl

theorem fibonacci_dp_uno :
    fibonacciDP 1 = 1 := by
  rfl

theorem fibonacci_dp_seis :
    fibonacciDP 6 = 8 := by
  decide

theorem busqueda_lineal_vacia (objetivo : ℚ) :
    busquedaLineal [] objetivo = -1 := by
  rfl

theorem busqueda_lineal_encontrada :
    busquedaLineal [10, 20, 30] 20 = 1 := by
  decide

theorem busqueda_lineal_no_encontrada :
    busquedaLineal [10, 20, 30] 99 = -1 := by
  decide

theorem ordenamiento_helicoidal_longitud (xs : List ℚ) :
    (ordenamientoHelicoidal xs).length = xs.length := by
  unfold ordenamientoHelicoidal
  simp

end CanonBase9.Algoritmos
