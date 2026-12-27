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
| **En curso** | **GVV-51**: guion gráfico mudo en español repartido a un subagente (2026-12-27), en `content/proyectos/galivelop-workflow/2026-12-27/01-guia/`; directo, sin tres enfoques (Q-69). Voz es 01, 02, 04, 05 y 09 entregada; faltan 03, 06, 07 y 08. **GVV-42**: elegido B, «El organillo», con el cartón más estrecho (Q-67); cambios al final de `enfoques/b/enfoque.md` y `plan.json` hecho, en `content/proyectos/galivelop-music-generator/2026-12-27/01-solo-cambia-la-musica/`. Pedidos el organillo (`P-fnrhza`), las notas (`P-qazc24`) y los efectos del cartón (`P-xdmjw5`). **GVV-43**: enfoque A (Q-65; los cambios, al final de su `enfoques/a/enfoque.md`) y título «La voz que se comía los finales», propuesto en el hilo (Q-66). El mar y la boya, pedidos a `gvig` en `P-vshj44`. **GVV-32**: pasos 1 a 5 de `docs/plans/trailer.md` hechos; el 6, la muestra, espera `P-s2q7pr` (faro, aceptada) y `P-a3dayv` (música de 18 s: vista, sin aceptar). Presupuesto de compactaciones: 2. **GVV-47**: falta que Evaluator cierre `P-cj8xxg`. W1 a W3: `A-40w13f` |
| **Siguiente paso** | **GVV-51** (`P-58ed0n`, va primero, 29 dic): al volver el subagente, mirar los fotogramas, lectores en frío y enseñar el guion gráfico y las tres miniaturas a la persona; después animar. Luego **GVV-49** (`P-eard6s`, primero): muestra de la escena 3. **GVV-50** (`P-rnqzpa`): piezas ya dichas en su hilo; esperar las piezas (`P-z8wqrk`). **GVV-42**: al llegar `organillo` (`P-fnrhza`), mirarlo y contestar en su hilo; mientras, fijos con el boceto (paso 5 de `gvv-guion-grafico`). **GVV-43** (`P-fvh06d`): al llegar `mar` (`P-vshj44`), mirarlo y contestar; luego `imagenes.py monta` y paso 5; falta el sí de social-manage al título. `P-d7sjvz`: falta saber si piden la figura de la fragua. GVV-32, paso 6, tras `P-s2q7pr` y `P-a3dayv`. GVV-33 (`P-d71x96`): espera dibujos y voz |
| **Check** | `python3 -B -m unittest discover -s tests`, `python3 .claude/gw/scripts/config.py validate`: verde en el CI sobre `eca2f68` |

- `galivelop-anime-generator` lo trabaja la persona en su sesión: aquí no se toca; pedida allí la pareja en 3D (`P-m0jhh7`).
- No borrar `entrega/` (Q-14) ni `marca/` (`P-m0jhh7`) de `content/proyectos/galivelop/2026-12-23/`. `P-aaxqv7`: `gvsd close` cuando su repo entregue.
- El vídeo del taller (GVV-29), solo en este equipo: `content/proyectos/galivelop-image-generator/2026-12-22/01-video-taller/video/work/taller-ig-faro.mp4`.
- La pieza de GVV-41 está en `content/proyectos/tarkor/2026-12-25/01-una-moneda/`, solo en este equipo (`.git/info/exclude`).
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
- `P-eard6s` (GVV-49) y `P-rnqzpa` (GVV-50): aceptadas, vivas.
- `P-58ed0n` (GVV-51): aceptada el 2026-12-27. Montar con los textos cambiados de su hilo (27 dic 16:23 UTC: líneas 3, 6, 7 y 8 en español; 3, 4, 5, 6 y 8 en inglés), no solo con el guion.
- Textos nuevos aprobados, en sus hilos: inglés de las escenas 3 y 4 (`P-d71x96`) y cartela de la intro, «Echoes of Tarkor · 1 · The Storm» (`P-rnqzpa`).
- `P-xdmjw5` (GVV-42): efectos del cartón del organillo, a `music-generator`, 2026-12-27. Abierta, como `P-qazc24`.
- `A-93ev87` (social): sin ver.
- `A-cc9kjv` (social): sin ver.
- `A-akg0nq` (social): sin ver.
- `A-zqcq88` (social): sin ver.
- `A-w1g6v3` (social): sin ver.
- `A-40w13f` (flujo, W1 a W3): sin ver.
- `P-m0jhh7` (pareja en 3D): aceptada, viva.
- `P-aaxqv7` (cerrar al entregar): aceptada, viva.
- `P-s2q7pr` (faro en capas): aceptada, viva.
- `P-fvh06d` (GVV-43): aceptada, viva.
- `P-d7sjvz` (GVV-42): aceptada, viva.
- `P-d71x96` (GVV-33, Tarkor): aceptada, viva.
- `P-vshj44` (mar y boya): creada el 2026-12-27, sin ver.
- `P-a3dayv` (música 18 s): vista, sin aceptar.
- `P-cj8xxg` (GVV-47): entregada, falta que Evaluator la cierre.

## Para la próxima publicación

El primer commit: flujo, skill de vídeo, piezas de prueba y licencias.

## Hecho (5 últimas)

1. 2026-12-27 — GVV-48: «It drew a coin» en español, en `…/2027-01/c1/dibujo-una-moneda.*` (pieza `content/proyectos/tarkor/2026-12-25/02-una-moneda-es/`, solo en este equipo). Check del motor y fotogramas mirados; sin lector en frío. Reputación sigue con el emoji (juego `d92c462f`).
2. 2026-12-27 — GVV-46: `scripts/copia.py` guarda en la SD lo que git no tiene y compara huellas (`docs/copia.md`).
3. 2026-12-27 — GVV-45: la bitácora, sin los avisos cerrados, que están en `docs/records/avisos-2026-12.md`.
4. 2026-12-25 — GVV-41: «It drew a coin», 26 s, entregado en `P-7yh927` con los textos nuevos de social-manage y la base A-5 cortada a medida. Lector en frío, 3/5; tras él, el segundo golpe de la escena 5 pasó de 3,4 a 4,5 s, sin otro lector. Antes del 12 de enero hay que mirar que Reputación siga con el emoji.
5. 2026-12-25 — GVV-31: esquemas y datos animados. `diagram.js` añade a `window.kit` trazo, enlaces, recorridos, barras y líneas (`FORMAT.md`, `docs/plans/esquemas.md`). Revisado: 1 grave y 3 medios, arreglados. La muestra interna gustó a la persona (Q-56).

## Pendiente

Lo pendiente está en el archivo de `pendingFile` (`.claude/gw.json`; por defecto `docs/records/pending.md`): decisiones de la persona que bloquean algo, problemas conocidos, ideas sin planificar. Se añade y se quita allí; `handoff.py move-pending` rehace esta línea y `handoff.py add-pending "texto"` añade sin leer el archivo.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `python3 -B -m unittest discover -s tests`, `python3 .claude/gw/scripts/config.py validate`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
