# Encargo: cómo se pide un vídeo

Quien pide el vídeo decide qué se cuenta y escribe el guion; aquí se diseña y se monta. El Encargo es un archivo JSON que va en una Petición de
`gvsd` (`gvsd send video-generator --type activo`). Ejemplo: [`examples/encargo.json`](examples/encargo.json), con datos inventados.

Se comprueba con `python3 scripts/encargo.py <encargo.json>`: separa **lo que falta** (solo lo sabe quien pide) de **lo que
recomendamos** (se hace como se pide). Las dos listas se contestan tal cual por el Hilo; mientras llega lo que falta, se avanza en lo demás.
Quien pide es el cliente: los tipos, duraciones, tamaños y destinos de abajo son nuestra recomendación, no un tope.

| Campo | Qué lleva |
|---|---|
| `type` | Uno de la tabla de abajo, u otro: se diseña a medida |
| `destinations` | Dónde se publicará: `youtube`, `discord`, `mastodon`, `linkedin`, `portal`, `web`, `readme`, `galivelop.com`, `internal` |
| `size` | `1920x1080`, `1080x1080`, `1080x1920`, `2560x1440` (largos con texto pequeño) u otro; sin él, el normal del tipo |
| `seconds` | Duración |
| `languages` | `es`, `en` o los dos; otro, se mira |
| `voice` | `true` o `false` |
| `audience`, `message` | A quién habla y la idea que tiene que quedar |
| `scenes` | El guion: `shows` (lo que se ve), `says` (voz) y `screen` (rótulo), los dos por idioma, y `facts` (ids de los hechos que usa) |
| `facts` | Cada hecho que se afirma: `id`, `claim` y `source`, como `dueño/repo@commit:ruta` |
| `call_to_action` | Lo que se pide al final, o «nada» |
| `approved_by_person` | `true` cuando la persona ha aprobado el guion |
| `never`, `notes` | Opcionales: lo que no puede salir, además de las reglas de siempre, y notas |

| `type` | Qué es | Segundos |
|---|---|---|
| `tutorial`, `guide`, `long-demo`, `devlog`, `news`, `channel`, `short` | Tutorial, guía completa, demo larga, devlog, novedades, presentación del canal y Short de [`video-guide.md`](video-guide.md) | los de la guía |
| `presentation`, `workshop`, `release`, `demo`, `figure`, `commercial`, `brand`, `internal` | Los cortos de [`TYPES.md`](../.claude/skills/gw-media-video/TYPES.md) | los de esa tabla |

La voz se calcula a 2,3 palabras por segundo: si el guion no cabe en la duración, el vídeo dura lo que la voz, y se avisa.
Un campo que no está en el formato no se descarta: se avisa y se lee como nota. Un texto en un idioma que no está en `languages` también se avisa.

**Qué no comprueba:** que un hecho sea cierto, que la fuente exista ni que el guion sea bueno. Eso se mira al hacer la Hoja.

**Qué se devuelve:** vídeo, miniatura, subtítulos y capítulos cuando los lleve. El título y la descripción los escribe quien pide.
