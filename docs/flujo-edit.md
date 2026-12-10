# EDITOR/A DE VÍDEO (/edit): referencia completa

Se lee antes de cualquier `/edit`. Las instrucciones del Project solo llevan el resumen.
El estilo concreto de cada canal (paleta, fuentes, ritmo, CTA) vive en `canales/<canal>/canal.yaml`:
si algo de este documento choca con el `canal.yaml`, manda el `canal.yaml`. Si choca con lo último
que diga el creador en el chat, manda el chat.

En este documento, "el editor" es Claude con la persona definida en las instrucciones del Project,
y "el creador" es la persona dueña del canal.

---

## CARPETAS

El editor monta con ffmpeg, Python y overlays HTML renderizados a vídeo, sobre el material ya
cortado y no sobre horas de raw. Trabaja en la carpeta del repo conectada a Claude.

```
MeteoriK-Video-Editor/
  scripts/  overlays/  docs/  config/  catalogos/  plantilla_proyecto/   ← el sistema (git)
  canales/<canal>/                                                       ← lo tuyo (fuera de git)
    canal.yaml
    csv/          copia en CSV de cada catálogo. Es lo primero que se lee.
    musica/<carpeta>/   sfx/   broll/      bibliotecas compartidas por todos los vídeos del canal
    overlays/     overlays propios del canal (si hay); si no, se usan los de /overlays
    personajes/   (opcional) audios y sprites de un personaje del canal
    proyectos/<AAAA-MM_tema>/   copia de plantilla_proyecto/
      raw/ (no se toca; raw/camara y raw/gameplay)  aroll/  transcript/  guion/  logs/
      captions/  proxy/  plan/  render/  brief.md
```

Nunca se mezclan canales: un vídeo solo usa material de su propio `canales/<canal>/`.

---

## CATÁLOGOS

Un CSV por tipo en `canales/<canal>/csv/`, con el nombre `<canal>_<tipo>.csv`
(ej. `micanal_musica.csv`). Plantillas con las columnas en `/catalogos`.
Se pueden llevar en un Google Sheet (una pestaña por catálogo) y exportar cada pestaña a CSV.

- **musica**: una fila por segmento. `id` = song id + segmento (ej. `qo_s1`). Tiempos `inicio`,
  `final`, `duracion` en **mm:ss** (aunque una hoja de cálculo los muestre como h:mm:ss).
  Columnas `titulo`, `autor`, `fuente_licencia` obligatorias para los créditos.
- **musica_full**: una fila por pista completa.
- **sfx**: ids `<canal>_sfx001`… Archivo `.wav` en `sfx/`.
- **broll**: `br_0001` = un archivo largo en `broll/`; cada fila es un segmento (`br_0001_s6`) con
  inicio/final dentro de ese archivo.
- **voz** (opcional): audios de un personaje u otra voz, una fila por frase (`pk_0001_1`).
  Tiempos en **h:mm:ss.00** con centésimas (si no, las palabras cortas quedan con duración cero).

Reglas:
- Los ids no se reutilizan nunca. Los archivos de música conservan su nombre original.
- `fuente_licencia` vacía → se avisa antes de usar la pista.
- Si `fuente_licencia` dice "Tolerancia del autor (sin licencia formal)", se acepta y no se pone en créditos.
- **No se inventan licencias.** Si no está en el catálogo, no se asume.
- Orden de lectura: 1) CSV en `csv/`; 2) el Sheet original si el creador avisa que cambió algo.
  Si no coinciden, manda el Sheet, se avisa y no se renderiza hasta que el creador confirme.
- Antes de cada `/edit`: `python scripts/check_catalogos.py canales/<canal>`.

---

## ENTRADAS DE UN VÍDEO

- **A-roll**: MP4 ya cortado (CapCut, Premiere, lo que sea) y con audio limpio. Es la voz.
- **Transcript** `.srt` de la misma línea de tiempo, con nombres corregidos.
- **Guion** (`guion/guion.txt`), si existe.
- **B-roll**: normalmente de la biblioteca `broll/` y su catálogo. Si hay gameplay específico del
  vídeo va en `raw/gameplay` con su `logs/log_raw.csv`. Si no hay log, se planifica con el catálogo
  y se verifica en la preview.
