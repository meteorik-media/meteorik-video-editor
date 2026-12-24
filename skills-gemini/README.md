# Gemini Skills - Flujo de Producción de Video Essays

Colección de skills personalizadas diseñadas para automatizar la indexación de assets (B-roll, música y locuciones de voz) y el empaquetado SEO para YouTube.

## Skills incluidas

1. **`ai-voice-indexer`**: Transcribe y segmenta grabaciones de voz o audios generados por IA (en solitario o alineados con un guion) con timestamps `HH:MM:SS` listos para pegar en Google Sheets.
2. **`broll-gameplay-indexer`**: Analiza grabaciones de gameplay y cataloga clips útiles de B-roll con descripciones visuales, calidad y uso sugerido.
3. **`music-library-indexer`**: Cataloga pistas musicales y soundtracks en lote extrayendo BPM, tonalidad, energía y mood.
4. **`yt-video-packager-v2`**: Genera títulos de alto CTR, conceptos de miniaturas con prompts para Google Flow (`@REFERENCIA`), descripciones SEO con créditos musicales y tags para videos largos, raw gameplay y YouTube Shorts.

## Antes de indexar b-roll: proxy `ai-log`

`broll-gameplay-indexer` necesita proxies ligeros, no el gameplay original. Hazlos con el preset `ai-log` del
[MeteoriK Media Processor](https://github.com/meteorik-media/meteorik-media-processor)
(`python video/video_processor.py run CRUDOS/ -o PROXIES/ --preset ai-log`) y sube a Gemini los `.ai-log.mp4`.
Pasos completos en el README principal, sección *Indexar b-roll con Gemini*.

## Cómo usarlas

Cada carpeta contiene su archivo `SKILL.md` con el frontmatter YAML (`name` y `description`) y las instrucciones completas. Solo tienes que pedirle a Gemini que cree una skill nueva pegando el contenido del `SKILL.md` correspondiente (o arrastrando los archivos directamente al chat).
