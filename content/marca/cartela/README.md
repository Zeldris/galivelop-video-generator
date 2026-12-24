# Cartela fija de Galivelop

SM-124. Entrada y cierre fijos, aprobados por la persona el 2026-12-22; qué tipos de vídeo la llevan, en la
[guía de vídeo](../../../docs/video-guide.md#entrada-y-cierre-por-tipo). Se pone **encima** de un vídeo ya hecho, sin tocarlo: fondo oscuro,
logo y nombre quietos; un borde inclinado con el color del proyecto lo destapa y, al final, lo vuelve a tapar.

    GW_PLAYWRIGHT_DIR=../galivelop node content/marca/cartela/cartela.mjs <pieza> <salida.mp4> "#6C5CE7" "línea del cierre" [música]

- **Tiempos:** 1,1 s quieta y 0,6 s de transición; al final, 0,6 s y 1,6 s quieta. El vídeo dura 2,7 s más.
- **Línea del cierre:** según el tipo de vídeo; vacía si el vídeo ya termina con su dirección.
- **Música:** quinto argumento, la del montaje entero, cartelas incluidas; se pide a `galivelop-music-generator`, aquí no se hace.
  Dura lo que el montaje (el vídeo más 2,7 s; tolerancia de 0,05 s), medido en lo que suena y no en su cabecera, y no puede ser
  silencio; queda a -14 LUFS, como los vídeos de la skill. Con la línea del cierre vacía, el cuarto argumento es `""`.
- **Sin música:** solo una pieza muda (`"silent": true` en `video/sound.json` y sin `video/music.*`); sale sin pista de audio, y si se
  le pasa música se rechaza. Las demás se rechazan diciendo cuántos segundos exactos de música hay que pedir.
- **No se puede:** una pieza con `voice.*`, que perdería la voz, ni una con `video/score.mjs` (la música por código se retiró).
- **Tamaño:** solo 1920×1080; otro se rechaza, porque el diseño aprobado es ese.
- **Fotograma 0:** es la cartela, no la portada; la miniatura se sube aparte (`media/miniatura.jpg`; en un corto de redes, la portada, `media/poster.jpg`).
- **Marca:** `#0d171e` y logo sin cambios, de `galivelop/docs/marca.md`; Big Shoulders Display e IBM Plex Sans, OFL (en `fonts/`).
- **Método de los vídeos:** [créditos](../../../.claude/skills/gw-media-video/CREDITS.md).

## Línea del cierre por tipo

**Si el vídeo ya termina con su dirección, la línea va vacía** (`""`), sea del tipo que sea: es lo normal en los hechos con la
skill, que cierran con ella. La tabla es para los que no la dan:

| Tipo | Línea |
|---|---|
| comercial | `Hablemos · galivelop.com` |
| novedad | `<proyecto> <versión> · <dónde conseguirla>` |
| demo | `Pruébalo · <dirección del repo o de la guía>` |
| dato | `Cómo se midió · <dónde está la medida>` |
| marca | vacía: solo logo y nombre |
| interno | `Interno: no publicar` |

Sale de la [tabla aprobada](../../../docs/entradas-y-cierres.md). «Hablemos» es el título del contacto en galivelop.com
(clave `home.contact.title` de `galivelop`, commit `1544832`). La línea no se ajusta sola: una larga se mira en el fotograma final.

La muestra aprobada es `~/Desktop/images-social/galivelop/GVTerm/videos/por-publicar/2026-12-22-demo-barras-cartela.mp4` (831
fotogramas). En cada vídeo cambian solo el color del proyecto y la línea del cierre.
