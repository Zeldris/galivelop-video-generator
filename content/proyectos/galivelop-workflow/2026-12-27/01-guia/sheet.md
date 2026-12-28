# Guía de Galivelop-workflow (GVV-51, P-58ed0n)

Vídeo de YouTube para desarrolladores, 1920x1080, `demo`. Guion gráfico, textos, 96 s (antes de alargarlo para leer) y miniatura a aprobados por la persona. Animado, con la voz a medias (faltan 03, 06, 07 y 08); borrador. Guion:
`galivelop-social-manage`, rama `claude/0.9.0-sm119`, `content/marca/youtube/guion-workflow-guia.md`.
Título de la ficha: «Que tu agente de código no pierda el hilo». La persona decidió ir directo al guion gráfico.

## Brand

| Fila | Valor | De dónde |
|---|---|---|
| Acento | `#3D6FD9` (Workflow) | `Portal-Galivelop/docs/marca.md`, «Acentos de producto». `Galivelop-workflow` no tiene `docs/marca.md` en `origin/main` |
| Fondo, superficie, filete, tinta | `#0d171e`, `#111f29`, `#2b3d49`, `#e6eef3` | nota `.claude/gw/gw-media-video.md`; fondo oscuro por la terminal, como la pieza de referencia |
| Letra | Big Shoulders Display y JetBrains Mono (`video/fonts/`, con licencia) | núcleo común de la marca |
| Forma | chaflán, sin degradados | núcleo común |
| Logo | `video/logo.svg` | `galivelop/public/marca/gv-logo.svg` |
| Arte | `video/img/portada.webp` | `Portal-Galivelop/public/proyectos/galivelop-workflow/portada.webp` |

## Verified facts

Salidas: `~/Desktop/images-social/galivelop/Workflow/2026-12-guia/`. Solo se recortan líneas y se parten las largas; se
quitan los avisos de `change-size` y `private-check` y las rutas del proyecto de prueba. Guion: el de arriba, «Hechos,
probados el 2026-12-27 con la v0.11.0».

| Dato en pantalla | Fuente |
|---|---|
| Reglas, bitácora y ganchos en el repositorio (`AGENTS.md`, `docs/handoff.md`, `.githooks/`) | guion, escena 2 |
| `git clone …/Galivelop-workflow`; «Sigue docs/es/apply.md» | guion, escena 3 |
| `python3 -m unittest`, `main`, «lo que no sabe, te lo pregunta» | guion, «Hechos» (orden `apply.py` y `apply.md`) |
| `tienda.py` antes y después | `es-4-tienda-mal.py`, `es-7-tienda-bien.py` |
| Commit rechazado y aceptado | `es-4a.txt`, `es-4b.txt` |
| Subida rechazada, `4.5 != 5` | `es-5.txt` |
| Bitácora y estado recuperado | `es-6.txt` |
| «all green» y rechazo en `main` | `es-7b.txt`, `es-7c.txt` |
| `--no-verify` se salta el gancho | `es-5.txt` y guion, «Hechos» |
| Recuperación automática en Claude Code | guion, «Hechos»; en la demo se lanzó a mano, no con un `/clear` |
| Repositorio público, MIT | guion, «Hechos» |
| Inglés: `shop.py`, commit, subidas y estado | `en-4*`, `en-5.txt`, `en-6.txt`, `en-7*`; se omite de `en-5` y `en-7c` el «error:» de Git, que sale en español |

Las órdenes `$ git commit`, `$ git push` y `$ git push origin main` no están en las salidas: son las que las producen.
«# ahora con «Siguiente:»», los rótulos y los títulos son texto nuestro.

El pie «Proyecto de prueba · salida real, recortada» sale solo donde hay salida capturada (commit, subidas y bitácora); no
en el montaje, el código ni el `/clear`. En inglés se recorta además «(commitNext: …)» del rechazo del commit, para que dé
tiempo a leerlo. Las filas resaltadas de la terminal llevan `data-read`.

## Voz y tiempos

Voz: galivelop-voice-generator, `proyectos/portal/escucha/entrega-2026-12-27-workflow/es/`, copiada en `video/voz/es/`.
Entregadas 01, 02, 04, 05 y 09. **Faltan 03, 06, 07 y 08**: en silencio, con la duración estimada (16,5 / 12,3 / 7,7 / 10,7 s).

