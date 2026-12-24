---
name: broll-gameplay-indexer
description: Indexa y cataloga clips de B-roll a partir de grabaciones de gameplay (proxies o videos largos) en una tabla estructurada lista para pegar en Google Sheets. Usala cuando el usuario suba un video de gameplay o proxy para extraer momentos, pida indexar B-roll, catalogar clips para video essays, o generar la tabla de inventario con columnas archivo, que_se_ve, tipo, inicio, final, duracion, calidad y uso_sugerido.
---

# B-Roll Gameplay Indexer

Analiza grabaciones de gameplay (especialmente proxies ligeros de baja resolucion y bajos FPS) para extraer un inventario cronologico de clips de B-roll listos para copiar y pegar directamente en Google Sheets.

## Cuando usar esta Skill

- El usuario sube un video de gameplay (crudo o proxy comprimido) y pide indexar sus momentos o sacar B-roll.
- El usuario pide analizar grabaciones de juegos para alimentar su base de datos de clips en Google Sheets para video essays.
- El usuario menciona catalogar clips con el formato `archivo | que_se_ve | tipo | inicio | final | duracion | calidad | uso_sugerido`.

## Entrada esperada

Normalmente recibirás proxies `.ai-log.mp4` (360p, 2 fps, sin audio) hechos con el MeteoriK Media Processor; pueden venir troceados (`.part01.mp4`, `.part02.mp4`…). Arriba a la izquierda llevan impreso el tiempo del gameplay original (también en los trozos): usa ese reloj para `inicio` y `final`, no el tiempo de reproducción del proxy. En `archivo` pon el id base sin `.ai-log` ni `.partNN` (ej. `br_0001.ai-log.part02.mp4` → `br_0001`).

## Flujo de trabajo

1. **Inspeccionar el video:** Carga el video adjunto usando `google:load_video` (pide frames con un muestreo adecuado a la duracion del video para cubrir todo el metraje sin perder cambios de escena).
2. **Identificar el nombre del archivo:** Toma exactamente el `filename` del video subido (sin la extension `.mp4` o `.mkv`, o conservando el identificador base del clip, por ejemplo `cards_0007`) para llenar la primera columna. Si el usuario sube varios videos en el mismo turno, procesa todos en orden y pon cada uno en su fila correspondiente.
3. **Detectar segmentos utiles de B-roll:** Recorre el video cronologicamente e identifica bloques continuos con valor visual para edicion (combates, exploracion, menus, cinematicas, momentos de tension, paisajes, bugs o mecanicas claras). Evita tiempos muertos largos donde no ocurre nada relevante.
4. **Clasificar cada clip segun el esquema exacto:**
   - **archivo:** Nombre base del archivo de video analizado (ej. `cards_0007` o `video_1` segun el identificador disponible).
   - **que_se_ve:** Descripcion concreta, visual y directa de lo que ocurre en pantalla (ej. `Pelea con un creeper en la entrada de la fabrica`).
   - **tipo:** Categoria corta en minusculas que clasifique la escena. Usa etiquetas consistentes como: `accion`, `exploracion`, `atmosfera`, `interfaz`, `cinematica`, `construccion`, `reaccion` o `detalle`.
   - **inicio:** Marca de tiempo de inicio en formato estricto `HH:MM:SS` (ej. `00:08:45`) para compatibilidad directa con Google Sheets.
   - **final:** Marca de tiempo de fin en formato estricto `HH:MM:SS` (ej. `00:09:10`) para compatibilidad directa con Google Sheets.
   - **duracion:** Diferencia exacta entre `final` e `inicio` en formato estricto `HH:MM:SS` (ej. `00:00:25`).
   - **calidad:** Calificacion del potencial visual del clip para edicion (`A` = excelente/limpio/muy expresivo, `B` = bueno/funcional de relleno, `C` = usable solo si falta material).
   - **uso_sugerido:** Idea practica de para que narrativa o tema de video essay sirve ese clip (ej. `b-roll de "peligro"`, `introduccion de mecanica`, `transicion de calma`, `ejemplo de saturacion visual`).
5. **Entregar en formato compatible con Google Sheets:** Presenta una unica tabla Markdown limpia con las 8 columnas exactas en minusculas y con guiones bajos, sin filas vacias ni celdas combinadas, para que el usuario pueda seleccionar, copiar y pegar directo en su hoja de calculo.

## Formato de salida obligatorio

Usa exactamente estos encabezados y estructura:

| archivo | que_se_ve | tipo | inicio | final | duracion | calidad | uso_sugerido |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| cards_0007 | Pelea con un creeper en la entrada de la fábrica | acción | 00:08:45 | 00:09:10 | 00:00:25 | A | b-roll de "peligro" |

## Reglas y buenas practicas

- **Cero celdas vacias:** Repite siempre el nombre del `archivo` en cada fila; nunca dejes la celda en blanco asumiendo que pertenece al archivo de arriba, porque al ordenar o filtrar en Google Sheets se pierde la referencia.
- **Formato de tiempo estricto (`HH:MM:SS`):** Escribe siempre `inicio`, `final` y `duracion` con dos digitos por unidad (`00:02:15`, `00:00:35`), nunca `MM:SS`, para que Google Sheets los parsee correctamente como duraciones/horas.
- **Tiempos exactos:** `inicio` y `final` tienen que coincidir 1:1 con el archivo original de alta calidad. Si el video trae un reloj impreso (proxies `ai-log`), manda ese reloj; si no, usa el tiempo de reproduccion del archivo cargado.
- **Lotes multiples:** Si el usuario sube 2 o mas proxies en un mismo mensaje, consolida todos los hallazgos en una sola tabla continua ordenada por archivo y luego por tiempo de entrada.
- **Idioma:** Redacta siempre las descripciones, tipos y usos sugeridos en espanol claro y conciso.
