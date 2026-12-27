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
| **En curso** | **GVV-42**: elegido B, «El organillo», con el cartón más estrecho (Q-67); cambios al final de `enfoques/b/enfoque.md` y `plan.json` hecho, en `content/proyectos/galivelop-music-generator/2026-12-27/01-solo-cambia-la-musica/`. Pedidos el organillo (`P-fnrhza`) y las notas (`P-qazc24`). **GVV-43**: enfoque A (Q-65; los cambios, al final de su `enfoques/a/enfoque.md`) y título «La voz que se comía los finales», propuesto en el hilo (Q-66). El mar y la boya, pedidos a `gvig` en `P-vshj44`. **GVV-32**: pasos 1 a 5 de `docs/plans/trailer.md` hechos; el 6, la muestra, espera `P-s2q7pr` (faro, aceptada) y `P-a3dayv` (música de 18 s: vista, sin aceptar). Presupuesto de compactaciones: 2. **GVV-47**: falta que Evaluator cierre `P-cj8xxg`. Propuestas W1 a W3, avisadas al flujo (`A-40w13f`) |
| **Siguiente paso** | **GVV-48 primero** (`P-2tbqrk`, entrega el 29, aceptada, rótulos aprobados, Q-68): la persona cambia a Sonnet medio; copiar en español `video/index.html` y `miniatura.html` de `content/proyectos/tarkor/2026-12-25/01-una-moneda/` sin tocar el inglés, con la nota «pedido original en inglés», render, `.srt`, alt y créditos, y entregar en `…/2027-01/c1/dibujo-una-moneda.*`. Mirar el emoji de Reputación: en `main` del juego (`d92c462f`, 12-08) sigue (`NavTabs.ts:40`). Después: **GVV-42**: al llegar `organillo` de `P-fnrhza`, mirarlo y contestar en ese hilo (hasta entonces no hacen lo demás). Mientras, montar los fijos con el boceto (paso 5 de `gvv-guion-grafico`). **GVV-43** (`P-fvh06d`): al llegar el `mar` de `P-vshj44`, mirarlo y contestar en ese hilo (hasta entonces no hacen lo demás); con todo, `imagenes.py monta` y paso 5 de `gvv-guion-grafico`. Falta el sí de social-manage al título; el final lo confirma la persona. En `P-d7sjvz` falta que social-manage diga si pide la figura de la fragua. GVV-32, paso 6, cuando lleguen `P-s2q7pr` y `P-a3dayv` (esta la acepta la persona en su repo). GVV-33 (Tarkor, `P-d71x96`): guion aprobado, no se monta hasta que lleguen los dibujos y la voz |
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
- `P-2tbqrk` (GVV-48): aceptada, viva.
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

1. 2026-12-27 — GVV-46: `scripts/copia.py` guarda en la SD lo que git no tiene y compara huellas (`docs/copia.md`).
2. 2026-12-27 — GVV-45: la bitácora, sin los avisos cerrados, que están en `docs/records/avisos-2026-12.md`.
3. 2026-12-25 — GVV-41: «It drew a coin», 26 s, entregado en `P-7yh927` con los textos nuevos de social-manage y la base A-5 cortada a medida. Lector en frío, 3/5; tras él, el segundo golpe de la escena 5 pasó de 3,4 a 4,5 s, sin otro lector. Antes del 12 de enero hay que mirar que Reputación siga con el emoji.
4. 2026-12-25 — GVV-31: esquemas y datos animados. `diagram.js` añade a `window.kit` trazo, enlaces, recorridos, barras y líneas (`FORMAT.md`, `docs/plans/esquemas.md`). Revisado: 1 grave y 3 medios, arreglados. La muestra interna gustó a la persona (Q-56).
5. 2026-12-25 — GVV-34: el Marcador. `scripts/marcador.py` apunta rondas y una nota general del 1 al 10 (D-15) y saca la tabla; `video.mjs render` apunta lo que tarda en `video/renders.jsonl` (`docs/marcador.md`). Revisado: 8 hallazgos; los 2 medios, arreglados; los 6 leves, en pendientes.

## Pendiente

Lo pendiente está en el archivo de `pendingFile` (`.claude/gw.json`; por defecto `docs/records/pending.md`): decisiones de la persona que bloquean algo, problemas conocidos, ideas sin planificar. Se añade y se quita allí; `handoff.py move-pending` rehace esta línea y `handoff.py add-pending "texto"` añade sin leer el archivo.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `python3 -B -m unittest discover -s tests`, `python3 .claude/gw/scripts/config.py validate`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
