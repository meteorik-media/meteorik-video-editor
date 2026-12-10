"""Saca el bloque de créditos para la descripción a partir de los ids que aparecen en plan/plan_edicion.md.

Uso: python scripts/creditos.py micanal 2026-12_mi-tema
     python scripts/creditos.py micanal 2026-12_mi-tema --guardar   (lo deja en render/creditos.txt)

- Música con licencia "Tolerancia del autor (sin licencia formal)": no va en créditos.
- Licencia vacía: se avisa y no se pone nada inventado.
"""
import argparse
import re

from comun import error, es_tolerancia, indice, ruta_canal


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("canal")
    ap.add_argument("proyecto")
    ap.add_argument("--guardar", action="store_true")
    a = ap.parse_args()

    d = ruta_canal(a.canal)
    proy = d / "proyectos" / a.proyecto
    plan = proy / "plan" / "plan_edicion.md"
    if not plan.exists():
        error(f"no existe {plan}")
    texto = plan.read_text(encoding="utf-8")

    musica, full, sfx = indice(d, "musica"), indice(d, "musica_full", "song_id"), indice(d, "sfx")
    tokens = set(re.findall(r"[A-Za-z0-9_]+", texto))

    pistas, efectos, avisos = {}, {}, []
    for t in sorted(tokens):
        if t in musica:
            f = musica[t]
            clave = f.get("song_id") or t
            base = full.get(clave, {})
            titulo = f.get("titulo") or base.get("titulo", "")
            autor = f.get("autor") or base.get("autor", "")
            lic = f.get("fuente_licencia") or base.get("fuente_licencia", "")
            if not lic:
                avisos.append(f"música {t}: sin fuente_licencia, no la pongo en créditos hasta que se confirme")
                continue
            if es_tolerancia(lic):
                continue
            pistas[clave] = (titulo, autor, lic)
        elif t in sfx:
            f = sfx[t]
            lic = f.get("fuente_licencia", "")
            if not lic:
                avisos.append(f"sfx {t}: sin fuente_licencia")
                continue
            if es_tolerancia(lic) or not f.get("autor"):
                continue
            efectos[f["autor"]] = lic

    lineas = []
    if pistas:
        lineas.append("🎵 Música")
        for titulo, autor, lic in pistas.values():
            lineas.append(f"• {titulo} – {autor}" + (f" ({lic})" if lic.lower().startswith(("cc", "http")) else ""))
    if efectos:
        lineas.append("")
        lineas.append("🔊 SFX")
        for autor, lic in efectos.items():
            lineas.append(f"• {autor}" + (f" ({lic})" if lic.lower().startswith(("cc", "http")) else ""))
    bloque = "\n".join(lineas) if lineas else "(no hay créditos que poner)"

    print(bloque)
    for x in avisos:
        print("AVISO:", x)
    if a.guardar:
        (proy / "render").mkdir(exist_ok=True)
        (proy / "render" / "creditos.txt").write_text(bloque + "\n", encoding="utf-8")
        print(f"\nGuardado en {proy / 'render' / 'creditos.txt'}")


if __name__ == "__main__":
    main()
