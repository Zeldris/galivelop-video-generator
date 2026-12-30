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

## En 3D (`--3d`, GVV-36)

La pareja del faro en 3D, con los mismos textos, fuente y logotipo. La 2D sigue igual sin la opción.

    GW_PLAYWRIGHT_DIR=../galivelop node content/marca/faro/faro.mjs --3d <pieza> <salida.mp4> "#3D6FD9" <es|en> [subtitulos.srt]

- **Capas:** las entrega `galivelop-anime-generator` (petición `P-m0jhh7`, commit `043d1490`) y **no entran en git**. Se leen de
  `<salida>/entregas/faro/{entrada,cierre}/estable-*/`, con `<salida>` de `~/.config/galivelop-anime/config.json`; otra carpeta, en
  `GVV_FARO_CAPAS`. De varias `estable-*`, la más reciente. Si falta una capa o un fotograma, se rechaza.
- **Montaje por fotograma:** `fondo`, `haz`, nuestro texto, la pieza donde `ola-mascara` es blanca, `ola` y `ola-borde` teñida con el color
  del proyecto (alfa recto, mezcla en sRGB). El `video.mp4` de cada entrega es solo la referencia.
- **Tiempos:** 5 s de entrada (150 fotogramas; ola en 114-149), la pieza y 6 s de cierre (180; ola en 0-23). Los subtítulos se desplazan
  5 s. El cierre funde a negro en sus fotogramas 159-177.
- **Textos:** los descubre el haz al pasar; un fundido los completa a los 85 fotogramas de la entrada y a los 117 del cierre (el haz no llega a
  su esquina de abajo a la derecha).
- **Sonido:** `sonido/entrada.flac` retrasado 1,4 s, para que su ola caiga en la de las capas (3,8 s), y el mismo `cierre.flac`, a los niveles
  de arriba. Si existe `sonido/entrada-5.flac` (hecho para los 5 s), se usa ese, sin retraso.
- **Licencia de las capas**, según su ficha (`entregas/faro/cierre.json` de aquel repo): geometría, materiales y movimiento propios, sin
  modelos, texturas, fotografías ni movimientos de terceros; el faro está modelado a partir de la Torre de Hércules (s. XVIII) y la consola es
  una portátil genérica sin logotipos; uso comercial, público y continuado permitido por el dueño del proyecto para los vídeos de Galivelop.

## Entrada en vertical y en cuadrado (`P-38g8ff`)

La entrada en 3D sola, de 5 s y con su sonido, en 1080×1920 o 1080×1080. El apaisado no pasa por aquí.

    GW_PLAYWRIGHT_DIR=../galivelop node content/marca/faro/entrada-formato.mjs <vertical|cuadrado> <salida.mp4> "#3D6FD9"

- **Capas:** `entrada-vertical/estable-*/` y `entrada-cuadrado/estable-*/`, junto a las de `--3d` y con las mismas capas.
- **Nombre:** el mismo grupo de `faro.html`, a la medida de la zona libre de cada formato. Queda por encima de la linterna, así que no lo descubre
  el haz, sino una cortinilla de borde blando e inclinada 20°, como el haz: nada en el fotograma 14 (linterna encendida) y entero en el 72.
- **Falta:** ponerla delante de un vídeo, que espera al cierre de esos formatos. Donde la ola destapa la pieza queda negro.

## Licencias

- **`img/faro-noche.webp` y `img/cierre.webp`:** hechas para este proyecto por `galivelop-image-generator` (petición `P-wf1y7h`, modelo Z-Image
  Turbo). Contenido del repo: CC BY-NC-SA 4.0 ([`LICENSE-content.md`](../../../LICENSE-content.md)).
- **`img/gv-logo.svg`:** el logotipo GV, copia idéntica de `public/marca/gv-logo.svg` de Portal-Galivelop @ `d82933c`. Fuera de las licencias
  libres: el README de ese repo reserva todos los derechos del nombre, el logotipo y el monograma GV de Galivelop.
- **Sonido:** arpa (VCSL) y contrabajo (VSCO 2 CE), CC0 1.0; olas y gaviota, Public Domain Mark 1.0. Detalle en [`sonido/fuentes.json`](sonido/fuentes.json).
- **Fuente:** Big Shoulders Display, SIL OFL 1.1 (en `fonts/`).
