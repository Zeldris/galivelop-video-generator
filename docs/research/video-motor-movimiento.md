# Motor de vídeo: qué añadir para que deje de parecer unas diapositivas

Fecha: 2026-12-22. Alcance: `.claude/skills/gw-media-video/scripts/` (`video.mjs`, `kit.js`). Lo que lleva **(criterio)** es opinión, no medida ni fuente.

## Punto de partida

- `kit.js` tiene 29 líneas: aparecer con subida corta y fundido (`show`), cambio de escena en corte seco (`scenes`), texto que se escribe (`type`) y contador (`count`). No hay cámara, ni transiciones entre escenas, ni continuidad.
- **(criterio)** De ahí la sensación de diapositiva: cada escena se monta, se queda quieta y se sustituye entera. El problema no es el motor (pinta cualquier cosa que pinte Chromium), es que no ofrece piezas de movimiento y que `FORMAT.md` manda «todo lo demás quieto».
- Dos límites del motor actual que condicionan todo lo de abajo:
  - `check` exige quietud a cada `[data-read]` (misma posición y ancho) y que no salga del encuadre. Una cámara que no para lo pone en rojo. **(criterio)** Regla: la cámara se mueve entre lecturas y se detiene para leer; o el texto va en una capa fuera de la cámara.
  - `seek` ya puede devolver una promesa al pintar fotogramas (`page.evaluate` la espera), pero `check` llama a `seek` sin `await`: habría que añadirlo para clips e imágenes que se cargan.

## Medidas

Máquina de 8 hilos, carga 1,5-2; Chromium de Playwright sin GPU (WebGL salió por SwiftShader); 1920x1080, JPEG 95, 60 fotogramas por página. Ruido estimado ±10 ms (la página «plano» salió más lenta que una pieza real con 3 páginas). Una sola pasada.

| Página de prueba | 1 página, ms/fotograma | 3 páginas, ms/fotograma | 750 fotogramas con 3 páginas (calculado) |
|---|---|---|---|
| Pieza de demo existente (referencia) | 62 | 30 | 23 s |
| Titular que se desplaza | 51 | 35 | 26 s |
| Cámara: perspectiva 3D + zoom sobre una interfaz | 78 | 58 | 43 s |
| Paralaje con fondo desenfocado (`blur(14px)`) | 69 | 42 | 32 s |
| Canvas 2D, 8 submuestras dibujadas dentro de la página | 55 | 39 | 29 s |
| WebGL, fondo de sombreador a pantalla completa | 74 | 58 | 43 s |
| Clip como secuencia de JPEG en un `<img>` | 58 | 31 | 23 s |
| `<video>` con `currentTime`, WebM VP9 720p (45 fotogramas) | 106 | sin medir | - |
| `<video>` con `currentTime`, MP4 H.264 720p (45 fotogramas) | 147 | sin medir | - |

- En las siete primeras filas y en los dos `<video>`, pedir el mismo `t` tras pintar otro dio un JPEG idéntico byte a byte; en las siete primeras, también desde otra página. Es en la misma máquina y ejecución.
- `tmix` de 4 fotogramas en ffmpeg (360 de entrada, 90 de salida, 1080p): 4,6 s con él y 4,9 s sin él; el coste está en capturar las submuestras, no en mezclarlas.
- **Todo lo medido es asumible**: el peor caso duplica los ~28 s de hoy.

## Técnicas con `seek(t)`

