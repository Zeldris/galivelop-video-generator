# La marca de cada proyecto y el parecido de los vídeos

Investigación del 2026-12-22. Fuentes leídas en `origin/main` de cada repo (solo lectura). Rutas relativas a
`Desarrollos/`. Abreviaturas: **P** = `Portal-Galivelop/docs/marca.md`; **IG** =
`galivelop-image-generator/docs/marcas/`; **Sk** = `galivelop-social-manage/.claude/skills/gw-media-video/`.

## Conclusión

- **Las hojas sí son casi iguales en la base** (letra, neutros, chaflán, prohibiciones): es herencia declarada. Cambia el
  **acento** (todos distintos, varios azules cercanos) y, donde está escrito, el **motivo**.
- **Lo que distingue a cada proyecto existe y no se usó**: ilustración propia en grabado, monograma con su color y
  motivo en las hojas del generador.
- **Dos de los tres vídeos ni siquiera usan el acento de su proyecto**: van en el celeste de la casa.

## 1. Comparación por proyecto

Familia (se hereda salvo que se diga): papel `#fbfcfd` / noche `#0d171e`, tinta `#13212b` / `#e6eef3`; Big Shoulders
Display, Literata, JetBrains Mono; chaflán 10/14/28 sin radios; 200 ms y desplazamiento de 2-3 px (P:18-22, P:42-58,
P:118-135). Regla de diseño: de cada proyecto solo entra su acento, «donde el Portal usa el alga: nunca su paleta
entera» (P:82-83).

| Proyecto | Acento | Tema, fondos | Letra | Forma y movimiento propios | Motivo o metáfora propia |
|---|---|---|---|---|---|
| Portal (familia) | `#1aa6df` / `#0072a8` | claro; retícula 24 px | la de familia | animación del flujo (P:58) | carta náutica; «el mar pone el dónde, la tecnología el qué» (IG `portal/hoja.md`:57) |
| Empresa (`galivelop/docs/marca.md`) | celeste, único color (:26) | oscuro (:26) | **IBM Plex Sans** (:27) | barras planas y bandas, sin retícula (:28); entrada por líneas 600 ms (:31); una idea por pantalla (:32) | foto y capturas reales (:30) |
| ADE (`galivelop-ade/docs/marca.md`) | petróleo `#0097ac` (:18-27) | oscuro (:36-38) | heredada (:76-82) | sin spinners ni parpadeo (:72-74); retícula solo en vacíos (:89) | hoja: **no hay** (IG `galivelop-ade/hoja.md`:35); arte: baliza y tres boyas (P:274) |
| GVTerm (`galivelop-terminal/docs/marca.md`) | índigo `#6C5CE7` (:20-24) | terminal oscuro; verde y ámbar propios (:39-47) | Mono; sin Literata en terminal (:103-104) | banda índigo (:91-93); **no anima nada** (:120) | hoja: **no hay** (IG `galivelop-terminal/hoja.md`:31); arte: ventana con barco de papel |
| Marketplace (`galivelop-marketplace/docs/marca.md`) | ninguno en su hoja (:5); `#1a85c8` en P:563 | las del Portal | copia byte a byte (:9-20) | distintivo «Beta» (:36) | arte: muelle, cajas selladas, balanza y baliza (P:563, P:566) |
| GVSDealer (`galivelop-shared-dealer/docs/marca.md`) | azul acero `#4391d7` (:15-25) | oscuro por defecto (:32-33) | sin Big Shoulders (:97) | sin sombras ni transiciones (:106, :112) | **no hay** (IG `galivelop-shared-dealer/hoja.md`:34); arte: boyas, botella, faro |
| Voice (`galivelop-voice-generator/docs/marca.md`) | frambuesa `#d9467a` (:14-19) | del Portal | del Portal | toma elegida marcada con forma (:21-22) | **la onda como dato** (:26; IG `galivelop-voice-generator/hoja.md`:294-299); arte: boya de campana con ondas |
| Image Generator (IG `galivelop-image-generator/hoja.md`) | violeta `#7C5CD6` (monograma) | del Portal | del Portal | marcos de esquina viva (:351) | **ventana con miniaturas y una elegida** (:345); arte: láminas flotando |
| Workflow (IG `galivelop-workflow/hoja.md`) | cobalto `#3D6FD9` (P:95-96) | del Portal | del Portal | nodos redondos y líneas que se bifurcan (:358) | **el relevo como historial de commits** (:43, :353); arte: cadena de boyas con visto |
| Developer (IG `galivelop-developer/hoja.md`) | `#0E9A93` (P:98-99) | del Portal | del Portal | ventana de terminal y rama (:48) | **barco de papel**; terminal y rama que vuelve revisada (:47-48, :313) |
| Evaluator (`galivelop-evaluator/docs/design/marca/hoja.md`, **sin aprobar**, :9) | verde nivel `#b4c424` (:30) | del Portal | del Portal (su interfaz usa la del sistema, :163) | un chaflán de 14 px (:164) | **la medida que deja rastro**: dial, nivel, regla de mareas (:33, :173-174, :234-247) |
| GVSocial (`galivelop-social-manage/docs/marca.md`) | turquesa `#0ca387` (:17-21) | sigue al sistema (:29) | heredada (:39) | 200 ms (:41-42) | **ninguno escrito** |

