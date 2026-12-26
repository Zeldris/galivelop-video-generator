# El faro: entrada y cierre del taller

GVV-29. La pareja aprobada por la persona el 2026-12-24: mar grabado y faro. Va **delante y detrás** de un vídeo ya hecho, sin tocarlo ni mover
sus tiempos. Qué tipos de vídeo la llevan, en la [guía de vídeo](../../../docs/video-guide.md#entrada-y-cierre-por-tipo). Esta herramienta
pone siempre las dos: no sirve para un vídeo cuyo cierre va dentro de la propia pieza.

    GW_PLAYWRIGHT_DIR=../galivelop node content/marca/faro/faro.mjs <pieza> <salida.mp4> "#6C5CE7" <es|en> [subtitulos.srt]

- **Entra:** `<pieza>/media/video.mp4`, su imagen y su sonido (también con voz o música grabada). Solo 1920×1080 a 30 imágenes por segundo, en
  bt709 de rango tv o sin etiquetas de color (se toma por bt709); con otras etiquetas se rechaza. También se rechaza un giro apuntado en los
  metadatos y una imagen que no empiece en el segundo 0. Si el sonido empieza más tarde que la imagen, el hueco se rellena y suena cuando sonaba.
- **Tiempos:** 3,2 s de entrada (96 fotogramas), la pieza y 6 s de cierre (180). La ola destapa el fotograma 1, quieto, y al final tapa el último;
  el fotograma 0, que es la portada, se cambia por el 1. La miniatura se sube aparte.
- **Color:** el del proyecto, solo en el trazo de fuera del borde de la ola.
- **Cierre:** `galivelop.com/es/taller` (`es`) o `galivelop.com/workshop` (`en`). La entrada lleva `galivelop.com`.
- **Sonido:** la pieza a -14 LUFS con ganancia fija, la entrada a -18 y el cierre a -20; el conjunto se nivela y se comprueba a -14 LUFS.
- **Subtítulos:** con un `.srt` en UTF-8, sale `<salida>.srt` al lado, desplazado 3,2 s: el que se da se hace **sin** `--desde`. Si no se puede
  leer o se perdería alguno, se rechaza. No pisa ningún archivo.
- **Salida:** `.mp4` acabado en `-faro.mp4`.

## Licencias

- **`img/faro-noche.webp` y `img/cierre.webp`:** hechas para este proyecto por `galivelop-image-generator` (petición `P-wf1y7h`, modelo Z-Image
  Turbo). Contenido del repo: CC BY-NC-SA 4.0 ([`LICENSE-content.md`](../../../LICENSE-content.md)).
- **`img/gv-logo.svg`:** el logotipo GV, copia idéntica de `public/marca/gv-logo.svg` de Portal-Galivelop @ `d82933c`. Fuera de las licencias
  libres: el README de ese repo reserva todos los derechos del nombre, el logotipo y el monograma GV de Galivelop.
- **Sonido:** arpa (VCSL) y contrabajo (VSCO 2 CE), CC0 1.0; olas y gaviota, Public Domain Mark 1.0. Detalle en [`sonido/fuentes.json`](sonido/fuentes.json).
- **Fuente:** Big Shoulders Display, SIL OFL 1.1 (en `fonts/`).
