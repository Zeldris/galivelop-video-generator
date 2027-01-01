# Tarkor: apertura nueva (GVV-33, `P-d71x96`)

Guion de la persona, con su sí el 2026-12-30 (párrafo 2, cambiado ese mismo día: Q-75). Sustituye a las escenas 3 y 4 anteriores.

> Me llamo Gorhorn. Quizá soy el último de los Maktor.
>
> Tenía diez años cuando los Goirntes arrasaron mi clan. Los Serhu nos traicionaron: se quedaron mirando.
>
> Han pasado diez años. Me quedan un hacha rota y un tótem, lo único que pude rescatar de las ruinas.
>
> Voy a recuperar el honor que nos arrebataron. Y el nombre de los Maktor volverá a resonar por todo Berig.

| Imagen | Qué se ve | Qué se oye |
|---|---|---|
| Hondonada | tormenta de arena que casi no la deja ver; afloja un instante en «los Maktor» | primer párrafo y viento |
| Niño, de espaldas | de pie ante el fuego; al acabar la frase cae de rodillas | segundo párrafo |
| Niño, de rodillas | mira al cielo y grita, siempre de espaldas | sin voz: el grito y su eco |
| Gorhorn hoy | la escena ya animada | desde «Han pasado diez años» |

- Si se anima una imagen, se animan todas.
- No se enseña hasta que la caída y el grito se vean bien.
- Comprobado con la historia del juego (2026-12-30, `World-Maker-Fantasy/docs/rpgtarkor/lore-mundo/`): a los Maktor los aniquila una incursión
  de los Goirntes y los Serhu, que mandaban sobre ellos, miran sin intervenir (`clanes-orcos.md`, «El segundo golpe»). La Concordia se forma hacia
  4.005-4.008, después de la matanza (4.000), aunque `cronologia.md:52` ya la nombra entonces. Edades, Berig y el honor, bien. El tótem lo talló él con
  el trozo que rescató: licencia menor, se deja. Por eso cambió el párrafo 2 (Q-75).

## Tiempos (2026-12-31)

Medidos sobre las cuatro grabaciones elegidas, enteras y sin cortes (3,76, 6,67, 6,62 y 6,08 s; `P-r2m3vz`, sumas comprobadas), con el párrafo 2
nuevo. La voz queda fija; el grito dura 1,45 s (entregado el 1-01) y la caída la fija su clip, que falta. La apertura dura **40,6 s**: 4 más que
las escenas 3 y 4 que sustituye, por la Hondonada limpia que la persona aprobó en galivelop-anime-generator (31-12). La escena 5 empieza en el 64,6 y todo lo de
detrás se corre 4,0 s. El 0 es el segundo 24.

| Segundo | Qué pasa |
|---|---|
| 0 | Tormenta sola |
| 1,5 a 5,3 | Párrafo 1; «los Maktor», de 4,5 a 5,1: la Hondonada ya asoma |
| 5,2 a 8,2 | Hondonada limpia, sin voz, con el viento; después vuelve la arena |
| 10,2 | Empieza el fundido al niño |
| 11,0 a 17,7 | Párrafo 2: «…arrasaron mi clan» acaba en 13,8; «Los Serhu nos traicionaron», de 14,6 a 16,0; «se quedaron mirando», de 16,6 a 17,5 |
| 17,8 a 19,6 | Cae de rodillas: hasta 1,8 s (lo fija el clip) |
| 20,0 a 21,45 | Grito, de orco adulto: la persona lo eligió de oído en voz (1-01), también para el niño; eco hasta el 25 |
| 24,8 | Empieza el fundido a Gorhorn hoy |
| 25,5 a 32,1 | Párrafo 3, «Han pasado diez años» |
| 33,0 a 39,1 | Párrafo 4 |
| 40,6 | Empieza la escena 5 |

El párrafo 2 nuevo dura 1 s menos que el anterior: ese segundo va a la caída y al grito, no a adelantar lo de detrás. Si el grito o la caída salen
más largos, se comen el eco, no la voz; solo si no caben se alarga la apertura, y se avisa a la música.

## Montaje (2026-12-31)

`content/proyectos/tarkor/2026-12-29/01-grito-mi-nombre/` (solo en este equipo), v2: los tiempos de arriba, la voz definitiva y las imágenes fijas.
Provisionales: la tormenta (polvo y niebla del motor), el niño quieto y la música, que es la de la apertura anterior. No se enseña.

- **Desde el 31-12 se trabaja en la pieza entera** (`2026-12-31/01-grito-mi-nombre-entero/`), con los tiempos nuevos; esta v2 conserva los de antes.
- **Clips:** cada uno a `video/clips/` y a `video/clips.json`, con su huella; en `index.html`, un `kit.clip` por clip en los segundos de
  `video/cuts.js` (`hondonada`, `nino`, `cae` y `grito`), en lugar de los dibujos y de los dos `ambient` de la tormenta.
- **Tormenta, montada el 1-01** en la pieza entera: clip aprobado de gvag (`P-ty62py`), 12 s; el segundo 0 del plano es el 0,5 del clip.
- **Grito:** limpio en `~/.local/share/galivelop-voice/proyectos/tarkor/entrega-2027-01-01-grito/` (`P-r2m3vz`, cerrada). No se añade a la
  voz: vuelve con su eco dentro de la música (`P-hfva98`), para que no suene dos veces.
- **El silencio de 8 s** entre los párrafos 2 y 3 pasa del tope de 2 s del motor: está declarado en `voices.json` (`maxGap`, con su porqué).

## La escena 10 (2026-12-31)

El guion pedía la Hondonada «con la misma luz que en la 3», y la 3 es ahora una tormenta. En la 10 sale **en calma**: el mismo encuadre y las
mismas cuatro capas, vacía, con el polvo posándose y la luz del claro que se abre en «los Maktor». El viento baja hasta oírse solo en «ese nombre
solo se lo devolvía el viento». Así la 10 cierra lo que abre la tormenta.
