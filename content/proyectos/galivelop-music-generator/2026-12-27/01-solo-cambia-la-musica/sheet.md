# Solo cambia la música (GVV-42, P-d7sjvz)

Vídeo `demo` de 37 s, 1920x1080, en español, para LinkedIn. Se publica el 26 de enero de 2027; la persona lo ve el 22.
Tipo, textos y orden: el guion, aprobado por la persona el 2026-12-26 (Q-133). Enfoque b, «El organillo»: la persona (Q-67).
**Estado:** primer montaje, con bocetos donde falta dibujo y sin narración.

## Tiempos

Vueltas de 8 s, no de 7: es lo que dura cada música, que así suena entera y con su final. La frase entra en el segundo 3,2 de cada vuelta.
Todos los tiempos están en `video/cuts.js`; tras moverlos, `python3 video/material.py sonido`.

## Brand

| Fila | Valor | De dónde |
|---|---|---|
| Acento, fondo | `#1aa6df` (logo), `#0072a8`, `#005f8d` | nota `.claude/gw/gw-media-video.md` |
| Papel, tinta | `#fbfcfd`, `#13212b` | la misma nota |
| Letra | Big Shoulders Display y Literata (OFL, en `video/fonts/`) | núcleo común |
| Motivo | el cartón con notas perforadas: la luz sale por ellas y se apaga en el silencio | `enfoques/b/enfoque.md` |

## Verified facts

| Dato en pantalla | Fuente |
|---|---|
| El dibujo no cambia entre vueltas | la escena se pinta con `u = t - vuelta · 8`; comparadas las tres vueltas sin rótulo ni cartón, iguales píxel a píxel (2026-12-29) |
| «hechos con nuestras herramientas» | `zeldris/galivelop-video-generator@5b3229a:docs/ddd.md`; `zeldris/galivelop-music-generator@5d67958:prototipo/bases.py` |
| Cada nota cruza el lector cuando suena | notas de `P-qazc24`, en `video/notas.js` |

## Material y créditos

| Pieza | Origen |
|---|---|
| Frase, `fragua-1`, una sola toma las tres veces | `P-hwnbx4`, voz sintética diseñada, Apache 2.0 |
| Músicas `traviesa-1`, `inquietante-1`, `triste-1` | `P-bmtc0n` |
| Roce y encaje del cartón | `P-xdmjw5`, CC0: Freesound 487850 y 487852 (BenDrain), 364932 (newagesoup) |
| Taller y cuatro artesanos; organillo | `P-9nygag`; `P-fnrhza` (Z-Image Turbo, Apache 2.0) |

Crédito obligatorio al publicar (inquietante y triste): «Salamander Grand Piano, Alexander Holm, CC BY 3.0 (https://creativecommons.org/licenses/by/3.0/), modificado: ecualizado y mezclado».

Las ilustraciones no se suben hasta que salga el vídeo (`P-fnrhza`): las trae `python3 video/material.py`.

## Provisional

- Bocetos de `video/bocetos.py`: `marco`, `carton`, `mano-agarra`, `mano-suelta` (`P-fnrhza`) y `artesano-fragua` (`P-0v0ge9`). Se cambian en `PIEZAS` y `GENTE`, en `video/index.html`.
- La narración (`P-hwnbx4`) no está grabada: tiene su sitio y su subtítulo de 27,5 a 31,4 s.
- `margin` de `video/sound.json` (13): el valor final lo elige la persona de oído, entre 13 y 17. Con 10, la comprobación de voz del motor no reconoce la frase bajo la inquietante; 11 y 12, sin probar.
