# Plan: sonido y montaje (GVV-15, GVV-5 y la parte de volumen de GVV-7)

> **Estado: en marcha (2026-12-23).** Corregido con `docs/research/sonido-y-mezcla.md`, que tiene la receta de ffmpeg y sus medidas.
> Música bajo la voz: 18 LU, elegido de oído por la persona frente a 12 (Q-9); cambiable por pieza. El guion de Tarkor va con prioridad baja.

Este repo monta y diseña el vídeo entero. Los generadores entregan pistas; aquí se decide qué suena, cuándo y a qué volumen.

## Qué falla hoy

- El motor solo admite la partitura por código: la música de fuera se pega a mano y cada `render` la borra.
- Nada comprueba que la música cubra el vídeo: la prueba de 70,4 s lleva una pista de 35 s y `check` da OK.
- El volumen final es −16 LUFS y la guía pide −14.
- `loudnorm` en una pasada cambia el volumen sobre la marcha y la música «respira».
- `sidechaincompress`, que baja la música bajo la voz, no es determinista: corta el final en un punto que cambia de una vez a otra.
- La música llega a −14,2 LUFS y la voz a −22,9 (medido): sin nivelarlas antes, la mezcla no es previsible.

## Guion de sonido de las escenas 5 a 7, sin voz (70,4 s)

Lento y limpio: el mismo vals (92 BPM, arpegio y caja de música), sin batería, golpes ni efectos.

| Segundo | Imagen | Música |
|---|---|---|
| 0 | La idea de la balanza | El motivo, sencillo y equilibrado: una frase y su espejo |
| 9,9 | Entran las tres balanzas, torcidas | El motivo sigue, con una nota ligeramente fuera de sitio por balanza (9,9, 15,8 y 18,7) |
| 21,2 | Las tres juntas, con su mancha | Se recoge; queda en el aire, sin resolver |
| 28,2 | Se reescribe el pedido | Vuelve limpio y recto |
| 37,8 | Sale la moneda | Se va quedando solo el arpegio |
| 42,4 | «detrás.» | Se calla; la última nota se apaga sola |
| 44,8 | ¿De dónde salió la moneda? | Arpegio suelto, muy poco |
| 58,8 | Pausa | Silencio |
| 59,9 | La cita | Caja de música sola, suave |
| 63,6 | «no lo había hecho mal» | El motivo entero, resuelto |
| 67 a 70,4 | «nos había hecho caso» | Cierra y deja cola hasta el final |

Los silencios de 42,4 a 44,8 y de 58,8 a 59,9 son a propósito y se declaran.

## Volúmenes

| Qué | Valor | De dónde sale |
|---|---|---|
| Vídeo terminado | −14 LUFS ±1; pico −1 dBTP o menos, medido en el MP4 | Guía y mediciones de terceros; YouTube no publica cifra |
| Audio | AAC-LC, 48 kHz, estéreo, 384 kbps | Ayuda de YouTube; el motor usa 192 |
| Música bajo la voz | 18 LU por debajo, por defecto | Guía. Un estudio (JAES 2019) recomienda al menos 10; los 20 dB de WCAG 1.4.7 son para solo audio |
| Música en las pausas | Sube solo si la pausa pasa de 1,5 s | Para que no suba y baje entre frases |
| Bajada | Empieza 0,3 s antes de la voz | Propuesta nuestra, a juzgar de oído |

El volumen de la música se calcula de los tramos con voz, conocidos de antemano, no con un compresor que reacciona tarde. Mismas
entradas, misma mezcla: ganancia fija medida antes y limitador, sin `loudnorm` ni `sidechaincompress`.

## Pasos

1. **`video/sound.json`:** el guion de sonido, por nombre de marca de `cuts.js`, no por segundos; si cambia un corte, se mueve solo.
2. **`video.mjs brief <pieza>`:** escribe de ahí la petición para el generador de música: duración, marcas en segundos, silencios y carácter.
3. **`video/music.wav`:** el motor admite música de fuera; la partitura por código solo sirve a las piezas ya hechas (D-7).
4. **`video.mjs mix <pieza>`:** nivela, mezcla y pone el sonido sin volver a dibujar la imagen. `render` hace lo mismo al terminar.
5. **`check` falla si:** la música no cubre el vídeo, hay un silencio sin declarar, la música se hizo con otras marcas, la voz se
   sale del vídeo, la música se acerca de más a la voz, el volumen final no cumple o el audio no dura lo que el vídeo.
6. Una prueba por regla, que falle sin su arreglo.

**Lo que ningún script dirá:** si la música es bonita o encaja con la emoción. Eso lo juzga la persona, de oído.
