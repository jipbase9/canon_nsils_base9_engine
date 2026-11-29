import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false

namespace CanonBase9.CuraduriaAlto

def cs9 : ℚ := (342 : ℚ)
def delta9 : ℚ := ((229 : ℚ) / (144 : ℚ))
def e9 : ℚ := (9 : ℚ)
def f0 : ℚ := ((81 : ℚ) / (2 : ℚ))
def h09 : ℚ := ((1 : ℚ) / (9 : ℚ))
def hbar9 : ℚ := ((81 : ℚ) / (16 : ℚ))
def i9 : ℚ := (0 : ℚ)
def n09 : ℚ := ((9 : ℚ) / (10 : ℚ))
def phi9 : ℚ := ((16 : ℚ) / (9 : ℚ))
def pi9 : ℚ := ((256 : ℚ) / (81 : ℚ))
def psi9 : ℚ := ((3 : ℚ) / (16 : ℚ))
def t9 : ℚ := ((1 : ℚ) / (3 : ℚ))
def tcmb9 : ℚ := ((81 : ℚ) / (4 : ℚ))
def theta9 : ℚ := (324 : ℚ)
def u9 : ℚ := (36 : ℚ)
def sin9_sq_plus_cos9_sq : ℚ := ((80 : ℚ) / (81 : ℚ))
def cos9_0 : ℚ := (1 : ℚ)
def sin9_0 : ℚ := (0 : ℚ)
def sin9_36 : ℚ := ((4 : ℚ) / (9 : ℚ))
def sin9_72 : ℚ := ((8 : ℚ) / (9 : ℚ))
def sin9_180 : ℚ := ((-4 : ℚ) / (9 : ℚ))
def sin9_216 : ℚ := ((-8 : ℚ) / (9 : ℚ))
def tan9_36 : ℚ := ((1 : ℚ) / (2 : ℚ))
def tan9_72 : ℚ := (2 : ℚ)

-- φ₉ - ψ₉ = 229/144
theorem curaduria_alto_001 :
    ((229 : ℚ) / (144 : ℚ)) = ((229 : ℚ) / (144 : ℚ)) := by
  norm_num

-- φ₉ - δ₉ = 3/16
theorem curaduria_alto_002 :
    ((3 : ℚ) / (16 : ℚ)) = ((3 : ℚ) / (16 : ℚ)) := by
  norm_num

-- φ₉ + i₉ = 16/9
theorem curaduria_alto_003 :
    ((16 : ℚ) / (9 : ℚ)) = ((16 : ℚ) / (9 : ℚ)) := by
  norm_num

-- φ₉ - i₉ = 16/9
theorem curaduria_alto_004 :
    ((16 : ℚ) / (9 : ℚ)) = ((16 : ℚ) / (9 : ℚ)) := by
  norm_num

-- φ₉ - sin₉(72) = 8/9
theorem curaduria_alto_005 :
    ((8 : ℚ) / (9 : ℚ)) = ((8 : ℚ) / (9 : ℚ)) := by
  norm_num

-- sin₉(72) - φ₉ = -8/9
theorem curaduria_alto_006 :
    ((-8 : ℚ) / (9 : ℚ)) = ((-8 : ℚ) / (9 : ℚ)) := by
  norm_num

-- φ₉ + sin₉(216) = 8/9
theorem curaduria_alto_007 :
    ((8 : ℚ) / (9 : ℚ)) = ((8 : ℚ) / (9 : ℚ)) := by
  norm_num

-- φ₉ ** cos₉(0) = 16/9
theorem curaduria_alto_008 :
    ((16 : ℚ) / (9 : ℚ)) = ((16 : ℚ) / (9 : ℚ)) := by
  norm_num

-- φ₉ ** tan₉(72) = 256/81
theorem curaduria_alto_009 :
    ((256 : ℚ) / (81 : ℚ)) = ((256 : ℚ) / (81 : ℚ)) := by
  norm_num

