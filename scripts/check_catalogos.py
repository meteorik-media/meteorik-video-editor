"""Revisa los catálogos de un canal: ids repetidos, tiempos que no se leen, archivos que faltan
y licencias vacías.

Uso: python scripts/check_catalogos.py canales/micanal
Sale con código 1 si hay errores (los avisos no cuentan como error).
"""
import argparse
import csv

from comun import RAIZ, TIPOS_CATALOGO, a_segundos, es_tolerancia, leer_catalogo, ruta_canal

CARPETA_ARCHIVO = {"musica": "musica", "musica_full": "musica", "sfx": "sfx", "broll": "broll", "voz": "personajes"}
CLAVE = {"musica_full": "song_id"}


def buscar(base, carpeta, archivo):
    if not archivo:
        return True
    p = base / carpeta / archivo
    if p.exists():
        return True
    return any(base.joinpath(carpeta).rglob(archivo))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("canal")
    ap.add_argument("--sin-archivos", action="store_true", help="no comprobar que existan los archivos")
    a = ap.parse_args()
    d = ruta_canal(a.canal)

    errores, avisos = [], []
    for tipo in TIPOS_CATALOGO:
        f = d / "csv" / f"{d.name}_{tipo}.csv"
        if not f.exists():
            avisos.append(f"{tipo}: no hay {f.name}")
            continue
        # columnas esperadas
        with open(RAIZ / "catalogos" / f"plantilla_{tipo}.csv", encoding="utf-8") as fh:
            esperadas = next(csv.reader(fh))
        filas = leer_catalogo(d, tipo)
        if filas:
            faltan = [c for c in esperadas if c not in filas[0]]
            if faltan:
                errores.append(f"{tipo}: faltan columnas {faltan}")
        clave = CLAVE.get(tipo, "id")
        vistos = {}
        for n, fila in enumerate(filas, start=2):
            i = fila.get(clave, "")
            if not i:
                errores.append(f"{tipo} fila {n}: sin {clave}")
                continue
            if i in vistos:
                errores.append(f"{tipo}: id '{i}' repetido (filas {vistos[i]} y {n})")
            vistos[i] = n
            for col in ("inicio", "final"):
                if col in fila and fila[col] and a_segundos(fila[col]) is None:
                    errores.append(f"{tipo} {i}: '{col}' no se entiende ({fila[col]})")
            ini, fin = a_segundos(fila.get("inicio")), a_segundos(fila.get("final"))
            if ini is not None and fin is not None and fin <= ini:
                errores.append(f"{tipo} {i}: final <= inicio")
            if "fuente_licencia" in fila:
                lic = fila["fuente_licencia"]
                if not lic:
                    avisos.append(f"{tipo} {i}: fuente_licencia vacía")
            if not a.sin_archivos:
                carpeta = CARPETA_ARCHIVO[tipo]
                if tipo.startswith("musica") and fila.get("carpeta"):
                    carpeta = f"musica/{fila['carpeta']}"
                if not buscar(d, carpeta, fila.get("archivo", "")):
                    errores.append(f"{tipo} {i}: no encuentro el archivo '{fila.get('archivo')}' en {carpeta}/")
        print(f"{tipo:12s} {len(filas):4d} filas")

    for x in avisos:
        print("AVISO:", x)
    for x in errores:
        print("ERROR:", x)
    print(f"\n{len(errores)} errores, {len(avisos)} avisos")
    raise SystemExit(1 if errores else 0)


if __name__ == "__main__":
    main()
