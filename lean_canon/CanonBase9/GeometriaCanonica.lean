import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.GeometriaCanonica

def CIRCULO_CANONICO : ℚ := 324
def CIRCULO_EUCLIDIANO : ℚ := 360
def FACTOR_CANONICO_A_EUCLIDIANO : ℚ := 10 / 9
def FACTOR_EUCLIDIANO_A_CANONICO : ℚ := 9 / 10
def PHI9_Q : ℚ := 16 / 9

def canonicoAEuclidiano (anguloCanonico : ℚ) : ℚ :=
  anguloCanonico * FACTOR_CANONICO_A_EUCLIDIANO

def euclidianoACanonico (anguloEuclidiano : ℚ) : ℚ :=
  anguloEuclidiano * FACTOR_EUCLIDIANO_A_CANONICO

def pasoAngularCanonico (nAngulos : ℚ) : ℚ :=
  CIRCULO_CANONICO / nAngulos

theorem circulo_canonico_a_euclidiano :
    canonicoAEuclidiano CIRCULO_CANONICO = CIRCULO_EUCLIDIANO := by
  unfold canonicoAEuclidiano FACTOR_CANONICO_A_EUCLIDIANO CIRCULO_CANONICO CIRCULO_EUCLIDIANO
  norm_num

theorem euclidiano_a_canonico_circulo :
    euclidianoACanonico CIRCULO_EUCLIDIANO = CIRCULO_CANONICO := by
  unfold euclidianoACanonico FACTOR_EUCLIDIANO_A_CANONICO CIRCULO_EUCLIDIANO CIRCULO_CANONICO
  norm_num

theorem conversion_inversa (ang : ℚ) :
    euclidianoACanonico (canonicoAEuclidiano ang) = ang := by
  unfold euclidianoACanonico canonicoAEuclidiano FACTOR_EUCLIDIANO_A_CANONICO FACTOR_CANONICO_A_EUCLIDIANO
  ring

theorem paso_doce_angulos :
    pasoAngularCanonico 12 = 27 := by
  unfold pasoAngularCanonico CIRCULO_CANONICO
  norm_num

end CanonBase9.GeometriaCanonica
