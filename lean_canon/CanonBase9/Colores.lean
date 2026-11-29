import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.Colores

def NIVELES_RGB9 : ℤ := 9
def THETA9_Q : ℚ := 324
def PHI9_Q : ℚ := 16 / 9

structure ColorRGB9 where
  r : ℚ
  g : ℚ
  b : ℚ
  deriving DecidableEq, Repr

def canalRGB9aRGB10 (c9 : ℚ) : ℚ :=
  c9 * 255 / 8

def mezclarCanal9 (c1 c2 : ℚ) (k : Nat) : ℚ :=
  (c1 + c2) * (PHI9_Q ^ k) / 2

def mezclarColor9 (u v : ColorRGB9) (k : Nat) : ColorRGB9 :=
  { r := mezclarCanal9 u.r v.r k
  , g := mezclarCanal9 u.g v.g k
  , b := mezclarCanal9 u.b v.b k }

theorem negro_a_rgb10_es_cero :
    canalRGB9aRGB10 0 = 0 := by
  unfold canalRGB9aRGB10
  norm_num

theorem blanco_a_rgb10_es_255 :
    canalRGB9aRGB10 8 = 255 := by
  unfold canalRGB9aRGB10
  norm_num

theorem mezcla_canal_conmutativa (c1 c2 : ℚ) (k : Nat) :
    mezclarCanal9 c1 c2 k = mezclarCanal9 c2 c1 k := by
  unfold mezclarCanal9
  ring

theorem mezcla_mismo_canal_ciclo_cero (c : ℚ) :
    mezclarCanal9 c c 0 = c := by
  unfold mezclarCanal9
  simp

end CanonBase9.Colores
