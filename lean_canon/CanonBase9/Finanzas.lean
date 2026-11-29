import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.Finanzas

def PHI9_Q : ℚ := 16 / 9

def interesSimple (P r t : ℚ) : ℚ :=
  P * r * t

def interesCompuestoNat (P r : ℚ) (n : Nat) : ℚ :=
  P * ((1 + r) ^ n)

def valorPresenteNat (FV r : ℚ) (t : Nat) : ℚ :=
  FV / ((1 + r) ^ t)

def valorFuturoNat (PV r : ℚ) (t : Nat) : ℚ :=
  PV * ((1 + r) ^ t)

def capm (tasaLibre beta primaMercado : ℚ) : ℚ :=
  tasaLibre + beta * primaMercado

def sharpeRatio (rendimiento tasaLibre desviacion : ℚ) : ℚ :=
  (rendimiento - tasaLibre) / desviacion

def valoracionGordon (D r g : ℚ) : ℚ :=
  D / (r - g)

def precioBeneficio (precio BPA : ℚ) : ℚ :=
  precio / BPA

theorem futuro_presente_inversa_nat (PV r : ℚ) (t : Nat) (h : (1 + r) ^ t ≠ 0) :
    valorPresenteNat (valorFuturoNat PV r t) r t = PV := by
  unfold valorPresenteNat valorFuturoNat
  field_simp [h]

theorem interes_simple_cero_tiempo (P r : ℚ) :
    interesSimple P r 0 = 0 := by
  unfold interesSimple
  ring

theorem capm_beta_cero (rf pm : ℚ) :
    capm rf 0 pm = rf := by
  unfold capm
  ring

theorem gordon_ejemplo :
    valoracionGordon 3 (1 / 2) (1 / 4) = 12 := by
  unfold valoracionGordon
  norm_num

end CanonBase9.Finanzas
