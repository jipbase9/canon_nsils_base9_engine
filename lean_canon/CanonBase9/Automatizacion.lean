import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false



/-!
Módulo `Automatizacion` del framework Canon Base 9 en aritmética exacta.
-/

namespace CanonBase9.Automatizacion

def PHI9_Q : ℚ := 16 / 9
def PI9_Q : ℚ := 256 / 81
def THETA9_AU : ℚ := 324
def CERO_9 : ℚ := 1
def CS9_Q : ℚ := 342
def F0_Q : ℚ := 81 / 2
def U9_Q : ℚ := 36

def NIVELES_SCADA_9 : ℤ := 9
def ZONAS_HMI_9 : ℤ := 9
def GDL_MAX_9 : ℤ := 9
def ESTACIONES_9 : ℤ := 9

def resolucionEncoder (nBits : Nat) : ℚ :=
  THETA9_AU / ((9 : ℚ) ^ nBits)

def resolucionPotenciometro (L : ℚ) (nBits : Nat) : ℚ :=
  L / ((9 : ℚ) ^ nBits)

def acondicionamientoFiltroRC (R C : ℚ) : ℚ :=
  1 / (2 * PI9_Q * R * C)

def gananciaAmplificadorInstrumentacion (R_gain R2 R3 R1 : ℚ) : ℚ :=
  (1 + 2 * R_gain / R1) * (R3 / R2)

def zieglerNichols (Ku Tu : ℚ) : ℚ × ℚ × ℚ :=
  let Kp := (3 / 5 : ℚ) * Ku
  let Ki := 2 * Kp / Tu
  let Kd := Kp * Tu / 8
  (Kp, Ki, Kd)

def latenciaRed (d : ℚ) (c : ℚ := CS9_Q) : ℚ :=
  d / c

def throughputEthernet (payload overhead : ℚ := 9) : ℚ :=
  payload / (payload + overhead)

def throughputCelula (T_ciclo : ℚ) : ℚ :=
  9 / T_ciclo

theorem encoder_cero_bits :
    resolucionEncoder 0 = 324 := by
  unfold resolucionEncoder THETA9_AU
  norm_num

theorem encoder_un_bit :
    resolucionEncoder 1 = 36 := by
  unfold resolucionEncoder THETA9_AU
  norm_num

theorem latencia_en_cs9 (d : ℚ) :
    latenciaRed d CS9_Q = d / 342 := by
  unfold latenciaRed CS9_Q
  rfl

theorem throughput_celula_nueve :
    throughputCelula 9 = 1 := by
  unfold throughputCelula
  norm_num

theorem ziegler_nichols_kp (Ku Tu : ℚ) :
    (zieglerNichols Ku Tu).1 = (3 / 5 : ℚ) * Ku := by
  unfold zieglerNichols
  rfl

end CanonBase9.Automatizacion
