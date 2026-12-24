<!-- galivelop-workflow v0.11.0 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/0.1.0-ddd` (sale de `v/0.1.0`) |
| **Fase / tarea** | 0.1.0: GVV-9, presentación del canal, animada sobre el guion gráfico aprobado (Q-28, Q-29); plan general aprobado en `docs/plans/maquetador.md` |
| **Último punto estable** | La fusión del comprobador del plan por escena (GVV-28), revisado; los leves, en `docs/records/pending.md` |
| **Siguiente paso** | GVV-9 y GVV-29: **imagen aprobada**, con galivelop.com en la entrada y logo y enlace en el cierre (`P-gh7ncq`, entregada). **Música recibida y comprobada** (`P-h7jkhy`, cerrada), aprobada por la persona de oído y copiada en `video/music.wav` de los dos vídeos. Falta montarla: en `video/sound.json`, `margin` 15 (no 18: la persona la pidió más alta) y `musicMarks` `473df50c` (es) y `45b2f6b6` (en); luego `render` y `marca/une.sh`. **Crédito obligatorio** en `share.md` de los dos: «Salamander Grand Piano, Alexander Holm, CC BY 3.0 (https://creativecommons.org/licenses/by/3.0/), modificado: ecualizado y mezclado». El audio no se sube a git ni se publica suelto (decisión de la persona). Falta por llegar el sonido de la entrada y el cierre (`P-afnkdj`), en do mayor; elige la persona de oído. Si se mueve un corte, avisarles. Cerrar `P-aaxqv7` cuando llegue su entrega. Al acabar, entregar `P-k242e3` a `gvsm` con lo aprendido (Q-26): la persona prefirió empezar con la entrada, y el final lleva enlace, con el botón debajo. **Solo en local** (Q-14): `content/proyectos/galivelop/2026-12-23/`; borradores en `media/borrador.mp4` |
| **Check** | `python3 -B -m unittest discover -s tests`, `python3 .claude/gw/scripts/config.py validate`: verde (98 pruebas, unos 3 min) |

## Decisiones de la persona (2026-12-22)

- La regla «Nunca en pantalla» dice «clientes y empresas ajenas», sin nombres de empresas; el historial de git no se reescribe.
- `main` se crea esta vez sin retro; la primera retro completa, en el PR `v/0.1.0` → `main`.

- **2026-12-23: quien pide un vídeo es el cliente.** Se construye todo lo que pide, o mejor, sin perder nada; nuestras guías recomiendan y no ponen
  topes. Los modelos y herramientas que usamos no son «empresas ajenas». Aplicado en `scripts/encargo.py`, `docs/encargo.md`, la guía y el DDD.

## Avisos por gvsd

Enviados el 2026-12-22, sin respuesta aún: A-93ev87, A-xwfb4k, A-cc9kjv, A-akg0nq, A-zqcq88, A-w1g6v3, A-a6nkty, A-1vgrkf (social), A-brrnen (imagen), A-9z2d9s (música), A-ftk5n0 (voz).

Recibido el 2026-12-23: A-56q3cg (`gvrun`, turnos de GPU y CPU), visto. **Aplicado con el sí de la persona:** `checkWrapper` en `.claude/gw.json` pide turno
de CPU para el check, y `AGENTS.md` dice que el `check` y el `render` de un vídeo van con `gvrun hold cpu --app gvvideo`. Un `push` puede esperar turno.

## Para la próxima publicación

El primer commit: flujo, skill de vídeo, piezas de prueba y licencias.

## Hecho (5 últimas)

1. 2026-12-23 — GVV-7: `check` rechaza lo que pinta sobre un `<img>` sin `data-over`; `02-demo-barras` y `01-video-taller` (image-generator) no lo pasan hasta declararlo.
2. 2026-12-22 — 4 hallazgos de la revisión: fuentes y licencias dentro de cada pieza, `ciInstall` con ffmpeg y Playwright, las pruebas de vídeo fallan en CI si falta una herramienta y encuentran Playwright desde un worktree.
3. 2026-12-22 — investigación de campo en `docs/research/video-campo-2026-12.md`; `gvsd` dado de alta.
4. 2026-12-22 — instalado Galivelop-workflow v0.11.0 con licencia dual.

## Pendiente

Lo pendiente está en el archivo de `pendingFile` (`.claude/gw.json`; por defecto `docs/records/pending.md`): decisiones de la persona que bloquean algo, problemas conocidos, ideas sin planificar. Se añade y se quita allí; `handoff.py move-pending` rehace esta línea y `handoff.py add-pending "texto"` añade sin leer el archivo.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `python3 -B -m unittest discover -s tests`, `python3 .claude/gw/scripts/config.py validate`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
