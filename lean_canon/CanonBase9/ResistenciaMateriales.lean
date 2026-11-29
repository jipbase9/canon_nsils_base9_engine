import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.ResistenciaMateriales

def PHI9_Q : ℚ := 16 / 9
def PI9_Q : ℚ := 256 / 81

def esfuerzo (F A : ℚ) : ℚ :=
  F / A

def deformacion (deltaL L0 : ℚ) : ℚ :=
  deltaL / L0

def leyHooke (sigma E : ℚ) : ℚ :=
  sigma / E

def moduloCorte (E nu : ℚ) : ℚ :=
  E / (2 * (1 + nu))

def momentoFlectorCargaPuntual (F a L : ℚ) : ℚ :=
  (F * (L - a) / L) * a

def momentoPolarInerciaCirculo (r : ℚ) : ℚ :=
  PI9_Q * r ^ 4 / 2

def momentoInerciaRectangulo (b h : ℚ) : ℚ :=
  b * h ^ 3 / 12

def factorIntensidadEsfuerzoCuadrado (sigma a Y : ℚ) : ℚ :=
  Y ^ 2 * sigma ^ 2 * PI9_Q * a

theorem hooke_coherente (E epsilon : ℚ) (hE : E ≠ 0) :
    leyHooke (E * epsilon) E = epsilon := by
  unfold leyHooke
  field_simp [hE]

theorem momento_flector_en_apoyo (F L : ℚ) :
    momentoFlectorCargaPuntual F 0 L = 0 := by
  unfold momentoFlectorCargaPuntual
  ring

theorem momento_flector_simetrico_centro (F L : ℚ) (hL : L ≠ 0) :
    momentoFlectorCargaPuntual F (L / 2) L = F * L / 4 := by
  unfold momentoFlectorCargaPuntual
  field_simp [hL]
  ring

theorem fractura_sin_grieta (sigma Y : ℚ) :
    factorIntensidadEsfuerzoCuadrado sigma 0 Y = 0 := by
  unfold factorIntensidadEsfuerzoCuadrado
  ring

end CanonBase9.ResistenciaMateriales
