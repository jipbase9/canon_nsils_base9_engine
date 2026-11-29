import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.Vectores

def PHI9_Q : ℚ := 16 / 9
def THETA9_Q : ℚ := 324
def U9_Q : ℚ := 36
def N_NOTAS_CROMATICAS : ℤ := 12
def ANGULO_POR_NOTA : ℤ := 27

structure Vector3_9 where
  x : ℚ
  y : ℚ
  z : ℚ
  deriving DecidableEq, Repr

def sumarV3 (u v : Vector3_9) : Vector3_9 :=
  { x := u.x + v.x, y := u.y + v.y, z := u.z + v.z }

def restarV3 (u v : Vector3_9) : Vector3_9 :=
  { x := u.x - v.x, y := u.y - v.y, z := u.z - v.z }

def escalarV3 (c : ℚ) (v : Vector3_9) : Vector3_9 :=
  { x := c * v.x, y := c * v.y, z := c * v.z }

def productoPuntoV3 (u v : Vector3_9) : ℚ :=
  u.x * v.x + u.y * v.y + u.z * v.z

def normaCuadradoV3 (v : Vector3_9) : ℚ :=
  productoPuntoV3 v v

def productoCruzV3 (u v : Vector3_9) : Vector3_9 :=
  { x := u.y * v.z - u.z * v.y
  , y := u.z * v.x - u.x * v.z
  , z := u.x * v.y - u.y * v.x }

def radioCapa3x3 (rBase : ℚ) (capa : Nat) : ℚ :=
  rBase * (PHI9_Q ^ (capa / 3))

theorem reticula_cromatica_cierra_theta9 :
    N_NOTAS_CROMATICAS * ANGULO_POR_NOTA = 324 := by
  unfold N_NOTAS_CROMATICAS ANGULO_POR_NOTA
  norm_num

theorem producto_punto_conmutativo (u v : Vector3_9) :
    productoPuntoV3 u v = productoPuntoV3 v u := by
  unfold productoPuntoV3
  ring

theorem norma_cuadrado_no_negativa (v : Vector3_9) :
    0 ≤ normaCuadradoV3 v := by
  unfold normaCuadradoV3 productoPuntoV3
  have hx : 0 ≤ v.x * v.x := mul_self_nonneg v.x
  have hy : 0 ≤ v.y * v.y := mul_self_nonneg v.y
  have hz : 0 ≤ v.z * v.z := mul_self_nonneg v.z
  linarith

theorem producto_cruz_antisimetrico_x (u v : Vector3_9) :
    (productoCruzV3 u v).x = -(productoCruzV3 v u).x := by
  unfold productoCruzV3
  ring

theorem radio_capa_cero (rBase : ℚ) :
    radioCapa3x3 rBase 0 = rBase := by
  unfold radioCapa3x3
  simp

end CanonBase9.Vectores
