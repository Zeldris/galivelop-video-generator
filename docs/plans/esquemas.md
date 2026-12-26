# Plan: esquemas y datos animados (GVV-31)

> **Estado:** diseño del 2026-12-25. Los nombres y las reglas de aquí son el contrato: el código, las pruebas y `FORMAT.md` lo siguen.

**Para qué.** Hoy cada pieza dibuja a mano sus flechas, sus líneas y sus barras. Con estas piezas, un esquema se escribe en pocas líneas, se
mueve igual en todos los vídeos y no puede enseñar un dato torcido. Los primeros que las usan: «La misma escena, cuatro veces» (GVV-42:
cuatro nombres que entran uno a uno y peticiones que viajan entre ellos) y «La misma voz, otra receta» (GVV-43: seis líneas de tono medidas,
al ritmo del audio, en horizontal y en vertical).

## Dónde vive

`.claude/skills/gw-media-video/scripts/diagram.js`, que el motor inyecta después de `kit.js` y suma sus funciones a `window.kit`. Va aparte para
que `kit.js` siga siendo corto. Todo es función pura de `t`, como el resto: los fotogramas se dibujan sin orden y en varias páginas a la vez.
Solo SVG y DOM; ninguna biblioteca de fuera.

## Piezas

`from` y `dur`, en segundos. `sel`, un selector o un elemento, como en `kit.js`.

| Función | Qué hace |
|---|---|
| `each(t, sel, from, step, fn)` | Llama a `fn(t, elemento, from + i·step, i)` por cada elemento, en su orden: entradas una a una |
| `draw(t, sel, from, dur, { ease })` | Traza una forma SVG (`path`, `line`, `polyline`, `polygon`, `circle`, `ellipse`, `rect`) de principio a fin. Antes de `from` no se ve nada, tampoco el punto de un extremo redondo |
| `link(t, sel, a, b, from, dur, { bend, gap, sides, ease })` | Une dos elementos con un `path` y lo traza. Sale y llega por los lados que se miran (o los de `sides: ['right', 'left']`), a `gap` px del borde; `bend` curva la línea. Sigue a los elementos aunque se muevan y aunque la cámara amplíe: se llama después de moverlos |
| `along(t, sel, path, from, dur, { turn, ease })` | Lleva un elemento por un `path`, centrado en él, y lo oculta antes de `from` y al llegar. `turn: true` lo gira con la línea |
| `plot({ box: [x, y, w, h], x: [min, max], y: [min, max], cut })` | El marco de una gráfica: da `X(v)`, `Y(v)` y las tres de abajo. `y` crece hacia arriba |
| `plot.line(t, sel, points, from, dur, { ease })` | Línea de `[[x, y], …]` que aparece **por su eje x** y a ritmo constante, para que vaya con el audio que mide. Un `null` corta la línea: no se inventa lo que no se midió |
| `plot.morph(t, sel, before, after, from, dur, { ease })` | La misma línea pasa de unos datos a otros. Mismos puntos en `x` y mismos huecos, o error |
| `plot.bars(t, sel, values, from, dur, { step, ease })` | Un `rect` por valor, que crece desde el cero |
| `num(lang, decimals)` | Da el formato para `count`: `0,60` en español y `0.60` en inglés, siempre con los mismos decimales |

## Reglas que hace cumplir

Lo que no se cumple lanza un error que nombra la función y la causa; `check` ya convierte los errores de la página en fallo.

1. **Nada se sale del marco.** Un dato fuera de `x` o `y` es un error, no un recorte.
2. **Las barras salen de cero.** `plot.bars` exige que el cero esté en `y`. Un eje de barras cortado solo se admite con `cut: true`, y entonces la
   pieza lo dice en pantalla.
3. **Nada de números raros.** `NaN`, infinito, un rango al revés o vacío, `x` que no crece, o distinto número de `rect` y de valores: error.
4. **Un selector que no encuentra nada es un error** en estas piezas: un nombre mal escrito no puede dejar un esquema a medias sin aviso.
5. **`draw` y `link` rechazan un elemento con su propia línea de puntos**, porque el trazado la usa.

Los datos van en un archivo de la pieza (`video/data.js`) con su fuente, y en la hoja, como cualquier cifra.

## Hecho cuando

- Cada función y cada regla tiene su prueba, también con la cámara ampliada y con los fotogramas pedidos en desorden.
- `FORMAT.md` las explica con un ejemplo corto.
- Una pieza de muestra, muda y para uso interno, las enseña con datos reales y la ve la persona.

Fuera: tartas, mapas, esquemas que se colocan solos y ejes con marcas automáticas. Las marcas de un eje se ponen a mano con `X` e `Y`.
