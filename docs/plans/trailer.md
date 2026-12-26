# Plan: tráiler (GVV-32)

> **Estado:** diseño del 2026-12-26, con las respuestas de la persona a Q-60 a Q-64. Los nombres y las reglas de aquí son el contrato: el código,
> las pruebas y `FORMAT.md` lo siguen.

**Para qué.** Que una pieza pueda tener aire de cine: profundidad, ambiente, cortes a ritmo y partida grabada. Lo estrena una muestra interna con el
faro; el primer vídeo real es «Grito mi nombre», de Tarkor (GVV-33). `kit.camera` y `kit.wipe` ya existen y no cambian.

## Lo decidido

| Q | Decisión |
|---|---|
| Q-60 | El vídeo grabado entra en esta tarea, y una espera recortada se avisa en pantalla |
| Q-61 | Con voz, manda la voz: la música se ajusta y solo los golpes importantes caen en su pulso. Sin voz, manda la música |
| Q-62 | Aquí se hace el ambiente sin forma propia (polvo, niebla, lluvia, chispas, luz). Lo que es un dibujo se pide por capas |
| Q-63 | Cortes secos a ritmo y un empujón corto de cámara en los golpes. Ni sacudidas ni destellos |
| Q-64 | Muestra interna de 15-20 s con el faro de noche: capas y música, pedidas a sus repos |

## Dónde vive

`.claude/skills/gw-media-video/scripts/trailer.js`, que el motor inyecta después de `diagram.js` y suma sus funciones a `window.kit`. Función pura
de `t`, como el resto. El pulso y los clips tocan además `sound.mjs` y `video.mjs`. Ninguna biblioteca de fuera, y sin WebGL.

## Piezas

`stops`, como en `kit.camera`: `[[from, dur, x, y, width], …]`.

| Pieza | Qué hace |
|---|---|
| `layers(t, world, stops, ease)` | La cámara, con profundidad. Mueve cada hijo de `world` según su `data-depth`: `1` es el plano del sujeto y va igual que con `camera`; mayor, más lejos y se mueve menos; menor, más cerca y se mueve más. En el encuadre entero, todo se ve como se dibujó |
| `push(t, sel, hits, { amount, dur })` | Empujón de cámara en cada segundo de `hits`: entra de golpe y vuelve suave, en una sola dirección. `amount`, 0,04 por defecto |
| `ambient(t, canvas, kind, { amount, wind, color, seed, from, to })` | Ambiente en un `<canvas>`: `dust`, `fog`, `rain` o `sparks`. Azar con semilla: el mismo `t` da siempre los mismos píxeles |
| `light(t, sel, stops)` | La luz de una capa, `[[from, dur, opacity], …]`: encender, apagar o teñir |
| `clip(t, img, name, from, { hold })` | Enseña en un `<img>` el fotograma que toca de un vídeo grabado. Antes de `from`, nada; al acabar, nada, o el último fotograma con `hold: true` |

**La cuenta de `layers`:** con `D = width / ancho del cuadro` y `X`, lo que se aparta el centro del encuadre del centro del cuadro, un punto a
distancia `q` del centro, en una capa de profundidad `d`, se ve a `(q·d − X) / (D + d − 1)` del centro. Con `d = 1` es `kit.camera`; con una `d` muy
grande, el cielo no se mueve.

**Cómo se monta** (lo contrario es un error que dice qué poner; está en `TRAILER.md`, en la skill):

- `layers`: el mundo es HTML y no es `static`. Cada hijo directo es una capa HTML o `<svg>`, `position: absolute`, con `data-depth` y sin
  `scale`, `translate` ni `rotate` propios. `layers` escribe su `transform` encima
  del que tuviera, sin avisar: uno propio va en un elemento de dentro. Nada de 3D. Se llama después de lo que mueva la escena o los dibujos. Con `kit.show`
  en la escena, `y: 0`, o se ve el borde.
- `push`: sobre el mundo o un envoltorio HTML `position: absolute`, dentro de escenas absolutas; nunca sobre una capa, y sin `scale` ni `translate`
  propios. Una vez por elemento, y después de `camera` o `show`. `dur`, 0,4 s; `hits` vacío es un error. El límite de 1,25 no cuenta el empujón.

**`ambient`: qué admite** (lo demás es un error que dice qué poner; está en `TRAILER.md`, en la skill):

