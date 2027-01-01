# Guía de vídeo: tipos, medidas y reglas

Pedida por la persona el 2026-12-22. Decide qué vídeo toca, cuánto dura y con qué medidas sale. Los cortos se hacen con la skill
[`gw-media-video`](../.claude/skills/gw-media-video/SKILL.md) ([tipos](../.claude/skills/gw-media-video/TYPES.md),
[nota del proyecto](../.claude/gw/gw-media-video.md)); los largos aún no tienen skill (SM-126). Normas de cada red:
`docs/social-guide.md` de `galivelop-social-manage`.

**Las duraciones, las medidas y el ritmo son recomendaciones nuestras**, no de YouTube ni un tope: manda el Encargo. Se revisan con las cifras de los cinco primeros largos.

## Qué vídeo toca

| Tipo | Cuándo | Duración | Formato | Destino | Voz |
|---|---|---|---|---|---|
| **Tutorial** | Alguien quiere hacer una tarea concreta | 5-12 min | 16:9 | YouTube | sí |
| **Guía completa** | De instalar a usar, una aplicación entera | 15-30 min; si pasa, en partes | 16:9 | YouTube | sí |
| **Demo larga** | Enseñar qué hace, sin enseñar a hacerlo | 3-6 min | 16:9 | YouTube, Portal | sí |
| **Devlog** | Cómo se hizo algo, con lo que falló | 5-10 min | 16:9 | YouTube | sí |
| **Novedades** | Una versión con varios cambios que se ven | 2-4 min | 16:9 | YouTube, Discord | sí |
| **Presentación del canal** | Una vez; se rehace si cambia el canal | 35-95 s; unos 45 si no se pide otra cosa | 16:9 | YouTube | sí |
| **Short** | Un momento de un largo, que se entiende solo | 20-45 s | 9:16 | YouTube | opcional |
| **Corto de redes** (taller, novedad, demo, dato, marca) | Lo de `TYPES.md` | 10-40 s | 16:9 o 1:1 | Mastodon, Discord, LinkedIn | opcional |
| **Comercial** | Una oferta viva | 15-25 s | 16:9 | solo galivelop.com | sí |

Fuera por ahora: directos y vídeos con la cara o la presencia de la persona, porque piden su tiempo.

**Elegir:** ¿se quiere *hacer* algo? Tutorial. ¿Ver si *interesa*? Demo. ¿Saber *cómo se hizo*? Devlog. Entre dos, el más corto.
Un vídeo 16:9 de 3 minutos o menos sigue siendo normal; cuadrado o vertical, YouTube lo clasifica como Short.

## Cuánto dura una pantalla con texto

Recomendación calibrada con la persona el 2026-12-28 (GVV-53, [investigación](research/video-tiempos-lectura.md)).

- **Mínimo:** `E + 0,5 + caracteres / v × k + V`, y nunca menos de 2 s. `E`: lo que tarda el texto en estar completo y quieto. `v`: 15 caracteres por segundo en español, 17 en inglés; código, órdenes y direcciones cuentan doble; la salida de terminal en prosa, una vez. En el código y el terminal cuenta solo la línea resaltada (sin ninguna, todo). Lo que sigue puesto de la pantalla anterior, como el título, no vuelve a contar. `k`: 1 con fondo quieto, 1,25 con fondo en movimiento. `V`: 1 s por cada imagen que hay que mirar, hasta 3.
- **Máximo:** 1,3 veces el mínimo, o 1,5 s más que él, lo que sea mayor. Con voz manda la voz: hasta 1,5 s después de que acabe. En las piezas con voz los avisos de `check` son orientativos: la regla se calibró sin voz.

## Estructura de un largo

1. **0:00-0:15:** el resultado final, ya funcionando. Sin saludo ni «en este vídeo».
2. **0:15-0:30:** qué se va a conseguir y qué hace falta tener. YouTube mide cuánta gente sigue a los 30 segundos.
3. **Pasos:** un capítulo por paso, de 1 a 3 minutos; cada uno acaba con algo que se ve funcionar.
4. **Lo que suele fallar**, y cómo se arregla. En un devlog, lo que falló de verdad.
5. **Cierre, 10-20 s:** el resultado y un solo sitio adonde ir. Los últimos 5-20 s quedan sin texto importante, por si lleva pantalla final.