**Cuando lleguen:** copiar cada `NN.wav` a `video/voz/es/`, ejecutar `node <pieza>/video/montar.mjs`, y `check` y `render`.
El script recalcula `cuts.js`, `voice.wav`, `sound.json`, `media/subtitulos-es.srt` y `plan.json` (no editar a mano).
Hoy sale en 148 s (inglés, 136); con las voces reales la duración puede cambiar.

**Ritmo de lectura** (pedido de la persona, «va demasiado rápido»): cada cosa aparece cuando la voz la nombra y el tiempo
de leer va después, con la pantalla completa y quieta: 0,3 s por palabra nueva (ni dicha por la voz ni vista antes en la
escena) más 1,5 s; de la escena 5 al final, 0,23 s más 1,2 s (`FINAL`). Donde la voz sigue y no da, `montar.mjs` mete un silencio antes de la frase siguiente (ES: 29 s en
total, el mayor de 7,7 s; la voz no cambia). La tabla `PANTALLAS` de `montar.mjs` dice qué trozo de frase trae cada cosa; el
momento sale de las pausas del WAV o, sin él, de la posición de las palabras. Con `GW_ANCLAS=1` imprime los momentos: al
llegar una voz, mirar que casan con lo que se oye. Los subtítulos ES y EN se desplazan con los silencios.

Las esperas no quedan quietas: en código y terminal una franja tenue baja fila a fila y acaba en las filas que importan
(`guide` en `index.html`), y los paneles de las escenas 3 a 8 se acercan muy despacio, hasta un 2,2 % (`push`), cuando las
filas `data-read` ya han estado quietas el tiempo que mide `check`.

Subtítulos: texto en `video/guion-es.txt` (tabla «Voz ES» del guion aprobado). Los de las frases sin voz van repartidos
por longitud.

## Inglés

`T.en` en `video/index.html`. La pieza inglesa es `en/`: `video/index.html`, `fonts`, `img` y `logo.svg` son enlaces; sus `cuts.js`
(`lang: 'en'`), `voice.wav`, `sound.json` y `plan.json` los escribe `montar.mjs` (monta los dos idiomas). Borrador de 136 s en
`en/media/video.mp4`; subtítulos en `media/subtitulos-en.srt`, texto en `video/guion-en.txt`. Voz en `video/voz/en/`:
01, 02, 07 y 09. **Faltan 03, 04, 05, 06 y 08** (estimadas 14 / 12 / 8 / 12,5 / 10 s); copiarlas ahí y repetir `montar.mjs`,
`check <pieza>/en` y `render <pieza>/en`. Textos en pantalla traducidos por nosotros (títulos, rótulos, notas): a aprobar.

## Miniaturas

`video/miniatura.html`. La persona aprobó la **a**, «Sigue donde iba»: `media/miniatura.jpg`. Las otras, en
`media/miniatura-{b,c}.jpg`.

## Entrada y cierre

El cierre va dentro de la pieza (dirección y licencia). La cartela no se puede poner: `cartela.mjs` rechaza una pieza con voz.

## Aprobación (2026-12-27)

La persona: «listo», con dos cambios: regrabar es 09 («GitHub» suena «gitllab»; `P-3tg851` a voz) y ponerle la intro y el cierre nuevos.
Elegido por la persona: el **faro 2D**, y el cierre del faro **detrás** de la pantalla de GitHub (excepción al reparto de `docs/video-guide.md`).
Después pidió el **faro en 3D** de la Torre de Hércules (sin barco; la versión del barco, sin terminar): sale en
`media/video-faro3d.mp4` y `en/media/video-faro3d.mp4` (`faro.mjs --3d`, color `#3D6FD9`), con su `.srt` al lado. Sonido de 5 s
pedido en `P-tdb30k`. Los vídeos actuales son anteriores al arreglo del orden de la escena 2: hay que volver a renderizar.

## Entrega (2026-12-28)

La primera entrega salió con la voz partida (silencios metidos a media frase) y se retiró. Rehecha con cada grabación
entera: `media/video-faro3d.mp4` (104 s) y `en/media/video-faro3d.mp4` (105 s), cada uno con su `.srt` al lado; la persona
los oyó enteros y los aprobó; entregados (`P-58ed0n`). Miniaturas: `media/miniatura.jpg` («Sigue donde iba», aprobada) y `en/media/miniatura.jpg`
(«Back on track», aprobada). Nota de la persona al primer montaje: 7/10. Texto para compartir: `share.md`.
