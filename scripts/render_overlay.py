"""Renderiza un overlay HTML a vídeo con alfa (.mov ProRes 4444) usando los colores del canal.

Uso:
  python scripts/render_overlay.py micanal terminal render/ov_01.mov --param texto="Hola" --dur 4
  python scripts/render_overlay.py micanal cinematico render/cap.mov --param titulo="EL PLAN" --dur 3 --fps 30

Busca primero canales/<canal>/overlays/<nombre>.html y si no, overlays/<nombre>.html.
Necesita: pip install playwright && playwright install chromium
"""
import argparse
import subprocess
from pathlib import Path
from urllib.parse import urlencode

from comun import RAIZ, cargar_config, error, ruta_canal


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("canal")
    ap.add_argument("overlay", help="terminal, cinematico o uno propio del canal")
    ap.add_argument("salida")
    ap.add_argument("--param", action="append", default=[], help="clave=valor (repetible)")
    ap.add_argument("--dur", type=float, default=4)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--png", help="en vez de vídeo, guarda un solo frame en este segundo (para enseñar muestra)")
    a = ap.parse_args()

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        error("falta playwright: pip install playwright && playwright install chromium")

    d = ruta_canal(a.canal)
    cfg = cargar_config(d)
    html = d / "overlays" / f"{a.overlay}.html"
    if not html.exists():
        html = RAIZ / "overlays" / f"{a.overlay}.html"
    if not html.exists():
        error(f"no existe el overlay '{a.overlay}'")

    pal, fu = cfg.get("paleta", {}), cfg.get("fuentes", {})
    params = {
        "acento": pal.get("acento", ""), "primario": pal.get("primario", ""),
        "texto_color": pal.get("texto", ""), "fondo": pal.get("fondo", ""),
        "fuente": fu.get("titulo" if a.overlay == "cinematico" else "terminal", ""),
        "dur": a.dur,
    }
    for p in a.param:
        if "=" not in p:
            error(f"--param '{p}' debe ser clave=valor")
        k, v = p.split("=", 1)
        params[k] = v
    url = html.resolve().as_uri() + "?" + urlencode({k: v for k, v in params.items() if v != ""})

    salida = Path(a.salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        nav = pw.chromium.launch()
        pag = nav.new_page(viewport={"width": 1920, "height": 1080})
        pag.goto(url)
        pag.wait_for_load_state("networkidle")
        pag.evaluate("document.fonts.ready")

        if a.png is not None:
            pag.evaluate(f"window.setT({float(a.png)})")
            pag.screenshot(path=str(salida), omit_background=True)
            nav.close()
            print(f"Muestra: {salida}")
            return

        n = int(round(a.dur * a.fps))
        ff = subprocess.Popen(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "image2pipe", "-framerate", str(a.fps),
             "-c:v", "png", "-i", "-", "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le",
             str(salida)],
            stdin=subprocess.PIPE,
        )
        for i in range(n):
            pag.evaluate(f"window.setT({i / a.fps})")
            ff.stdin.write(pag.screenshot(omit_background=True, type="png"))
        ff.stdin.close()
        ff.wait()
        nav.close()
    if ff.returncode != 0:
        error("ffmpeg falló al escribir el overlay")
    print(f"Overlay listo: {salida} ({a.dur}s a {a.fps} fps)")


if __name__ == "__main__":
    main()
