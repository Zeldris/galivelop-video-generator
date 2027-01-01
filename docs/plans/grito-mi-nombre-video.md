# Tarkor, «Grito mi nombre»: el vídeo entero en español (GVV-33, `P-d71x96`)

Tiempos cerrados el 2026-12-31 con las 13 grabaciones definitivas, enteras. Dura **176,0 s (2:56)**, sin contar la cartela: el 31-12 la persona
aprobó en galivelop-anime-generator una Hondonada más larga (3 s limpia, sin tormenta), y todo lo que va tras el primer párrafo se corrió 4,0 s. La apertura (escenas 3
y 4) tiene su plan: [`grito-mi-nombre-apertura.md`](grito-mi-nombre-apertura.md). Sale el 14 de enero.

Datos: `video/tiempos.json` de la pieza (escenas, grabaciones y cada frase). Pista: `video/montar-voz-entera.sh` hace `video/voice.wav`
(48 kHz, 176,0 s, cada grabación a -24 LUFS). La pieza, solo en este equipo: `content/proyectos/tarkor/2026-12-31/01-grito-mi-nombre-entero/`; la de 172 s se
guarda en `video/tiempos-172.json`.

## Tiempos

Segundos del vídeo. «Archivo» es dónde se coloca la grabación; «Se oye», la voz, sin el silencio que trae en los bordes.

| # | Escena | Archivo | Se oye | Aire hasta la voz siguiente |
|---|---|---|---|---|
| 1 | 0 a 8,0 | 1,6 a 7,2 | 2,85 a 6,97 | 2,0 |
| 2 | 8,0 a 24 | 8,2 a 18,36 | 9,0 a 18,06 | 7,5: silencio, y 1,5 de tormenta |
| 3 | 24 a 48,8 | 25,5 a 29,26 y 35,0 a 41,67 | 25,54 a 29,14 y 35,04 a 41,54 | 8,0: caída, grito y eco |
| 4 | 48,8 a 64,6 | 49,5 a 56,12 y 57,0 a 63,08 | 49,53 a 55,99 y 57,03 a 62,98 | 3,2 |
| 5 | 64,6 a 73,8 | 65,2 a 73,36 | 66,15 a 73,25 | 1,2 |
| 6 | 73,8 a 86,9 | 74,4 a 86,59 | 74,48 a 86,51 | 3,9: 3,5 vienen dentro de la 7 |
| 7 | 86,9 a 106,0 | 86,9 a 105,58 | 90,42 a 105,44 | 1,2 |
| 8 | 106,0 a 125,9 | 106,5 a 123,73 | 106,59 a 123,65 | 2,8: grito final |
| 9 | 125,9 a 144,4 | 126,4 a 143,47 | 126,49 a 143,38 | 2,0 |
| 10 | 144,4 a 159,0 | 144,8 a 158,32 | 145,41 a 158,22 | 2,0 |
| 11 | 159,0 a 176,0 | 159,0 a 169,8 | 160,24 a 169,64 | 6,4: cola |

- **La 1 y la 2 caben en 0-24** y sobran 5,9 s tras «silencio» (18,06). El 24 no se mueve; la escena 5 empieza ahora en 64,6.
- Los huecos de más de 2 s son a propósito (guion o música) y están en `video/voices-entera.json`.
- Las frases salen de los silencios medidos, no de una transcripción: el número de tramos cuadra con el de frases en las 13.

## Lo que la música tiene que clavar

| Segundo | Qué pasa |
|---|---|
| 0 a 8,0 | Solo teclas y viento. Se escribe la frase de 3,9 a 5,7; «Actuar» se pulsa hacia 6,9 |
| 14,3, 15,3 y 16,2 | «Una vez», «Dos», «Tres»: los tres golpes, cada vez más lejos; caben tras cada palabra (14,75, 15,68 y 16,57) |
| 18,1 a 24 | Silencio tras «Y luego, silencio»; el viento puede asomar hacia el 22 |
| 24 a 64,6 | La apertura: 4 s más de Hondonada, solo viento, entre el primer párrafo y el segundo |
| 64,6 | Arranca el ritmo |
| 81,3 | Dados: acaba «eso lo deciden los dados». «Lo que menos esperabas» acaba en 86,5 |
| 86,9 a 90,4 | Música sola, dos gritos |
| 95,9 a 98,2 | Tras «los ojos encendidos», dos gritos seguidos |
| 99,3 a 102,2 | Tras «Y lo que escribimos fue»: gritan todos y **corte en seco**, antes de 102,2 |
| 102,2 a 107,8 | Silencio total: «Me siento… y descanso» (102,2 a 104,25), «Como si nada» y «Y el juego te hace caso» |
| 113,1 a 115,9 | «En cuanto echa a andar, se topa de frente con seis»: pasos cada vez más cerca, desde el 108 |
| 119,1 y 121,2 | Dados: antes de «Falla» (119,4) y antes de «y escapa» (121,6) |
| 123,7 a 125,9 | Grito final |
| 143,4 | Tras «Y puede que Gorhorn lo lamente»: un solo golpe del eco |
| 150,1 a 154,6 | La promesa (el nombre y el yugo): el motivo entero, bajo la voz; se apaga antes del 155,2 |
| 156,3 a 158,2 | «Ese nombre solo se lo devolvía el viento»: solo viento |
| 169,0 a 169,6 | «¿Qué escribes?». Después, viento y cursor, y la cola hasta el 176,0 |

