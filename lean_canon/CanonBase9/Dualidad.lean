import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.Dualidad

def PHI9_Q : ℚ := 16 / 9
def THETA9_Z : ℤ := 324
def PASO_ANGULAR_Z : ℤ := 36

def pasosRetícula (angulo : ℤ) : ℤ :=
  angulo / PASO_ANGULAR_Z

def radioPlanoExacto (r0 : ℚ) (pasos36 : ℤ) : ℚ :=
  r0 * (PHI9_Q ^ pasos36)

def radioEsfericoExacto (r0 : ℚ) (pasos36 pasos324 : ℤ) : ℚ :=
  r0 * (PHI9_Q ^ pasos36) * (PHI9_Q ^ pasos324)

theorem invariancia_azimut_cero (r0 : ℚ) (pasos36 : ℤ) :
    radioEsfericoExacto r0 pasos36 0 = radioPlanoExacto r0 pasos36 := by
  unfold radioEsfericoExacto radioPlanoExacto
  simp

theorem circulo_pleno_son_nueve_pasos :
    pasosRetícula THETA9_Z = 9 := by
  unfold pasosRetícula THETA9_Z PASO_ANGULAR_Z
  norm_num

theorem radio_plano_un_paso_canon :
    radioPlanoExacto 1 1 = 16 / 9 := by
  unfold radioPlanoExacto PHI9_Q
  norm_num

end CanonBase9.Dualidad
