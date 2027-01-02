<!-- galivelop-workflow v0.11.0 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/0.2.0-esquemas`, ya con `main` (`v0.1.0`) dentro |
| **Fase / tarea** | **0.1.0, cerrada el 2026-12-26:** en `main` (`eca2f68`, PR 4) y etiquetada `v0.1.0`, con el sí de la persona y el CI en verde. Retro aprobada (Q-58): GVV-44, GVV-45, GVV-46 y el comienzo de GVV-8. Toca la 0.2.0 (`docs/roadmap.md`) |
| **Último punto estable** | `main` en `eca2f68`, con el CI en verde |
| **En curso** | **GVV-33**: apertura en montaje v2, con huecos (`docs/plans/grito-mi-nombre-apertura.md`); voz en español y tiempos, 181 s desde el 1-01 (antes 176) (`…-video.md`); grito y tormenta, recibidos (1-01); faltan el niño (`P-ty62py`, sin fecha) y la música (`P-hfva98`). **GVV-42**: «la cola de la fragua» (`docs/plans/la-cola-de-la-fragua.md`), bocetos y miniatura aprobados; esperan las piezas (`P-gzxdvm`, `P-cs38c1`, `P-8c2gm9`). **GVV-43**: enfoque A; 1, 3, 4 y 6, montadas; «bastante bien» (1-01); toma de «antes» entregada con otra frase (Q-82, a); mar, en `P-vshj44`. **GVV-54** (GVTerm, `P-3kv1vz`): encargo en `content/proyectos/galivelop-terminal/2026-12-30/01-tres-preguntas/`; miniaturas A, B y C montadas (1-01). **GVV-32**: paso 6 espera `P-s2q7pr`.  Monogramas en `P-se5671`. Compact.: 3 |
| **Siguiente paso** | **Orden por fecha**: 1 **GVV-33** (14 ene): **la 9**, `…-estilo.md`, dibujos en `P-d9wve2` (Q-104), final: VERDUGO entero (Q-101); luego, gvag; narrador, por partes (`P-38bywh`); música, `P-hfva98`; niño, `P-ty62py`; **efectos, gvag** (`P-2m6sgx`: eco 1, montado; el resto, 9 y 10 ene sin garantía); Aullador (`P-ehs9ay`, 4 ene); 6 y 8 rehechas (Q-105; 181 s), aprobadas; 1, 2, 4, 5 y 10, montadas: **no enseñar sin piezas finales**. 2 **GVV-43** (25 ene): vídeo y miniatura aprobados (Q-99, Q-100); esperan música y efectos (`P-684xy2`, 15 ene, sin confirmar), mar y boya (`P-vshj44`). 3 **GVV-54** (22 ene): plan y miniatura en español, hechos (2-01); faltan las capturas finales y el guion gráfico. 4 **GVV-42** (2 feb): esperan las piezas. 5 **GVV-50**: emblema. 6 **GVV-32**. Mientras, GVV-56. |
| **Check** | `python3 -B .claude/gw/scripts/test-run.py tests --jobs 3`, `python3 .claude/gw/scripts/config.py validate`, `python3 .claude/gw/scripts/ci-local.py --validate`: las pruebas, en paralelo desde el 31-12 (GVV-44); verde en local y en el CI sobre `5f916ae` |

- **GVV-55**, retro de pieza (31-12, con el sí de la persona): `scripts/metodo.py` y `docs/metodo.md`, enlazados en `gvv-guion-grafico` y `.claude/gw/gw-media-video.md`; `scripts/plan.py` falla si queda algo sin clasificar o sin responder. Primer caso, «Grito mi nombre»: seis comentarios apuntados, clasificados con ella (Q-81: los tres primeros en todos los vídeos, el resto en Tarkor) y respondidos en la pieza; un séptimo (efectos del mundo de Tarkor) y un octavo (los efectos se piden a gvag, para todos), también. Pedida para todos en `P-q8zmda` (galivelop-workflow), donde se cuenta cómo va; avisados anime (`A-qw0eve`), imagen (`A-kggx0b`), música (`A-3arq5y`) y voz (`A-be2t28`).
- **GVV-54** (2-01): `plan.json` en verde, con los tiempos de la mezcla aprobada (65 s en español, `~/.local/share/galivelop-audio/escuchas/gvterm-locucion/`; se usa sin estirar ni cortar). Miniatura en
  español, hecha: mano sobre Intro y la fila real de la rama; primer lector, 2 de 5; rehecha más grande, el segundo la entiende sin título, 3 de 5 (el título promete tres preguntas y se ve una). La aprueba la persona con el guion gráfico. Falta: la inglesa (pide una captura real en inglés), las capturas finales de
  General, Procesos, ocho terminales e instalación, pedir la mano acabada y su movimiento, y el guion gráfico para la persona.
- **GVV-33, eco 1 y voz de la 9** (2-01): montados en la pieza (solo local), renderizados y mirados en fotogramas; no escuchados. Eco 1, aceptado en `P-2m6sgx`. gvag hace antes el niño; `nombre-viento` (escena 10), 9 ene sin garantía; ecos 2 y 3
  y `frase-arena`, quizá después del 10. Detalle en `…-estilo.md`.
- **Revisión de bloque** `b4ad403..435ac10` (2-01): 2 medios y 3 leves, todos en `01-la-misma-voz` y arreglados. El vídeo que aprobó la persona (Q-99) cambia en un detalle: en la 2, la onda se corta de golpe, sin hundirse un instante.
  Render nuevo, 41,3 s, mirado solo en el corte y no oído; el aprobado, en `pruebas/video-antes-de-la-onda.mp4` (local). Su `plan.json` aún reparte 45 s.
- **Métodos, no reglas** (persona, 1-01): `docs/metodos-probados.md` guarda lo que sale bien como opción, con cuándo encaja; C-9 a C-12 y C-14 a C-17 valen solo para «Grito mi nombre» (Q-102). Una regla para todos, solo si ella lo dice.
- **Escena 9, al renderizar:** en la hoja de fotogramas el primero sale negro (la escena aún carga sus imágenes); comprobar que el segundo 0 del vídeo no lo esté.
- **Revisión de bloque** `59e800a..5f916ae` (1-01): 2 medios, arreglados en `scripts/metodo.py` (lo apuntado en una pieza alcanza a sus carpetas de dentro; cambiar una regla le da número nuevo), y 2 leves en `docs/records/pending.md`. `content/marca/faro/faro.mjs` y el código de `01-la-misma-voz`, sin revisar.
- **GVV-43**, toma nueva (31-12): `antes-conexion.wav` y `ahora-conexion.wav`, en `~/.local/share/galivelop-voice/proyectos/portal/escucha/social-2027-01-hwnbx4/pareja-B/`, huellas comprobadas; la persona las oyó en voz. Con la frase del guion el fallo no llega a «a que ter…»: Q-82, a. En `P-fvh06d`, social-manage acepta (1-01) que suene solo la segunda frase y propone nuestro subtítulo («…no necesita conexió—»); **el texto espera el sí de la persona**, antes del 12-01. Pareja recortada por el principio (5,61 y 4,79 s, en silencio; finales idénticos) en `pruebas/*-solo-segunda.wav` de la pieza, sin versionar: aprobada (Q-93, a). Onda del cierre, corregida y vídeo montado de nuevo (1-01): 41,93 s, check en verde, mirado en fotogramas. Texto de 2 y 5, aprobado (Q-97) y dicho a social-manage: montadas (1-01): vídeo de 41,3 s, check en verde, mirado en fotogramas, no reproducido; aprobado (Q-99). En la 2, con la narración, solo se mueve el mar unos 4 s. `P-j5d8dn`, cerrada. Miniatura nueva, hecha (1-01; lector, 4 y 5 de 5): aprobada (Q-100).
- **GVV-44**, cerrada el 31-12: el check usa `test-run.py tests --jobs 3` tras diez pasadas seguidas en verde y sin reintentos (359 pruebas, de 506 a 965 s con el equipo cargado; en serie, entre 680 y 1.270 s). `Faro`, dividida en tres clases y con captura rápida, da el mismo vídeo fotograma a fotograma. `doctorTestDirsIgnore: ["tests"]` sobra cuando el flujo reconozca `test-run.py` (`P-k0vqg6`).
- **GVV-56, app instalable** (D-18), en marcha desde el 31-12 en los huecos de los vídeos (Q-83, a): `docs/plans/app.md`. Decidido por la persona el 1-01 (Q-84 a Q-87): se llama **GVVideo** (`gvvideo`), primero el mando, y la nota que vale es la suya. App e instalador, **con Freya** y a la carpeta común de apps (D-19, sustituye al navegador). **Prototipo del mando, hecho el 1-01**: `docs/plans/mando/prototipo.html` y `notas.md`, probado con clics; respondidas Q-88 a Q-92 (1-01), todas como se recomendó. La misma idea base, pedida a música (`P-0j9ae4`) y a anime (`P-58kmp8`): un diseño corto suyo, sin programar aún; ya saben lo decidido, Freya incluido. En `docs/roadmap.md` sigue «pendiente»: `roadmap.py` solo marca «hecho».
- **GVV-33, tiempos nuevos** (31-12): 176,0 s. La persona aprobó en gvag la Hondonada más larga (octavo Previo), y desde el párrafo 2 todo se corre 4,0 s; avisados gvag, música y social-manage. La pieza entera ya los usa y su voz está comprobada; los de antes, en `video/tiempos-172.json`. Dos poses clave por grupo, con su sí (`P-ehs9ay`). La prueba de los tres ecos («no está mal»), en `pruebas/ecos/` de la pieza. Mirado en 25 momentos y `video.mjs check` en verde. Aún hay ondas en 1, 7 y 8, que se cambian por los efectos de `P-2m6sgx`; **la 9, montada el 1-01** con lo que hay (título real, la misma cara con dos luces, la mano, el horizonte que se enrojece): se sostiene sin el dibujo de Gorhorn herido (`P-qdc5py`), que entraría en lugar de la mano. `video.mjs check` de la pieza entera, en verde; avisa de que «Clemente» y «Verdugo» duran 1,0 y 1,2 s: son una palabra y la voz la dice a la vez, se quedan. Falta que la vea la persona (`media/escena-9-v1.mp4` de la pieza).
- **GVV-33, grito y tormenta** (1-01): grito de orco adulto, 1,45 s, en el 44,0 (`P-r2m3vz`, cerrada); pasado a música con el guion de la apertura que pedía, y a gvag para el gesto. Tormenta aprobada, montada en la escena 3, mirada en 14 momentos y `video.mjs check` en verde. Riesgo: el niño no tiene fecha y la música definitiva espera a esa escena.
- **GVV-33, dado** (1-01): los tres clips de `P-8krm3a`, huellas comprobadas, en las escenas 6 y 8 en lugar de los números gigantes (`media/escena-6-v3.mp4` y `escena-8-v3.mp4` de la pieza, solo en local). Fechas de los hilos: música, un día tras cerrar la escena; niño, mejor el 11-01 y tope el 12 (dicho a gvag); muestra de ecos, 5-01; narrador, la 9 el 4-01 y el resto el 8; gvig, prueba de brasa y diseños del enemigo hacia el 4-01, sin asegurar, y pide el mínimo para el 14. Un tramo de `tramo.py` con la escena 8 y sin la 7 falla por el `data-trimmed="e07-roca"` de `08.js`: se quita en la copia.
- El armazón de GVV-33, en `content/proyectos/tarkor/2026-12-31/01-grito-mi-nombre-entero/` (local). Los cierres de marca de 6 y 8 s cambiaron (`A-kff4qj`).
- `galivelop-anime-generator` lo trabaja la persona en su sesión: aquí no se toca; pedida allí la pareja en 3D (`P-m0jhh7`).
- No borrar `entrega/` (Q-14) ni `marca/` (`P-m0jhh7`) de `content/proyectos/galivelop/2026-12-23/`. `P-aaxqv7`: `gvsd close` cuando su repo entregue.
- El vídeo del taller (GVV-29), solo en este equipo: `content/proyectos/galivelop-image-generator/2026-12-22/01-video-taller/video/work/taller-ig-faro.mp4`.
- La pieza de GVV-41 está en `content/proyectos/tarkor/2026-12-25/01-una-moneda/`, solo en este equipo (`.git/info/exclude`).
- Un commit hecho mientras corre `push.sh` sube también, sin check local (2026-12-31, dos veces): git manda la rama como está al acabar. Esperar a la subida o mirar el CI de ese commit.
- Con `/tmp` por encima del 70 %, check y subida con `TMPDIR=~/.cache/gvv-push-tmp`: si no, fallan las pruebas del faro por cuota (2026-12-25).
- Al recibir cambios sobre un vídeo ya montado, antes de tocar nada: `python3 scripts/marcador.py ronda` (`docs/marcador.md`).
- Antes del 12 de enero, mirar que Reputación siga con el emoji (GVV-41).
- Al aprobar un vídeo o cerrar una versión: `python3 scripts/copia.py`, la segunda copia en la SD (`docs/copia.md`).
- Un texto de guion cambiado vuelve a la persona antes de montar; si social-manage no contesta, vale el guion aprobado.

## Decisiones de la persona (2026-12-22)

- La regla «Nunca en pantalla» dice «clientes y empresas ajenas», sin nombres de empresas; el historial de git no se reescribe.
- `main` se crea esta vez sin retro; la primera retro completa, en el PR `v/0.1.0` → `main`.

- **2026-12-23: quien pide un vídeo es el cliente.** Se construye todo lo que pide, o mejor, sin perder nada; nuestras guías recomiendan y no ponen
  topes. Los modelos y herramientas que usamos no son «empresas ajenas». Aplicado en `scripts/encargo.py`, `docs/encargo.md`, la guía y el DDD.

## Avisos por gvsd

Solo lo que espera respuesta o queda por hacer (mirado el 2026-12-27); el resto y la historia, en `docs/records/avisos-2026-12.md`.

- `A-6vdkkm` (ejecutables en `~/Desktop/galivelop-apps/`): acusado; aquí no hay aplicación que instalar.
- `P-2tbqrk` (GVV-48): **retirada** por social-manage el 2026-12-27, antes de entregar; la persona: el vídeo era malo y repetía el tema de uno anterior.
- 2026-12-30: cerrada `P-1qyg5z` (sonido de Gorhorn) y retirada `P-fnrhza` (organillo, `A-0xftad`); `P-38g8ff` (cortinilla del faro) aceptada (Q-72) y hecha (`750fa4e`); vídeos sobre Previos en `~/.cache/faro-cortinilla/entrada-{vertical,cuadrado}.mp4`. La persona dio el sí (30-12) y Q-73 = a. `P-38g8ff` entregada (30-12); capas definitivas de vertical y cuadrado, entregadas, comprobadas (409 archivos cada una, sumas bien) y `P-mhkyd0` cerrada (31-12); las dos entradas finales, montadas y miradas por fotogramas en `~/.cache/faro-cortinilla/estable/` (5 s, -14,1 LUFS); falta que la persona las vea en movimiento. Escena 3 con viento en `media/video-v4.mp4` (pieza 2026-12-27, solo en local): le encanta (30-12); el soplido se va demasiado rápido. la persona aprueba `video-v5.mp4` («perfecto», 30-12): es la escena «Gorhorn hoy».
- `P-3kv1vz` (vídeo de GVTerm, para el 22 de enero): aceptada el 2026-12-30, viva (GVV-54). Voz y música, aprobadas de oído por la persona.
- `P-rnqzpa` (GVV-50): aceptada, viva; primero la corta, de 3-4 s, y si «TARKOR» y la cartela no se leen en ese tiempo, decírselo a social. `P-t0fjhk` (GVV-52): cerrada el 2026-12-28.
- `P-eard6s` (GVV-49): cerrada por social-manage el 2026-12-29. Su regla para dibujos fijos, en `docs/roadmap.md`.
- `P-58ed0n` (GVV-51): aceptada el 2026-12-27. Montar con los textos cambiados de su hilo (27 dic 16:23 UTC: líneas 3, 6, 7 y 8 en español; 3, 4, 5, 6 y 8 en inglés), no solo con el guion.
- Textos nuevos aprobados, en sus hilos: inglés de las escenas 3 y 4 (`P-d71x96`, el del 31-12 08:44; voice lo tiene en `P-y9gw47`) y cartela de la intro, «Echoes of Tarkor · 1 · The Storm» (`P-rnqzpa`).
- `P-xdmjw5` y `P-qazc24` (GVV-42, efectos y notas): cerradas.
- `A-93ev87` (social): sin ver.
- `A-cc9kjv` (social): sin ver.
- `A-akg0nq` (social): sin ver.
- `A-zqcq88` (social): sin ver.
- `A-w1g6v3` (social): sin ver.
- `A-40w13f` (flujo, W1 a W3): sin ver.
- `P-m0jhh7` (pareja en 3D) y `P-3tg851` (es 09): cerradas el 2026-12-28.
- `P-aaxqv7` (cerrar al entregar): aceptada, viva.
- `P-s2q7pr` (faro en capas): aceptada, viva.
- `P-fvh06d` (GVV-43): aceptada, viva.
- `P-d7sjvz` (GVV-42): aceptada, viva.
- `P-d71x96` (GVV-33, Tarkor): aceptada, viva.
- `P-vshj44` (mar y boya): aceptada el 2026-12-27, sin fecha.
- `P-0j9ae4` (diseño de la app de música, GVV-56): leída y cerrada el 2-01; lo que nos llevamos, en `docs/plans/app.md`.
- `P-a3dayv` (música 18 s): vista, sin aceptar.
- `P-cj8xxg` (GVV-47): entregada, falta que Evaluator la cierre.

## Para la próxima publicación

El primer commit: flujo, skill de vídeo, piezas de prueba y licencias.

## Hecho (5 últimas)

1. 2026-12-28 — GVV-53 (2026-12-28): tiempos de lectura en docs/video-guide.md y aviso en video.mjs check; informe en docs/research/video-tiempos-lectura.md
2. 2026-12-27 — GVV-48: «It drew a coin» en español, en `…/2027-01/c1/dibujo-una-moneda.*` (pieza `content/proyectos/tarkor/2026-12-25/02-una-moneda-es/`, solo en este equipo). Check del motor y fotogramas mirados; sin lector en frío. Reputación sigue con el emoji (juego `d92c462f`).
3. 2026-12-27 — GVV-46: `scripts/copia.py` guarda en la SD lo que git no tiene y compara huellas (`docs/copia.md`).
4. 2026-12-27 — GVV-45: la bitácora, sin los avisos cerrados, que están en `docs/records/avisos-2026-12.md`.
5. 2026-12-25 — GVV-41: «It drew a coin», 26 s, entregado en `P-7yh927` con los textos nuevos de social-manage y la base A-5 cortada a medida. Lector en frío, 3/5; tras él, el segundo golpe de la escena 5 pasó de 3,4 a 4,5 s, sin otro lector. Antes del 12 de enero hay que mirar que Reputación siga con el emoji.

## Pendiente

Lo pendiente está en el archivo de `pendingFile` (`.claude/gw.json`; por defecto `docs/records/pending.md`): decisiones de la persona que bloquean algo, problemas conocidos, ideas sin planificar. Se añade y se quita allí; `handoff.py move-pending` rehace esta línea y `handoff.py add-pending "texto"` añade sin leer el archivo.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `python3 -B .claude/gw/scripts/test-run.py tests --jobs 3`, `python3 .claude/gw/scripts/config.py validate`, `python3 .claude/gw/scripts/ci-local.py --validate`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
