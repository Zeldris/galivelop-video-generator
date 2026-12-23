<!-- galivelop-workflow v0.11.0 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/0.1.0-ddd` (sale de `v/0.1.0`) |
| **Fase / tarea** | 0.1.0: GVV-3, revisar el DDD |
| **Último punto estable** | El commit «Fuentes dentro de cada pieza y pruebas de vídeo en CI»: 4 hallazgos de la revisión arreglados, check en verde; los menores, en `docs/records/pending.md` |
| **Siguiente paso** | GVV-3 en curso: la persona responde Q-3 a Q-6 (`docs/questions.md`), de una en una, empezando por Q-3. Después, en `docs/ddd.md`: sus respuestas, el tipo `presentation` que falta, el hito 1 (el guion lo escribe social-manage) y el paso de guion en el recorrido. GVV-6 (`P-k242e3`, aceptada): guion nuevo en el hilo (2026-12-22, borrador 2 sin aprobar, unos 2 min, con voz): se puede empezar la **prueba de las escenas 8-10** en español, A con voz y B con rótulos, sin cartela; sin locución todavía (`P-y9gw47`), solo B y boceto de planos. Capturas pedidas en `P-rm65sz`, recortes en `P-e29cfc`. El vídeo entero, con el guion aprobado. Prueba B montada (32 s) en `content/proyectos/tarkor/2026-12-23/01-icono-diez-intentos/`, **solo en este equipo** (excluida en `.git/info/exclude`: repo público y guion sin aprobar); falta que la persona la vea y decida si se avisa a social-manage de dos hechos que no cuadran (causa de la moneda; notas de q1506 y q1507) |
| **Check** | `python3 -B -m unittest discover -s tests`, `python3 .claude/gw/scripts/config.py validate`: verde (21 pruebas, unos 5 min) |

## Decisiones de la persona (2026-12-22)

- La regla «Nunca en pantalla» dice «clientes y empresas ajenas», sin nombres de empresas; el historial de git no se reescribe.
- `main` se crea esta vez sin retro; la primera retro completa, en el PR `v/0.1.0` → `main`.

## Avisos por gvsd

Enviados el 2026-12-22, sin respuesta aún: A-93ev87, A-xwfb4k, A-cc9kjv, A-akg0nq, A-zqcq88, A-w1g6v3, A-a6nkty, A-1vgrkf (social), A-brrnen (imagen), A-9z2d9s (música), A-ftk5n0 (voz).

## Para la próxima publicación

El primer commit: flujo, skill de vídeo, piezas de prueba y licencias.

## Hecho (5 últimas)

1. 2026-12-22 — 4 hallazgos de la revisión: fuentes y licencias dentro de cada pieza, `ciInstall` con ffmpeg y Playwright, las pruebas de vídeo fallan en CI si falta una herramienta y encuentran Playwright desde un worktree.
2. 2026-12-22 — investigación de campo en `docs/research/video-campo-2026-12.md`; `gvsd` dado de alta.
3. 2026-12-22 — instalado Galivelop-workflow v0.11.0 con licencia dual.

## Pendiente

Lo pendiente está en el archivo de `pendingFile` (`.claude/gw.json`; por defecto `docs/records/pending.md`): decisiones de la persona que bloquean algo, problemas conocidos, ideas sin planificar. Se añade y se quita allí; `handoff.py move-pending` rehace esta línea y `handoff.py add-pending "texto"` añade sin leer el archivo.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `python3 -B -m unittest discover -s tests`, `python3 .claude/gw/scripts/config.py validate`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
