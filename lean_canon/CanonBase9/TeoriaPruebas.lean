import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.TeoriaPruebas

inductive TipoExpr where
  | atomo : String → TipoExpr
  | funcion : TipoExpr → TipoExpr → TipoExpr
  | producto : TipoExpr → TipoExpr → TipoExpr
  | suma : TipoExpr → TipoExpr → TipoExpr

structure SecuenteSimple where
  antecedentes : List String
  consecuentes : List String

def axiomaSecuente (a : String) : SecuenteSimple :=
  { antecedentes := [a], consecuentes := [a] }

def terminoIdentidadQ (x : ℚ) : ℚ :=
  x

def terminoComposicionQ (f g : ℚ → ℚ) (x : ℚ) : ℚ :=
  g (f x)

def terminoAplicacionQ (f : ℚ → ℚ) (x : ℚ) : ℚ :=
  f x

theorem identidad_curry_howard {A : Prop} (h : A) : A := by
  exact h

theorem composicion_curry_howard {A B C : Prop} (f : A → B) (g : B → C) (h : A) : C := by
  exact g (f h)

theorem introduccion_conjuncion_ch {A B : Prop} (ha : A) (hb : B) : A ∧ B := by
  exact ⟨ha, hb⟩

theorem eliminacion_conjuncion_izq {A B : Prop} (h : A ∧ B) : A := by
  exact h.1

theorem eliminacion_conjuncion_der {A B : Prop} (h : A ∧ B) : B := by
  exact h.2

theorem composicion_q_coherente (x : ℚ) :
    terminoComposicionQ (fun y => y + 1) (fun y => 2 * y) x = 2 * (x + 1) := by
  unfold terminoComposicionQ
  ring

end CanonBase9.TeoriaPruebas
