import hashlib
import re
from pathlib import Path
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent

CANDIDATE_DIRS = [
    BASE_DIR,
    BASE_DIR / "lean_canon",
    BASE_DIR.parent / "Base 9 LEAN" / "canon_asease9_lean",
    Path("/var/www/base9/lean_canon"),
]

LOG_NAMES = [
    "VERIFICACION_LEAN.txt",
    "VERIFICACION_LEAN_2.txt",
]


def _resolver_dir_y_log() -> tuple[Path | None, Path | None]:
    # 1. Buscar primero un directorio que contenga algún archivo de verificación
    for d in CANDIDATE_DIRS:
        if d.exists():
            for nombre in LOG_NAMES:
                p = d / nombre
                if p.exists():
                    return d, p

    # 2. Si el log está en BASE_DIR pero los módulos .lean están en otra carpeta
    for nombre in LOG_NAMES:
        log_raiz = BASE_DIR / nombre
        if log_raiz.exists():
            for d in CANDIDATE_DIRS:
                if d.exists() and any(d.rglob("*.lean")):
                    return d, log_raiz
            return BASE_DIR, log_raiz

    return None, None


def _sha256_archivo(ruta: Path) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(65536), b""):
            h.update(bloque)
    return h.hexdigest().upper()


def _parsear_verificacion(contenido: str) -> dict:
    estado_ok = "Build completed successfully" in contenido
    m_jobs = re.search(r"Build completed successfully \((\d+) jobs\)", contenido)
    jobs = int(m_jobs.group(1)) if m_jobs else 0

    hashes = {}
    if "=== HASHES SHA-256 ===" in contenido:
        bloque_hashes = contenido.split("=== HASHES SHA-256 ===", 1)[1]
        for linea in bloque_hashes.splitlines():
            linea = linea.strip()
            if not linea:
                continue
            partes = linea.split(maxsplit=1)
            if len(partes) == 2 and len(partes[0]) == 64:
                sha = partes[0].upper()
                archivo = partes[1].strip().replace("\\", "/")
                hashes[archivo] = sha

    advertencias = [
        l for l in contenido.splitlines()
        if l.strip().startswith("warning:")
    ]

    return {
        "ok": estado_ok,
        "jobs": jobs,
        "hashes": hashes,
        "advertencias": advertencias,
    }


def render(tema_actual=None):
    st.subheader("Verificación Formal en Lean 4 — Canon Base 9")
    st.caption(
        "Validación pre-compilada con Lake + Mathlib · Auditoría SHA-256 sin carga de compilación en el servidor"
    )

    lean_dir, log_file = _resolver_dir_y_log()
    if not lean_dir or not log_file:
        st.warning(
            "No se encontró el archivo de verificación (`VERIFICACION_LEAN.txt` / `VERIFICACION_LEAN_2.txt`) "
            "ni el directorio del canon Lean en las rutas configuradas."
        )
        return

    contenido_log = log_file.read_text(encoding="utf-8", errors="replace")
    datos = _parsear_verificacion(contenido_log)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Estado Compilación", "EXITOSO" if datos["ok"] else "REVISAR")
    with col2:
        st.metric("Tareas Lake (Jobs)", f"{datos['jobs']:,}".replace(",", "."))
    with col3:
        st.metric("Módulos Auditados (SHA-256)", len(datos["hashes"]))

    if datos["ok"]:
        st.success(
            f"Build completed successfully ({datos['jobs']} jobs) — Compilación verificada sin errores."
        )

    st.download_button(
        label=f"⬇️ Descargar certificado {log_file.name}",
        data=contenido_log,
        file_name=log_file.name,
        mime="text/plain",
    )

    st.divider()

    archivos_lean = sorted(
        [p.relative_to(lean_dir).as_posix() for p in lean_dir.rglob("*.lean")]
    )

    if not archivos_lean:
        st.info(
            f"Se cargó `{log_file.name}` desde `{log_file.parent}`, pero no hay archivos `.lean` en `{lean_dir}`."
        )
        return

    filtro = st.text_input(
        "🔍 Filtrar módulo Lean (ej: Egipto, Milenio, AlgebraHelicoidal, Basic):",
        "",
    )
    opciones = [a for a in archivos_lean if filtro.lower() in a.lower()] if filtro else archivos_lean

    if not opciones:
        st.info("Ningún módulo coincide con el filtro.")
        return

    seleccion = st.selectbox("📄 Seleccionar archivo fuente (.lean):", opciones)
    ruta_sel = lean_dir / seleccion
    codigo = ruta_sel.read_text(encoding="utf-8", errors="replace")

    hash_registrado = datos["hashes"].get(seleccion)
    hash_actual = _sha256_archivo(ruta_sel)

    if hash_registrado:
        if hash_registrado == hash_actual:
            st.success(f"Integridad SHA-256 verificada: `{hash_actual}`")
        else:
            st.error(
                f"Diferencia de hash detectada.\n\n"
                f"- Registrado: `{hash_registrado}`\n"
                f"- En disco:   `{hash_actual}`"
            )
    else:
        st.info(f"SHA-256 en disco: `{hash_actual}`")

    st.code(codigo, language="lean")

    extras = []
    for rel in ["curaduria_alto.json", "lakefile.toml", "lean-toolchain"]:
        p = lean_dir / rel
        if p.exists():
            extras.append((rel, p))
    for carpeta in ["Treatise", "script"]:
        c_dir = lean_dir / carpeta
        if c_dir.exists():
            for p in sorted(c_dir.rglob("*")):
                if p.is_file():
                    extras.append((p.relative_to(lean_dir).as_posix(), p))

    if extras:
        with st.expander("📚 Archivos complementarios del canon Lean (JSON, Lake, Treatise, scripts)"):
            nombres_extra = [e[0] for e in extras]
            sel_extra = st.selectbox("Seleccionar archivo complementario:", nombres_extra, key="lean_extra_sel")
            ruta_extra = lean_dir / sel_extra
            contenido_extra = ruta_extra.read_text(encoding="utf-8", errors="replace")
            st.code(contenido_extra, language="json" if sel_extra.endswith(".json") else "text")

    with st.expander("📋 Ver salida completa del log de compilación y advertencias del linter"):
        st.caption(f"Advertencias informativas del linter: {len(datos['advertencias'])}")
        st.text(contenido_log)


if __name__ == "__main__":
    render()