import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.TeoriaCategorias

structure CategoriaSimple (Obj : Type) (Mor : Obj → Obj → Type) where
  idMor : (a : Obj) → Mor a a
  compMor : {a b c : Obj} → Mor b c → Mor a b → Mor a c
  id_comp : {a b : Obj} → (f : Mor a b) → compMor (idMor b) f = f
  comp_id : {a b : Obj} → (f : Mor a b) → compMor f (idMor a) = f

structure FunctorSimple {ObjC ObjD : Type} {MorC : ObjC → ObjC → Type} {MorD : ObjD → ObjD → Type}
    (C : CategoriaSimple ObjC MorC) (D : CategoriaSimple ObjD MorD) where
  mapObj : ObjC → ObjD
  mapMor : {a b : ObjC} → MorC a b → MorD (mapObj a) (mapObj b)
  map_id : (a : ObjC) → mapMor (C.idMor a) = D.idMor (mapObj a)
  map_comp : {a b c : ObjC} → (g : MorC b c) → (f : MorC a b) →
    mapMor (C.compMor g f) = D.compMor (mapMor g) (mapMor f)

def functorIdentidad {Obj : Type} {Mor : Obj → Obj → Type}
    (C : CategoriaSimple Obj Mor) : FunctorSimple C C where
  mapObj := fun x => x
  mapMor := fun f => f
  map_id := fun _ => rfl
  map_comp := fun _ _ => rfl

def productoCategoricoQ (a b : ℚ) : ℚ × ℚ :=
  (a, b)

def coproductoCategoricoQ (a b : ℚ) : ℚ × ℚ :=
  (a, b)

theorem identidad_aplica_objeto {Obj : Type} {Mor : Obj → Obj → Type}
    (C : CategoriaSimple Obj Mor) (x : Obj) :
    (functorIdentidad C).mapObj x = x := by
  rfl

theorem identidad_aplica_morfismo {Obj : Type} {Mor : Obj → Obj → Type}
    (C : CategoriaSimple Obj Mor) {a b : Obj} (f : Mor a b) :
    (functorIdentidad C).mapMor f = f := by
  rfl

theorem producto_primera_coord (a b : ℚ) :
    (productoCategoricoQ a b).1 = a := by
  rfl

theorem producto_segunda_coord (a b : ℚ) :
    (productoCategoricoQ a b).2 = b := by
  rfl

end CanonBase9.TeoriaCategorias
