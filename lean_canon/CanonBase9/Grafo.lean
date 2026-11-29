import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false



/-!
Módulo `Grafo` del framework Canon Base 9 en aritmética exacta.
-/

namespace CanonBase9.Grafo

def reticula36 : List ℤ :=
  [0, 36, 72, 108, 144, 180, 216, 252, 288, 324]

def enReticula36 (ang : ℤ) : Prop :=
  ang ∈ reticula36

def phi9 : ℚ := 16 / 9
def psi9 : ℚ := 3 / 16
def delta9 : ℚ := 229 / 144
def pi9 : ℚ := 256 / 81
def t9 : ℚ := 1 / 3
def e9 : ℚ := 9
def n09 : ℚ := 9 / 10
def f0 : ℚ := 81 / 2
def cs9 : ℚ := 342
def c9 : ℚ := 9
def u9 : ℚ := 36
def theta9 : ℚ := 324

def v9 : ℚ := 9
def h9 : ℚ := 81 / 16
def h09 : ℚ := 1 / 9
def tcmb9 : ℚ := 81 / 4
def pitagoricaAlgebra : ℚ := 80 / 81
def negCero : ℚ := 8
def i9Val : ℚ := 0

theorem longitud_reticula36 :
    reticula36.length = 10 := by
  rfl

theorem paso_36_en_reticula :
    enReticula36 36 := by
  unfold enReticula36 reticula36
  simp

theorem theta9_en_reticula :
    enReticula36 324 := by
  unfold enReticula36 reticula36
  simp

theorem phi9_por_psi9 :
    phi9 * psi9 = 3 / 9 := by
  unfold phi9 psi9
  norm_num

theorem pi9_es_phi9_cuadrado :
    pi9 = phi9 * phi9 := by
  unfold pi9 phi9
  norm_num

theorem pitagorica_estructura_valor :
    pitagoricaAlgebra = 80 / 81 := by
  unfold pitagoricaAlgebra
  rfl

end CanonBase9.Grafo
