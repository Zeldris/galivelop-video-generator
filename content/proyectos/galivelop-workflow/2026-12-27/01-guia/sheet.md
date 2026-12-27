# Guía de Galivelop-workflow (GVV-51, P-58ed0n)

Vídeo de YouTube para desarrolladores, 1920x1080, `demo`. **Solo guion gráfico mudo: sin aprobar, sin animar.** Guion:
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

Las órdenes `$ git commit`, `$ git push` y `$ git push origin main` no están en las salidas: son las que las producen.
«# ahora con «Siguiente:»», los rótulos y los títulos son texto nuestro.

## Ritmo

Narración entregada (es 01, 02, 04, 05, 09): 7,8 / 9,8 / 11,8 / 8,6 / 6,6 s. Estimadas por palabras, a 2,6 por segundo:
03, 16,5; 06, 12,3; 07, 7,7; 08, 10,7. Suma 92 s de voz; con pausas, **96 s** (no 85). Tiempos en `video/cuts.js`.

## Miniaturas

`video/miniatura.html`, `data-v`: **a** «Sigue donde iba» (recomendada, la del plan), **b** «¿Por dónde íbamos?»,
**c** «No empieza de cero». En `media/miniatura-{a,b,c}.jpg`; a 336 px, en `video/work/`.

## Falta

Inglés (`T.en` en `video/index.html`, con las salidas `en-*`), lectores en frío, animar, voz y música (pedida fuera).
