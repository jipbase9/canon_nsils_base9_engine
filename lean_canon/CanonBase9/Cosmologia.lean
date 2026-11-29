import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false



/-!
Módulo `Cosmologia` del framework Canon Base 9 en aritmética exacta.
-/

namespace CanonBase9.Cosmologia

def PHI9_Q : ℚ := 16 / 9
def PI9_Q : ℚ := 256 / 81
def H0_9 : ℚ := 1 / 9
def G_9 : ℚ := 81 / 256
def C_9 : ℚ := 9
def T_CMB_9 : ℚ := 9 / 4

def OMEGA_MATERIA : ℚ := 1 / 4
def OMEGA_RADIACION : ℚ := 0
def OMEGA_VACIO : ℚ := 3 / 4
def OMEGA_TOTAL : ℚ := 1
def N_ESPECTRAL : ℚ := 1
def X_HIDROGENO : ℚ := 3 / 4
def Y_HELIO : ℚ := 1 / 4

def densidadCritica (H : ℚ := H0_9) (G : ℚ := G_9) : ℚ :=
  3 * (H ^ 2) / (8 * PI9_Q * G)

def parametroDensidad (rho rho_c : ℚ) : ℚ :=
  rho / rho_c

def ecuacionFriedmann (a rho : ℚ) (k : ℤ := 0) (Lambda : ℚ := 0)
    (G : ℚ := G_9) (c : ℚ := C_9) : ℚ :=
  (8 * PI9_Q * G / 3) * rho - (k : ℚ) * (c ^ 2) / (a ^ 2) + Lambda * (c ^ 2) / 3

def factorEscalaVacio (exponente : ℤ := 0) : ℚ :=
  (9 : ℚ) ^ exponente

def factorEscalaRadiacionCuadrado (t : ℚ) (t0 : ℚ := 1) : ℚ :=
  t / t0

def edadUniverso (H0 : ℚ := H0_9) : ℚ :=
  1 / H0

def redshift (a : ℚ) : ℚ :=
  1 / a - 1

def factorEscalaDesdeZ (z : ℚ) : ℚ :=
  1 / (1 + z)

def velocidadRecesion (z : ℚ) (c : ℚ := C_9) : ℚ :=
  c * z

def temperaturaUniverso (a : ℚ) (T0 : ℚ := T_CMB_9) : ℚ :=
  T0 / a

def densidadEnergia9 (_H0 : ℚ := H0_9)
    (Lambda : ℚ := 3 * (H0_9 ^ 2) / (C_9 ^ 2)) : ℚ :=
  Lambda * (C_9 ^ 2) / (8 * PI9_Q * G_9)

def escaladoDensidad (rho0 a : ℚ) (exponenteEntero : ℤ) : ℚ :=
  rho0 * (a ^ exponenteEntero)

def funcionCorrelacion (r r0 : ℚ := 1) (n : ℤ := 2) : ℚ :=
  (r / r0) ^ (-n)

def espectroPotencia (k : ℚ) (n : ℤ := 1) : ℚ :=
  k ^ n

def horizonteParticula (t : ℚ) (c : ℚ := C_9) : ℚ :=
  c * t

def horizonteEvento (H0 : ℚ := H0_9) (c : ℚ := C_9) : ℚ :=
  c / H0

def distanciaComovil (z : ℚ) (H0 : ℚ := H0_9) (c : ℚ := C_9) : ℚ :=
  (c / H0) * z

def tiempoConformacional (a : ℚ) (H0 : ℚ := H0_9) : ℚ :=
  -(1 : ℚ) / (H0 * a)

theorem suma_densidades_canonicas :
    OMEGA_MATERIA + OMEGA_RADIACION + OMEGA_VACIO = OMEGA_TOTAL := by
  unfold OMEGA_MATERIA OMEGA_RADIACION OMEGA_VACIO OMEGA_TOTAL
  norm_num

theorem suma_abundancias_primordiales :
    X_HIDROGENO + Y_HELIO = 1 := by
  unfold X_HIDROGENO Y_HELIO
  norm_num

theorem edad_universo_canonica :
    edadUniverso H0_9 = 9 := by
  unfold edadUniverso H0_9
  norm_num

theorem horizonte_evento_canonico :
    horizonteEvento H0_9 C_9 = 81 := by
  unfold horizonteEvento H0_9 C_9
  norm_num

theorem densidad_critica_canonica :
    densidadCritica H0_9 G_9 = 1 / 216 := by
  unfold densidadCritica H0_9 G_9 PI9_Q
  norm_num

theorem densidad_energia9_canonica :
    densidadEnergia9 H0_9 (3 * (H0_9 ^ 2) / (C_9 ^ 2)) = 1 / 216 := by
  unfold densidadEnergia9 H0_9 C_9 PI9_Q G_9
  norm_num

theorem factor_escala_vacio_cero :
    factorEscalaVacio 0 = 1 := by
  unfold factorEscalaVacio
  norm_num

theorem factor_escala_radiacion_cuadrado_uno :
    factorEscalaRadiacionCuadrado 1 1 = 1 := by
  unfold factorEscalaRadiacionCuadrado
  norm_num

theorem redshift_de_un_medio :
    redshift (1 / 2) = 1 := by
  unfold redshift
  norm_num

theorem factor_escala_desde_z_uno :
    factorEscalaDesdeZ 1 = 1 / 2 := by
  unfold factorEscalaDesdeZ
  norm_num

theorem velocidad_recesion_z_un_noveno :
    velocidadRecesion (1 / 9) C_9 = 1 := by
  unfold velocidadRecesion C_9
  norm_num

theorem temperatura_universo_en_uno :
    temperaturaUniverso 1 T_CMB_9 = 9 / 4 := by
  unfold temperaturaUniverso T_CMB_9
  norm_num

theorem horizonte_particula_en_uno :
    horizonteParticula 1 C_9 = 9 := by
  unfold horizonteParticula C_9
  norm_num

theorem distancia_comovil_z_uno :
    distanciaComovil 1 H0_9 C_9 = 81 := by
  unfold distanciaComovil H0_9 C_9
  norm_num

theorem tiempo_conformacional_en_uno :
    tiempoConformacional 1 H0_9 = -9 := by
  unfold tiempoConformacional H0_9
  norm_num

end CanonBase9.Cosmologia
