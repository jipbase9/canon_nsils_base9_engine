import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.Optimizacion

def LR_9 : ℚ := 1 / 10
def MAX_ITER_9 : Nat := 100
def TOL_9 : ℚ := 1 / (10 ^ 8)
def MOMENTUM_9 : ℚ := 9 / 10
def T9_Q : ℚ := 1 / 3
def PHI9_Q : ℚ := 16 / 9

def pasoGradienteEscalar (x lr g factor : ℚ) : ℚ :=
  x - lr * g * factor

def pasoMomentumVelocidad (v momentum lr g factor : ℚ) : ℚ :=
  momentum * v + lr * g * factor

def puntoMedioTernario (a b : ℚ) : ℚ :=
  (a + b) / 2

def primerTercio (a b : ℚ) : ℚ :=
  a + (b - a) * T9_Q

def segundoTercio (a b : ℚ) : ℚ :=
  b - (b - a) * T9_Q

theorem paso_gradiente_gradiente_cero (x lr factor : ℚ) :
    pasoGradienteEscalar x lr 0 factor = x := by
  unfold pasoGradienteEscalar
  ring

theorem punto_medio_en_extremos (a : ℚ) :
    puntoMedioTernario a a = a := by
  unfold puntoMedioTernario
  ring

theorem tercios_simetricos (a b : ℚ) :
    primerTercio a b + segundoTercio a b = a + b := by
  unfold primerTercio segundoTercio T9_Q
  ring

theorem momentum_complemento_uno :
    MOMENTUM_9 + (1 / 10 : ℚ) = 1 := by
  unfold MOMENTUM_9
  norm_num

end CanonBase9.Optimizacion
