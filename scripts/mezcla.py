"""Mezcla voz + música (con ducking) + SFX y deja el resultado a -14 LUFS / -1 dBTP (o lo que diga canal.yaml).

La música y los SFX se piden por id del catálogo y el momento en que entran en la línea de tiempo:

  python scripts/mezcla.py micanal --voz aroll/aroll.mp4 \
      --musica qo_s1@00:00 --musica qo_s2@01:12 \
      --sfx micanal_sfx003@00:14.5 \
      --salida render/mezcla.wav

  # mismo, pero devolviendo el vídeo con el audio nuevo (el vídeo se copia sin recodificar):
  python scripts/mezcla.py micanal --voz aroll/aroll.mp4 --musica qo_s1@0 --video aroll/aroll.mp4 --salida render/con_audio.mp4

Música: se mide la voz y cada segmento (recortado según inicio/final del catálogo) se pone a
(musica_bajo_voz_db - 6) dB bajo la voz; cuando hay voz, el ducking la baja ~6 dB más, así que bajo la voz
queda a unos `musica_bajo_voz_db` dB.
Entre segmentos se aplica un fundido de `crossfade_s`. Si un tramo es más largo que el segmento, encadena otro segmento.
"""
import argparse
import json
import re
import tempfile
from pathlib import Path

from comun import a_segundos, cargar_config, error, ffmpeg, indice, ruta_canal

DUCK_DB = 6  # cuánto baja la música extra cuando hay voz (sidechain)


def medir_lufs(archivo, inicio=0.0, final=None) -> float:
    args = ["-ss", str(inicio)] + (["-to", str(final)] if final else []) + ["-i", str(archivo)]
    r = ffmpeg(*args, "-vn", "-af", "ebur128", "-f", "null", "-")
    v = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    return float(v[-1]) if v else -70.0


def parse_entrada(txt: str):
    if "@" not in txt:
        error(f"'{txt}' debe ir como id@tiempo (ej. qo_s1@01:12)")
    i, t = txt.split("@", 1)
    s = a_segundos(t)
    if s is None:
        error(f"tiempo no válido en '{txt}'")
    return i.strip(), s


def buscar_archivo(base: Path, sub: str, nombre: str) -> Path:
    p = base / sub / nombre
    if p.exists():
        return p
    hits = list((base / sub).rglob(nombre))
    if not hits:
        error(f"no encuentro '{nombre}' en {base / sub}")
    return hits[0]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("canal")
    ap.add_argument("--voz", required=True, help="archivo con la voz (el A-roll vale)")
    ap.add_argument("--musica", action="append", default=[], help="id@tiempo (repetible)")
    ap.add_argument("--sfx", action="append", default=[], help="id@tiempo (repetible)")
    ap.add_argument("--video", help="si se da, sale un vídeo con este video + la mezcla")
    ap.add_argument("--salida", required=True)
    a = ap.parse_args()

    d = ruta_canal(a.canal)
    mz = cargar_config(d).get("mezcla", {})
    lufs = float(mz.get("loudness_lufs", -14))
    tp = float(mz.get("true_peak_dbtp", -1))
    bajo = float(mz.get("musica_bajo_voz_db", 20))
    xf = float(mz.get("crossfade_s", 2))

    cat_m, cat_s = indice(d, "musica"), indice(d, "sfx")
    voz_lufs = medir_lufs(a.voz)
    if voz_lufs < -60:
        error("la voz está en silencio o no tiene audio")
    entradas = ["-i", a.voz]
    filtros, musica_labels, sfx_labels = [], [], []
    n = 1

    for txt in a.musica:
        i, t = parse_entrada(txt)
        if i not in cat_m:
            error(f"'{i}' no está en el catálogo de música")
        fila = cat_m[i]
        sub = f"musica/{fila['carpeta']}" if fila.get("carpeta") else "musica"
        ini, fin = a_segundos(fila.get("inicio")) or 0, a_segundos(fila.get("final"))
        arch = buscar_archivo(d, sub, fila["archivo"])
        entradas += ["-i", str(arch)]
        # sin voz la música queda (bajo - DUCK_DB) dB bajo la voz; con voz, el ducking la baja DUCK_DB más
        gan = (voz_lufs - bajo + DUCK_DB) - medir_lufs(arch, ini, fin)
        dur = (fin - ini) if fin else None
        trim = f"atrim=start={ini}" + (f":end={fin}" if fin else "")
        fades = f",afade=t=in:d={xf/2}" + (f",afade=t=out:st={dur - xf/2}:d={xf/2}" if dur and dur > xf else "")
        filtros.append(
            f"[{n}:a]{trim},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
            f"volume={gan:.2f}dB{fades},adelay=delays={int(t*1000)}:all=1[m{n}]"
        )
        musica_labels.append(f"[m{n}]")
        n += 1

    for txt in a.sfx:
        i, t = parse_entrada(txt)
        if i not in cat_s:
            error(f"'{i}' no está en el catálogo de sfx")
        entradas += ["-i", str(buscar_archivo(d, "sfx", cat_s[i]["archivo"]))]
        filtros.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.7,"
                       f"adelay=delays={int(t*1000)}:all=1[s{n}]")
        sfx_labels.append(f"[s{n}]")
        n += 1

    filtros.append("[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[voz][sc0]")
    filtros.append(f"[sc0]volume={-20 - voz_lufs:.2f}dB[sc]")  # sidechain a -20 LUFS: el ducking baja igual con voz fuerte o suave
    mezcla = ["[voz]"]
    if musica_labels:
        if len(musica_labels) > 1:
            filtros.append(f"{''.join(musica_labels)}amix=inputs={len(musica_labels)}:normalize=0:duration=longest[cama]")
        else:
            filtros.append(f"{musica_labels[0]}anull[cama]")
        filtros.append(f"[cama][sc]sidechaincompress=threshold=0.04:ratio=4:attack=20:release=400:makeup=1[duck]")
        mezcla.append("[duck]")
    else:
        filtros.append("[sc]anullsink")
    mezcla += sfx_labels
    filtros.append(f"{''.join(mezcla)}amix=inputs={len(mezcla)}:normalize=0:duration=first[pre]")

    with tempfile.TemporaryDirectory() as tmp:
        pre = Path(tmp) / "pre.wav"
        ffmpeg(*entradas, "-filter_complex", ";".join(filtros), "-map", "[pre]", "-c:a", "pcm_s24le", str(pre))

        # loudnorm en dos pasadas
        r = ffmpeg("-i", str(pre), "-af", f"loudnorm=I={lufs}:TP={tp}:LRA=11:print_format=json", "-f", "null", "-")
        m = json.loads(re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr)[-1])
        ln = (f"loudnorm=I={lufs}:TP={tp}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
              f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")

        Path(a.salida).parent.mkdir(parents=True, exist_ok=True)
        if a.video:
            ffmpeg("-i", a.video, "-i", str(pre), "-map", "0:v:0", "-map", "1:a:0", "-af", ln + ",aresample=48000",
                   "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-shortest", a.salida)
        else:
            ffmpeg("-i", str(pre), "-af", ln + ",aresample=48000", "-c:a", "pcm_s24le", a.salida)

    r = ffmpeg("-i", a.salida, "-af", "ebur128=peak=true", "-f", "null", "-")
    i_m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    p_m = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)
    print(f"Mezcla lista: {a.salida}")
    if i_m:
        print(f"  Loudness integrado: {i_m[-1]} LUFS (objetivo {lufs})")
    if p_m:
        print(f"  True peak: {p_m[-1]} dBTP (objetivo {tp})")


if __name__ == "__main__":
    main()
