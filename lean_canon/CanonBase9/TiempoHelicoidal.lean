import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.TiempoHelicoidal

def PHI9_Q : ℚ := 16 / 9
def PI9_Q : ℚ := 256 / 81
def THETA9_Q : ℚ := 324
def U9_Q : ℚ := 36
def E9_Q : ℚ := 9
def T9_Q : ℚ := 1 / 3
def N09_Q : ℚ := 9 / 10
def F0_Q : ℚ := 81 / 2
def T_UC_Q : ℚ := 54

def tiempoBase9 (t10 : ℚ) : ℚ :=
  t10 * N09_Q

def tiempoBase10 (t9 : ℚ) : ℚ :=
  t9 / N09_Q

def periodoDesdeFrecuencia (f9 : ℚ) : ℚ :=
  1 / f9

def tiempoCanonico (t9 : ℚ) : ℚ :=
  t9 / T_UC_Q

def tiempoDesdeCanonico (tCan : ℚ) : ℚ :=
  tCan * T_UC_Q

def periodoMAS (omega9 : ℚ) : ℚ :=
  2 * PI9_Q / omega9

def periodoPenduloCuadrado (l9 g9 : ℚ) : ℚ :=
  4 * PI9_Q * PI9_Q * l9 / g9

def vidaMedia (lambda9 : ℚ) : ℚ :=
  1 / lambda9

theorem conversion_tiempo_ida_vuelta (t10 : ℚ) :
    tiempoBase10 (tiempoBase9 t10) = t10 := by
  unfold tiempoBase10 tiempoBase9 N09_Q
  norm_num

theorem conversion_canonico_ida_vuelta (tCan : ℚ) :
    tiempoCanonico (tiempoDesdeCanonico tCan) = tCan := by
  unfold tiempoCanonico tiempoDesdeCanonico T_UC_Q
  norm_num

theorem vida_media_inversa_frecuencia (f9 : ℚ) (hf : f9 ≠ 0) :
    vidaMedia (periodoDesdeFrecuencia f9) = f9 := by
  unfold vidaMedia periodoDesdeFrecuencia
  field_simp [hf]

theorem octava_tres_frecuencia_base9 :
    F0_Q * (2 ^ 3) = 324 := by
  unfold F0_Q
  norm_num

end CanonBase9.TiempoHelicoidal
