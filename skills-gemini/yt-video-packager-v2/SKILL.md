---
name: yt-video-packager-v2
description: Genera y optimiza titulos, descripciones (con creditos musicales), tags, conceptos de miniaturas (con prompts para Google Flow y etiquetas @REFERENCIA) y titulos/hashtags para YouTube Shorts en espanol. Usala cuando el usuario suba un video, proxy o archivo .srt, comparta un guion o idea de video essay (worldbuilding, gaming u off-topic), pida empaquetar un video o Short para YouTube, o pida titulos, descripciones SEO y tags rapidos para su canal secundario de raw gameplay sin voz.
---

# YT Video Packager

Skill para empaquetar videos de YouTube y YouTube Shorts en espanol, investigando el nicho en tiempo real y entregando titulos de alto CTR, conceptos de miniaturas con prompts listos para Google Flow y descripciones optimizadas para SEO (incluyendo creditos musicales), listos para copiar y pegar en el chat.

## Cuando usar esta skill

- El usuario sube un video, proxy de video, archivo `.srt` o guion para preparar su publicacion en YouTube.
- El usuario comparte una idea de video essay (worldbuilding, videojuegos u off-topic) y pide titulos, miniaturas y descripcion.
- El usuario pide titulos y hashtags para YouTube Shorts derivados de un video largo o de una idea puntual.
- El usuario indica que va para el canal de raw gameplay ("va para el de raw", "raw gameplay", "version light") y da una descripcion breve de la partida para sacar SEO rapido.
- El usuario pide optimizar o variar titulos, thumbnails o descripciones de un video existente o en proceso.

## Deteccion de Modo

Identifica primero que formato o canal pide el usuario:

- **Modo Principal (Worldbuilding / Video Essays / Off-Topic):** Si hay video, `.srt`, guion o tema de ensayo largo.
- **Modo Light (Raw Gameplay / SEO sin voz):** Si indica que va para el canal secundario o da una descripcion breve de una partida sin voz.
- **Modo Shorts (Clips verticales derivados):** Si pide empaquetar uno o varios Shorts a partir del video largo o de una idea breve. (Puede combinarse con el Modo Principal si pide todo junto).

### Modo 1: Principal (Worldbuilding / Video Essays / Off-Topic)

1. **Analizar el material de entrada y pedir creditos musicales:**
   - Si el usuario subio video (y/o `.srt`) o guion, extrae el tema central, el conflicto o tesis principal, los momentos clave (con marcas de tiempo si existen) y las palabras clave naturales del tema.
   - Si solo dio una idea, desarrolla los posibles angulos narrativos antes de investigar.
   - **Musica usada:** Si el usuario no menciono las canciones o soundtracks que uso en la edicion, preguntale brevemente que temas uso (o deja un bloque limpio de "Musica utilizada" en la descripcion y recuerdale pasartelos para rellenarlo con sus creditos exactos). Si ya los menciono, formatea los creditos limpiamente en la descripcion.

2. **Investigar el nicho en YouTube:**
   - Realiza busquedas en tiempo real sobre el juego, obra o tema en YouTube (en espanol y en ingles para detectar tendencias trasladables al mercado hispano).
   - Identifica patrones de titulos que funcionan en ese nicho, palabras clave con alta intencion de busqueda y angulos poco explotados que diferencien el ensayo.

3. **Generar el paquete completo en espanol (formato listo para copiar y pegar):**
   - **Titulos (6 opciones):** Divididos por enfoque psicologico (Curiosidad/Misterio, Analisis/Worldbuilding, Reto/Experimento, Narrativa). Manten cada titulo idealmente debajo de 60 caracteres para evitar cortes en movil, usando espanol natural (evita traducciones literales del ingles y no uses guiones largos).
   - **Miniaturas para Google Flow (3 conceptos distintos):**
     - **Composicion visual:** Describe que va en primer plano, fondo, expresion o elemento focal, paleta de contraste y texto en pantalla (maximo 3-4 palabras que complementen al titulo sin repetirlo).
     - **Prompt para Google Flow:** Redacta el prompt listo para pegar en Google Flow usando etiquetas tipo `@REFERENCIA` (por ejemplo `@PERSONAJE`, `@ESCENARIO`, `@OBJETO`) para los elementos especificos del juego o tema.
     - **Referencias a conseguir:** Lista exactamente que capturas de pantalla, sprites o imagenes debe buscar/generar el usuario aparte para cargarlas como cada `@REFERENCIA`.
   - **Descripcion y SEO:**
     - **Primeras 2 lineas (Hook):** Gancho fuerte visible antes del boton "Mostrar mas" que refuerce la promesa del titulo e incluya la keyword principal.
     - **Cuerpo:** Resumen natural de 1 a 2 parrafos con terminos de busqueda relevantes del nicho.
     - **Capitulos / Timestamps:** Si se proporciono video o `.srt`, incluye marcas de tiempo en formato `00:00` con titulos claros por seccion.
     - **Creditos musicales:** Seccion dedicada con las canciones/soundtracks usados en el edit (artista, track y juego/album si aplica).
     - **Tags:** Bloque de etiquetas separadas por comas listas para copiar y pegar en YouTube Studio.

### Modo 2: Light (Canal Secundario de Raw Gameplay / SEO sin voz)

1. **Input esperado:** Una descripcion rapida del usuario (ej. juego, jefe, zona, mision, build o evento de la partida), sin necesidad de subir video ni guion.
2. **Investigacion rapida:** Busca como buscan los jugadores ese momento exacto en YouTube (terminos exactos de misiones, jefes, logros o mecanicas en espanol e ingles).
3. **Entrega directa y ligera en espanol:**
   - **Titulos SEO (4 opciones):** Enfocados 100% en busqueda *long-tail* (Juego + Accion/Jefe/Zona + diferenciador como "Sin Comentarios / Gameplay").
   - **Descripcion SEO:** 1 parrafo corto y directo con el nombre del juego, contexto exacto de lo que ocurre en el video y palabras clave para indexacion.
   - **Tags:** Lista separada por comas lista para pegar.

### Modo 3: Shorts (Clips verticales derivados)

1. **Input esperado:** La idea o el fragmento del video largo del que sale el Short (sin necesidad de subir el clip si ya se conoce el tema o el video largo).
2. **Entrega minimalista lista para copiar y pegar:**
   - **Titulos de Short (4 opciones):** Ganchos ultra cortos y directos (idealmente bajo 45-50 caracteres) pensados para retencion rapida en el feed vertical.
   - **Hashtags:** Combinacion de 4 a 6 hashtags relevantes (`#shorts` + nicho/juego/tema en espanol) listos para pegar al final del titulo o en la descripcion del Short.

## Reglas de Estilo y Formato

- **Idioma:** Todo el contenido entregable (titulos, textos de miniatura, descripciones, tags, hashtags) debe ir en espanol natural, cercano y atrapante, sin sonar robotico ni acartonado.
- **Cero guiones largos:** Nunca uses guiones largos (em-dashes) en titulos, descripciones ni textos sugeridos; usa dos puntos, comas o barras verticales si hace falta separar ideas.
- **Formato en chat:** Usa bloques limpios y bien separados para que el usuario pueda seleccionar y copiar directo al estudio de YouTube o a Google Flow sin friccion.
- **Complementariedad Titulo-Miniatura:** Asegurate de que el texto corto sugerido para la miniatura nunca repita literalmente palabras del titulo; deben funcionar juntos para abrir una brecha de curiosidad.
