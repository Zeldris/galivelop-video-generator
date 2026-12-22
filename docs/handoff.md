<!-- galivelop-workflow v0.11.0 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/gvvg-init` |
| **Fase / tarea** | Repo montado y en GitHub; investigación y revisión del DDD en curso |
| **Último punto estable** | `e8b8c4c`: flujo, skill de vídeo y piezas de prueba, check en verde |
| **Siguiente paso** | Mandar por `gvsd` los avisos a los repos que necesiten vídeos y revisar `docs/ddd.md` con la persona. Falta crear `main` en GitHub (lo decide la persona) |
| **Check** | `python3 -B -m unittest discover -s tests`, `python3 .claude/gw/scripts/config.py validate`: verde (21 pruebas, unos 5 min) |

## Para la próxima publicación

El primer commit: flujo, skill de vídeo, piezas de prueba y licencias.

## Hecho (5 últimas)

1. 2026-12-22 — investigación de campo en `docs/research/video-campo-2026-12.md`; `gvsd` dado de alta.
2. 2026-12-22 — instalado Galivelop-workflow v0.11.0 con licencia dual.

## Pendiente

Lo pendiente está en el archivo de `pendingFile` (`.claude/gw.json`; por defecto `docs/records/pending.md`): decisiones de la persona que bloquean algo, problemas conocidos, ideas sin planificar. Se añade y se quita allí; `handoff.py move-pending` rehace esta línea y `handoff.py add-pending "texto"` añade sin leer el archivo.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `python3 -B -m unittest discover -s tests`, `python3 .claude/gw/scripts/config.py validate`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
