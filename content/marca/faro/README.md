# El faro: entrada y cierre del taller

GVV-29. La pareja aprobada por la persona el 2026-12-24: mar grabado y faro. Va **delante y detrás** de un vídeo ya hecho, sin tocarlo ni mover
sus tiempos. Es para los vídeos `taller` y para la presentación, cuyo cierre va dentro de la propia pieza (esta herramienta pone los dos: no
sirve para ese cierre). Los demás tipos siguen con la [cartela](../cartela/README.md).

    GW_PLAYWRIGHT_DIR=../galivelop node content/marca/faro/faro.mjs <pieza> <salida.mp4> "#6C5CE7" <es|en> [subtitulos.srt]

- **Entra:** `<pieza>/media/video.mp4`, su imagen y su sonido (también con voz o música grabada). Solo 1920×1080 a 30 imágenes por segundo, en
  bt709 de rango tv o sin etiquetas de color (se toma por bt709); con otras etiquetas se rechaza.
- **Tiempos:** 3,2 s de entrada (96 fotogramas), la pieza y 6 s de cierre (180). La ola destapa el fotograma 1, quieto, y al final tapa el último;
  el fotograma 0, que es la portada, se cambia por el 1. La miniatura se sube aparte.
- **Color:** el del proyecto, solo en el trazo de fuera del borde de la ola.
- **Cierre:** `galivelop.com/es/taller` (`es`) o `galivelop.com/workshop` (`en`). La entrada lleva `galivelop.com`.
- **Sonido:** la pieza a -14 LUFS con ganancia fija, la entrada a -18 y el cierre a -20; el conjunto se nivela y se comprueba a -14 LUFS.
- **Subtítulos:** con un `.srt`, sale `<salida>.srt` al lado, desplazado 3,2 s. No pisa ningún archivo.
- **Salida:** `.mp4` acabado en `-faro.mp4`.

## Licencias

- **Ilustración:** mar grabado con faro, `public/marca/portada-desarrollo.webp` de Portal-Galivelop @ `fbbcb96`, CC BY 4.0
  ([ficha de la presentación](../../proyectos/galivelop/2026-12-23/01-presentacion-es/sheet.md)).
- **Sonido:** arpa (VCSL) y contrabajo (VSCO 2 CE), CC0 1.0; olas y gaviota, Public Domain Mark 1.0. Detalle en [`sonido/fuentes.json`](sonido/fuentes.json).
- **Fuente:** Big Shoulders Display, SIL OFL 1.1 (en `fonts/`).