## La imagen, escena por escena

Tomas en `~/Desktop/images-social/galivelop/Tarkor/2027-01/`; las del eco, en `World-Maker-Fantasy/logs/gvv9/`. Todas las tomas son de 2560×1440.

| # | Hay | Falta |
|---|---|---|
| 1 | `entrega/clip-es.mp4` (48,7 s): se escribe la frase y se pulsa | Montarla de cerca |
| 2 | el mismo clip, o el de espera recortada (13,8 s) | Montar el texto y el rótulo; qué se ve en los 5,9 s de silencio |
| 3 | Hondonada en 4 capas, niño de espaldas, fondo, suelo y niño de pie nuevos | Tormenta, montada (1-01). Clip de la caída y el grito (`P-ty62py`), sin fecha segura: espera las poses del niño |
| 4 | Gorhorn hoy en 3 capas, pelo con viento, primeros planos de cara y mano | Hacha y tótem de cerca (prometidos para el 7 de enero) |
| 5 | `partida/toma-7-8-jauria.mp4`, montada en la v2 | Nada; mejorar la pantalla sostenida |
| 6 | `partida/toma-6-tirada.mp4` (90,1 s): falla, 9 contra 15 | Montarla; la herida que cuenta el narrador no se destaca |
| 7 | `toma16/` (unos 700 fotogramas): el Aullador en pantalla y la respuesta escribiéndose entera | Montarla. El texto del turno en que aparece no se ve en los fotogramas mirados. El dibujo del Aullador es de otra herramienta: decidir si se rehace |
| 8 | `partida/toma-7-8-jauria.mp4` (200,8 s): descanso, mapa, jauría y las dos huidas | Montarla: de 200 s a 20, con el rótulo «Partida preparada…» |
| 9 | `partida/toma-9-titulos.mp4` (12,1 s): sale «Clemente». **Montada el 1-01** con lo que hay y sin hueco a la vista | Si llega, en lugar de la mano: **Gorhorn alejándose, herido**: pedido por social-manage para «Ecos de Tarkor» (`P-qdc5py`, dibujo 4, 12 de enero, fecha sin asegurar). «Verdugo» no sale en la toma |
| 10 | Las 4 capas de la Hondonada | La versión en calma se hace aquí; 14,6 s con un solo dibujo piden luz y polvo que cambien |
| 11 | `toma16/antes.png`: la barra vacía con el Aullador encima, justo lo que dice la voz | El cursor parpadeando y el primer plano se hacen aquí |

**A quién se pide:** el dibujo de Gorhorn herido no se pide otra vez: es el 4 de `P-qdc5py`, y solo hay que adelantarlo (duda 3). El
Aullador, si se rehace, a galivelop-image-generator; la miniatura sigue pendiente de aprobar en galivelop-image-generator. Los rótulos y el montaje, aquí. Después faltan el inglés
(voz y tiempos propios) y los subtítulos.

## Dudas

1. **Corte de la música en la 7: decidido (Q-76, 2026-12-31).** Antes de la frase (102,2), como en el boceto, y no en «descanso» como dice el guion.
2. **Los 5,9 s de silencio de la 2.** Se propone dejarlos: el texto del turno quieto y el viento que crece hasta la tormenta. Si al verlo se hace
   largo, se retrasan las grabaciones 1 y 2 hasta 1 s; el 24 no se toca.
3. **Gorhorn herido en la 9.** El dibujo 4 de `P-qdc5py` sirve tal cual, pero llega el 12 de enero como pronto. Decidido (Q-77,
   2026-12-31): pedido a social-manage en `P-d71x96` que vaya el primero de los cuatro; si no llega el 10, el final de la huida de la toma 8.
4. **Esperas recortadas en la 6, la 7 y la 8.** Social pidió decirlo en pantalla y el guion solo trae ese rótulo en la 2. Se propone repetirlo, pequeño.
5. **El Aullador de la 7 y la 11.** Es el que enseña el juego, pero no lo hizo nuestra herramienta. Se propone dejarlo: es la partida real.
6. **Cartela.** Si lleva la de entrada, todos los segundos se corren al montar; la música se compone sobre estos, sin ella.