Heredado en todos: letra, neutros, chaflán, «sin rojo» y lo prohibido. Propio: acento, monograma y tema por defecto;
el motivo vive en las hojas del generador, no en los `docs/marca.md` (salvo Voice).

Aviso: las hojas de IG conservan apartados de la identidad anterior (líneas de luz, halos, degradados, radios; por
ejemplo IG `galivelop-developer/hoja.md`:314). No valen: rige «Identidad vigente» (misma hoja, :11 y :36).

## 2. Qué limita un vídeo con más presencia

| Regla (literal) | Dónde | A qué se refiere |
|---|---|---|
| «sin degradados, resplandores ni desenfoques» | P:18; `galivelop/docs/marca.md`:14-15 | núcleo común: toda la marca |
| «chaflán (10, 14 y 28 px), nunca esquinas redondeadas; líneas antes que sombras» | P:20 | núcleo común |
| «curva `cubic-bezier(0.2, 0.7, 0.3, 1)`, 200 ms al pasar» | P:21 | interfaz (habla de pasar el ratón) |
| «Nada que se mueva solo, salvo la animación del flujo» | P:57-58 | web del Portal |
| «Toda la web va con esta hoja» | P:68 | alcance: la web |
| «Única excepción: lo que enseña cada proyecto [...] (galerías, capturas, **vídeos**, su propio arte), dentro de su contenedor» | P:72-74 | el contenido de un vídeo queda fuera del marco |
| «nada con degradado, resplandor o esquina redonda» | P:344 | imágenes pedidas al generador |
| «nada infinito»; entrada «600 ms, 80 ms entre líneas» | `galivelop/docs/marca.md`:18-19, :31 | web de empresa; admite entradas amplias |
| «GVTerm no anima nada, ni spinners ni parpadeo» | `galivelop-terminal/docs/marca.md`:120 | su pantalla (:117-118 habla del Instalador y la pantalla) |
| «GVTerm no suena [...] Se reabre si hay un vídeo de presentación con locución» | misma hoja, :144-145 | afecta a la voz de un vídeo de GVTerm |
| «Sin ruedas de carga, parpadeos» y sin animar el texto | `galivelop-ade/docs/marca.md`:72-74; GVSDealer :112 | interfaz |
| «sin degradados ni desenfoques propios» | `.claude/gw/gw-media-video.md`:11 | **toda pieza de vídeo** |
| «one idea per screen»; «cut words before adding seconds»; «Everything else stays still» | Sk `FORMAT.md`:19, :23 | toda pieza de vídeo |

Ninguna hoja define reglas de vídeo. **No prohíben**: transiciones entre escenas, movimiento de cámara, planos grandes de
color, ilustración a pantalla completa, capas, parallax, monogramas animados. Lo que más frena es la skill, no la marca.
Si las prohibiciones de interfaz (GVTerm, ADE) deben regir sus vídeos es una decisión de la persona; recomendación: solo
dentro de la pantalla que se enseña.

## 3. Materiales que ya existen

Ilustraciones en `Portal-Galivelop/public/proyectos/<slug>/` (WebP; `portada` 1600×900, `proxima` 720×405; todas sobre
el mismo mar grabado, con un objeto distinto). Monogramas SVG 128×128 en `public/marca/monogramas/<slug>.svg`. Bases
sin texto para `og` 1200×630 en `tools/og/fuentes/<slug>/`.

| Proyecto | Arte (peso) | Además |
|---|---|---|
| ADE | `proxima.webp` (79 KB) | sin capturas ni grabaciones |
| GVTerm | `portada.webp` (274 KB), `og.jpg` (204 KB) | `galivelop-image-generator/entregas/galivelop-terminal/` (15 archivos, 1,7 MB); narración mp3 es/en/gl; capturas en texto con tmux (así salió la demo) |
| Marketplace | `proxima.webp` (81 KB); la portada de P:566 no está en `origin/main` | `entregas/galivelop-marketplace/` (7, 9,4 MB); sin monograma en la carpeta del Portal |
| GVSDealer | `proxima.webp` (83 KB) | `galivelop-shared-dealer/docs/marca/steam/`: fondo 1920×620 (2 MB), cápsula 600×900, grabado `r3-cabecera-q2013.png` (1,8 MB) |
| Voice | `portada.webp` (323 KB), `proxima.webp` (71 KB) | narración mp3; muestra `examples/sample-es.wav` |
| Image Generator | `portada.webp` (273 KB) | `piloto/`: series de rondas (antes y después); narración mp3 |
| Workflow | `portada.webp` (220 KB), `flujo.webp` (1600×1000), `arquitectura`, `fases`, `pre-push`, `sesion`, `subagentes`, `versiones.webp` (46-62 KB) | SVG en `docs/diagramas/gw-*.svg`; animación `src/components/AnimacionFlujo.tsx`; narración mp3 |
| Developer | `public/productos/galivelop-developer/gd-harness.webp`; `tools/og/fuentes/galivelop-developer/` | `docs/diagramas/gd-harness.svg` (claro y oscuro) |
| Evaluator | `tools/og/fuentes/galivelop-evaluator/` | `docs/diagramas/gve-evaluacion.svg` |
| GVSocial | solo monograma | piezas publicadas en `content/`; páginas de `gvsm serve` para capturar |
| Familia | `public/marca/`: tres faros 1600×900 (desarrollo, diseño, publicado), `isobatas.svg`, `rosa-vientos.webp`, `sello.webp` | |

