"""Comprueba que el equipo tiene todo lo que necesita el sistema (Mac, Windows o Linux).

Uso: python3 scripts/check_entorno.py
"""
import platform
import shutil
import subprocess
import sys

OK, NO, OPC = "  OK ", "  FALTA", "  (opcional)"


def linea(estado, que, detalle=""):
    print(f"{estado:9s} {que}" + (f"  → {detalle}" if detalle else ""))


def main():
    so = platform.system()
    mac = so == "Darwin"
    print(f"Sistema: {so} {platform.release()} ({platform.machine()})  ·  Python {platform.python_version()}\n")
    faltan = 0

    if sys.version_info >= (3, 10):
        linea(OK, "Python 3.10+")
    else:
        faltan += 1
        linea(NO, "Python 3.10+", "brew install python" if mac else "instala Python 3.12 desde python.org")

    for prog in ("ffmpeg", "ffprobe"):
        if shutil.which(prog):
            linea(OK, prog)
        else:
            faltan += 1
            linea(NO, prog, "brew install ffmpeg" if mac else "winget install Gyan.FFmpeg")

    if shutil.which("ffmpeg"):
        enc = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True).stdout
        for codec, para in (("libx264", "previews y render"), ("aac", "audio"), ("prores_ks", "overlays con alfa")):
            if codec in enc:
                linea(OK, f"ffmpeg con {codec}")
            else:
                faltan += 1
                linea(NO, f"ffmpeg con {codec} ({para})", "reinstala ffmpeg con: brew reinstall ffmpeg" if mac else "usa la build completa de ffmpeg")

    if shutil.which("git"):
        linea(OK, "git")
    else:
        faltan += 1
        linea(NO, "git", "xcode-select --install  (o brew install git)" if mac else "winget install Git.Git")

    try:
        import yaml  # noqa: F401
        linea(OK, "pyyaml")
    except ImportError:
        faltan += 1
        linea(NO, "pyyaml", "pip3 install -r requirements.txt")

    try:
        import playwright  # noqa: F401
        linea(OK, "playwright (render de overlays)")
    except ImportError:
        linea(OPC, "playwright (render de overlays)", "pip3 install playwright && python3 -m playwright install chromium")

    print()
    if faltan:
        print(f"Faltan {faltan} cosas. Instálalas y vuelve a correr este script.")
        sys.exit(1)
    print("Todo listo.")


if __name__ == "__main__":
    main()
