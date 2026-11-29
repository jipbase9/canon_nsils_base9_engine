import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.Estadistica

def MU_9 : ℚ := 81 / 2
def SIGMA_9 : ℚ := 1 / 9
def NIVEL_CONFIANZA_9 : ℚ := 9 / 10
def PHI9_Q : ℚ := 16 / 9

def mediaRacional (xs : List ℚ) : ℚ :=
  if xs.length = 0 then 0 else xs.sum / (xs.length : ℚ)

def sumaCuadradosDesvios (xs : List ℚ) (mu : ℚ) : ℚ :=
  (xs.map (fun x => (x - mu) ^ 2)).sum

def varianzaBaseRacional (xs : List ℚ) : ℚ :=
  if xs.length = 0 then 0 else sumaCuadradosDesvios xs (mediaRacional xs) / (xs.length : ℚ)

def rangoRacional (minVal maxVal : ℚ) : ℚ :=
  maxVal - minVal

theorem media_racional_ejemplo :
    mediaRacional [2, 4, 6] = 4 := by
  unfold mediaRacional
  norm_num

theorem varianza_base_constante :
    varianzaBaseRacional [5, 5, 5, 5] = 0 := by
  unfold varianzaBaseRacional sumaCuadradosDesvios mediaRacional
  norm_num

theorem rango_racional_simetrico (a b : ℚ) :
    rangoRacional a b + rangoRacional b a = 0 := by
  unfold rangoRacional
  ring

end CanonBase9.Estadistica
