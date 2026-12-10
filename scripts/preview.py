"""Preview ligera a 540p (16:9) o 540x960 (9:16) para revisar antes del render final.

Uso:
  python scripts/preview.py entrada.mp4 render/preview.mp4
  python scripts/preview.py entrada.mp4 render/preview.mp4 --audio render/mezcla.wav
  python scripts/preview.py entrada.mp4 render/short1_preview.mp4 --vertical
"""
import argparse
from pathlib import Path

from comun import ffmpeg


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entrada")
    ap.add_argument("salida")
    ap.add_argument("--audio", help="sustituir el audio por este archivo (p. ej. la mezcla)")
    ap.add_argument("--vertical", action="store_true", help="9:16 a 540x960")
    a = ap.parse_args()

    w, h = (540, 960) if a.vertical else (960, 540)
    vf = (f"scale={w}:{h}:force_original_aspect_ratio=decrease:flags=neighbor,"
          f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1")
    args = ["-i", a.entrada]
    if a.audio:
        args += ["-i", a.audio, "-map", "0:v:0", "-map", "1:a:0", "-shortest"]
    args += ["-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "28",
             "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", a.salida]
    Path(a.salida).parent.mkdir(parents=True, exist_ok=True)
    ffmpeg(*args)
    print(f"Preview lista: {a.salida}")


if __name__ == "__main__":
    main()
