# «La voz que se comía los finales» (en montaje)

Tarea GVV-43, petición `P-fvh06d`. 41,3 s, 1920×1080, español; el vertical y el orden de publicación, al final. **No es una entrega.**
El guion y los tiempos por escena, en `plan.json`; las reglas del Método respondidas, en `metodo.json`.

## Estado

| Escena | Tramo (s) | Cómo está |
|---|---|---|
| 1 | 0–5,94 | montada |
| 2 | 5,94–13,56 | montada: «Grabación · antes», la segunda frase (6,24–8,62) cortada a pico en «conexió—», un segundo de nada (8,62–9,62) y la línea 2 sobre el hueco |
| 3 | 13,56–20,61 | montada: las 24 lecturas de antes, «5 de 24» |
| 4 | 20,61–29,93 | montada: las 24 de ahora, «17 de 24» |
| 5 | 29,93–33,62 | montada: «Grabación · ahora», mismo encuadre y escala (30,23–32,62); acaba entera y baja al agua |
| 6 | 33,62–41,3 | montada, con el sitio de la boya libre |

Falta además el mar definitivo y la boya (`P-vshj44`), y la música, los efectos y el ambiente de mar (`P-684xy2`). La persona aprobó el vídeo entero y la miniatura el 1-01 (Q-99, Q-100). Mientras, el cartel de arriba
a la derecha dice qué es provisional.

## Cómo se hace

- `python3 video/datos.py` mide los audios y escribe `cuts.js`, `datos.js`, `voice.wav`, `voices.json` y `sound.json`. No se editan a mano.
- `video/montaje.js` dibuja las escenas y lleva los subtítulos (`SUBS`). Todo se calcula por segundo: ninguna animación depende de la anterior.
- Las grabaciones de las escenas 2 y 5 son `pruebas/antes-solo-segunda.wav` y `pruebas/ahora-solo-segunda.wav` (1-01), sin tocar. Las dos duran casi
  lo mismo (2,38 y 2,39 s): la diferencia está en cómo acaban. El segundo de cada palabra va en `DICE` (`video/grabaciones.js`, que cargan el vídeo y la miniatura), leído del espectrograma.
- Las formas de onda salen de los audios reales; no son decorativas. Corte, clic y tono se marcan donde los midió el filtro (`video/criba.txt`).
- La prueba de la onda que aprobó la persona el 2026-12-31, en `pruebas/onda-aprobada.html`.
- Los audios no se suben al repo, que es público (`.gitignore` de la carpeta).

## Verified facts

| En pantalla o en la voz | Fuente |
|---|---|
| «Funciona en Linux y no necesita conexió—» y «…conexión.» | las dos grabaciones de `pruebas/`, la segunda frase de la pareja real de galivelop-voice-generator |
| «5 de 24» y «17 de 24» | las 48 lecturas vueltas a pasar por el filtro el 2027-01-01: `video/criba.txt`. Cortes, tono y clics, de ahí; la nota de calidad de las semillas 7 y 11 está aparte (`parejas/verif/` de voice), así que contar líneas del archivo no da el total: lo cuenta y lo exige `datos.py`. Falta DNSMOS en todas. Los mismos números que dio galivelop-voice-generator |
| Las siete que fallan ahora lo hacen por clics | la misma criba |

## Miniatura (1-01)

`media/miniatura.jpg`, sacada de `video/miniatura.html` con `node scripts/miniatura.mjs es=<pieza>`; sin fallos ni avisos. Es la elegida,
con la palabra que suena ahora («conexió—» y «conexión.») y las ondas de esa palabra en cada grabación. La bajada al agua es un remate
dibujado, como en el vídeo. Lector nuevo, a tamaño de móvil: 4 de 5 sin el título y 5 con él; el mar y la palabra «conexión» le hicieron
dudar un momento. Aprobada (Q-100).