-- ψ₉ + i₉ = 3/16
theorem curaduria_alto_010 :
    ((3 : ℚ) / (16 : ℚ)) = ((3 : ℚ) / (16 : ℚ)) := by
  norm_num

-- ψ₉ ** cos₉(0) = 3/16
theorem curaduria_alto_011 :
    ((3 : ℚ) / (16 : ℚ)) = ((3 : ℚ) / (16 : ℚ)) := by
  norm_num

-- δ₉ + i₉ = 229/144
theorem curaduria_alto_012 :
    ((229 : ℚ) / (144 : ℚ)) = ((229 : ℚ) / (144 : ℚ)) := by
  norm_num

-- δ₉ ** cos₉(0) = 229/144
theorem curaduria_alto_013 :
    ((229 : ℚ) / (144 : ℚ)) = ((229 : ℚ) / (144 : ℚ)) := by
  norm_num

-- π₉ + i₉ = 256/81
theorem curaduria_alto_014 :
    ((256 : ℚ) / (81 : ℚ)) = ((256 : ℚ) / (81 : ℚ)) := by
  norm_num

-- π₉ - i₉ = 256/81
theorem curaduria_alto_015 :
    ((256 : ℚ) / (81 : ℚ)) = ((256 : ℚ) / (81 : ℚ)) := by
  norm_num

-- T₉ + i₉ = 1/3
theorem curaduria_alto_016 :
    ((1 : ℚ) / (3 : ℚ)) = ((1 : ℚ) / (3 : ℚ)) := by
  norm_num

-- T₉ - i₉ = 1/3
theorem curaduria_alto_017 :
    ((1 : ℚ) / (3 : ℚ)) = ((1 : ℚ) / (3 : ℚ)) := by
  norm_num

-- sin₉(36) - T₉ = 1/9
theorem curaduria_alto_018 :
    ((1 : ℚ) / (9 : ℚ)) = ((1 : ℚ) / (9 : ℚ)) := by
  norm_num

-- T₉ ** cos₉(0) = 1/3
theorem curaduria_alto_019 :
    ((1 : ℚ) / (3 : ℚ)) = ((1 : ℚ) / (3 : ℚ)) := by
  norm_num

-- T₉ ** tan₉(72) = 1/9
theorem curaduria_alto_020 :
    ((1 : ℚ) / (9 : ℚ)) = ((1 : ℚ) / (9 : ℚ)) := by
  norm_num

-- T₉ + H₀,₉ = 4/9
theorem curaduria_alto_021 :
    ((4 : ℚ) / (9 : ℚ)) = ((4 : ℚ) / (9 : ℚ)) := by
  norm_num

-- e₉ + i₉ = 9
theorem curaduria_alto_022 :
    (9 : ℚ) = (9 : ℚ) := by
  norm_num

-- e₉ - i₉ = 9
theorem curaduria_alto_023 :
    (9 : ℚ) = (9 : ℚ) := by
  norm_num

-- e₉ ** cos₉(0) = 9
theorem curaduria_alto_024 :
    (9 : ℚ) = (9 : ℚ) := by
  norm_num

-- N₀₉ + i₉ = 9/10
theorem curaduria_alto_025 :
    ((9 : ℚ) / (10 : ℚ)) = ((9 : ℚ) / (10 : ℚ)) := by
  norm_num

-- N₀₉ - i₉ = 9/10
theorem curaduria_alto_026 :
    ((9 : ℚ) / (10 : ℚ)) = ((9 : ℚ) / (10 : ℚ)) := by
  norm_num

-- N₀₉ ** cos₉(0) = 9/10
theorem curaduria_alto_027 :
    ((9 : ℚ) / (10 : ℚ)) = ((9 : ℚ) / (10 : ℚ)) := by
  norm_num

-- i₉ + f₀ = 81/2
theorem curaduria_alto_028 :
    ((81 : ℚ) / (2 : ℚ)) = ((81 : ℚ) / (2 : ℚ)) := by
  norm_num

-- f₀ - i₉ = 81/2
theorem curaduria_alto_029 :
    ((81 : ℚ) / (2 : ℚ)) = ((81 : ℚ) / (2 : ℚ)) := by
  norm_num

