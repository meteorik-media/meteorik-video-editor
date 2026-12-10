# Plantillas de catálogo

Copia cada una a `canales/<canal>/csv/<canal>_<tipo>.csv` (ej. `micanal_musica.csv`).
`scripts/nuevo_canal.py` ya lo hace por ti.

| Archivo | Una fila es | Ejemplo de id | Tiempos |
|---|---|---|---|
| musica | un segmento de una pista | `qo_s1` | mm:ss |
| musica_full | una pista completa | `qo` | mm:ss |
| sfx | un efecto | `micanal_sfx001` | — |
| broll | un segmento de un archivo largo | `br_0001_s6` | mm:ss o h:mm:ss |
| voz | una frase grabada | `pk_0001_1` | h:mm:ss.00 |

- `id` nunca se reutiliza.
- `fuente_licencia` vacía = aviso antes de usar.
- "Tolerancia del autor (sin licencia formal)" = se acepta y no va en créditos.
