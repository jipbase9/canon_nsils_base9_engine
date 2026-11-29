import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.Relatividad

def C_9 : ℚ := 9
def G_9 : ℚ := 81 / 256
def HBAR_9 : ℚ := 81 / 16
def ALPHA_9 : ℚ := 8 / 121

def gammaCuadrado (v c : ℚ) : ℚ :=
  1 / (1 - (v / c) ^ 2)

def energiaReposo (m0 c : ℚ) : ℚ :=
  m0 * c ^ 2

def energiaReposoCuadrado (m0 c : ℚ) : ℚ :=
  m0 ^ 2 * c ^ 4

def energiaMomentoCuadrado (p m0 c : ℚ) : ℚ :=
  p ^ 2 * c ^ 2 + m0 ^ 2 * c ^ 4

def intervaloEspaciotiempoCuadrado (dx dt c : ℚ) : ℚ :=
  c ^ 2 * dt ^ 2 - dx ^ 2

def radioSchwarzschild (M G c : ℚ) : ℚ :=
  2 * G * M / c ^ 2

theorem energia_en_reposo_momento_cero (m0 c : ℚ) :
    energiaMomentoCuadrado 0 m0 c = energiaReposoCuadrado m0 c := by
  unfold energiaMomentoCuadrado energiaReposoCuadrado
  ring

theorem energia_reposo_al_cuadrado (m0 c : ℚ) :
    (energiaReposo m0 c) ^ 2 = energiaReposoCuadrado m0 c := by
  unfold energiaReposo energiaReposoCuadrado
  ring

theorem intervalo_nulo_en_luz (dx dt : ℚ) (h : dx = C_9 * dt) :
    intervaloEspaciotiempoCuadrado dx dt C_9 = 0 := by
  unfold intervaloEspaciotiempoCuadrado C_9
  rw [h]
  simp [C_9]
  ring

theorem gamma_cuadrado_en_reposo (c : ℚ) (_hc : c ≠ 0) :
    gammaCuadrado 0 c = 1 := by
  unfold gammaCuadrado
  simp

end CanonBase9.Relatividad
