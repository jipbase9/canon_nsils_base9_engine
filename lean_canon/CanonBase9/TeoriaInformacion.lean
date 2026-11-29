import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.TeoriaInformacion

def PHI9_Q : ℚ := 16 / 9

def razonCompresion (tamOriginal tamComprimido : ℚ) : ℚ :=
  tamOriginal / tamComprimido

def redundancia (entropia longitudMedia : ℚ) : ℚ :=
  longitudMedia - entropia

theorem redundancia_nula_si_igual (h : ℚ) :
    redundancia h h = 0 := by
  unfold redundancia
  ring

theorem redundancia_aditiva_en_longitud (entropia lBase deltaL : ℚ) :
    redundancia entropia (lBase + deltaL) = redundancia entropia lBase + deltaL := by
  unfold redundancia
  ring

theorem razon_compresion_identidad (tam : ℚ) (htam : tam ≠ 0) :
    razonCompresion tam tam = 1 := by
  unfold razonCompresion
  field_simp [htam]

theorem razon_compresion_coherente (tamComprimido r : ℚ) (h : tamComprimido ≠ 0) :
    razonCompresion (r * tamComprimido) tamComprimido = r := by
  unfold razonCompresion
  field_simp [h]

end CanonBase9.TeoriaInformacion
