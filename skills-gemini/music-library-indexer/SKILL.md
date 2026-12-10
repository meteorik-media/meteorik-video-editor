---
name: music-library-indexer
description: Cataloga y analiza pistas de musica o soundtracks de videojuegos subidas en lote para video essays, generando una tabla estructurada lista para pegar en Google Sheets o Excel. Usala cuando el usuario suba uno o varios archivos de audio (.mp3, .wav, .ogg) para indexar musica, catalogar soundtracks, o pida generar la tabla de biblioteca musical con columnas archivo, titulo, juego, bpm, tonalidad, energia, mood y duracion.
---

# Music Library Indexer

Analiza lotes de archivos de audio (soundtracks de videojuegos o musica de fondo) combinando metadatos matematicos incluidos en el nombre del archivo con audicion directa de cada pista, devolviendo una tabla lista para copiar y pegar en Google Sheets o Excel.

## Cuando usar esta Skill

- El usuario sube un lote de canciones o pistas de audio y pide catalogarlas o indexarlas para su biblioteca de edicion.
- El usuario menciona el esquema de columnas `archivo`, `titulo`, `juego`, `bpm`, `tonalidad`, `energia`, `mood` y `duracion`.
- El usuario indica el nombre del juego para un lote de pistas o sube archivos renombrados por su script local con metadatos tecnicos.

## Flujo de trabajo

1. **Identificar el juego del lote:** Revisa si el usuario indico el nombre del videojuego o album en el mensaje del lote (por ejemplo, "estas son de Hollow Knight"). Si no lo menciono, infierelo por el nombre o estilo de las pistas; si es musica generica sin juego asociado, coloca `-` o `N/A`.
2. **Parsear metadatos del nombre del archivo:** Extrae los datos incluidos por el script del usuario en el filename (separados habitualmente por `__`, por ejemplo `04 - False Knight__140bpm__Dm__03m05s.mp3`):
   - **archivo:** Nombre limpio del archivo original (sin los sufijos tecnicos del proxy ni extension, o conservando el nombre base del track original como `04 - False Knight`).
   - **titulo:** Nombre limpio de la cancion sin numero de pista inicial ni extension (ej. `False Knight`).
   - **bpm:** Valor exacto extraido del nombre del archivo (ej. `140`). Si el archivo no trae el dato en el nombre, estima el tempo aproximado indicando `~140`.
   - **tonalidad:** Tonalidad exacta extraida del nombre del archivo (ej. `Dm`). Si no viene en el nombre, dejalo en `-` para no inventar un dato impreciso.
   - **duracion:** Duracion exacta extraida del nombre del archivo o de la lectura del audio en formato `MM:SS` (ej. `03:05`).
3. **Escuchar cada pista completa:** Analiza el audio de cada archivo subido para determinar sus atributos expresivos y de edicion:
   - **energia:** Clasifica la intensidad dinamica de la pista usando etiquetas claras como `Baja`, `Media`, `Alta`, `Muy Alta` o transiciones (`Baja -> Alta`).
   - **mood:** Describe en 3 a 5 palabras clave en espanol el tono emocional, atmosfera e instrumentacion principal (ej. `Epico, tenso, orquestal, combate` o `Melancolico, tranquilo, piano, lluvia`).
4. **Entregar la tabla lista para pegar:** Genera una unica tabla Markdown limpia con las 8 columnas exactas en minusculas (dejando fuera la columna `id` que el usuario gestiona con formula en su hoja), sin celdas vacias ni filas separadoras.

## Formato de salida obligatorio

Usa exactamente estos encabezados y orden de columnas:

| archivo | titulo | juego | bpm | tonalidad | energia | mood | duracion |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 04 - False Knight | False Knight | Hollow Knight | 140 | Dm | Alta | Épico, tenso, orquestal, combate | 03:05 |

## Reglas y buenas practicas

- **Orden del lote:** Respeta el orden en el que fueron subidos los archivos (o ordenalos numericamente por pista si tienen prefijo `01`, `02`, etc.) para facilitar el pegado continuo en Excel/Sheets.
- **Cero celdas vacias:** Rellena todas las celdas de cada fila, incluyendo el nombre del `juego` en cada renglon aunque sea el mismo para todo el lote, para evitar problemas al filtrar en la hoja de calculo.
- **Precision sobre invencion:** Nunca inventes un BPM decimal ni una tonalidad si no vienen en el nombre del archivo; usa el dato exacto del script o marca `-` en tonalidad.
- **Notas opcionales fuera de la tabla:** Si detectas un corte limpio o cambio drastico util para edicion en alguna pista, mencionalo brevemente en viñetas debajo de la tabla para no romper el formato de columnas de Google Sheets.
