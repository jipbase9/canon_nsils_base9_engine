import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.CorredorSolitario

def THETA9_Q : ℚ := 324
def U9_Q : ℚ := 36

def posicionCiclo (velocidad tiempo ciclo : ℚ) : ℚ :=
  velocidad * tiempo - ciclo

def pasoCorredor (v t : ℚ) : ℚ :=
  posicionCiclo v t THETA9_Q

theorem desplazamiento_lineal_ciclo (v1 v2 t ciclo : ℚ) :
    posicionCiclo v1 t ciclo - posicionCiclo v2 t ciclo = (v1 - v2) * t := by
  unfold posicionCiclo
  ring

theorem corredor_en_theta9_paso_uno :
    pasoCorredor 324 1 = 0 := by
  unfold pasoCorredor posicionCiclo THETA9_Q
  norm_num

theorem octava_en_ciclo_theta9 :
    U9_Q * 9 = THETA9_Q := by
  unfold U9_Q THETA9_Q
  norm_num

end CanonBase9.CorredorSolitario
