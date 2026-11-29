import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.Frecuencia

def F0_Q : ℚ := 81 / 2
def F_CLOCK_9 : ℚ := 54
def FS_9 : ℚ := 486
def N_OCTAVAS : Nat := 6
def N_NOTAS : Nat := 12

def secuenciaA : Nat -> ℚ
  | 0 => 0
  | 1 => 4
  | 2 => 9
  | 3 => 14
  | 4 => 19
  | 5 => 24
  | 6 => 30
  | 7 => 36
  | 8 => 42
  | 9 => 49
  | 10 => 56
  | 11 => 64
  | _ => 0

def frecuenciaCanonica (n m : Nat) : ℚ :=
  9 * (72 + secuenciaA n) * ((2 : ℚ) ^ m) / 16

def frecuenciaMi (m : Nat) : ℚ :=
  frecuenciaCanonica 0 m

def frecuenciaDesplazada (n m : Nat) (k : ℤ) : ℚ :=
  frecuenciaCanonica n m * ((2 : ℚ) ^ k)

theorem f0_nota_mi_octava_cero :
    frecuenciaCanonica 0 0 = F0_Q := by
  unfold frecuenciaCanonica secuenciaA F0_Q
  norm_num

theorem muestreo_es_nueve_por_reloj :
    FS_9 = 9 * F_CLOCK_9 := by
  unfold FS_9 F_CLOCK_9
  norm_num

theorem matriz_total_72_valores :
    N_OCTAVAS * N_NOTAS = 72 := by
  unfold N_OCTAVAS N_NOTAS
  norm_num

theorem mi_octava_uno_es_81 :
    frecuenciaMi 1 = 81 := by
  unfold frecuenciaMi frecuenciaCanonica secuenciaA
  norm_num

theorem desplazamiento_cero_identidad (n m : Nat) :
    frecuenciaDesplazada n m (0 : ℤ) = frecuenciaCanonica n m := by
  unfold frecuenciaDesplazada
  simp

end CanonBase9.Frecuencia
