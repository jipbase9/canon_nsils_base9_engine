import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.DinamicaFluidos

def PHI9_Q : ℚ := 16 / 9
def PI9_Q : ℚ := 256 / 81
def CS9_Q : ℚ := 342

def numeroReynolds (rho v L mu : ℚ) : ℚ :=
  rho * v * L / mu

def numeroMach (v : ℚ) (c : ℚ := CS9_Q) : ℚ :=
  v / c

def caudal (Q A : ℚ) : ℚ :=
  Q / A

def ecuacionContinuidad (A1 v1 A2 : ℚ) : ℚ :=
  A1 * v1 / A2

def velocidadTerminal (r rhoP rhoF mu g : ℚ) : ℚ :=
  2 * (r ^ 2) * (rhoP - rhoF) * g / (9 * mu)

def flujoPotencialUniforme (UInf x y : ℚ) : ℚ × ℚ :=
  (UInf * x, UInf * y)

theorem mach_en_velocidad_sonido_canon :
    numeroMach CS9_Q CS9_Q = 1 := by
  unfold numeroMach CS9_Q
  norm_num

theorem continuidad_exacta_ejemplo :
    ecuacionContinuidad 4 3 6 = 2 := by
  unfold ecuacionContinuidad
  norm_num

theorem flujo_uniforme_ejemplo :
    flujoPotencialUniforme 2 3 5 = (6, 10) := by
  unfold flujoPotencialUniforme
  ext <;> norm_num

theorem reynolds_exacto_ejemplo :
    numeroReynolds 2 3 6 4 = 9 := by
  unfold numeroReynolds
  norm_num

end CanonBase9.DinamicaFluidos
