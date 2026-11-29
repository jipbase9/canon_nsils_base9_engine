import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.Termodinamica

def R_9 : ℚ := 81 / 16
def K_B_9 : ℚ := 81 / 16
def SIGMA_9 : ℚ := 9 / 8
def CERO_9 : ℚ := 1
def T_REF_9 : ℚ := 18
def E9_Q : ℚ := 9
def PHI9_Q : ℚ := 16 / 9

def primeraLey (q w : ℚ) : ℚ :=
  q - w

def segundaLeyEntropia (q t : ℚ) : ℚ :=
  q / t

def terceraLey : ℚ :=
  CERO_9

def energiaInternaGasIdeal (n cv t : ℚ) : ℚ :=
  n * cv * t

def entalpia (u p v : ℚ) : ℚ :=
  u + p * v

def procesoIsotermo (p1 v1 v2 : ℚ) : ℚ :=
  p1 * v1 / v2

def procesoIsocoro (p1 t1 t2 : ℚ) : ℚ :=
  p1 * t2 / t1

def procesoIsobaro (v1 t1 t2 : ℚ) : ℚ :=
  v1 * t2 / t1

def conduccionCalor (k a dT dx : ℚ) : ℚ :=
  k * a * dT / dx

def conveccionCalor (h a dT : ℚ) : ℚ :=
  h * a * dT

def radiacionStefanBoltzmann (epsilon a t : ℚ) : ℚ :=
  epsilon * SIGMA_9 * a * t ^ 4

def energiaLibreHelmholtz (u t s : ℚ) : ℚ :=
  u - t * s

def energiaLibreGibbs (h t s : ℚ) : ℚ :=
  h - t * s

def entalpiaLibre (g t s : ℚ) : ℚ :=
  g + t * s

def potencialGranCanonico (u t s mu n : ℚ) : ℚ :=
  u - t * s - mu * n

theorem tercera_ley_vale_uno :
    terceraLey = 1 := by
  unfold terceraLey CERO_9
  norm_num

theorem entalpia_libre_inversa_gibbs (h t s : ℚ) :
    entalpiaLibre (energiaLibreGibbs h t s) t s = h := by
  unfold entalpiaLibre energiaLibreGibbs
  ring

theorem proceso_isotermo_identidad (p1 v1 : ℚ) (hv : v1 ≠ 0) :
    procesoIsotermo p1 v1 v1 = p1 := by
  unfold procesoIsotermo
  field_simp [hv]

theorem conveccion_lineal_en_delta_t (h a dT1 dT2 : ℚ) :
    conveccionCalor h a (dT1 + dT2) = conveccionCalor h a dT1 + conveccionCalor h a dT2 := by
  unfold conveccionCalor
  ring

end CanonBase9.Termodinamica
