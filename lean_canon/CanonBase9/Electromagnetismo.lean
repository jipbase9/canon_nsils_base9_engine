import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.Electromagnetismo

def EPSILON_0_9 : ℚ := 1
def MU_0_9 : ℚ := 1
def C_9 : ℚ := 9
def E_9 : ℚ := 9
def Z_0_9 : ℚ := 1
def K_E_9 : ℚ := 1 / 4
def PHI9_Q : ℚ := 16 / 9
def PI9_Q : ℚ := 256 / 81

def fuerzaCoulombBase (q1 q2 r : ℚ) : ℚ :=
  K_E_9 * q1 * q2 / (r ^ 2)

def campoElectricoBase (q r : ℚ) : ℚ :=
  K_E_9 * q / (r ^ 2)

def leyGaussFlujo (cargaTotal : ℚ) : ℚ :=
  cargaTotal / EPSILON_0_9

def femInducida (deltaFlujo deltaT : ℚ) : ℚ :=
  -deltaFlujo / deltaT

def campoMagneticoOnda (E c : ℚ := C_9) : ℚ :=
  E / c

def vectorPoyntingCanonico (Ex Ey Ez Bx By Bz : ℚ) : ℚ × ℚ × ℚ :=
  ( (Ey * Bz - Ez * By) / MU_0_9
  , (Ez * Bx - Ex * Bz) / MU_0_9
  , (Ex * By - Ey * Bx) / MU_0_9 )

def densidadEnergiaEM (E B : ℚ) : ℚ :=
  (1 / 2 : ℚ) * EPSILON_0_9 * (E ^ 2) + (1 / 2 : ℚ) * (1 / MU_0_9) * (B ^ 2)

def maxwellAmpere (J dE_dt : ℚ) : ℚ :=
  MU_0_9 * J + MU_0_9 * EPSILON_0_9 * dE_dt

def leyOhm (V R : ℚ) : ℚ :=
  V / R

def resonanciaLCCuadrado (L C : ℚ) : ℚ :=
  1 / (L * C)

def coeficienteReflexion (n1 n2 : ℚ) : ℚ :=
  ((n1 - n2) / (n1 + n2)) ^ 2

def coeficienteTransmision (n1 n2 : ℚ) : ℚ :=
  1 - coeficienteReflexion n1 n2

theorem coulomb_unitario_canon :
    fuerzaCoulombBase 2 2 1 = 1 := by
  unfold fuerzaCoulombBase K_E_9
  norm_num

theorem campo_onda_en_luz_canon :
    campoMagneticoOnda 9 C_9 = 1 := by
  unfold campoMagneticoOnda C_9
  norm_num

theorem poynting_ejes_canonicos :
    vectorPoyntingCanonico 1 0 0 0 1 0 = (0, 0, 1) := by
  unfold vectorPoyntingCanonico MU_0_9
  norm_num

theorem resonancia_lc_cuadrado_ejemplo :
    resonanciaLCCuadrado 2 (1 / 2) = 1 := by
  unfold resonanciaLCCuadrado
  norm_num

theorem reflexion_mas_transmision_uno (n1 n2 : ℚ) (_h : n1 + n2 ≠ 0) :
    coeficienteReflexion n1 n2 + coeficienteTransmision n1 n2 = 1 := by
  unfold coeficienteTransmision coeficienteReflexion
  ring

end CanonBase9.Electromagnetismo
