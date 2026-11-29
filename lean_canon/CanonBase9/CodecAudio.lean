import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.CodecAudio

def FS_CANON_9_Q : ℚ := 46656
def N_BLOQUE_9_Q : ℚ := 729
def N_VENTANA_9_Q : ℚ := 1458
def N_BARRAS_9_Q : ℚ := 9
def NIVEL_Q_9_Q : ℚ := 9
def F0_Q : ℚ := 81 / 2
def PHI9_Q : ℚ := 16 / 9

def N_BLOQUE_9 : ℤ := 729
def N_VENTANA_9 : ℤ := 1458
def N_BARRAS_9 : ℤ := 9

def frecuenciaBarraBark9 (i : Nat) : ℚ :=
  F0_Q * (PHI9_Q ^ i)

def pasoMatrizCuantizacion9 (nivel i j : Nat) : ℚ :=
  (PHI9_Q ^ nivel) * ((i + 1 : ℚ) / (j + 1 : ℚ))

def umbralAudicionBase9 (k : Nat) : ℚ :=
  (PHI9_Q ^ k)⁻¹ * (1 / 9)

theorem ventana_es_doble_bloque :
    N_VENTANA_9 = 2 * N_BLOQUE_9 := by
  unfold N_VENTANA_9 N_BLOQUE_9
  norm_num

theorem bloque9_es_nueve_al_cubo :
    N_BLOQUE_9_Q = 9 ^ 3 := by
  unfold N_BLOQUE_9_Q
  norm_num

theorem barra_bark_cero_es_f0 :
    frecuenciaBarraBark9 0 = F0_Q := by
  unfold frecuenciaBarraBark9
  simp

theorem paso_cuantizacion_diagonal (nivel i : Nat) (hi : (i : ℚ) + 1 ≠ 0) :
    pasoMatrizCuantizacion9 nivel i i = PHI9_Q ^ nivel := by
  unfold pasoMatrizCuantizacion9
  field_simp [hi]

end CanonBase9.CodecAudio
