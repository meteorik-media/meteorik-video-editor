---
name: ai-voice-indexer
description: Indexa y transcribe grabaciones de voz, locuciones o audios generados por IA (en solitario o alineados con un guion previo) en una tabla estructurada lista para pegar en Google Sheets con columnas archivo, inicio, final, duracion y transcript. Usala cuando el usuario suba uno o varios archivos de audio (.wav, .mp3, .ogg, .m4a), pida sacar el transcript con timestamps, alinear un guion contra un audio, o indexar locuciones de voz para edicion.
---

# AI Voice Indexer

Analiza archivos de audio de locuciones, grabaciones de voz o sintesis de voz por IA para extraer un inventario cronologico de frases y bloques con sus marcas de tiempo exactas en formato `HH:MM:SS`, listo para copiar y pegar directamente en Google Sheets.

## Cuando usar esta Skill

- El usuario sube uno o varios archivos de audio (`.wav`, `.mp3`, `.ogg`, `.m4a`, etc.) y pide indexarlos, sacar el transcript o extraer los cortes de tiempo.
- El usuario comparte un guion o texto junto con un archivo de audio y pide hacer match o alineacion temporal de donde se dice cada parte.
- El usuario menciona catalogar locuciones con el formato `archivo | inicio | final | duracion | transcript`.

## Deteccion de Modo

1. **Modo Transcripcion Directa (solo audio):** El usuario sube uno o varios audios sin texto previo. Escucha el audio, segmenta por frases o bloques naturales (aprovechando las pausas o silencios entre tomas) y transcribe exactamente lo que se dice en cada segmento.
2. **Modo Alineacion con Guion (audio + texto):** El usuario sube el audio junto con un guion o lista de frases. Escucha el audio para ubicar en que marca de tiempo exacta se pronuncia cada linea o bloque del texto proporcionado. Si el hablante repite una toma o se equivoca, registra la toma limpia o indica brevemente entre corchetes `[toma repetida]` / `[error]` si hay tomas descartables utiles para edicion.

## Flujo de trabajo

1. **Escuchar y segmentar el audio:** Analiza la pista de audio completa identificando el inicio y fin real de cada frase, intervencion o toma separada por pausas.
2. **Identificar el nombre del archivo:** Toma el nombre base del archivo subido sin su extension (por ejemplo `Pinky1-5 (1)` o `audio_1` segun corresponda) para llenar la primera columna. Si el usuario sube varios audios en el mismo turno, procesa todos en orden y consolidalos en una sola tabla.
3. **Extraer marcas de tiempo y texto segun el esquema exacto:**
   - **archivo:** Nombre base del archivo de audio analizado (repetido en todas sus filas).
   - **inicio:** Marca de tiempo de inicio de la frase/bloque en formato estricto `HH:MM:SS` (ej. `00:00:04`).
   - **final:** Marca de tiempo de fin de la frase/bloque en formato estricto `HH:MM:SS` (ej. `00:00:07`).
   - **duracion:** Diferencia exacta entre `final` e `inicio` en formato estricto `HH:MM:SS` (ej. `00:00:03`).
   - **transcript:** Transcripcion exacta y limpia de lo que se dice en ese fragmento (con puntuacion clara y en el idioma original del audio).
4. **Entregar en formato compatible con Google Sheets:** Presenta una unica tabla Markdown limpia con las 5 columnas exactas en minusculas, sin filas vacias ni celdas combinadas, para copiar y pegar directo en la hoja de calculo.

## Formato de salida obligatorio

Usa exactamente estos encabezados y estructura:

| archivo | inicio | final | duracion | transcript |
| :--- | :--- | :--- | :--- | :--- |
| Pinky1-5 (1) | 00:00:00 | 00:00:02 | 00:00:02 | Dale like y suscríbete. |

## Reglas y buenas practicas

- **Cero celdas vacias:** Repite siempre el nombre del `archivo` en cada fila; nunca dejes la celda en blanco, para evitar perder la referencia al ordenar o filtrar en Google Sheets.
- **Formato de tiempo estricto (`HH:MM:SS`):** Escribe siempre `inicio`, `final` y `duracion` con dos digitos por unidad (`00:00:12`, `00:01:05`), nunca `MM:SS`, para que Google Sheets los parsee correctamente como tiempos/duraciones.
- **Respeto a pausas:** Aprovecha los silencios de respiro entre frases para delimitar los cortes de manera limpia y evitar traslapes cuando el usuario deje pausas entre tomas.
- **Lotes multiples:** Si el usuario sube 2 o mas audios en el mismo mensaje, consolida todos los resultados en una sola tabla continua ordenada por archivo y cronologicamente.
