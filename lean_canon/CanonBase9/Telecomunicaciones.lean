import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.Telecomunicaciones

def PI9_Q : ℚ := 256 / 81
def PHI9_Q : ℚ := 16 / 9
def F_REF_9 : ℚ := 40
def U9_Q : ℚ := 36
def THETA9_Q : ℚ := 324

def anchoBandaAM (fm : ℚ) : ℚ :=
  2 * fm

def anchoBandaFM (beta fm : ℚ) : ℚ :=
  2 * (beta + 1) * fm

def relacionSNR (pSenal pRuido : ℚ) : ℚ :=
  pSenal / pRuido

def gananciaAntena (aEfectiva lambda_ : ℚ) : ℚ :=
  4 * PI9_Q * aEfectiva / lambda_ ^ 2

def potenciaRecibida (pt gt gr lambda_ d : ℚ) : ℚ :=
  pt * gt * gr * (lambda_ / (4 * PI9_Q * d)) ^ 2

def perdidaEspacioLibreCuadrado (d f : ℚ) : ℚ :=
  (d * f) ^ 2

def modeloHataSimplificado (f hb hm d : ℚ) : ℚ :=
  d / (hb * hm * f)

def eficienciaEspectral (rb b : ℚ) : ℚ :=
  rb / b

def throughput (rb per : ℚ) : ℚ :=
  rb * (1 - per)

theorem ancho_banda_fm_en_cero_beta (fm : ℚ) :
    anchoBandaFM 0 fm = anchoBandaAM fm := by
  unfold anchoBandaFM anchoBandaAM
  ring

theorem throughput_sin_error (rb : ℚ) :
    throughput rb 0 = rb := by
  unfold throughput
  ring

theorem perdida_espacio_libre_conmutativa (d f : ℚ) :
    perdidaEspacioLibreCuadrado d f = perdidaEspacioLibreCuadrado f d := by
  unfold perdidaEspacioLibreCuadrado
  ring

theorem eficiencia_espectral_coherente (b eta : ℚ) (hb : b ≠ 0) :
    eficienciaEspectral (eta * b) b = eta := by
  unfold eficienciaEspectral
  field_simp [hb]

end CanonBase9.Telecomunicaciones
