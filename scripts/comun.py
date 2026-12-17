"""Utilidades compartidas: rutas, config del canal, tiempos y catálogos."""
from __future__ import annotations

import csv
import io
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CANALES = RAIZ / "canales"
TIPOS_CATALOGO = ["musica", "musica_full", "sfx", "broll", "voz"]


def error(msg: str, code: int = 1):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def ruta_canal(canal: str | Path) -> Path:
    p = Path(canal)
    if p.is_dir():
        return p.resolve()
    p = CANALES / str(canal)
    if not p.is_dir():
        error(f"no existe el canal '{canal}'. Créalo con: python scripts/nuevo_canal.py {canal}")
    return p


def cargar_config(canal_dir: Path) -> dict:
    import yaml

    f = canal_dir / "canal.yaml"
    if not f.exists():
        error(f"falta {f}")
    with open(f, encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def a_segundos(t: str | float | int | None) -> float | None:
    """Acepta ss, mm:ss, h:mm:ss y con decimales (.00). Devuelve segundos."""
    if t is None:
        return None
    if isinstance(t, (int, float)):
        return float(t)
    t = str(t).strip().replace(",", ".")
    if not t:
        return None
    partes = t.split(":")
    try:
        nums = [float(x) for x in partes]
    except ValueError:
        return None
    s = 0.0
    for n in nums:
        s = s * 60 + n
    return s


def a_tiempo(s: float) -> str:
    m, s = divmod(s, 60)
    h, m = divmod(int(m), 60)
    return f"{h}:{m:02d}:{s:05.2f}" if h else f"{m:02d}:{s:05.2f}"


def leer_catalogo(canal_dir: Path, tipo: str) -> list[dict]:
    canal = canal_dir.name
    f = canal_dir / "csv" / f"{canal}_{tipo}.csv"
    if not f.exists():
        return []
    return leer_csv(f)


def leer_csv(f: Path) -> list[dict]:
    """Lee un CSV aunque venga de Excel (Windows o Mac) o de Numbers: UTF-8, Windows-1252 o Mac Roman,
    y separado por comas o por punto y coma."""
    datos = Path(f).read_bytes()
    try:
        texto = datos.decode("utf-8-sig")
    except UnicodeDecodeError:
        # Excel en Windows guarda en cp1252 y Excel en Mac en Mac Roman: gana la que dé más letras del español
        def puntos(t):
            return sum(t.count(c) for c in "áéíóúñüÁÉÍÓÚÑÜ¿¡") - 5 * sum(t.count(c) for c in "ŽœŸ–—ˆ‡†•")
        opciones = [datos.decode(c, errors="replace") for c in ("cp1252", "mac_roman")]
        texto = max(opciones, key=puntos)
    texto = unicodedata.normalize("NFC", texto)
    primera = texto.split("\n", 1)[0]
    sep = ";" if primera.count(";") > primera.count(",") else ","
    lector = csv.DictReader(io.StringIO(texto, newline=""), delimiter=sep)
    return [{k.strip(): (v or "").strip() for k, v in fila.items() if k} for fila in lector]


def _clave(nombre: str) -> str:
    return unicodedata.normalize("NFC", nombre).casefold()


def buscar_archivo(base: Path, sub: str, nombre: str) -> Path | None:
    """Busca un archivo de la biblioteca por nombre dentro de base/sub (y subcarpetas).
    Ignora mayúsculas y la forma en que el sistema guarda los acentos (macOS los separa a veces)."""
    if not nombre:
        return None
    carpeta = base / sub
    directo = carpeta / nombre
    if directo.exists():
        return directo
    if not carpeta.is_dir():
        return None
    objetivo = _clave(nombre)
    for p in carpeta.rglob("*"):
        if p.is_file() and _clave(p.name) == objetivo:
            return p
    return None


def indice(canal_dir: Path, tipo: str, clave: str = "id") -> dict[str, dict]:
    return {f[clave]: f for f in leer_catalogo(canal_dir, tipo) if f.get(clave)}


def es_tolerancia(licencia: str) -> bool:
    return "tolerancia del autor" in licencia.lower()


def ffmpeg(*args: str, silencioso: bool = True) -> subprocess.CompletedProcess:
    if not shutil.which("ffmpeg"):
        error("ffmpeg no está en el PATH")
    cmd = ["ffmpeg", "-hide_banner", "-y", *args]
    r = subprocess.run(cmd, capture_output=silencioso, text=True)
    if r.returncode != 0:
        print(r.stderr[-3000:] if r.stderr else "", file=sys.stderr)
        error("ffmpeg falló: " + " ".join(cmd))
    return r


def duracion(archivo: Path) -> float:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(archivo)],
        capture_output=True, text=True,
    )
    try:
        return float(r.stdout.strip())
    except ValueError:
        error(f"no pude leer la duración de {archivo}")
        return 0.0
