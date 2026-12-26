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
  ancho, la que se enseña a un lector en frío). Todo o nada; repetir la orden las rehace, y `--vertical` pisa la horizontal.
- Las animaciones se miden como salen en la foto: las que acaban, al final; las infinitas, quitadas.

**Falla** (sale en 1): falta la página; error de JavaScript; una imagen (también de fondo), fuente o archivo que no carga;
cualquier petición a la red; la página no responde en 30 s por paso (`GW_MINIATURA_PLAZO`); el texto visible no es el del
plan (sin mirar mayúsculas ni espacios; en el orden del DOM); la caja de una línea se sale del cuadro (incluye el hueco de
ascendentes y descendentes: deja margen); cuerpo menor de 12 px a 336 px de ancho; contraste menor de 3:1; texto que solo
se ve por su borde o su sombra. Sale en 2 si no puede leer las entradas o escribir.

**Avisa**: más de 4 palabras; texto en la esquina inferior derecha (15 % × 12 %), donde va la duración; texto en 3D, cuyo
tamaño no se mide; una fuente que no existe. Los 12 px, los 336 px, el 3:1 y la esquina son criterio nuestro.

**El contraste** compara, en el interior de cada letra (también donde una máscara o una capa la atenúan), su relleno sin
borde ni sombra con lo que hay detrás sin ningún texto, y toma el percentil 5: hasta un 5 % del interior de cada trozo
puede perderse en el fondo sin que falle.

**Lo que no se comprueba**

- Borde y sombra del texto: no cuentan. Un texto que solo se lee gracias a ellos falla (hay que darle fondo).
- Texto dentro de una imagen, un `canvas`, un `::before`/`::after`, un marco o *shadow DOM*, el `value` de un `input`, los
  números de lista y los emojis en color: no se lee.
- Un borde tan grueso que tape el relleno de la letra: pasa sin aviso.
- Letras recortadas por `overflow` o `clip-path`, o tapadas o borradas del todo en parte (atenuadas sí se miden).
- La red desde un *worker*: queda bloqueada (no resuelve nombres), pero puede no contar como fallo.
- Si se entiende (lo dice el lector en frío de la skill `gvv-guion-grafico`), si completa el título y si gusta (la persona).
