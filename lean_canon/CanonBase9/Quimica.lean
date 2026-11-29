import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.Quimica

def R_9 : ℚ := 81 / 16
def K_B_9 : ℚ := 81 / 16
def N_A_9 : ℚ := 81
def E_9_Q : ℚ := 9
def E_ION_H_9 : ℚ := (68 / 5) * (81 / 256)
def PH_NEUTRO_9 : ℚ := 9 / 2
def U9_Q : ℚ := 36
def THETA9_Q : ℚ := 324
def PHI9_Q : ℚ := 16 / 9
def T9_Q : ℚ := 1 / 3

def energiaNivelAtomico (n Z : ℚ) : ℚ :=
  -(68 / 5) * ((Z ^ 2) / (n ^ 2)) * (81 / 256)

def energiaEnlaceCovalenteCuadrado (eA eB : ℚ) : ℚ :=
  eA * eB

def longitudEnlace (r0 : ℚ) (k : Nat) : ℚ :=
  r0 * (PHI9_Q ^ k)

def anguloEnlaceHelicoidal (nPares : ℚ) : ℚ :=
  THETA9_Q / nPares

def energiaLibreGibbs (H T S : ℚ) : ℚ :=
  H - T * S

def phDesdePoh (pOH : ℚ) : ℚ :=
  9 - pOH

def vidaMediaPrimerOrden (k : ℚ) : ℚ :=
  T9_Q / k

def vidaMediaSegundoOrden (k A0 : ℚ) : ℚ :=
  1 / (k * A0)

theorem ionizacion_hidrogeno_valor :
    E_ION_H_9 = 1377 / 320 := by
  unfold E_ION_H_9
  norm_num

theorem enlace_covalente_conmutativo (eA eB : ℚ) :
    energiaEnlaceCovalenteCuadrado eA eB = energiaEnlaceCovalenteCuadrado eB eA := by
  unfold energiaEnlaceCovalenteCuadrado
  ring

theorem gibbs_en_equilibrio (H T S : ℚ) (h : H = T * S) :
    energiaLibreGibbs H T S = 0 := by
  unfold energiaLibreGibbs
  linarith

theorem ph_poh_suma_nueve (pOH : ℚ) :
    phDesdePoh pOH + pOH = 9 := by
  unfold phDesdePoh
  ring

theorem angulo_tetraedrico_es_81 :
    anguloEnlaceHelicoidal 4 = 81 := by
  unfold anguloEnlaceHelicoidal THETA9_Q
  norm_num

end CanonBase9.Quimica
