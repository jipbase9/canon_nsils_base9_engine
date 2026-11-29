import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.VelocidadLuz

def C9_Q : ℚ := 9
def THETA9_Q : ℚ := 324
def U9_Q : ℚ := 36
def N09_Q : ℚ := 9 / 10
def H9_Q : ℚ := 81 / 16

def velocidadLuzCuadrado : ℚ :=
  C9_Q * C9_Q

def tiempoViajeLuz (d9 : ℚ) : ℚ :=
  d9 / C9_Q

def distanciaViajeLuz (t9 : ℚ) : ℚ :=
  C9_Q * t9

def longitudOndaLuz (f9 : ℚ) : ℚ :=
  C9_Q / f9

def factorLorentzCuadrado (v9 : ℚ) : ℚ :=
  1 / (1 - (v9 * v9) / (C9_Q * C9_Q))

def energiaReposo (m9 : ℚ) : ℚ :=
  m9 * C9_Q * C9_Q

def energiaTotalCuadrado (m9 v9 : ℚ) : ℚ :=
  factorLorentzCuadrado v9 * m9 * m9 * C9_Q * C9_Q * C9_Q * C9_Q

def momentoCuadrado (m9 v9 : ℚ) : ℚ :=
  factorLorentzCuadrado v9 * m9 * m9 * v9 * v9

def energiaFoton (f9 : ℚ) : ℚ :=
  H9_Q * f9

theorem c9_coherente_con_parametros :
    THETA9_Q / 36 = C9_Q ∧ 10 * N09_Q = C9_Q ∧ U9_Q / 4 = C9_Q := by
  unfold THETA9_Q N09_Q U9_Q C9_Q
  norm_num

theorem c9_cuadrado_vale_81 :
    velocidadLuzCuadrado = 81 := by
  unfold velocidadLuzCuadrado C9_Q
  norm_num

theorem tiempo_y_distancia_luz_inversos (t9 : ℚ) :
    tiempoViajeLuz (distanciaViajeLuz t9) = t9 := by
  unfold tiempoViajeLuz distanciaViajeLuz C9_Q
  norm_num

theorem energia_reposo_unidad :
    energiaReposo 1 = 81 := by
  unfold energiaReposo C9_Q
  norm_num

end CanonBase9.VelocidadLuz