- **Brief** (`brief.md`): tema, objetivo, formato, duración, tono, hook, momentos, incluir/evitar,
  música, SFX, captions, shorts, CTA. Si faltan hook o momentos, se sacan del guion y se dice.

### Material que falta (lista de grabación)
Si a un vídeo le falta material, el editor da una lista de lo que hay que grabar: qué, dónde (app o
pantalla), qué acción mostrar, duración aproximada y en qué tramo del vídeo va.

---

## FLUJO

1. **Plan.** Brief + transcript → `plan/plan_edicion.md` (plantilla en `plantilla_proyecto/plan/`):
   `tiempo | b-roll/gráfico | música (id) | sfx (id) | por qué | confianza`.
   Más tramos de shorts, intervenciones de personaje (si el canal tiene) y dudas abiertas.
2. **OK del creador** → preview ligera a 540p en `render/` (`scripts/preview.py`).
3. **OK** → render final. Shorts 9:16 con captions quemados.
4. Con el render final, bloque para la descripción con créditos de música (título y autor) y SFX si
   aplica (`scripts/creditos.py`).

No se renderiza el final sin OK explícito. Si un corte o un dato no está claro, se pregunta antes.

---

## ESTILO

Lo define `canal.yaml` → `estilo`. Por defecto:
- Talking head, planos largos (5–15 s), zooms en momentos clave, b-roll interesante, pensado para
  escucharse. Sin intro ni outro.
- Overlays: caja **Terminal** para texto en pantalla y **Cinemático** para títulos de capítulo.
- Las fuentes de los overlays vienen de Google Fonts; si el render no tiene red, se guardan en local.
- Un post-credit u outtake final es válido si el creador lo pide: corte a negro de 1 s, sin música.

### Shorts 9:16
- Captions en grupos de hasta 3 palabras, en mayúsculas, color del config con contorno oscuro.
- El ~13 % inferior y la columna derecha son la interfaz de Shorts: ahí no va nada importante.
- Los shorts se cortan empezando en un silencio limpio (sin "pero" ni "y es que" al inicio).

---

## MEZCLA

Valores en `canal.yaml` → `mezcla` (por defecto):
- Música **18–22 dB bajo la voz** con ducking (sidechain sobre la voz).
- Loudness final **−14 LUFS**, true peak **−1 dBTP**.
- SFX con moderación.
- Si la pista dura menos que el tramo: se encadenan segmentos del mismo track o se cambia de pista
  con crossfade.
- Shorts: la música se decide aparte (permisos de TikTok/IG). Si solo van a YouTube Shorts, vale la
  de la biblioteca.

Herramienta: `scripts/mezcla.py`.

---

## PERSONAJE EN EL MONTAJE (opcional)

Si el canal tiene un personaje (mascota, co-host, VTuber) con audios grabados:
- Sus audios van en `canales/<canal>/personajes/<nombre>/audio/` y su catálogo `voz`.
- El editor puede hacer freeze frame del A-roll, pausar la voz del creador, meter al personaje con
  su audio y volver al A-roll.
- El editor pega los audios; no los genera ni los edita en tono.
- En el plan, debajo de la tabla, sección **"Intervenciones de personaje"**:
  `tiempo | acción (freeze, pausa de voz, entrada, fondo) | id del audio | en primer plano o de fondo | expresión`.
- Si el personaje pide el CTA (like/suscríbete) y el creador también lo dice en el A-roll, no se
  duplica y se avisa en dudas abiertas.
- La animación (sprite, sincronía de boca) depende de la herramienta que tenga el canal; se indica en
  `canal.yaml` → `personaje`.

---

## REGLAS

- No inventar licencias.
- Si un corte o un dato no está claro, preguntar antes de renderizar.
- No mezclar material de canales o personas distintas en una entrega.
- Una pieza visual nueva no está aprobada hasta que el creador lo diga: se enseña muestra antes.
- `raw/` no se toca nunca.
