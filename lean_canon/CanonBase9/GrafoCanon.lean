import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.GrafoCanon

structure NodoCanon where
  nombre : String
  valor : ℚ
  frecuencia : Nat
  grado : Nat
  deriving Repr, DecidableEq

structure AristaCanon where
  origen : String
  destino : String
  peso : ℚ
  deriving Repr, DecidableEq

def mismosValores (v1 v2 : ℚ) : Prop :=
  v1 = v2

def gradoTotalPar (nodos : List NodoCanon) : Nat :=
  (nodos.map (fun n => n.grado)).sum

def sumaFrecuencias (nodos : List NodoCanon) : Nat :=
  (nodos.map (fun n => n.frecuencia)).sum

theorem equivalencia_reflexiva (v : ℚ) :
    mismosValores v v := by
  rfl

theorem equivalencia_simetrica (v1 v2 : ℚ) (h : mismosValores v1 v2) :
    mismosValores v2 v1 := by
  exact h.symm

theorem suma_frecuencias_ejemplo :
    sumaFrecuencias [⟨"e9", 9, 10, 3⟩, ⟨"phi9", 16 / 9, 5, 2⟩] = 15 := by
  unfold sumaFrecuencias
  norm_num

theorem grado_total_ejemplo :
    gradoTotalPar [⟨"e9", 9, 10, 3⟩, ⟨"phi9", 16 / 9, 5, 2⟩] = 5 := by
  unfold gradoTotalPar
  norm_num

end CanonBase9.GrafoCanon