`Portal-Galivelop/capturas/` (127 MB, sin versionar) tiene capturas de las páginas de casi todos. No se han encontrado
grabaciones de interfaz (mp4, gif, cast) versionadas en los repos mirados.

## 4. Los tres vídeos de prueba

`content/proyectos/<proyecto>/2026-12-22/*/video/index.html`: taller de Image Generator (25 s), demo de GVTerm (25 s),
comercial de Workflow (21 s).

| Aspecto | Qué comparten | Origen |
|---|---|---|
| Titulares | Big Shoulders 800, mayúsculas, 150-300 px, arriba o a la izquierda a 96-112 px (los tres) | marca (letra) + skill (`FORMAT.md`:20) |
| Datos | JetBrains Mono (los tres) | marca |
| Fondo | `#0d171e` plano en dos; papel con retícula en el taller | marca de familia + tabla por defecto de la nota (:13-19) |
| Color | celeste en taller y comercial; índigo apenas en la demo (números, subrayados, cierre) | **fallo de aplicación**, no de la marca |
| Composición | título grande y debajo o al lado una sola caja; un plano, sin capas ni fondo ilustrado | skill (`FORMAT.md`:19) y agente |
| Animación | `kit.show` (subida de 28 px y fundido) para casi todo; el mismo sello `scale 1.5-.5n` en taller y comercial | skill (`scripts/kit.js`, `FORMAT.md`:23) y agente; la curva de marca no se usa (`kit.js` usa cúbicas propias) |
| Transiciones | corte seco (`kit.scenes`); algún barrido aislado | skill (`kit.js` no ofrece ninguna) |
| Música | el mismo sintetizador; demo y comercial con 120 BPM y los mismos cuatro acordes | skill (`scripts/synth.mjs`) y agente |
| Arte propio | ninguna portada ni motivo; monograma solo al cierre (demo y comercial) | skill |

Causas, por orden:

1. **La skill no pide el motivo ni la ilustración.** La tabla de Sk `BRAND.md`:15-23 recoge acento, fondos, letra, logo,
   formas, voz y prohibiciones: todo lo que la familia comparte y casi nada de lo que distingue. Lo ausente se rellena
   con «the family's» (:18-21).
2. **No encuentra las hojas propias.** Busca `marca.md` o `brand.md` (Sk `BRAND.md`:6); las de Workflow, Image Generator
   y Developer son `docs/marcas/<slug>/hoja.md`, y la de Evaluator `docs/design/marca/hoja.md`. La nota manda ir al
   Portal cuando no hay `docs/marca.md` (`gw-media-video.md`:5). Workflow no tiene; el generador solo tiene uno de
   interfaz (`docs/interfaz/marca.md`, borrador).
3. **La nota impone un aspecto por defecto por destino** (`gw-media-video.md`:9-19), igual para todos los proyectos.
4. **Las fichas no siguieron el paso 1**: solo la de la demo tiene `## Brand` (Sk `SKILL.md`:19-20).
5. La marca explica letra, neutros y chaflán; no explica la falta de ilustración, color propio, capas ni transiciones.

## Qué cambiar (propuesta, sin aplicar)

1. En la nota o en `BRAND.md`: ruta de la hoja de cada proyecto, también las de IG y Evaluator.
2. Filas nuevas obligatorias en `## Brand`: motivo, arte disponible (ruta) y monograma; que `check` falle sin ellas.
3. Una portada o motivo a pantalla completa por vídeo y el acento del proyecto en un plano grande.
4. En `kit.js`: barridos, bandas y movimiento lento sobre imagen, sin degradados ni desenfoques.
5. Decidir si Workflow comercial va con la línea de empresa (celeste) o con su cobalto.
6. Completar el motivo de ADE, GVTerm, GVSDealer, Marketplace y GVSocial.

## No comprobado

- Las imágenes solo se vieron en una hoja de contactos: nueve portadas o tarjetas y las tres carátulas; los vídeos no se
  reprodujeron ni se escucharon.
- No se miraron los `.cast` o vídeos sin versionar fuera de las carpetas revisadas, ni los repos sin hoja en el encargo.
- Los pesos y medidas salen de los índices de git y de las tablas de las hojas; no se midió cada archivo.
