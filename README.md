# MeteoriK Video Editor

Sistema de edición de vídeo para YouTube pensado para usarse **con Claude como editor/a**.
Tú grabas y cortas el A-roll; Claude planifica la edición, monta b-roll, música, SFX y overlays
con ffmpeg y Python, te enseña una preview ligera y, cuando das el OK, renderiza el final y los shorts.

No es un editor con interfaz: es un **método + herramientas + plantillas** que Claude sigue.

---

## Qué incluye

| Carpeta | Qué hay |
|---|---|
| `docs/flujo-edit.md` | La referencia completa del comando `/edit`: flujo, catálogos, mezcla, reglas. Claude la lee antes de cada edición. |
| `docs/persona.example.md` | Plantilla para darle nombre y personalidad a tu editor/a. |
| `docs/instrucciones-proyecto.md` | Lo que pegas en las instrucciones de tu Project de Claude. |
| `config/canal.example.yaml` | Tu estilo: paleta, fuentes, ritmo de planos, mezcla, CTA. Copia a `canal.yaml` por canal. |
| `catalogos/` | CSVs vacíos con las columnas correctas (música, SFX, b-roll, voces). |
| `plantilla_proyecto/` | Estructura de carpetas de cada vídeo + plantillas de brief y plan. |
| `overlays/` | Overlays HTML (caja Terminal y título Cinemático) que toman los colores del config. |
| `skills-gemini/` | Skills de Gemini para indexar la biblioteca (música, b-roll, voces) y empaquetar el vídeo (títulos, miniatura, descripción, tags). Las tablas que sacan se pegan en los catálogos. Ver su README. |
| `scripts/` | Herramientas: crear proyecto, validar catálogos, preview 540p, mezcla con ducking, render de overlays y créditos. |

Lo que **no** incluye: música, b-roll, SFX ni ningún material. Cada quien usa su propia biblioteca
(y sus propias licencias).

---

## Requisitos

- **Claude** con la app de escritorio (para que Claude trabaje sobre una carpeta de tu PC).
- **Python 3.10+** (en Mac, mira *Setup en Mac* más abajo)
- **ffmpeg** en el PATH (`ffmpeg -version` debe funcionar).
- Opcional, para renderizar overlays a vídeo: `pip install playwright && playwright install chromium`
- Para indexar b-roll con Gemini: **[MeteoriK Media Processor](https://github.com/meteorik-media/meteorik-media-processor)**. Su preset `ai-log` saca un proxy ligero de cada gameplay (360p, 2 fps, sin audio, ~99 % menos peso) que Gemini sí puede leer. Ver *Indexar b-roll* más abajo.

```bash
pip install -r requirements.txt
```

---

## Setup en Mac

El sistema funciona igual en Mac y en Windows. En Mac solo cambia la instalación:

```bash
git clone https://github.com/meteorik-media/meteorik-video-editor
cd meteorik-video-editor
bash setup_mac.sh              # Homebrew: python, ffmpeg, git + fuente DejaVu + entorno .venv
bash setup_mac.sh --overlays   # lo mismo + playwright para renderizar overlays
```

Necesitas [Homebrew](https://brew.sh) instalado antes.

Diferencias con Windows:
- Los comandos van con `python3` en lugar de `python`.
- Antes de usar los scripts en una terminal nueva: `source .venv/bin/activate`.
  (Claude los llama directamente con `.venv/bin/python3 scripts/...`, ver `docs/instrucciones-proyecto.md`.)
- Si un archivo de la biblioteca tiene acentos o mayúsculas distintas a las del CSV, los scripts lo
  encuentran igual.
- Los CSV exportados desde Excel para Mac o Numbers (con `;` o en Mac Roman) se leen sin convertir.

Comprobar que todo está bien en cualquier momento:
```bash
python3 scripts/check_entorno.py
```

Después sigue con el *Setup (una vez)* de abajo desde el paso 2, cambiando `python` por `python3`.

---

## Setup (una vez)

1. **Clona el repo** dentro de la carpeta que vas a conectar a Claude, por ejemplo `Documentos/For Claude/`.
2. **Crea tu canal** (una carpeta por canal, nunca se mezclan):
   ```bash
   python scripts/nuevo_canal.py micanal
   ```
   Esto crea `canales/micanal/` con `csv/`, `musica/`, `sfx/`, `broll/`, `overlays/`, `proyectos/` y un `canal.yaml` copiado del ejemplo.
3. **Edita `canales/micanal/canal.yaml`**: nombre del canal, paleta, fuentes, estilo.
4. **Llena los catálogos** en `canales/micanal/csv/` (o en un Google Sheet con una pestaña por catálogo y exportas a CSV). Formato en `docs/flujo-edit.md` → *Catálogos*.
5. **Crea tu Project en Claude**:
   - Instrucciones del Project: pega `docs/instrucciones-proyecto.md` y, debajo, tu persona (copia `docs/persona.example.md`, llénala y pégala).
   - Sube `docs/flujo-edit.md` como documento del Project.
6. **Conecta la carpeta** en la app de escritorio de Claude (menú **+** → *Add folder*).

Comprueba que todo está bien:
```bash
python scripts/check_catalogos.py canales/micanal
```

---

## Uso (cada vídeo)

```bash
python scripts/nuevo_proyecto.py micanal "2026-12_mi-tema"
```

1. Mete en el proyecto: A-roll en `aroll/`, transcript `.srt` en `transcript/`, guion en `guion/` (si hay), y llena `brief.md`.
2. En Claude: `/edit micanal 2026-12_mi-tema`
3. Claude escribe `plan/plan_edicion.md` → lo revisas → OK.
4. Preview a 540p en `render/` → revisas → OK.
5. Render final + shorts + bloque de créditos para la descripción.

---

## Indexar b-roll con Gemini

Gemini no puede con horas de gameplay en calidad original, así que primero se hace un proxy con el
[MeteoriK Media Processor](https://github.com/meteorik-media/meteorik-media-processor):

```bash
# en la carpeta del Media Processor
python video/video_processor.py run <carpeta-con-gameplay>/ -o PROXIES/ --preset ai-log
#   texto pequeño en pantalla → --preset ai-log-480     ·     acción muy rápida → --preset ai-log-fine
#   vídeos muy largos → añade --chunk 30m (salen .part01, .part02…)
```

1. Nombra los gameplays sin puntos y con el id del catálogo (`br_0001.mp4`); ese nombre es el que acaba en la columna `archivo`.
2. Sube los `.ai-log.mp4` a Gemini con la skill `broll-gameplay-indexer` (ver `skills-gemini/`).
3. Pega la tabla que te devuelve en el catálogo `broll` del canal. El proxy lleva impreso arriba a la izquierda el tiempo del original (también si se troceó), así que los tiempos del catálogo valen para cortar del archivo grande en `broll/`.

Los proxies solo sirven para indexar: no van a `broll/` ni se usan en el montaje.

---

## Actualizar

```bash
git pull
```
Tus canales (`canales/`) están en `.gitignore`: un `pull` nunca toca tu material ni tus catálogos.
