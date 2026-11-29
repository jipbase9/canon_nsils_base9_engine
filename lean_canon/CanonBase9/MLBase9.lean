import Mathlib.Data.Rat.Defs
import Mathlib.Tactic

set_option linter.style.header false
set_option linter.style.docString false
set_option linter.style.whitespace false

namespace CanonBase9.MLBase9

def PHI9_Q : ℚ := 16 / 9
def PI9_Q : ℚ := 256 / 81
def U9_Q : ℚ := 36
def THETA9_Q : ℚ := 324
def PASO_B9 : ℚ := 1 / 9

def nodoGrilla (k paso : ℚ) : ℚ :=
  k * paso

def actualizacionRacional (w grad lr : ℚ) : ℚ :=
  w - lr * grad

def actualizacionProyectada (k grad lr paso : ℚ) : ℚ :=
  actualizacionRacional (nodoGrilla k paso) grad lr

def actualizarDosPasos (w g1 g2 lr : ℚ) : ℚ :=
  actualizacionRacional (actualizacionRacional w g1 lr) g2 lr

theorem nodo_grilla_aditivo (k1 k2 paso : ℚ) :
    nodoGrilla (k1 + k2) paso = nodoGrilla k1 paso + nodoGrilla k2 paso := by
  unfold nodoGrilla
  ring

theorem nodo_grilla_conmutativo (k paso : ℚ) :
    nodoGrilla k paso = nodoGrilla paso k := by
  unfold nodoGrilla
  ring

theorem paso_base9_nueve_es_uno :
    nodoGrilla 9 PASO_B9 = 1 := by
  unfold nodoGrilla PASO_B9
  norm_num

theorem paso_base9_treinta_y_seis_es_cuatro :
    nodoGrilla U9_Q PASO_B9 = 4 := by
  unfold nodoGrilla U9_Q PASO_B9
  norm_num

theorem paso_base9_theta_es_u9 :
    nodoGrilla THETA9_Q PASO_B9 = U9_Q := by
  unfold nodoGrilla THETA9_Q PASO_B9 U9_Q
  norm_num

theorem actualizacion_desde_nodo (k grad lr paso : ℚ) :
    actualizacionProyectada k grad lr paso = k * paso - lr * grad := by
  unfold actualizacionProyectada actualizacionRacional nodoGrilla
  ring

theorem actualizacion_gradiente_cero (w lr : ℚ) :
    actualizacionRacional w 0 lr = w := by
  unfold actualizacionRacional
  ring

theorem actualizacion_lr_cero (w grad : ℚ) :
    actualizacionRacional w grad 0 = w := by
  unfold actualizacionRacional
  ring

theorem dos_pasos_forma_cerrada (w g1 g2 lr : ℚ) :
    actualizarDosPasos w g1 g2 lr = w - lr * (g1 + g2) := by
  unfold actualizarDosPasos actualizacionRacional
  ring

theorem linealidad_gradientes_secuencial (w g1 g2 lr : ℚ) :
    actualizacionRacional w (g1 + g2) lr =
      actualizacionRacional (actualizacionRacional w g1 lr) g2 lr := by
  unfold actualizacionRacional
  ring

theorem pi9_es_phi9_cuadrado :
    PI9_Q = PHI9_Q ^ 2 := by
  unfold PI9_Q PHI9_Q
  norm_num

theorem paso_base9_dieciseis_es_phi9 :
    nodoGrilla 16 PASO_B9 = PHI9_Q := by
  unfold nodoGrilla PASO_B9 PHI9_Q
  norm_num

theorem paso_base9_doscientos_cincuenta_y_seis_es_pi9 :
    nodoGrilla 256 (PASO_B9 ^ 2) = PI9_Q := by
  unfold nodoGrilla PASO_B9 PI9_Q
  norm_num

theorem actualizacion_desde_phi9 (grad lr : ℚ) :
    actualizacionRacional PHI9_Q grad lr = PHI9_Q - lr * grad := by
  unfold actualizacionRacional
  ring

end CanonBase9.MLBase9