Ritmo: algo cambia en pantalla cada 5-10 s; las esperas (instalar, generar) se cortan y se dice cuánto duraron.

## Entrada y cierre por tipo

Este es el único sitio donde se reparten (la decisión, Q-35 en [`questions.md`](questions.md)):

| Tipo | Entrada | Cierre |
|---|---|---|
| `taller` | [faro](../content/marca/faro/README.md) | faro |
| presentación | faro, delante | el suyo, dentro de la pieza |
| los demás | [cartela](../content/marca/cartela/README.md) | cartela |

## Medidas

| | Largo | Short | Corto de redes |
|---|---|---|---|
| Tamaño | 1920×1080; 2560×1440 si hay texto pequeño | 1080×1920 | 1920×1080 o 1080×1080 |
| Imágenes por segundo | las de la grabación: 30, o 60 si hay juego o movimiento | igual | 30 |
| Vídeo | MP4, H.264 High, 4:2:0, progresivo, «fast start» | igual | igual |
| Tasa a 1080p | 8 Mbps (12 a 60 fps); a 1440p, 16 (24) | 8 (12) | la que quepa en el tope de la red |
| Audio | AAC-LC, 48 kHz, estéreo, 384 kbps | igual | igual |
| Volumen (nuestro) | −14 LUFS, pico −1 dBTP; música 18 dB o más bajo la voz | igual | igual |
| Miniatura | 3840×2160, JPG o PNG | 2160×3840 | portada del vídeo |
| Tope de la red | 12 h o 256 GB | 3 min | tabla de la 0.9.1 en el roadmap (roadmap de `galivelop-social-manage`) |

Sin barras negras añadidas. Un Short de más de 1 minuto con una reclamación de derechos se bloquea en todo el mundo: música, solo propia.

**Pantalla grabada:** letra de la aplicación a 40 px o más sobre 1920; si no llega, se amplía la zona o el zoom de la aplicación. Ratón visible;
nada de notificaciones, correos, rutas personales, claves ni otros proyectos.

## Textos y extras de YouTube

- **Título:** tope 100 caracteres; el nuestro, 60, con la tarea primero («Instalar X en la Steam Deck»). Promete solo lo que se ve.
- **Descripción:** tope 5.000. Dos líneas con lo que se consigue, enlace a la aplicación, versión usada, capítulos y, si la hay, voz generada.
- **Capítulos:** desde 00:00, tres o más, en orden y de 10 s o más cada uno. Obligatorios en todo largo de más de 3 minutos.
- **Miniatura:** captura real más 2-4 palabras, distintas del título; se tiene que leer en un móvil. La saca y la comprueba `node scripts/miniatura.mjs <pieza>` ([`miniatura.md`](miniatura.md)). Las imágenes se piden y se montan con `scripts/imagenes.py` ([`imagenes.md`](imagenes.md)).
- **La voz se pide por partes y se monta aquí** (persona, 2027-01-01): una grabación por idea, separadas en finales de frase, todas con el mismo tono, más la escena entera como referencia. El silencio entre partes lo decide quien monta, según lo que haya que leer o ver. **Una grabación recibida no se corta por dentro** (error del 2026-12-28), y un silencio largo sin motivo sigue siendo un fallo: 2 s como mucho, salvo que pase algo en pantalla. `video/voices.json` las lista y `video.mjs check` y `render` fallan si una está partida; al vídeo con entrada y cierre, `node .claude/skills/gw-media-video/scripts/voices.mjs <mp4> <voices.json>`. La persona oye el montaje final entero antes de entregar.
- **Subtítulos:** siempre, `.srt` en español sacado del guion y corregido con lo que se oye. En inglés, solo si el tema tiene público fuera. Los hace `python3 scripts/subtitulos.py <guion.txt> <tiempos.tsv> <voz.wav> <salida.srt>` (el que se da a [`faro.mjs`](../content/marca/faro/README.md) se hace sin `--desde`, porque ya suma la entrada (3,2 s; 5 s con `--3d`); `--desde 3.2`, solo si la entrada va delante y no la pone él, como en la presentación). La locución se pide y se monta con `scripts/voz.py` ([`voz.md`](voz.md)).
- **Etiquetas:** pocas; YouTube dice que casi no cuentan, y meter muchas en la descripción es spam.
- **Contenido sintético:** se declara lo que parezca real. Pantalla real con voz generada: se dice en la descripción aunque no lo exija.
- **Pantalla final:** no se ha visto cómo ponerla por la API. Sin ella por defecto; si se quiere, la pone la persona en Studio.

