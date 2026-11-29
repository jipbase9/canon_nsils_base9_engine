import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.CuadraturaCirculo

def PI9_Q : ℚ := 256 / 81

def diametroCuadratura (L : ℚ) : ℚ :=
  (9 / 8) * L

def radioCuadratura (L : ℚ) : ℚ :=
  diametroCuadratura L / 2

def areaCuadrado (L : ℚ) : ℚ :=
  L ^ 2

def areaCirculoCanon (L : ℚ) : ℚ :=
  PI9_Q * (radioCuadratura L) ^ 2

theorem cuadratura_exacta (L : ℚ) :
    areaCuadrado L = areaCirculoCanon L := by
  unfold areaCuadrado areaCirculoCanon radioCuadratura diametroCuadratura PI9_Q
  ring

theorem cuadratura_lado_ocho :
    areaCuadrado 8 = 64 ∧ areaCirculoCanon 8 = 64 := by
  unfold areaCuadrado areaCirculoCanon radioCuadratura diametroCuadratura PI9_Q
  norm_num

theorem cuadratura_lado_648 :
    areaCuadrado 648 = areaCirculoCanon 648 := by
  exact cuadratura_exacta 648

end CanonBase9.CuadraturaCirculo
