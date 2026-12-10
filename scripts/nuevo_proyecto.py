"""Crea un proyecto de vídeo copiando plantilla_proyecto/.

Uso: python scripts/nuevo_proyecto.py micanal 2026-12_mi-tema
"""
import argparse
import re
import shutil

from comun import RAIZ, error, ruta_canal


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("canal")
    ap.add_argument("proyecto", help="formato AAAA-MM_tema")
    a = ap.parse_args()

    if not re.fullmatch(r"\d{4}-\d{2}_[\w-]+", a.proyecto):
        error("el nombre del proyecto va como AAAA-MM_tema (ej. 2026-12_mi-tema)")
    destino = ruta_canal(a.canal) / "proyectos" / a.proyecto
    if destino.exists():
        error(f"{destino} ya existe")
    shutil.copytree(RAIZ / "plantilla_proyecto", destino, ignore=shutil.ignore_patterns(".gitkeep"))
    print(f"Proyecto creado en {destino}")
    print("Mete el A-roll en aroll/, el .srt en transcript/ y llena brief.md.")


if __name__ == "__main__":
    main()
