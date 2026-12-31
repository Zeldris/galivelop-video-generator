# Vídeo: lo propio de este proyecto

Lo lee la skill `gw-media-video`. Carpeta de las piezas: `content/proyectos/<slug>/`.

- **Antes de montar:** el guion gráfico y la miniatura salen de la skill `gvv-guion-grafico`, y se aprueban antes de animar.
- **Lo que comenta la persona:** se apunta al momento y se clasifica con ella al cerrar la ronda; ningún montaje empieza sin `python3 scripts/metodo.py comprueba <pieza>` en regla ([`docs/metodo.md`](../../docs/metodo.md)).
- **Brand:** el `docs/marca.md` del repo del que trata el vídeo (con `git show origin/main:docs/marca.md`); sin él, `../Portal-Galivelop/docs/marca.md`. El de este repo solo vale para vídeos de GVSocial.
- **Destinos:** en redes, `workshop`, `release`, `demo`, `figure` y `brand`, nunca `commercial`, que va solo a galivelop.com.
- **Playwright:** `export GW_PLAYWRIGHT_DIR="$(realpath ../galivelop)"`.
- **Efectos, 3D y animación:** se piden a `gvag` (galivelop-anime-generator) por capas y con sus tiempos (D-17 de [`docs/ddd.md`](../../docs/ddd.md)); aquí, como mucho, un boceto.
- **Generadores locales:** las imágenes no se generan aquí: se piden a `gvig` y se montan con `scripts/imagenes.py` ([`docs/imagenes.md`](../../docs/imagenes.md)); voces con `PYTHONPATH="$(realpath ../galivelop-voice-generator)" python3 -m gvoice`.
- **Entrega:** el `.mp4`, su portada y, si la pieza la tiene, `media/miniatura.jpg` ([`docs/miniatura.md`](../../docs/miniatura.md)), con el mismo nombre (`AAAA-MM-DD-<tema>`), a la carpeta de contenidos de `content/README.md` de `galivelop-social-manage`, `<proyecto>/videos/por-publicar/`.
- **Entrada y cierre:** los pone este repo sobre el vídeo terminado; qué tipo lleva el faro, cuál la cartela y cuál un cierre dentro de la pieza, en [`docs/video-guide.md`](../../docs/video-guide.md#entrada-y-cierre-por-tipo). A `por-publicar/` va el acabado: con el [faro](../../content/marca/faro/README.md), en `-faro.mp4`; con la [cartela](../../content/marca/cartela/README.md) y la línea de su tipo, en `-cartela.mp4`. La portada es la de la pieza, sin ese final.
- **Nunca en pantalla:** clientes y empresas ajenas, correos, precios ni personas reales. Los modelos y herramientas que usamos y nombra el guion no son empresas ajenas.
- **Marca común:** celeste `#1aa6df`, hondo `#0072a8`, tinta `#13212b`; chaflán, nunca esquinas redondeadas; sin degradados ni desenfoques propios. Títulos en Big Shoulders Display, mayúsculas; datos en JetBrains Mono. Fuentes en `../galivelop/node_modules/@fontsource-variable/` y `../Portal-Galivelop/node_modules/@fontsource-variable/`; logo en `../galivelop/public/marca/gv-logo.svg`.

Aspecto por defecto; lo que diga la marca del repo manda:

| | Redes y Portal | Comercial |
|---|---|---|
| Destino | Portal y redes | galivelop.com |
| Fondo | papel `#fbfcfd` con retícula de 24 px | `#0d171e`, superficie `#111f29`, filete `#2b3d49` |
| Texto | Literata | IBM Plex Sans; tinta `#e6eef3`, secundaria `#9fb2bf` |
| Voz | primera persona; enseña lo que salió mal | «nosotros» y tuteo; sereno, sin exclamaciones |
| Cierre | dónde leer las pruebas | una acción y `galivelop.com` |
| Oferta | ninguna | solo lo que `../galivelop/src/i18n/texts/` ofrece hoy |

**Estilo de referencia** (aprobado por la persona el 2026-12-22): `content/proyectos/galivelop-terminal/2026-12-22/02-demo-barras/`.

Motivos aprobados ese día, mientras no estén en la marca de cada repo: GVTerm, barras vivas que suben y bajan; GVADE, paneles que
encajan; GVSDealer, un mensaje que viaja de un repo a otro; GVMarketplace, piezas en un estante; GVSocial, en `docs/marca.md`.
El «no anima nada» de GVTerm rige solo dentro de la terminal que se enseña. Arte: `../Portal-Galivelop/public/proyectos/<repo>/portada.webp`.

Anteriores a ese estilo (sirven de datos y marca, no de aspecto): `content/proyectos/galivelop-image-generator/2026-12-22/01-video-taller/` y `content/proyectos/galivelop-workflow/2026-12-22/01-video-comercial/`.