- Un `<canvas>` por ambiente, encima de la escena y con ancho y alto en CSS (`inset: 0` no estira un lienzo); la función le da los píxeles de su caja,
  antes de cualquier `transform`. Si la caja depende de esos píxeles, error.
  Tamaños y velocidades van con el alto del lienzo.
- `amount`, de 0 a 1 (0,5 por defecto). `wind`, de -1 (izquierda) a 1 (derecha); 0 es aire quieto. `color`, cualquier color de CSS; cada clase trae el suyo.
  `seed`, un número. `wind` y `seed` son fijos en la escena: de ellos y de `t` sale dónde está cada cosa, y cambiarlos a mitad la hace saltar.
- Fuera de `from` y `to` no se pinta nada. Entra y sale en 0,5 s; con `from: 0` no entra, ya está. En una escena que empieza por corte se deja
  `from: 0`, o el ambiente aparece después del corte.
- **Con `kit.scenes`, antes o después da igual.** Llamada antes, no puede saber si `scenes` va a enseñar el lienzo en ese mismo fotograma. Por eso uno
  escondido por `scenes` se mide y se pinta como si se viera, y cuesta lo mismo que a la vista. Uno escondido por una hoja de estilo se salta.

**`light`:** anda como `camera`. La primera parada es el valor de salida, se mantiene hasta la segunda, y su `dur` no cuenta. Las demás van en orden y sin
solaparse. Escribe `opacity`, igual que `kit.show`: sobre el mismo elemento, una de las dos va en un envoltorio.

### El pulso: `"pulse"` en `video/sound.json`

```json
"pulse": { "bpm": 100, "first": 0, "hits": ["enciende", "cerca", "final"] }
```

`hits` son marcas de `cuts.js` que caen en un pulso. `brief` las pone en la petición de música. Los demás cortes van libres: con voz, donde diga la voz.
El tempo, el primer pulso y los segundos de los golpes entran en la huella de las marcas: con otro pulso, la música ya no vale. Sin `pulse`, la huella no
cambia.

### Los clips: `video/clips.json`

```json
{ "tirada": { "file": "clips/toma-6.mp4", "sha256": "…", "parts": [[12, 15.5], [40, 44]], "width": 2560 } }
```

- El motor saca los fotogramas con ffmpeg a `video/work/clips/<nombre>/`, a 30 por segundo, y los guarda mientras no cambien el archivo ni los tramos.
- Los originales van en `video/clips/`, fuera de git; en git queda la huella. Sin sonido: el de la pieza lo pone `sound.json`.
- `file` va desde `video/` y no puede salir de ahí, tampoco por un enlace. `parts`, en segundos del archivo, en orden y sin solaparse. `width` es optativo:
  sin él, el del archivo; mayor, error. Pedir solo los píxeles que se van a ver abarata `check` y `render`. El vídeo HDR se rechaza: hay que convertirlo antes.
  Un archivo sin duración escrita (una grabación cortada o por tubería) también: se rehace con `ffmpeg -c copy`. Ningún clip se llama `__proto__`.
- Cada fotograma es el del segundo pedido, contado desde el inicio del archivo. Si ffmpeg no sabe saltar a él (`.ts`, `.m2ts`, MP4 fragmentado), se lee el archivo
  desde el principio: tarda más en sacarse, solo la primera vez.
- Los fotogramas se sacan en una carpeta aparte que se renombra al acabar: una sesión cortada nunca deja un clip a medias que pase por bueno.
  De dos ejecuciones a la vez, la segunda en acabar usa lo que sacó la primera.
- **`clip`: cómo se llama.** Sobre un `<img>`, y antes de `layers`, que mide la imagen. Escribe `src` y `visibility`: mientras no toca verlo está escondido, con
  su primer o su último fotograma puesto, para que su caja no cambie. `from` admite el redondeo al milésimo. Lo que se escribe encima lleva `data-over`, como sobre cualquier imagen.
- El `seek` de la pieza sigue siendo síncrono: el motor espera lo que esté cargando y repite ese segundo antes de mirar o capturar. Vale también
  para cualquier `<img>` que cambie de archivo dentro de `seek`, y las reglas 1 y 2 se juzgan con cada imagen y su caja en su sitio. Un `seek`
  que pide archivos distintos cada vez para el mismo segundo es un error.

## Reglas que hace cumplir

El error nombra la función o la marca, y la causa.

1. **Sin huecos.** Una capa con `data-fill` tiene que tapar el cuadro en todo momento: si la cámara enseña su borde, error, con el segundo.
   También si es una toma que no ha empezado o ya acabó, y ninguna otra capa `data-fill` de su mundo está a la vista.