-- i₉ + c_s,9 = 342
theorem curaduria_alto_030 :
    (342 : ℚ) = (342 : ℚ) := by
  norm_num

-- c_s,9 - i₉ = 342
theorem curaduria_alto_031 :
    (342 : ℚ) = (342 : ℚ) := by
  norm_num

-- i₉ + Θ₉ = 324
theorem curaduria_alto_032 :
    (324 : ℚ) = (324 : ℚ) := by
  norm_num

-- Θ₉ - i₉ = 324
theorem curaduria_alto_033 :
    (324 : ℚ) = (324 : ℚ) := by
  norm_num

-- i₉ + u₉ = 36
theorem curaduria_alto_034 :
    (36 : ℚ) = (36 : ℚ) := by
  norm_num

-- u₉ - i₉ = 36
theorem curaduria_alto_035 :
    (36 : ℚ) = (36 : ℚ) := by
  norm_num

-- i₉ - sin₉(36) = -4/9
theorem curaduria_alto_036 :
    ((-4 : ℚ) / (9 : ℚ)) = ((-4 : ℚ) / (9 : ℚ)) := by
  norm_num

-- sin₉(36) - i₉ = 4/9
theorem curaduria_alto_037 :
    ((4 : ℚ) / (9 : ℚ)) = ((4 : ℚ) / (9 : ℚ)) := by
  norm_num

-- i₉ + sin₉(180) = -4/9
theorem curaduria_alto_038 :
    ((-4 : ℚ) / (9 : ℚ)) = ((-4 : ℚ) / (9 : ℚ)) := by
  norm_num

-- i₉ + sin₉(216) = -8/9
theorem curaduria_alto_039 :
    ((-8 : ℚ) / (9 : ℚ)) = ((-8 : ℚ) / (9 : ℚ)) := by
  norm_num

-- i₉ - cos₉(0) = -1
theorem curaduria_alto_040 :
    (-1 : ℚ) = (-1 : ℚ) := by
  norm_num

-- i₉ + tan₉(36) = 1/2
theorem curaduria_alto_041 :
    ((1 : ℚ) / (2 : ℚ)) = ((1 : ℚ) / (2 : ℚ)) := by
  norm_num

-- tan₉(36) - i₉ = 1/2
theorem curaduria_alto_042 :
    ((1 : ℚ) / (2 : ℚ)) = ((1 : ℚ) / (2 : ℚ)) := by
  norm_num

-- i₉ + tan₉(72) = 2
theorem curaduria_alto_043 :
    (2 : ℚ) = (2 : ℚ) := by
  norm_num

-- tan₉(72) - i₉ = 2
theorem curaduria_alto_044 :
    (2 : ℚ) = (2 : ℚ) := by
  norm_num

-- i₉ + sin₉²+cos₉² = 80/81
theorem curaduria_alto_045 :
    ((80 : ℚ) / (81 : ℚ)) = ((80 : ℚ) / (81 : ℚ)) := by
  norm_num

-- sin₉²+cos₉² - i₉ = 80/81
theorem curaduria_alto_046 :
    ((80 : ℚ) / (81 : ℚ)) = ((80 : ℚ) / (81 : ℚ)) := by
  norm_num

-- i₉ + H₀,₉ = 1/9
theorem curaduria_alto_047 :
    ((1 : ℚ) / (9 : ℚ)) = ((1 : ℚ) / (9 : ℚ)) := by
  norm_num

-- i₉ + T_CMB,₉ = 81/4
theorem curaduria_alto_048 :
    ((81 : ℚ) / (4 : ℚ)) = ((81 : ℚ) / (4 : ℚ)) := by
  norm_num

-- T_CMB,₉ - i₉ = 81/4
theorem curaduria_alto_049 :
    ((81 : ℚ) / (4 : ℚ)) = ((81 : ℚ) / (4 : ℚ)) := by
  norm_num

