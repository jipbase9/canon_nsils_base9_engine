import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.TeoriaMedida

def PHI9_Q : ℚ := 16 / 9

def medidaLebesgueIntervalo (a b : ℚ) : ℚ :=
  b - a

def medidaDiracIndicador (pertenece : Bool) : ℚ :=
  if pertenece then 1 else 0

def terminoIntegralSimple (a muA : ℚ) : ℚ :=
  a * muA

theorem medida_lebesgue_vacio (a : ℚ) :
    medidaLebesgueIntervalo a a = 0 := by
  unfold medidaLebesgueIntervalo
  ring

theorem medida_lebesgue_antisimetrica (a b : ℚ) :
    medidaLebesgueIntervalo a b = -medidaLebesgueIntervalo b a := by
  unfold medidaLebesgueIntervalo
  ring

theorem termino_simple_conmutativo (a muA : ℚ) :
    terminoIntegralSimple a muA = terminoIntegralSimple muA a := by
  unfold terminoIntegralSimple
  ring

theorem termino_simple_cero_medida (a : ℚ) :
    terminoIntegralSimple a 0 = 0 := by
  unfold terminoIntegralSimple
  ring

end CanonBase9.TeoriaMedida
