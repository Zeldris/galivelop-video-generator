# Demo: ver qué hace tu máquina, con barras

Segunda versión de [la primera](../01-demo-procesos/sheet.md), que la persona vio pobre: cámara, ilustración, motivo y menos texto.

Prueba de `gw-media-video` (SM-124). `demo`, 25 s, 1920×1080, es. Sin publicar.

- **Tema, tipo, duración y contenidos:** elegidos por la persona el 2026-12-22 (los cuatro, la opción recomendada).
- **Contenidos:** pantallas copiadas por el agente de una captura real; sin voz. Ilustración: la portada pública de GVTerm en el Portal.

Se hizo con música por código, retirada en GVV-40: para volver a renderizarla hay que pedir su música.

## Brand

| Dato | Valor | Fuente (`galivelop-terminal` @ `adf1bed`) |
|---|---|---|
| Acento | vivo `#6C5CE7` en barras; `#8f82ee` en texto sobre oscuro | `docs/marca.md`, «Acento: índigo» |
| Fondo, tinta, secundario, filete | `#0d171e`, `#e6eef3`, `#8fb09e`, `#2b3d49` | «Paleta de terminal» |
| Estados, siempre con icono | ✓ `#3fb27f`, ● `#1aa6df`, ◌ `#e0a526`, ✗ `#e0559a` | «Estado y Nivel» |
| Tipografías | JetBrains Mono en terminal; Big Shoulders Display en títulos | `docs/marca.md`; `installer/app/fuentes/`, copiadas con su licencia OFL en `video/fonts/` |
| Logo | símbolo GVT | `installer/app/iconos/fuente.svg` |
| Ilustración | mar grabado con monitor | `Portal-Galivelop/public/proyectos/galivelop-terminal/portada.webp` |
| Motivo | barras vivas, aprobado por la persona el 2026-12-22 | aún no está en `docs/marca.md` |
| Movimiento | «no anima nada» rige solo dentro de la terminal que se enseña (decisión de la persona, 2026-12-22) | `docs/marca.md:120` |
| Formas y voz | rectas, sin sombras ni degradados; tuteo y frases cortas | `docs/marca.md` |

## Verified facts

| Dato | Fuente |
|---|---|
| Filas, cifras y tiempos de las tablas | captura propia con tmux a 62 columnas, 2026-12-22: Claude Code 2.1.355 y GVTerm en una carpeta vacía, con cuatro procesos de prueba |
| `/gvterm procesos` abre esa vista | la misma captura |
| Un proceso terminado muestra su pico (`pico 204 MiB`) | la misma captura; `CHANGELOG.md`, 1.4.0 |
| La lista de procesos es solo para Linux | `CHANGELOG.md`, 1.4.0 |
| La vista existe desde la 1.4.0 | `CHANGELOG.md`, 1.4.0 (T60, T61) |
| GVTerm 1.5.1 publicada el 2026-12-20; repositorio público | `gh release view v1.5.1` |

Recortes: se quitan el marco, la leyenda, las columnas de la derecha y la lista de procesos. Dentro de la terminal, las filas entran
escalonadas y un realce las recorre: es efecto del vídeo. Las barras no existen en GVTerm: dibujan sus cifras a escala, y el vídeo
lo dice.
Versión: la captura salió con el GVTerm de desarrollo (1.6.0) cargado junto al 1.5.1 instalado; no se ha comprobado que la
1.5.1 la dibuje igual. En pantalla solo se afirma que la vista existe desde la 1.4.0. Antes de publicar, repetir la captura
con la versión publicada.