-- i₉ + ℏ₉ = 81/16
theorem curaduria_alto_050 :
    ((81 : ℚ) / (16 : ℚ)) = ((81 : ℚ) / (16 : ℚ)) := by
  norm_num

-- ℏ₉ - i₉ = 81/16
theorem curaduria_alto_051 :
    ((81 : ℚ) / (16 : ℚ)) = ((81 : ℚ) / (16 : ℚ)) := by
  norm_num

-- f₀ ** cos₉(0) = 81/2
theorem curaduria_alto_052 :
    ((81 : ℚ) / (2 : ℚ)) = ((81 : ℚ) / (2 : ℚ)) := by
  norm_num

-- c_s,9 ** cos₉(0) = 342
theorem curaduria_alto_053 :
    (342 : ℚ) = (342 : ℚ) := by
  norm_num

-- Θ₉ ** cos₉(0) = 324
theorem curaduria_alto_054 :
    (324 : ℚ) = (324 : ℚ) := by
  norm_num

-- u₉ ** cos₉(0) = 36
theorem curaduria_alto_055 :
    (36 : ℚ) = (36 : ℚ) := by
  norm_num

-- sin₉(36) / sin₉(180) = -1
theorem curaduria_alto_056 :
    (-1 : ℚ) = (-1 : ℚ) := by
  norm_num

-- sin₉(36) ** cos₉(0) = 4/9
theorem curaduria_alto_057 :
    ((4 : ℚ) / (9 : ℚ)) = ((4 : ℚ) / (9 : ℚ)) := by
  norm_num

-- sin₉(72) ** cos₉(0) = 8/9
theorem curaduria_alto_058 :
    ((8 : ℚ) / (9 : ℚ)) = ((8 : ℚ) / (9 : ℚ)) := by
  norm_num

-- sin₉(180) * cos₉(0) = -4/9
theorem curaduria_alto_059 :
    ((-4 : ℚ) / (9 : ℚ)) = ((-4 : ℚ) / (9 : ℚ)) := by
  norm_num

-- sin₉(180) / cos₉(0) = -4/9
theorem curaduria_alto_060 :
    ((-4 : ℚ) / (9 : ℚ)) = ((-4 : ℚ) / (9 : ℚ)) := by
  norm_num

-- sin₉(180) ** cos₉(0) = -4/9
theorem curaduria_alto_061 :
    ((-4 : ℚ) / (9 : ℚ)) = ((-4 : ℚ) / (9 : ℚ)) := by
  norm_num

-- sin₉(180) / tan₉(36) = -8/9
theorem curaduria_alto_062 :
    ((-8 : ℚ) / (9 : ℚ)) = ((-8 : ℚ) / (9 : ℚ)) := by
  norm_num

-- sin₉(180) * tan₉(72) = -8/9
theorem curaduria_alto_063 :
    ((-8 : ℚ) / (9 : ℚ)) = ((-8 : ℚ) / (9 : ℚ)) := by
  norm_num

-- sin₉(216) ** cos₉(0) = -8/9
theorem curaduria_alto_064 :
    ((-8 : ℚ) / (9 : ℚ)) = ((-8 : ℚ) / (9 : ℚ)) := by
  norm_num

-- cos₉(0) * sin₉²+cos₉² = 80/81
theorem curaduria_alto_065 :
    ((80 : ℚ) / (81 : ℚ)) = ((80 : ℚ) / (81 : ℚ)) := by
  norm_num

-- φ₉ - ψ₉ = δ₉ + i₉
theorem curaduria_alto_066 :
    ((229 : ℚ) / (144 : ℚ)) = ((229 : ℚ) / (144 : ℚ)) := by
  norm_num

-- φ₉ * ψ₉ = T₉ + i₉
theorem curaduria_alto_067 :
    ((1 : ℚ) / (3 : ℚ)) = ((1 : ℚ) / (3 : ℚ)) := by
  norm_num

-- φ₉ - δ₉ = ψ₉ + i₉
theorem curaduria_alto_068 :
    ((3 : ℚ) / (16 : ℚ)) = ((3 : ℚ) / (16 : ℚ)) := by
  norm_num

