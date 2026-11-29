import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.Series

def PHI9_Q : ℚ := 16 / 9
def PI9_Q : ℚ := 256 / 81
def THETA9_Q : ℚ := 324
def U9_Q : ℚ := 36

def fibonacciHelicoidalTerm (n : Nat) : ℚ :=
  PHI9_Q ^ n

def sucesionGeometricaTerm (a r : ℚ) (n : Nat) : ℚ :=
  a * (r ^ n)

def sucesionAritmeticaTerm (a d : ℚ) (n : Nat) : ℚ :=
  a + (n : ℚ) * d

def sumaGeometricaFinita (a r : ℚ) (n : Nat) : ℚ :=
  a * (1 - r ^ n) / (1 - r)

theorem fibonacci_cero_es_uno :
    fibonacciHelicoidalTerm 0 = 1 := by
  unfold fibonacciHelicoidalTerm
  simp

theorem fibonacci_uno_es_phi9 :
    fibonacciHelicoidalTerm 1 = 16 / 9 := by
  unfold fibonacciHelicoidalTerm PHI9_Q
  norm_num

theorem fibonacci_dos_es_pi9 :
    fibonacciHelicoidalTerm 2 = PI9_Q := by
  unfold fibonacciHelicoidalTerm PHI9_Q PI9_Q
  norm_num

theorem sucesion_aritmetica_en_cero (a d : ℚ) :
    sucesionAritmeticaTerm a d 0 = a := by
  unfold sucesionAritmeticaTerm
  simp

theorem suma_geometrica_un_termino (a r : ℚ) (hr : 1 - r ≠ 0) :
    sumaGeometricaFinita a r 1 = a := by
  unfold sumaGeometricaFinita
  field_simp [hr]

end CanonBase9.Series
