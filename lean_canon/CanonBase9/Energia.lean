import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.Energia

def C_9 : ℚ := 9
def G_9 : ℚ := 81 / 10
def FACTOR_EMISION_9 : ℚ := 5 / 10
def EFICIENCIA_SOLAR_9 : ℚ := 2 / 10
def CP_9 : ℚ := 4 / 10
def EFICIENCIA_HIDRO_9 : ℚ := 9 / 10
def PHI9_Q : ℚ := 16 / 9
def PI9_Q : ℚ := 256 / 81

def potenciaSolar (irradiancia area : ℚ) (eficiencia : ℚ := EFICIENCIA_SOLAR_9) : ℚ :=
  irradiancia * area * eficiencia

def irradianciaCuadrado (I0 : ℚ) (k : ℤ) : ℚ :=
  (I0 ^ 2) * (PHI9_Q ^ (2 * k))

def limiteBetz : ℚ :=
  16 / 27

def velocidadOptima (vEntrada : ℚ) : ℚ :=
  (2 / 3 : ℚ) * vEntrada

def potenciaEolica (rho A v : ℚ) (Cp : ℚ := CP_9) : ℚ :=
  (1 / 2 : ℚ) * rho * A * (v ^ 3) * Cp

def energiaNuclear (masa : ℚ) (c : ℚ := C_9) : ℚ :=
  masa * (c ^ 2)

def ahorroEnergetico (eAntes eDespues : ℚ) : ℚ :=
  (eAntes - eDespues) / eAntes

theorem energia_fision_masa_uno :
    energiaNuclear 1 C_9 = 81 := by
  unfold energiaNuclear C_9
  norm_num

theorem ahorro_energetico_mitad :
    ahorroEnergetico 10 5 = 1 / 2 := by
  unfold ahorroEnergetico
  norm_num

theorem velocidad_optima_lineal (v : ℚ) :
    velocidadOptima (3 * v) = 2 * v := by
  unfold velocidadOptima
  ring

theorem irradiancia_cuadrado_k_cero (I0 : ℚ) :
    irradianciaCuadrado I0 0 = I0 ^ 2 := by
  unfold irradianciaCuadrado
  simp

end CanonBase9.Energia