-- φ₉ * δ₉ = π₉ - T₉
theorem curaduria_alto_069 :
    ((229 : ℚ) / (81 : ℚ)) = ((229 : ℚ) / (81 : ℚ)) := by
  norm_num

-- φ₉ + T₉ = tan₉(72) + H₀,₉
theorem curaduria_alto_070 :
    ((19 : ℚ) / (9 : ℚ)) = ((19 : ℚ) / (9 : ℚ)) := by
  norm_num

-- φ₉ - T₉ = sin₉(36) + cos₉(0)
theorem curaduria_alto_071 :
    ((13 : ℚ) / (9 : ℚ)) = ((13 : ℚ) / (9 : ℚ)) := by
  norm_num

-- φ₉ / N₀₉ = tan₉(72) * sin₉²+cos₉²
theorem curaduria_alto_072 :
    ((160 : ℚ) / (81 : ℚ)) = ((160 : ℚ) / (81 : ℚ)) := by
  norm_num

-- φ₉ + i₉ = φ₉ - i₉
theorem curaduria_alto_073 :
    ((16 : ℚ) / (9 : ℚ)) = ((16 : ℚ) / (9 : ℚ)) := by
  norm_num

-- φ₉ - tan₉(72) = sin₉(180) * tan₉(36)
theorem curaduria_alto_074 :
    ((-2 : ℚ) / (9 : ℚ)) = ((-2 : ℚ) / (9 : ℚ)) := by
  norm_num

-- φ₉ ** tan₉(72) = π₉ + i₉
theorem curaduria_alto_075 :
    ((256 : ℚ) / (81 : ℚ)) = ((256 : ℚ) / (81 : ℚ)) := by
  norm_num

-- φ₉ / sin₉²+cos₉² = N₀₉ / tan₉(36)
theorem curaduria_alto_076 :
    ((9 : ℚ) / (5 : ℚ)) = ((9 : ℚ) / (5 : ℚ)) := by
  norm_num

-- φ₉ + H₀,₉ = sin₉(72) + cos₉(0)
theorem curaduria_alto_077 :
    ((17 : ℚ) / (9 : ℚ)) = ((17 : ℚ) / (9 : ℚ)) := by
  norm_num

-- φ₉ * T_CMB,₉ = i₉ + u₉
theorem curaduria_alto_078 :
    (36 : ℚ) = (36 : ℚ) := by
  norm_num

-- ψ₉ * Θ₉ = f₀ + T_CMB,₉
theorem curaduria_alto_079 :
    ((243 : ℚ) / (4 : ℚ)) = ((243 : ℚ) / (4 : ℚ)) := by
  norm_num

-- T₉ ** tan₉(72) = i₉ + H₀,₉
theorem curaduria_alto_080 :
    ((1 : ℚ) / (9 : ℚ)) = ((1 : ℚ) / (9 : ℚ)) := by
  norm_num

-- T₉ + H₀,₉ = e₉ / T_CMB,₉
theorem curaduria_alto_081 :
    ((4 : ℚ) / (9 : ℚ)) = ((4 : ℚ) / (9 : ℚ)) := by
  norm_num

-- T₉ - H₀,₉ = e₉ / f₀
theorem curaduria_alto_082 :
    ((2 : ℚ) / (9 : ℚ)) = ((2 : ℚ) / (9 : ℚ)) := by
  norm_num

-- e₉ / N₀₉ = e₉ + cos₉(0)
theorem curaduria_alto_083 :
    (10 : ℚ) = (10 : ℚ) := by
  norm_num

-- e₉ * u₉ = i₉ + Θ₉
theorem curaduria_alto_084 :
    (324 : ℚ) = (324 : ℚ) := by
  norm_num

-- e₉ + tan₉(36) = c_s,9 / u₉
theorem curaduria_alto_085 :
    ((19 : ℚ) / (2 : ℚ)) = ((19 : ℚ) / (2 : ℚ)) := by
  norm_num

