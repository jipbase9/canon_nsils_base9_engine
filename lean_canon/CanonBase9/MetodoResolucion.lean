import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.MetodoResolucion

def PHI9_Q : ℚ := 16 / 9
def PI9_Q : ℚ := 256 / 81
def THETA9_Q : ℚ := 324
def HBAR9_Q : ℚ := 81 / 16
def E9_Q : ℚ := 9
def CS9_Q : ℚ := 342
def G9_Q : ℚ := 81 / 256

structure ParHelicoidal where
  re : ℚ
  im : ℚ
  deriving DecidableEq, Repr

def mulPar (u v : ParHelicoidal) : ParHelicoidal :=
  { re := u.re * v.re - u.im * v.im
  , im := u.re * v.im + u.im * v.re }

def i9 : ParHelicoidal :=
  { re := 0, im := 1 }

def periodoOrbitalCuadrado (r0 M G : ℚ) (k2 : Nat) : ℚ :=
  (4 * PI9_Q * PI9_Q * (r0 ^ 3) / (G * M)) * (PHI9_Q ^ k2)

def frecuenciaAdnBase (cs lambda9 : ℚ) (k : Nat) : ℚ :=
  (cs / lambda9) * (PHI9_Q ^ k)

def energiaEnlaceBase : ℚ :=
  59049 / 1024

theorem i9_cuadrado_es_menos_uno :
    mulPar i9 i9 = { re := -1, im := 0 } := by
  unfold mulPar i9
  norm_num

theorem i9_cuarta_es_uno :
    mulPar (mulPar i9 i9) (mulPar i9 i9) = { re := 1, im := 0 } := by
  unfold mulPar i9
  norm_num

theorem periodo_orbital_caso_canonico :
    periodoOrbitalCuadrado 81 729 G9_Q 2 = (2 : ℚ) ^ 34 / (3 : ℚ) ^ 10 := by
  unfold periodoOrbitalCuadrado PI9_Q G9_Q PHI9_Q
  norm_num

theorem resonancia_magnetica_denominador_y_frecuencia :
    (2 * PI9_Q * (27 / 4) * HBAR9_Q = 216) ∧ (((243 : ℚ) / 4) / 216 = 9 / 32) := by
  unfold PI9_Q HBAR9_Q
  norm_num

theorem adn_k0_vale_38 :
    frecuenciaAdnBase CS9_Q 9 0 = 38 := by
  unfold frecuenciaAdnBase CS9_Q
  simp
  norm_num

theorem energia_enlace_factorizacion :
    energiaEnlaceBase = (9 : ℚ) ^ 5 / (2 : ℚ) ^ 10 := by
  unfold energiaEnlaceBase
  norm_num

end CanonBase9.MetodoResolucion
