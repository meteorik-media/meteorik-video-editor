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
- **Python 3.10+**
- **ffmpeg** en el PATH (`ffmpeg -version` debe funcionar).
- Opcional, para renderizar overlays a vídeo: `pip install playwright && playwright install chromium`

```bash
pip install -r requirements.txt
```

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

## Actualizar

```bash
git pull
```
Tus canales (`canales/`) están en `.gitignore`: un `pull` nunca toca tu material ni tus catálogos.