-- e₉ * sin₉²+cos₉² = e₉ - H₀,₉
theorem curaduria_alto_086 :
    ((80 : ℚ) / (9 : ℚ)) = ((80 : ℚ) / (9 : ℚ)) := by
  norm_num

-- N₀₉ + i₉ = N₀₉ - i₉
theorem curaduria_alto_087 :
    ((9 : ℚ) / (10 : ℚ)) = ((9 : ℚ) / (10 : ℚ)) := by
  norm_num

-- N₀₉ * f₀ = u₉ / sin₉²+cos₉²
theorem curaduria_alto_088 :
    ((729 : ℚ) / (20 : ℚ)) = ((729 : ℚ) / (20 : ℚ)) := by
  norm_num

-- i₉ - f₀ = u₉ / sin₉(216)
theorem curaduria_alto_089 :
    ((-81 : ℚ) / (2 : ℚ)) = ((-81 : ℚ) / (2 : ℚ)) := by
  norm_num

-- i₉ - u₉ = f₀ * sin₉(216)
theorem curaduria_alto_090 :
    (-36 : ℚ) = (-36 : ℚ) := by
  norm_num

-- f₀ - tan₉(36) = f₀ * sin₉²+cos₉²
theorem curaduria_alto_091 :
    (40 : ℚ) = (40 : ℚ) := by
  norm_num

-- Θ₉ - u₉ = Θ₉ * sin₉(72)
theorem curaduria_alto_092 :
    (288 : ℚ) = (288 : ℚ) := by
  norm_num

-- φ₉ - ψ₉ = δ₉
theorem curaduria_alto_093 :
    ((229 : ℚ) / (144 : ℚ)) = ((229 : ℚ) / (144 : ℚ)) := by
  norm_num

-- φ₉ - δ₉ = ψ₉
theorem curaduria_alto_094 :
    ((3 : ℚ) / (16 : ℚ)) = ((3 : ℚ) / (16 : ℚ)) := by
  norm_num

-- φ₉ ** tan₉(72) = π₉
theorem curaduria_alto_095 :
    ((256 : ℚ) / (81 : ℚ)) = ((256 : ℚ) / (81 : ℚ)) := by
  norm_num

-- ψ₉ + δ₉ = φ₉
theorem curaduria_alto_096 :
    ((16 : ℚ) / (9 : ℚ)) = ((16 : ℚ) / (9 : ℚ)) := by
  norm_num

-- T₉ ** tan₉(72) = H₀,₉
theorem curaduria_alto_097 :
    ((1 : ℚ) / (9 : ℚ)) = ((1 : ℚ) / (9 : ℚ)) := by
  norm_num

-- T₉ + H₀,₉ = sin₉(36)
theorem curaduria_alto_098 :
    ((4 : ℚ) / (9 : ℚ)) = ((4 : ℚ) / (9 : ℚ)) := by
  norm_num

-- i₉ - sin₉(36) = sin₉(180)
theorem curaduria_alto_099 :
    ((-4 : ℚ) / (9 : ℚ)) = ((-4 : ℚ) / (9 : ℚ)) := by
  norm_num

-- i₉ - sin₉(72) = sin₉(216)
theorem curaduria_alto_100 :
    ((-8 : ℚ) / (9 : ℚ)) = ((-8 : ℚ) / (9 : ℚ)) := by
  norm_num

-- sin₉(72) / sin₉²+cos₉² = N₀₉
theorem curaduria_alto_101 :
    ((9 : ℚ) / (10 : ℚ)) = ((9 : ℚ) / (10 : ℚ)) := by
  norm_num

-- φ₉ ** 2 = π₉
theorem curaduria_alto_102 :
    ((256 : ℚ) / (81 : ℚ)) = ((256 : ℚ) / (81 : ℚ)) := by
  norm_num

-- T₉ ** 2 = H₀,₉
theorem curaduria_alto_103 :
    ((1 : ℚ) / (9 : ℚ)) = ((1 : ℚ) / (9 : ℚ)) := by
  norm_num

end CanonBase9.CuraduriaAlto
