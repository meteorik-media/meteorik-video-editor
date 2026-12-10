"""Crea canales/<canal>/ con sus carpetas, su canal.yaml y los catálogos vacíos.

Uso: python scripts/nuevo_canal.py micanal
"""
import argparse
import re
import shutil

from comun import CANALES, RAIZ, TIPOS_CATALOGO, error


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("canal", help="id del canal: minúsculas, números, - o _")
    a = ap.parse_args()

    if not re.fullmatch(r"[a-z0-9_-]+", a.canal):
        error("usa solo minúsculas, números, - o _ en el id del canal")
    d = CANALES / a.canal
    if d.exists():
        error(f"{d} ya existe")

    for sub in ["csv", "musica", "sfx", "broll", "overlays", "personajes", "proyectos"]:
        (d / sub).mkdir(parents=True)

    cfg = (RAIZ / "config" / "canal.example.yaml").read_text(encoding="utf-8")
    cfg = cfg.replace("id: micanal", f"id: {a.canal}", 1)
    (d / "canal.yaml").write_text(cfg, encoding="utf-8")

    for tipo in TIPOS_CATALOGO:
        shutil.copy(RAIZ / "catalogos" / f"plantilla_{tipo}.csv", d / "csv" / f"{a.canal}_{tipo}.csv")

    print(f"Canal creado en {d}")
    print("Siguiente: edita canal.yaml y llena los CSV de csv/.")


if __name__ == "__main__":
    main()