2. **Sin dibujos borrosos.** Una imagen de `layers` ampliada a más de 1,25 veces sus píxeles es un error, salvo `data-soft`.
3. **La cámara no atraviesa una capa:** si `D + d − 1` llega a 0,1 o menos, error.
4. **Sin sacudidas ni destellos.** `push` no pasa de 0,08, dura 0,2 s o más y no se solapa con el siguiente. Cada cambio de `light` dura 0,35 s o más.
5. **Un golpe cae en su pulso**, con un fotograma de margen. Si no, `check` falla y dice el pulso más cercano.
6. **La música lleva ese pulso.** `check` mide los ataques de `music.wav` en cada golpe y **avisa**, sin fallar, si no encuentra ninguno a 0,08 s: en una
   música suave la medida puede equivocarse, y decide el oído.
7. **Una espera recortada se dice.** Un clip con más de un tramo necesita en pantalla, mientras se ve el salto, un texto con `data-trimmed="<nombre>"`:
   en el fotograma de antes y en el de después. `data-read`, obligatorio, exige que dé tiempo a leerlo. Un salto que no se ve no pide nada; cada vez que se ve, sí.
   Se juzga lo que hay en cada `<img>` en los fotogramas del vídeo, sea cual sea el `t` o el `from` con que se llamó a `clip`. Verse es estar colocado, visible,
   sin transparencia, dentro del cuadro, sin recortar y sin nada opaco encima, y vale para la imagen y para el aviso. No son saltos un hueco entre
   tramos menor que un fotograma ni volver atrás para repetir la toma.
8. **Un clip es el que se dijo:** si el archivo falta, no casa con su huella, o un tramo se sale de él, error antes de dibujar.
9. Lo de siempre: un selector que no encuentra nada, `NaN` o una duración negativa es un error.

Lo que se lee va fuera de la capa que se mueve o se empuja, como hasta ahora.

## Pasos

Cada uno, un encargo a un subagente con su commit; la sesión principal revisa el diff.

1. `layers`, `push` y sus reglas (1 a 4).
2. `ambient` y `light`.
3. El pulso: `sound.json`, `brief` y `check` (5 y 6).
4. Los clips: extracción, espera en `check`, `stills` y `render`, y sus reglas (7 y 8). Probado también con una toma real de Tarkor, sin guardarla en git.
5. `FORMAT.md` y `TYPES.md`: cuándo se usa cada pieza, y que los cortes secos y el empujón son solo del tráiler.
6. La muestra, con las capas y la música ya entregadas.

## La muestra: 18 s, a 100 pulsos por minuto

Interna y sin voz. Un pulso, 0,6 s; cada marca cae en uno. Pedidos el 2026-12-26: el dibujo en cuatro capas, `P-s2q7pr`; la música, `P-a3dayv`.
Esa petición lleva la huella sin pulso (`f9073867`): al recibirla se comprueban el tempo, el primer pulso y los golpes, y `musicMarks` se escribe con la nueva.

| Segundo | Marca | Se ve | Suena |
|---|---|---|---|
| 0 | `noche` | Mar oscuro y niebla. La cámara avanza despacio hacia un faro apagado | Muy poco, tensión |
| 4,8 | `enciende` | Se enciende la luz; empujón de cámara | Primer golpe |
| 7,2 | `cerca` | Corte seco: las rocas de cerca, con lluvia | Entra el ritmo |
| 9,6 | `linterna` | Corte: la linterna, muy de cerca | Golpe |
| 10,8 | `mar` | Corte: el mar, con el haz pasando por encima | Golpe |
| 12 | `chispas` | Corte: el faro desde abajo, con chispas | Golpe, lo más alto |
| 13,2 | `oscuro` | Se apaga todo, sin destello | Silencio declarado hasta 14,4 |
| 14,4 | `final` | El plano entero, con el haz, y el nombre «Galivelop» | Golpe final, y cola |
| 18 | | Fin | |

## Hecho cuando

- Cada función y cada regla tiene su prueba, también con los fotogramas pedidos en desorden y en páginas distintas.
- `TRAILER.md`, enlazada desde `FORMAT.md`, las explica con un ejemplo corto.
- La persona ha visto la muestra, con su música, y le ha puesto nota.

Fuera: desenfoque de movimiento, mapas de profundidad, 3D, sonido de los clips y el aviso general de destellos (GVV-7).
