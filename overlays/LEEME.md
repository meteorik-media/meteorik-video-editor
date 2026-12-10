# Overlays

HTML a 1920x1080 con fondo transparente. Toman los colores y fuentes de `canal.yaml` cuando se
renderizan con `scripts/render_overlay.py`. Para verlos, ábrelos en el navegador
(`terminal.html?texto=hola&t=2`).

| Overlay | Para qué | Parámetros |
|---|---|---|
| `terminal.html` | Texto en pantalla (dato, frase, lista corta) con tecleo | `texto`, `titulo`, `dur`, `tecleo` |
| `cinematico.html` | Título de capítulo | `titulo`, `capitulo`, `dur` |

Render a vídeo con alfa (`.mov` ProRes 4444) para superponer con ffmpeg:

```bash
python scripts/render_overlay.py micanal terminal render/ov_01.mov --param texto="3 errores que nadie te dice" --dur 4
python scripts/render_overlay.py micanal cinematico render/cap_02.mov --param titulo="EL PLAN" --param capitulo="CAPÍTULO 2" --dur 3
```

Superponer en un tramo (de 12 s a 16 s):
```bash
ffmpeg -i video.mp4 -itsoffset 12 -i render/ov_01.mov -filter_complex "[0:v][1:v]overlay=eof_action=pass" -c:a copy salida.mp4
```

## Crear un overlay nuevo

Cualquier HTML vale si:
1. mide 1920x1080 con `background: transparent`;
2. define `window.DURACION` y `window.setT(t)`, que dibuja el frame del segundo `t` sin depender de
   relojes ni de `requestAnimationFrame`;
3. lee colores de las variables CSS `--acento`, `--primario`, `--texto`, `--fondo`, `--fuente`.

Los overlays propios de un canal van en `canales/<canal>/overlays/` y tienen prioridad sobre estos.
