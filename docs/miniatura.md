# La miniatura

`scripts/miniatura.mjs` fotografía `<pieza>/video/miniatura.html` y la comprueba. Pide node y Playwright con Chromium
(`GW_PLAYWRIGHT_DIR`).

```
node scripts/miniatura.mjs <pieza> [--vertical]
node scripts/miniatura.mjs es=<pieza> [en=<pieza>…] [--vertical]
```

- La página y `plan.json` son los de la **primera** pieza. Con idiomas, la página lo lee del ancla (`#es`, `#en`); con
  `<pieza>` a secas se abre sin ancla. Mide 1920×1080, o 1080×1920 con `--vertical`.
- `thumbnail.text` del plan es lo que tiene que leerse: un texto, o un objeto `{"es": "…", "en": "…"}`.
- Escribe en cada pieza `media/miniatura.jpg` (3840×2160, o 2160×3840) y `video/work/miniatura-movil.jpg` (336 px de
  ancho, la que se enseña a un lector en frío). Todo o nada; repetir la orden las rehace.

**Falla** (sale en 1): falta la página; error de JavaScript; una imagen, fuente o archivo que no carga; cualquier
petición a la red; el texto visible no es el del plan (sin mirar mayúsculas ni espacios; en el orden del DOM); la caja
de una línea se sale del cuadro (incluye el hueco de ascendentes y descendentes: deja margen); cuerpo menor de 12 px a
336 px de ancho; contraste menor de 3:1. Sale en 2 si no puede leer las entradas o escribir.

**Avisa**: más de 4 palabras; texto en la esquina inferior derecha (15 % × 12 %), donde YouTube pone la duración.

**El contraste** compara, en los píxeles que cubre el relleno de cada letra, lo pintado con lo que hay detrás sin ningún
texto, y toma el percentil 5: hasta un 5 % de la letra de cada trozo puede perderse en el fondo sin que falle.

**Lo que no se comprueba**

- Borde y sombra del texto: no cuentan. Un texto que solo se lee gracias a ellos falla (hay que darle fondo).
- Texto dentro de una imagen, un `canvas`, un `::before`/`::after` o un marco: no se lee.
- Letras recortadas por `overflow` o `clip-path`, o tapadas en parte.
- La red desde un *worker*: queda bloqueada (no resuelve nombres), pero puede no contar como fallo.
- Si se entiende (lo dice el lector en frío de la skill `gvv-guion-grafico`), si completa el título y si gusta (la persona).