## Reglas

1. **Aplicación real y versión publicada.** Nada simulado, ni planes como si existieran. Se dice la versión.
2. **Se comprueba antes de grabar:** los pasos del guion se hacen desde cero, y el vídeo enseña esa pasada.
3. **Cada largo aporta algo propio.** Nada de series casi iguales ni guion leído sobre imágenes de IA: es el ejemplo de spam de YouTube.
4. **No se vende.** Enseñar una aplicación propia vale; ofertas y llamadas a contratar, no.
5. **Nunca en pantalla:** clientes y empresas ajenas, correos, precios ni personas reales. Los modelos y herramientas que usamos y nombra el guion no son empresas ajenas.
6. **Dos aprobaciones de la persona en un largo:** el guion, antes de grabar, y el vídeo terminado con título, miniatura y descripción.
7. **De cada largo salen 1-3 cortos** (Short y redes), cada uno entendible sin ver el largo.
8. **Ritmo:** un largo al mes como mucho hasta tener las cifras de cinco. Sin tema bueno, no hay vídeo.
9. **Guion:** unas 2,3 palabras por segundo; 8 minutos son unas 1.100 palabras.
10. **Se entiende sin ser del oficio.** Quien no sabe nada del tema tiene que poder decir al acabar qué es, para qué sirve y a quién. El para qué se dice con
    palabras de la calle y se enseña con un ejemplo de uso, pronto: la anécdota y el cómo se hace van después. La presentación contó cómo hacemos voces y
    dibujos y no para qué (7/10 de la persona, 2026-12-25: varias personas de fuera no lo entendieron).
11. **Mostrar más y decir menos.** Sobra el rótulo que repite lo que la imagen ya cuenta. Si hay que explicar algo, se recomienda voz: leer todo el rato cansa y
    la imagen pierde sitio. Lo que se explica va con algo de fondo, no solo la anécdota, y el final la amplía: tras la historia de un icono, el antes y después
    de otros ya aprobados. Si el Encargo no lo trae, se propone a quien lo pide («It drew a coin», 6/10 de la persona, 2026-12-25).

## Qué se mira

A los 7 y 28 días: gente que sigue a los 30 s, porcentaje medio visto, dónde se van y comentarios con dudas. Una caída clara en un paso cambia el
siguiente guion; una duda repetida es el siguiente tutorial. Las visitas solas no deciden.

## Fuentes

Leídas el 2026-12-22 en la ayuda de YouTube: [codificación](https://support.google.com/youtube/answer/1722171),
[tamaños](https://support.google.com/youtube/answer/6375112), [Shorts de 3 minutos](https://support.google.com/youtube/answer/15424877),
[duración y peso](https://support.google.com/youtube/answer/71673), [capítulos](https://support.google.com/youtube/answer/9884579),
[miniaturas](https://support.google.com/youtube/answer/72431), [pantalla final](https://support.google.com/youtube/answer/6388789),
[retención](https://support.google.com/youtube/answer/9314415), [etiquetas](https://support.google.com/youtube/answer/146402),
[spam](https://support.google.com/youtube/answer/2801973) y [contenido sintético](https://support.google.com/youtube/answer/14328491). Por la API:
miniatura de hasta [50 MiB](https://developers.google.com/youtube/v3/docs/thumbnails/set) y subtítulos de hasta
[20 MiB](https://developers.google.com/youtube/v3/docs/captions/insert).
