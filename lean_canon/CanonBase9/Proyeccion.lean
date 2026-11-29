import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false




namespace CanonBase9.Proyeccion

def PHI9_Q : ℚ := 16 / 9
def Z_BACKUP_Q : ℚ := 1 / 100

def zEfectiva (z : ℚ) : ℚ :=
  if z = 0 then Z_BACKUP_Q else z

def proyectarPantalla (x y z aspect : ℚ) : ℚ × ℚ :=
  let ze := zEfectiva z
  ((x / ze) * aspect, y / ze)

def proyectarCanon (x y z : ℚ) : ℚ × ℚ :=
  proyectarPantalla x y z PHI9_Q

theorem z_efectiva_no_cero_en_cero :
    zEfectiva 0 = 1 / 100 := by
  unfold zEfectiva Z_BACKUP_Q
  simp

theorem proyectar_origen_en_cero (z aspect : ℚ) :
    proyectarPantalla 0 0 z aspect = (0, 0) := by
  unfold proyectarPantalla
  simp

theorem proyectar_canon_usa_phi9 (x y z : ℚ) :
    proyectarCanon x y z = proyectarPantalla x y z PHI9_Q := by
  rfl

theorem relacion_aspecto_x (x y z aspect : ℚ) (hze : zEfectiva z ≠ 0) :
    (proyectarPantalla x y z aspect).1 * zEfectiva z = x * aspect := by
  unfold proyectarPantalla
  dsimp
  field_simp [hze]

end CanonBase9.Proyeccion
