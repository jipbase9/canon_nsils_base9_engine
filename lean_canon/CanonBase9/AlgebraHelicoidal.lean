import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false



/-!
Módulo `AlgebraHelicoidal` del framework Canon Base 9 en aritmética exacta.
-/

namespace CanonBase9.AlgebraHelicoidal

def BASE_9 : ℚ := 9
def PHI9_Q : ℚ := 16 / 9
def PI9_Q : ℚ := 256 / 81
def T9_Q : ℚ := 1 / 3
def DELTA9_Q : ℚ := 9 / 10
def THETA9_Q : ℚ := 324
def CS9_Q : ℚ := 342
def FACTOR_ROT_9 : ℚ := 9 / 8
def OMEGA9_CUAD : ℚ := 80 / 81

structure NumeroHelicoidal where
  a : ℤ
  b : ℤ
  c : ℤ
  d : ℤ
  e : ℤ
  deriving DecidableEq, Repr

def unoHelicoidal : NumeroHelicoidal :=
  ⟨0, 0, 0, 0, 0⟩

def mulHelicoidal (x y : NumeroHelicoidal) : NumeroHelicoidal :=
  ⟨x.a + y.a, x.b + y.b, x.c + y.c, x.d + y.d, x.e + y.e⟩

def invHelicoidal (x : NumeroHelicoidal) : NumeroHelicoidal :=
  ⟨-x.a, -x.b, -x.c, -x.d, -x.e⟩

def divHelicoidal (x y : NumeroHelicoidal) : NumeroHelicoidal :=
  mulHelicoidal x (invHelicoidal y)

def valorHelicoidal (x : NumeroHelicoidal) : ℚ :=
  (BASE_9 ^ x.a) * (PHI9_Q ^ x.b) * (PI9_Q ^ x.c) * (T9_Q ^ x.d) * (DELTA9_Q ^ x.e)

def ecuacionDiferencialLazoAH9 (y : ℚ) : ℚ :=
  -OMEGA9_CUAD * y

theorem pi9_es_phi9_cuadrado :
    PI9_Q = PHI9_Q ^ 2 := by
  unfold PI9_Q PHI9_Q
  norm_num

theorem valor_uno_helicoidal :
    valorHelicoidal unoHelicoidal = 1 := by
  unfold valorHelicoidal unoHelicoidal
  simp

theorem mul_helicoidal_conmutativa (x y : NumeroHelicoidal) :
    mulHelicoidal x y = mulHelicoidal y x := by
  rcases x with ⟨ax, bx, cx, dx, ex⟩
  rcases y with ⟨ay, by_, cy, dy, ey⟩
  unfold mulHelicoidal
  simp [add_comm]

theorem mul_helicoidal_asociativa (x y z : NumeroHelicoidal) :
    mulHelicoidal (mulHelicoidal x y) z = mulHelicoidal x (mulHelicoidal y z) := by
  rcases x with ⟨ax, bx, cx, dx, ex⟩
  rcases y with ⟨ay, by_, cy, dy, ey⟩
  rcases z with ⟨az, bz, cz, dz, ez⟩
  unfold mulHelicoidal
  simp [add_assoc]

theorem mul_helicoidal_uno_derecha (x : NumeroHelicoidal) :
    mulHelicoidal x unoHelicoidal = x := by
  unfold mulHelicoidal unoHelicoidal
  cases x
  simp

theorem inv_helicoidal_involutiva (x : NumeroHelicoidal) :
    invHelicoidal (invHelicoidal x) = x := by
  unfold invHelicoidal
  cases x
  simp

theorem edo_lazo_ah9_en_cero :
    ecuacionDiferencialLazoAH9 0 = 0 := by
  unfold ecuacionDiferencialLazoAH9
  simp

end CanonBase9.AlgebraHelicoidal
