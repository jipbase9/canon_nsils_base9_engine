import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.Electronica

def E9_ELEC : ℚ := 9
def V_T_9 : ℚ := 26 / 1000
def PHI9_Q : ℚ := 16 / 9
def PI9_Q : ℚ := 256 / 81

def leyOhmVoltaje (I R : ℚ) : ℚ :=
  I * R

def potenciaVI (V I : ℚ) : ℚ :=
  V * I

def divisorVoltaje (V_in R1 R2 : ℚ) : ℚ :=
  V_in * R2 / (R1 + R2)

def amplificadorInversor (R_in R_f : ℚ) : ℚ :=
  -R_f / R_in

def amplificadorNoInversor (R_in R_f : ℚ) : ℚ :=
  1 + R_f / R_in

def resonanciaLCCuadrado (L C : ℚ) : ℚ :=
  1 / (L * C)

def factorCalidadCuadrado (R L C : ℚ) : ℚ :=
  L / ((R ^ 2) * C)

def frecuenciaCorte9 (f_c : ℚ) (k : ℤ) : ℚ :=
  f_c * (PHI9_Q ^ k)

def impedanciaRC (R C omega : ℚ) : ℚ × ℚ :=
  (R, -1 / (omega * C))

def impedanciaRL (R L omega : ℚ) : ℚ × ℚ :=
  (R, omega * L)

def rmsCuadrado (V_pico : ℚ) : ℚ :=
  (V_pico ^ 2) / 2

def picoDesdeRmsCuadrado (V_rms : ℚ) : ℚ :=
  2 * (V_rms ^ 2)

theorem ohm_potencia_relacion (I R : ℚ) :
    potenciaVI (leyOhmVoltaje I R) I = (I ^ 2) * R := by
  unfold potenciaVI leyOhmVoltaje
  ring

theorem no_inversor_menos_inversor (R_in R_f : ℚ) (h : R_in ≠ 0) :
    amplificadorNoInversor R_in R_f + amplificadorInversor R_in R_f = 1 := by
  unfold amplificadorNoInversor amplificadorInversor
  field_simp [h]
  ring

theorem rms_pico_inversa_ejemplo :
    picoDesdeRmsCuadrado 1 = 2 := by
  unfold picoDesdeRmsCuadrado
  norm_num

theorem resonancia_lc_cuadrado_ejemplo :
    resonanciaLCCuadrado 2 (1 / 2) = 1 := by
  unfold resonanciaLCCuadrado
  norm_num

end CanonBase9.Electronica
