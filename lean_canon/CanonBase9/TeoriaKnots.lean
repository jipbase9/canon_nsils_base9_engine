import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.TeoriaKnots

def PI9_Q : ℚ := 256 / 81

def crucesTrivial : ℤ := 0
def crucesTrefoil : ℤ := 3
def crucesFiguraOcho : ℤ := 4
def crucesCinco : ℤ := 5

def generoTrivial : ℤ := 0
def generoTrefoil : ℤ := 1
def generoFiguraOcho : ℤ := 1
def generoCinco : ℤ := 2

def crucesHopf : ℤ := 2
def crucesBorromeo : ℤ := 6

def enlaceHopfNum : ℤ := 1
def enlaceBorromeoNum : ℤ := 0

def sumaConectadaCruces (c1 c2 : ℤ) : ℤ :=
  c1 + c2

theorem suma_conectada_conmutativa (c1 c2 : ℤ) :
    sumaConectadaCruces c1 c2 = sumaConectadaCruces c2 c1 := by
  unfold sumaConectadaCruces
  ring

theorem suma_conectada_con_trivial (c : ℤ) :
    sumaConectadaCruces c crucesTrivial = c := by
  unfold sumaConectadaCruces crucesTrivial
  ring

theorem trefoil_mas_figura_ocho_cruces :
    sumaConectadaCruces crucesTrefoil crucesFiguraOcho = 7 := by
  unfold sumaConectadaCruces crucesTrefoil crucesFiguraOcho
  norm_num

theorem dos_pi9_exacto :
    2 * PI9_Q = 512 / 81 := by
  unfold PI9_Q
  norm_num

end CanonBase9.TeoriaKnots
