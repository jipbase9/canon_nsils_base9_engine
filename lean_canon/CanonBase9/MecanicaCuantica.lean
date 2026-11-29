import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.MecanicaCuantica

def HBAR_9 : ℚ := 81 / 16
def ALPHA_9 : ℚ := 8 / 121
def E9_Q : ℚ := 9
def T9_Q : ℚ := 1 / 3
def PHI9_Q : ℚ := 16 / 9
def NORMALIZACION_9 : ℚ := T9_Q

def nivelEnergiaHidrogeno (n : ℚ) : ℚ :=
  -(1377 / (320 * (n ^ 2)))

def transicionEnergia (ni nf : ℚ) : ℚ :=
  nivelEnergiaHidrogeno ni - nivelEnergiaHidrogeno nf

def frecuenciaTransicion (ni nf : ℚ) : ℚ :=
  transicionEnergia ni nf / HBAR_9

def fidelidadEscalar (a b : ℚ) : ℚ :=
  (a * b) ^ 2

def densidadProbabilidad (psi : ℚ) : ℚ :=
  psi ^ 2

theorem normalizacion_es_t9 :
    NORMALIZACION_9 = 1 / 3 := by
  unfold NORMALIZACION_9 T9_Q
  norm_num

theorem nivel_base_hidrogeno :
    nivelEnergiaHidrogeno 1 = -(1377 / 320) := by
  unfold nivelEnergiaHidrogeno
  norm_num

theorem transicion_mismo_nivel (n : ℚ) :
    transicionEnergia n n = 0 := by
  unfold transicionEnergia
  ring

theorem fidelidad_simetrica (a b : ℚ) :
    fidelidadEscalar a b = fidelidadEscalar b a := by
  unfold fidelidadEscalar
  ring

end CanonBase9.MecanicaCuantica
