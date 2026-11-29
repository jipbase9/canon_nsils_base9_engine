import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false



/-!
Módulo `AnalisisComplejo` del framework Canon Base 9 en aritmética exacta.
-/

namespace CanonBase9.AnalisisComplejo

def PHI9_Q : ℚ := 16 / 9
def PI9_Q : ℚ := 256 / 81
def E9_AC : ℚ := 9
def THETA9_Q : ℚ := 324
def U9_Q : ℚ := 36

abbrev ComplejoQ := ℚ × ℚ

def sumaCompleja (z1 z2 : ComplejoQ) : ComplejoQ :=
  (z1.1 + z2.1, z1.2 + z2.2)

def restaCompleja (z1 z2 : ComplejoQ) : ComplejoQ :=
  (z1.1 - z2.1, z1.2 - z2.2)

def productoComplejo (z1 z2 : ComplejoQ) : ComplejoQ :=
  (z1.1 * z2.1 - z1.2 * z2.2, z1.1 * z2.2 + z1.2 * z2.1)

def conjugadoComplejo (z : ComplejoQ) : ComplejoQ :=
  (z.1, -z.2)

def moduloComplejoCuadrado (z : ComplejoQ) : ℚ :=
  z.1 ^ 2 + z.2 ^ 2

theorem suma_compleja_conmutativa (z1 z2 : ComplejoQ) :
    sumaCompleja z1 z2 = sumaCompleja z2 z1 := by
  unfold sumaCompleja
  ext <;> exact add_comm _ _

theorem producto_complejo_conmutativa (z1 z2 : ComplejoQ) :
    productoComplejo z1 z2 = productoComplejo z2 z1 := by
  unfold productoComplejo
  ext <;> ring

theorem conjugado_involutivo (z : ComplejoQ) :
    conjugadoComplejo (conjugadoComplejo z) = z := by
  unfold conjugadoComplejo
  ext <;> simp

theorem producto_por_conjugado_es_modulo_cuadrado (z : ComplejoQ) :
    (productoComplejo z (conjugadoComplejo z)).1 = moduloComplejoCuadrado z ∧
    (productoComplejo z (conjugadoComplejo z)).2 = 0 := by
  unfold productoComplejo conjugadoComplejo moduloComplejoCuadrado
  constructor <;> ring

theorem modulo_cuadrado_no_negativo (z : ComplejoQ) :
    0 ≤ moduloComplejoCuadrado z := by
  unfold moduloComplejoCuadrado
  positivity

end CanonBase9.AnalisisComplejo