| Técnica | Cómo | Coste | Riesgo |
|---|---|---|---|
| Cámara y zoom sobre interfaz | Un contenedor «mundo» con `translate/scale` interpolado entre encuadres nombrados (`[t, elemento]`), con [`transform`](https://developer.mozilla.org/en-US/docs/Web/CSS/transform) | Medido: +30 ms con 3D; en 2D, menos (criterio) | Captura de pantalla ampliada se ve borrosa: capturar a 2x. Choca con `check` (arriba) |
| Paralaje y 3D | [`perspective`](https://developer.mozilla.org/en-US/docs/Web/CSS/perspective) y [`transform-style`](https://developer.mozilla.org/en-US/docs/Web/CSS/transform-style); capas a distinta velocidad | Medido: 42-58 ms | Texto inclinado se lee peor; ángulos pequeños (criterio) |
| Máscaras y revelados | [`clip-path`](https://developer.mozilla.org/en-US/docs/Web/CSS/clip-path), [`mask-image`](https://developer.mozilla.org/en-US/docs/Web/CSS/mask-image) en función de `p(t)` | Sin medir; bajo (criterio) | Bajo |
| Transiciones con continuidad | Las dos escenas visibles durante la transición; un elemento compartido fuera de ambas va del rectángulo A al B (medidos con `offsetLeft/Top`, que ignoran transformaciones) | Sin medir; como la cámara (criterio) | `scenes` hoy es exclusivo: necesita solape. Las [View Transitions](https://developer.chrome.com/docs/web-platform/view-transitions) usan animaciones CSS y su documentación no habla de llevarlas a un instante: no usarlas |
| Animaciones declarativas | [`Animation.currentTime`](https://developer.mozilla.org/en-US/docs/Web/API/Animation/currentTime) permite situar una animación pausada en cualquier instante: keyframes con `element.animate()` y `seek` las coloca | Sin medir | Permitiría escribir keyframes sin romper la regla de función pura |
| Trazos y morph SVG | Trazo que se dibuja con [`stroke-dashoffset`](https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Attribute/stroke-dashoffset); morph con [flubber](https://github.com/veltman/flubber), que da una función `t -> path` | Sin medir; bajo (criterio) | Morph entre formas muy distintas queda raro (criterio) |
| Datos animados | SVG o canvas propios: barras, líneas que se trazan, contadores (`count` ya existe) | Sin medir; bajo (criterio) | Datos solo de la ficha de la pieza |
| Canvas 2D (partículas, fondos) | Posición calculada solo de `t` e índice; azar con semilla fija | Medido: 39 ms | Nada de estado acumulado entre fotogramas |
| WebGL / sombreadores | Un triángulo y un uniforme `t`; `preserveDrawingBuffer` | Medido: 58 ms sin GPU | Sin GPU, un sombreador pesado se dispara; otra máquina o versión puede dar otros píxeles (sin comprobar) |
| Desenfoque de movimiento | a) N capturas por fotograma y `tmix` ([filtros de ffmpeg](https://ffmpeg.org/ffmpeg-filters.html#tmix)); b) dentro de canvas, sumando N instantes | a) capturas x N: con 4, ~90 s por 750 fotogramas (calculado); b) casi gratis, medido 39 ms | a) con 4 se ven fantasmas en movimientos rápidos (criterio): solo en los tramos que lo pidan |
| Clips de vídeo dentro | Extraer antes con ffmpeg a JPEG y cambiar `src` + [`decode()`](https://developer.mozilla.org/en-US/docs/Web/API/HTMLImageElement/decode) en `seek` | Medido: 31 ms, como hoy | Ocupa disco en `video/work/`. `<video>` es 3-5 veces más lento (tabla); además Playwright avisa de que su [Chromium no trae todos los códecs](https://playwright.dev/docs/browsers) |
| Terminal desde grabación real | Leer [asciicast v2](https://docs.asciinema.org/manual/asciicast/v2/) (una línea JSON por evento con su segundo) y aplicar la salida hasta `t` en un emulador ([xterm.js](https://github.com/xtermjs/xterm.js), MIT) | Sin medir. Reproducir desde cero en cada fotograma, o guardar antes una instantánea de pantalla por evento (criterio: lo segundo) | xterm escribe en asíncrono. [asciinema](https://github.com/asciinema/asciinema) no está instalado en esta máquina; la grabación puede llevar rutas o datos privados: revisarla |

## Bibliotecas

Versión y tamaño: `npm view` el 2026-12-22 (tamaño del paquete **descomprimido**, no lo que se cargaría en la página).

| Biblioteca | Licencia (fuente) | Ir a un tiempo exacto | Versión, tamaño | ¿Compensa? (criterio) |
|---|---|---|---|---|
| GSAP | [Licencia propia gratuita](https://gsap.com/community/standard-license/) (vigente desde 2025-04-30): uso comercial incluido; prohíbe usarla en herramientas que dejen crear animaciones visuales sin código. No es software libre | Sí, [`timeline.seek()`](https://gsap.com/docs/v3/GSAP/Timeline/seek()) | 3.15.1, 6,3 MB | No. La restricción puede tocar a una aplicación futura que genere vídeos sin código |
| anime.js | [MIT](https://github.com/juliangarnier/anime/blob/master/LICENSE.md) | Sí, [`seek()`](https://animejs.com/documentation/timeline/timeline-methods/seek) | 5.1.0, 2,5 MB | La mejor si `kit.js` se queda corto en secuencias y muelles. Aún no |
| Motion Canvas | [MIT](https://github.com/motion-canvas/motion-canvas/blob/main/LICENSE) | Modelo propio; la [documentación de render](https://motioncanvas.io/docs/rendering/) solo describe el botón del editor, no uno sin interfaz | core 3.17.2, 0,9 MB + 2d 1,7 MB | No: sustituye al motor entero |
| Remotion | [Licencia propia](https://github.com/remotion-dev/remotion/blob/main/LICENSE.md): gratis para particulares y organizaciones de hasta 3 empleados; el resto, licencia de empresa. La [FAQ](https://www.remotion.dev/docs/license/faq) suma las plantillas de ambas partes si el cliente opera el proyecto | Sí, por fotograma (sin probar) | 4.0.551, 2,3 MB (solo el núcleo) | No: exige React, cambia el motor y la licencia condiciona a quien use la skill |
| Three.js | [MIT](https://github.com/mrdoob/three.js/blob/dev/LICENSE) | Sí: se pinta la escena que se calcule con `t` (criterio; sin probar) | 0.188.0, 19 MB | Solo para 3D de verdad (objetos, luces). Para inclinar pantallas basta CSS |
| flubber | [MIT](https://github.com/veltman/flubber/blob/master/LICENSE) | Sí, [función de `t`](https://github.com/veltman/flubber#readme) | 0.4.2, 88 KB | Solo si una pieza pide morph |
| xterm.js | [MIT](https://github.com/xtermjs/xterm.js/blob/master/LICENSE) | No por sí sola: se le alimenta hasta `t` | headless 6.0.0, 2,0 MB | Sí, para el tipo demo con grabación real |

**(criterio)** Ampliar `kit.js`. Sin red al renderizar, cualquier biblioteca hay que copiarla al repo con su licencia; lo que falta (cámara, transición, revelado) son unas decenas de líneas cada cosa.

## Imagen y vídeo generados en local: qué necesita el motor

Qué modelo usar queda fuera. Para aprovechar el material el motor necesita:

- **Capas y recortes:** PNG o WebP con transparencia, un archivo por plano (fondo, sujeto, delante), más el fondo rellenado detrás del sujeto; sin eso el paralaje enseña el hueco.
- **Profundidad:** un mapa en gris del mismo tamaño que la imagen (lo producen modelos como [Depth Anything V2](https://github.com/DepthAnything/Depth-Anything-V2), cuya licencia cambia según el tamaño) y un sombreador WebGL que desplace píxeles según él. Sin probar.
- **Resolución:** al menos 1,3x el encuadre para poder acercar la cámara (criterio).
- **Clips:** convertirlos a secuencia de imágenes antes de pintar (fila de clips); un `seek` que devuelva la promesa de `decode()`, y `await` en `check`.
- **Registro:** archivo, orden de generación y semilla en la ficha de la pieza; el archivo se guarda, no se regenera al renderizar (criterio).

## Qué añadir primero

Ordenado por efecto visual frente a trabajo. Todo este apartado es **(criterio)**; los costes de render vienen de la tabla.

1. **`kit.camera(t, mundo, encuadres)`**: acercar, recorrer y volver sobre una interfaz, con paradas para leer. Efecto muy alto, trabajo bajo. Con ello, capturas a 2x.
2. **Transiciones con solape y elemento compartido** (`kit.move(de, a)`, `scenes` con solape, barridos con `clip-path`). Efecto muy alto, trabajo medio. Es lo que más quita el «pase de diapositiva».
3. **Entradas variadas y escalonadas** (`stagger`, muelle, revelado por máscara) en lugar del único `show`. Efecto alto, trabajo muy bajo.
4. **Fondo vivo y paralaje** (capas lentas, degradado o partículas en canvas 2D). Efecto medio-alto, trabajo bajo. WebGL, más tarde.
5. **Clips como secuencia de imágenes** (`kit.clip`, extracción en `video.mjs`, `await` en `check`). Efecto muy alto en demo y con material generado, trabajo medio.
6. **Terminal desde `.cast`**. Efecto alto en demos de línea de órdenes, trabajo medio-alto.
7. **Datos y trazos SVG** (barras, líneas que se dibujan). Efecto medio, trabajo bajo.
8. **Desenfoque de movimiento** por tramos y **profundidad en WebGL**. Efecto fino, trabajo medio; al final.

Además, cambiar con ello `FORMAT.md` («Motion explains… Everything else stays still» y «a scene every 4 to 6 s») y `TYPES.md` con el movimiento propio de cada tipo: sin eso, las piezas nuevas saldrán igual de quietas aunque el kit sepa moverse.

## No comprobado

- El efecto visual de cada técnica: las páginas de prueba miden tiempo y repetibilidad, nadie las ha mirado.
- Repetibilidad entre máquinas, versiones de Chromium o con GPU.
- Three.js, xterm.js, flubber, anime.js, mapas de profundidad y `element.animate()`: no instalados ni probados.
- Render completo con ffmpeg de las páginas de prueba (los segundos de la tabla son solo captura, calculados).
- Nitidez del texto al escalar capas en Chromium.
