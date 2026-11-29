import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.Geofisica

def R_T_9 : ℚ := 729
def M_T_9 : ℚ := 531441
def G_9 : ℚ := 81 / 256
def G_T_9 : ℚ := 9
def RHO_T_9 : ℚ := 9
def OMEGA_T_9 : ℚ := 1 / 9
def C_S9_GEO : ℚ := 342
def PHI9_Q : ℚ := 16 / 9
def PI9_Q : ℚ := 256 / 81

def velocidadOndaSCuadrado : ℚ :=
  (C_S9_GEO ^ 2) / 3

def tiempoViaje (distancia : ℚ) (velocidad : ℚ := C_S9_GEO) : ℚ :=
  distancia / velocidad

def declinacionMagneticaCuadrado (Bx By : ℚ) : ℚ :=
  (By / Bx) ^ 2

def flujoGeotermico (K : ℚ) (dT_dz : ℚ := 1 / 9) : ℚ :=
  -K * dT_dz

def numeroRayleigh (alpha rho g dT d kappa eta : ℚ) : ℚ :=
  alpha * rho * g * dT * (d ^ 3) / (kappa * eta)

def distanciaGeodesicaCuadrado (dr r dtheta : ℚ) : ℚ :=
  (dr ^ 2) + (r ^ 2) * (dtheta ^ 2)

def derivaContinental (k : ℤ) (v0 : ℚ := G_T_9) : ℚ :=
  v0 * (PHI9_Q ^ k)

def radioPlano9 (k : ℤ) : ℚ :=
  R_T_9 * (PHI9_Q ^ k)

theorem vp_vs_cuadrado_es_tres (h : C_S9_GEO ^ 2 ≠ 0) :
    (C_S9_GEO ^ 2) / velocidadOndaSCuadrado = 3 := by
  unfold velocidadOndaSCuadrado C_S9_GEO
  field_simp [h]

theorem viaje_en_un_segundo_canon :
    tiempoViaje C_S9_GEO C_S9_GEO = 1 := by
  unfold tiempoViaje C_S9_GEO
  norm_num

theorem deriva_k_cero (v0 : ℚ) :
    derivaContinental (0 : ℤ) v0 = v0 := by
  unfold derivaContinental
  simp

theorem radio_plano_k_cero :
    radioPlano9 (0 : ℤ) = R_T_9 := by
  unfold radioPlano9
  simp

end CanonBase9.Geofisica
