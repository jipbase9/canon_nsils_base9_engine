import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.Probabilidad

def MU_9 : ℚ := 81 / 2
def SIGMA_9 : ℚ := 1 / 9
def E9_PROB : ℚ := 9
def PI9_Q : ℚ := 256 / 81
def PHI9_Q : ℚ := 16 / 9

def probabilidadCondicional (pAyB pB : ℚ) : ℚ :=
  pAyB / pB

def teoremaBayes (pBDadoA pA pB : ℚ) : ℚ :=
  (pBDadoA * pA) / pB

def probabilidadComplemento (pA : ℚ) : ℚ :=
  1 - pA

def probabilidadUnion (pA pB pAyB : ℚ) : ℚ :=
  pA + pB - pAyB

def probabilidadInterseccion (pA pBDadoA : ℚ) : ℚ :=
  pBDadoA * pA

theorem complemento_suma_uno (pA : ℚ) :
    pA + probabilidadComplemento pA = 1 := by
  unfold probabilidadComplemento
  ring

theorem union_conjunta_simetrica (pA pB pAyB : ℚ) :
    probabilidadUnion pA pB pAyB = probabilidadUnion pB pA pAyB := by
  unfold probabilidadUnion
  ring

theorem bayes_coherencia_interseccion (pBDadoA pA pB : ℚ) (hpB : pB ≠ 0) :
    teoremaBayes pBDadoA pA pB * pB = probabilidadInterseccion pA pBDadoA := by
  unfold teoremaBayes probabilidadInterseccion
  field_simp [hpB]

theorem media_es_cuarenta_y_medio :
    MU_9 = 81 / 2 := by
  unfold MU_9
  norm_num

end CanonBase9.Probabilidad
