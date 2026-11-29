import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.ProcesamientoSenales

def PI9_Q : ℚ := 256 / 81
def PHI9_Q : ℚ := 16 / 9
def DOS_PI9_Q : ℚ := 2 * PI9_Q

def escalaHelicoidalEscalar (x factor : ℚ) : ℚ :=
  x * factor

def potenciaSenalEscalar (x : ℚ) : ℚ :=
  x ^ 2

def pasoVentanaHannEscalar (c : ℚ) : ℚ :=
  (1 / 2) * (1 - c)

def filtroPasaBandaEscalar (bajo alto : ℚ) : ℚ :=
  alto - bajo

theorem dos_pi9_valor :
    DOS_PI9_Q = 512 / 81 := by
  unfold DOS_PI9_Q PI9_Q
  norm_num

theorem escala_identidad (x : ℚ) :
    escalaHelicoidalEscalar x 1 = x := by
  unfold escalaHelicoidalEscalar
  ring

theorem pasa_banda_simetrico_cero (f : ℚ) :
    filtroPasaBandaEscalar f f = 0 := by
  unfold filtroPasaBandaEscalar
  ring

theorem potencia_en_cero :
    potenciaSenalEscalar 0 = 0 := by
  unfold potenciaSenalEscalar
  ring

end CanonBase9.ProcesamientoSenales
