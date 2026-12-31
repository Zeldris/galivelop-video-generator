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
nuevo. La voz queda fija; la caída y el grito los fijan su clip y su grabación, que faltan. La apertura dura **36,6 s**, lo mismo que las
escenas 3 y 4 que sustituye: la escena 5 sigue empezando en el segundo 60,6 del vídeo y de la música, y nada se mueve detrás. El 0 es el segundo 24.

| Segundo | Qué pasa |
|---|---|
| 0 | Tormenta sola |
| 1,5 a 5,3 | Párrafo 1; «los Maktor», de 4,5 a 5,1: ahí afloja la tormenta |
| 6,2 | Empieza el fundido al niño |
| 7,0 a 13,7 | Párrafo 2: «…arrasaron mi clan» acaba en 9,8; «Los Serhu nos traicionaron», de 10,6 a 12,0; «se quedaron mirando», de 12,6 a 13,5 |
| 13,8 a 15,6 | Cae de rodillas: hasta 1,8 s (lo fija el clip) |
| 16,0 a 18,4 | Grito: hasta 2,4 s (lo fija su grabación); eco hasta el 21 |
| 20,8 | Empieza el fundido a Gorhorn hoy |
| 21,5 a 28,1 | Párrafo 3, «Han pasado diez años» |
| 29,0 a 35,1 | Párrafo 4 |
| 36,6 | Empieza la escena 5 |

El párrafo 2 nuevo dura 1 s menos que el anterior: ese segundo va a la caída y al grito, no a adelantar lo de detrás. Si el grito o la caída salen
más largos, se comen el eco, no la voz; solo si no caben se alarga la apertura, y se avisa a la música.

## Montaje (2026-12-31)

`content/proyectos/tarkor/2026-12-29/01-grito-mi-nombre/` (solo en este equipo), v2: los tiempos de arriba, la voz definitiva y las imágenes fijas.
Provisionales: la tormenta (polvo y niebla del motor), el niño quieto y la música, que es la de la apertura anterior. No se enseña.

- **Clips:** cada uno a `video/clips/` y a `video/clips.json`, con su huella; en `index.html`, un `kit.clip` por clip en los segundos de
  `video/cuts.js` (`hondonada`, `nino`, `cae` y `grito`), en lugar de los dibujos y de los dos `ambient` de la tormenta.
- **Grito:** con su eco, lo entrega la música (`P-hfva98`). Si va en la voz, se añade a `montar-voz.sh` y a `voices.json`.
- **El silencio de 8 s** entre los párrafos 2 y 3 pasa del tope de 2 s del motor: está declarado en `voices.json` (`maxGap`, con su porqué).

## La escena 10 (2026-12-31)

El guion pedía la Hondonada «con la misma luz que en la 3», y la 3 es ahora una tormenta. En la 10 sale **en calma**: el mismo encuadre y las
mismas cuatro capas, vacía, con el polvo posándose y la luz del claro que se abre en «los Maktor». El viento baja hasta oírse solo en «ese nombre
solo se lo devolvía el viento». Así la 10 cierra lo que abre la tormenta.
