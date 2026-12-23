<!-- galivelop-workflow v0.11.0 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/0.1.0-ddd` (sale de `v/0.1.0`) |
| **Fase / tarea** | 0.1.0: GVV-15, montaje de sonido; plan general aprobado en `docs/plans/maquetador.md` |
| **Último punto estable** | El commit «Fuentes dentro de cada pieza y pruebas de vídeo en CI»: 4 hallazgos de la revisión arreglados, check en verde; los menores, en `docs/records/pending.md` |
| **Siguiente paso** | Revisión del bloque de sonido (dac3818..373ca26) hecha: 0 graves, 6 medios, 5 leves (los leves, en `docs/records/pending.md`). **En curso, sin subir:** arreglos de los 6 medios en `sound.mjs`, `video.mjs`, `cartela.mjs` y sus pruebas (más de 93 tramos de voz, cartela con `music.*` y a −14 LUFS, pico tras codificar y sonido antes de dibujar, `check` mide el MP4, `::after` tardío, 8 reglas sin prueba); el commit lleva `Findings: 6`. Después, GVV-9 (guion gráfico). GVV-6 (`P-k242e3`): esperar el guion nuevo de social-manage, en el formato de `docs/encargo.md`. Tarkor, prioridad baja: música pedida (`P-ghffwg`). Abiertas: Q-4, Q-5 y si la cuenta de YouTube tiene «funciones avanzadas» |
| **Check** | `python3 -B -m unittest discover -s tests`, `python3 .claude/gw/scripts/config.py validate`: verde (53 pruebas, unos 2 min) |

## Decisiones de la persona (2026-12-22)

- La regla «Nunca en pantalla» dice «clientes y empresas ajenas», sin nombres de empresas; el historial de git no se reescribe.
- `main` se crea esta vez sin retro; la primera retro completa, en el PR `v/0.1.0` → `main`.

## Avisos por gvsd

Enviados el 2026-12-22, sin respuesta aún: A-93ev87, A-xwfb4k, A-cc9kjv, A-akg0nq, A-zqcq88, A-w1g6v3, A-a6nkty, A-1vgrkf (social), A-brrnen (imagen), A-9z2d9s (música), A-ftk5n0 (voz).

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
