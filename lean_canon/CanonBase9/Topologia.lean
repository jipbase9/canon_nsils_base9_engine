import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.Topologia

def THETA9_Q : ℚ := 324
def U9_Q : ℚ := 36
def PHI9_Q : ℚ := 16 / 9
def PI9_Q : ℚ := 256 / 81

def distanciaHelicoidalPuraCuadrado (r1 t1 r2 t2 : ℚ) : ℚ :=
  let dr := r2 - r1
  let dt := r2 * t2 - r1 * t1
  dr ^ 2 + dt ^ 2

def radioEspiralTopologica (r0 : ℚ) (k : Nat) : ℚ :=
  r0 * (PHI9_Q ^ k)

theorem distancia_pura_no_negativa (r1 t1 r2 t2 : ℚ) :
    0 ≤ distanciaHelicoidalPuraCuadrado r1 t1 r2 t2 := by
  unfold distanciaHelicoidalPuraCuadrado
  dsimp only
  have h1 : 0 ≤ (r2 - r1) ^ 2 := sq_nonneg (r2 - r1)
  have h2 : 0 ≤ (r2 * t2 - r1 * t1) ^ 2 := sq_nonneg (r2 * t2 - r1 * t1)
  linarith

theorem distancia_pura_reflexiva (r t : ℚ) :
    distanciaHelicoidalPuraCuadrado r t r t = 0 := by
  unfold distanciaHelicoidalPuraCuadrado
  dsimp only
  ring

theorem radio_espiral_paso_cero (r0 : ℚ) :
    radioEspiralTopologica r0 0 = r0 := by
  unfold radioEspiralTopologica
  simp

theorem radio_espiral_paso_dos_es_pi9 :
    radioEspiralTopologica 1 2 = PI9_Q := by
  unfold radioEspiralTopologica PHI9_Q PI9_Q
  norm_num

end CanonBase9.Topologia
