import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false



/-!
Módulo `Fisica` del framework Canon Base 9 en aritmética exacta.
-/

namespace CanonBase9.Fisica

def PHI9_Q : ℚ := 16 / 9
def PI9_Q : ℚ := 256 / 81
def THETA9_Q : ℚ := 324
def F0_Q : ℚ := 81 / 2
def CS9_Q : ℚ := 342
def C9_Q : ℚ := 9
def H9_PLANCK : ℚ := 81 / 16
def G9 : ℚ := 81 / 256
def ALPHA9 : ℚ := 8 / 121
def K_B9 : ℚ := 81 / 16
def Z_AIRE_9 : ℚ := CS9_Q

def longitudOndaHelicoidal (f : ℚ) : ℚ := CS9_Q / f
def periodoHelicoidal (f : ℚ) : ℚ := 1 / f
def frecuenciaAngular (f : ℚ) : ℚ := THETA9_Q * f
def numeroOnda (f : ℚ) : ℚ := THETA9_Q / longitudOndaHelicoidal f
def impedanciaAcustica (densidad : ℚ) : ℚ := densidad * CS9_Q
def intensidadAcustica (presion densidad : ℚ) : ℚ :=
  (presion * presion) / (2 * densidad * CS9_Q)
def potenciaAcustica (intensidad area : ℚ) : ℚ := intensidad * area
def nivelIntensidad (I I0 : ℚ) : ℚ := F0_Q * (I / I0)
def nivelPresion (p p0 : ℚ) : ℚ := F0_Q * (p / p0)

def factorRadialEntero (k : ℤ) : ℚ := PHI9_Q ^ k

def dopplerBinaural (f_src v_obs v_src : ℚ) (k : ℤ) : ℚ :=
  f_src * ((CS9_Q + v_obs) / (CS9_Q + v_src)) * factorRadialEntero k

def energiaCinetica (masa velocidad : ℚ) (k : ℤ) : ℚ :=
  (1 / 2 : ℚ) * masa * (velocidad * velocidad) * factorRadialEntero k

def energiaPotencial (masa g altura : ℚ) : ℚ := masa * g * altura

def energiaTotal (masa velocidad g altura : ℚ) (k : ℤ) : ℚ :=
  energiaCinetica masa velocidad k + energiaPotencial masa g altura

def fuerzaNewtonHelicoidal (masa aceleracion : ℚ) : ℚ := masa * aceleracion
def momentumLineal (masa velocidad : ℚ) : ℚ := masa * velocidad
def energiaReposo (masa : ℚ) : ℚ := masa * (C9_Q * C9_Q)

theorem coherencia_velocidad_onda (f : ℚ) (hf : f ≠ 0) :
    frecuenciaAngular f / numeroOnda f = CS9_Q := by
  unfold frecuenciaAngular numeroOnda longitudOndaHelicoidal THETA9_Q CS9_Q
  field_simp [hf]

theorem lambda_por_frecuencia (f : ℚ) (hf : f ≠ 0) :
    longitudOndaHelicoidal f * f = CS9_Q := by
  unfold longitudOndaHelicoidal
  field_simp [hf]

theorem frecuencia_angular_no_2pi :
    frecuenciaAngular 1 ≠ 2 * PI9_Q := by
  unfold frecuenciaAngular THETA9_Q PI9_Q
  norm_num

theorem nivel_intensidad_lineal (I1 I2 I0 : ℚ) :
    nivelIntensidad (I1 + I2) I0 = nivelIntensidad I1 I0 + nivelIntensidad I2 I0 := by
  unfold nivelIntensidad
  ring

theorem doppler_estacionario (f_src : ℚ) (k : ℤ) :
    dopplerBinaural f_src 0 0 k = f_src * factorRadialEntero k := by
  unfold dopplerBinaural CS9_Q
  simp

theorem energia_reposo_exacta (m : ℚ) :
    energiaReposo m = 81 * m := by
  unfold energiaReposo C9_Q
  ring

theorem energia_cinetica_k0 (m v : ℚ) :
    energiaCinetica m v 0 = (1 / 2 : ℚ) * m * (v * v) := by
  unfold energiaCinetica factorRadialEntero
  simp

end CanonBase9.Fisica
