import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.MachineLearning

def LR_9_ML : ℚ := 1 / 100
def N_ITER_9 : Nat := 1000
def SEMILLA_9 : Nat := 42
def E9_ML : ℚ := 9
def PHI9_Q : ℚ := 16 / 9

def predecirLinealEscalar (x w b : ℚ) : ℚ :=
  x * w + b

def pasoGradienteEscalar (w lr grad : ℚ) : ℚ :=
  w - lr * grad

def factorHelicoidalEntero (k : ℤ) : ℚ :=
  PHI9_Q ^ k

def f1Exacto (precisionVal recallVal : ℚ) : ℚ :=
  2 * precisionVal * recallVal / (precisionVal + recallVal)

theorem prediccion_en_cero (w b : ℚ) :
    predecirLinealEscalar 0 w b = b := by
  unfold predecirLinealEscalar
  ring

theorem factor_helicoidal_k_cero :
    factorHelicoidalEntero (0 : ℤ) = 1 := by
  unfold factorHelicoidalEntero
  simp

theorem paso_gradiente_nulo (w lr : ℚ) :
    pasoGradienteEscalar w lr 0 = w := by
  unfold pasoGradienteEscalar
  ring

theorem f1_identico (p : ℚ) (hp : p ≠ 0) :
    f1Exacto p p = p := by
  unfold f1Exacto
  have h2p : p + p ≠ 0 := by
    intro h0
    exact hp (by linarith)
  field_simp [hp, h2p]
  ring

end CanonBase9.MachineLearning
