# Vídeo corto de producto de software, por tipo

Investigación del 2026-12-22 para la skill [`gw-media-video`](../../.claude/skills/gw-media-video/TYPES.md).
Cada dato lleva su enlace. **[C]** = criterio nuestro, no dato. **[2]** = fuente secundaria o solo vista como extracto
del buscador (no se abrió la original). Lo de anuncios de pago no prueba nada sobre publicaciones normales.

## Resumen por tipo (todo [C], salvo lo que se cita abajo)

| Tipo | Duración | Momentos | Plano cada | Texto propio | Qué se ve | Sonido | Cierre |
|---|---|---|---|---|---|---|---|
| presentación | 30-45 s | 7-9 | 3-5 s | ≤45 palabras | producto en uso, 3 pantallas | música; voz opcional | nombre + dónde, 3 s |
| taller | 25-40 s | 6-9 | 3-5 s | ≤50 palabras | intentos fallidos, antes/después | música baja; voz propia ideal | lo aprendido + prueba |
| novedad | 15-30 s | 4-7 | 2-4 s | ≤25 palabras | el cambio funcionando | música con golpes | versión + dónde |
| demo | 20-40 s | 4-6 pasos | 4-6 s | 1 frase por paso | captura real con zoom | clics y teclas | resultado 3 s |
| dato | 10-15 s | 3 | 3-6 s | ≤20 palabras | la cifra hecha forma | un golpe en la cifra | método y límite |
| comercial | 15-30 s | 5-6 | 3-4 s | ≤35 palabras | problema y 2-3 pruebas | música sobria | una acción, ≥3 s |
| marca | 10-20 s | 3-5 | 3-5 s | ≤12 palabras | una sola metáfora | diseño sonoro | logotipo |
| interno | 30-90 s | según tareas | 5-10 s | el necesario | diagrama y pantallas | voz | qué hace cada uno |

## Lo que dicen los datos sobre la hipótesis

Hipótesis: «más presencia, menos texto, más contenidos, más transiciones y quizá más duración».

| Parte | Veredicto | Por qué |
|---|---|---|
| Más duración | **No en general** | LinkedIn: 7-15 s, hasta +300 % de vídeos completados ([guía, datos 2025](https://business.linkedin.com/marketing-solutions/success/best-practices/video-ad-tips)); la misma guía dice que los largos logran los mismos clics y vistas |
| | Matiz a favor | En 38 000 anuncios: ≤15 s para alcance, ≤45 s para interacción (demos, animación), ≤2 min para clics ([guía 2021](https://business.linkedin.com/content/dam/lem/business/en/advertise/ads/sponsored-content/Fundamental_Strategies_Video_Ads_LinkedIn_EMEA-Research_24Feb2021.pdf)) |
| Más transiciones | **No como tal** | Más cortes subieron activación y memoria sin cargar más ([Lang 2000, resumen](https://scholars.cityu.edu.hk/en/publications/the-effects-of-edits-on-arousal-attention-and-memory-for-televisi/) [2]), pero los cortes entre cosas sin relación empeoran la memoria ([Lang 1993](https://journals.sagepub.com/doi/10.1177/009365093020001001) [2]). Televisión, no interfaces |
| | Lo que sí se ve | Las piezas de Linear casi no tienen cortes secos: mueven cámara y funden (ver «Ejemplos medidos») |
| Menos texto | **Sí, con límite** | Se ve mucho sin sonido ([79 % según LinkedIn](https://business.linkedin.com/content/dam/lem/business/en/advertise/ads/sponsored-content/Fundamental_Strategies_Video_Ads_LinkedIn_EMEA-Research_24Feb2021.pdf)): hace falta texto, pero corto y apoyado en la imagen |
| Más contenidos y presencia | **Sí, por ejemplos y [C]** | Ningún estudio lo mide para software; los ejemplos vistos llenan el cuadro y mueven la interfaz |

## Ejemplos medidos

Bajados y mirados (12 fotogramas de cada uno) con `ffprobe` y `ffmpeg`. «Cortes» = cambios bruscos detectados
(umbral 0,08); en fondos oscuros cuenta de menos y un fundido no cuenta. La música no se ha podido escuchar.

| Pieza | Duración, tamaño | Cortes | Qué hace |
|---|---|---|---|
| [Linear, bucles en el chat](https://webassets.linear.app/files/ornj730p/production/9e1278d821662e7bea1b814dc3cbb89f28671943.mp4) | 30 s, 16:9 | 0 | se teclea una orden, el hilo crece solo; rótulos solo al final («Now available») y logotipo |
| [Linear, disparadores](https://webassets.linear.app/files/ornj730p/production/80f59b063433c661b3aeae3f613f0cf2a58d3a35.mp4) | 28 s, 16:9 | 2 | sin interfaz: un dial en 3D con profundidad; cada función es una muesca; una frase final y logotipo |
| [Linear, entornos](https://webassets.linear.app/files/ornj730p/production/3922f252288414570e31823dbfc947723a2e59a2.mp4) | 17 s, 4:3 | 0 | tres tarjetas de ajustes en 3D, cámara cerca y desenfoque; una frase de 6 palabras y logotipo |
| [Cursor, publicar apps](https://ptht05hbb1ssoooe.public.blob.vercel-storage.com/Cursor_PublishApps_15.mp4) | 24 s, 16:9, pista muda | 14 | unos 9 planos: título, orden tecleada, lista que se marca, ventana, diálogo, enlace vivo, logotipo |
| [Cursor, lienzos](https://cursor.com/marketing-static/changelog/cloud-agent-canvases-and-environments.mp4) | 23 s, 16:9 | 2 | una captura con zoom y paneos; arriba una frase por paso (4); tarjeta con dirección al final |
| [lazygit, README](https://github.com/jesseduffield/lazygit) | 11 y 17 s | 0 | terminal a pantalla completa, sin audio; rótulo de una línea con la tecla pulsada |

Los tres enlaces de Linear salen de su [registro de cambios](https://linear.app/changelog) y los de Cursor del
[suyo](https://cursor.com/changelog); pueden caducar.

**Comparado con las tres pruebas propias** (21-25 s, medidas y miradas igual) [C]: la duración es la misma que la de
Linear y Cursor. Cambia la puesta en escena: titular arriba y caja debajo en casi todos los planos, cámara quieta,
terminal pequeña dentro del cuadro y texto en todo momento. En dos de las tres, además, la misma plantilla y paleta.

## Plataformas

| Sitio | Dato | Fuente |
|---|---|---|
| LinkedIn | lo importante en los primeros 10 s; en un vídeo de ~30 s, la idea en los primeros 5; subtítulos grabados | [guía de anuncios](https://business.linkedin.com/marketing-solutions/success/best-practices/video-ad-tips) |
| LinkedIn | la atención cae pronto: unos 3,7 s por anuncio; una persona o humor al principio la alargan | [B2B Institute](https://business.linkedin.com/advertise/resources/b2b-institute/winning-the-b2b-buying-group-with-video) |
| LinkedIn | los GIF y bucles muy cortos, de lo peor en clics; el producto como protagonista rinde al final del embudo | [guía 2021](https://business.linkedin.com/content/dam/lem/business/en/advertise/ads/sponsored-content/Fundamental_Strategies_Video_Ads_LinkedIn_EMEA-Research_24Feb2021.pdf) |
| LinkedIn | formato: un anunciante ve ganar 16:9 ([Wilcox](https://ajwilcox.com/2025/10/31/what-video-format-performs-best-on-linkedin-ads-horizontal-vs-vertical-vs-square/)) y un panel ve ganar 1:1 ([Kiin](https://kiin.co/blog/linkedin-video-ads)): **sin resolver** | [2], de pago |
| X | 15 s o menos; marca y movimiento en los primeros 3 s; subtítulos, +28 % de tiempo visto | [vídeo](https://business.x.com/en/advertising/campaign-types/video-views), [creatividad](https://business.x.com/en/advertising/creative-best-practices) [2] |
| YouTube | anuncios: ir al grano, ritmo y encuadre cerrado, marca desde el principio, texto que refuerza el audio, una llamada a la acción; 95 % con sonido | [ABCD](https://support.google.com/google-ads/answer/14783551), [hoja](https://services.google.com/fh/files/misc/core_abcds_of_effective_creative.pdf) |
| Shorts | hasta 3 min, vertical | [ayuda](https://support.google.com/youtube/answer/10059070?hl=en) |
| Mastodon | un vídeo por publicación, 99 MB; **se recodifica a 1300 kbps como máximo** | [documentación](https://docs.joinmastodon.org/user/posting/) |
| Discord | 20 MB sin suscripción (subió desde 10) | [ayuda](https://support.discord.com/hc/en-us/articles/25444343291031-File-Attachments-FAQ) [2] |

- En vídeo alojado (no redes), cuanto más corto, más se ve: menos de 1 min, 50 % de media; los tutoriales cortos, 82 %
  ([Wistia 2025](https://www.prnewswire.com/news-releases/wistias-2025-state-of-video-report-shows-use-of-ai-in-video-production-more-than-doubled-over-last-year-302411243.html) [2];
  [método](https://wistia.com/blog/video-marketing-statistics)).
- El «80 % más de vídeos terminados con subtítulos» es lo que la gente **dice** en una encuesta, no una medida
  ([resumen](https://www.3playmedia.com/blog/verizon-media-and-publicis-media-find-viewers-want-captions/) [2]).
- No se encontró ningún estudio sobre cuántas transiciones poner, ni datos de retención de publicaciones normales en
  X o Mastodon.

**Formato [C]:** 16:9 para web, README y YouTube; para el muro de LinkedIn, probar 1:1 recompuesto (no recortado) y
comparar con las cifras propias. 9:16 solo si se va a Shorts.

## Por tipo

Todo es [C] apoyado en lo de arriba. Regla común: el segundo 0 ya enseña el producto o el resultado (nada de rótulo
sobre fondo vacío); la marca se reconoce desde el principio en pequeño; se entiende sin sonido.

- **Presentación (30-45 s).** 0-4 s: el producto haciendo lo más vistoso. 4-9: qué es y para quién (una frase). 9-32:
  tres usos reales de 7 s, cada uno acercando la cámara a lo que importa. 32-38: vista de conjunto. Últimos 3-5 s:
  nombre y dónde. Transiciones: la cámara pasa de una pantalla a otra en un mismo espacio. Ejemplo citado y no visto:
  what3words, 18 s con cámara y animación ([guía 2021](https://business.linkedin.com/content/dam/lem/business/en/advertise/ads/sponsored-content/Fundamental_Strategies_Video_Ads_LinkedIn_EMEA-Research_24Feb2021.pdf)).
- **Taller (25-40 s).** 0-3: el fallo en grande. 3-8: qué se quería. 8-28: tres o cuatro intentos, uno por plano, con
  la diferencia señalada (antes/después, tachado, cortina). 28-35: lo aprendido. 35-40: dónde está la prueba. Cortes
  secos entre intentos al compás: comparan. Sin ejemplo público comprobado.
- **Novedad (15-30 s; hoy 15-20).** 0-3: el cambio ya funcionando y su nombre. 3-20: uno a tres cambios. Final:
  versión y dónde, 3 s. Vistos: Linear bucles y Cursor publicar apps (tabla), ambos de 24-30 s.
- **Demo (20-40 s).** 0-3: la tarea en una frase sobre el resultado ya visible. 3-32: cuatro a seis pasos; una frase
  fija fuera de la interfaz, zoom al control, pulsación visible, sin saltos de estado. 32-40: resultado y conjunto.
  Sin transiciones decorativas. Vistos: Cursor lienzos, lazygit.
- **Dato (10-15 s).** 0-2: la cifra ya en pantalla, a todo tamaño. 2-8: se convierte en forma (barras, puntos que se
  cuentan, área) frente a su referencia. 8-12: cómo se midió. 12-15: el límite. Un solo plano que se transforma. Sin
  ejemplo comprobado.
- **Comercial (15-30 s).** 0-3: el problema visto, no escrito. 3-7: la promesa. 7-20: dos o tres pruebas en
  pantalla. 20-30: una acción quieta 3 s o más. Ritmo calmado, cortes limpios. Sin ejemplo comprobado.
- **Marca (10-20 s).** 0-3: una imagen que intriga. 3-14: se transforma hasta probar la idea. Últimos 3 s:
  logotipo. Cámara continua, profundidad. Vistos: Linear disparadores y entornos (anuncian una función, pero su
  lenguaje es de marca).
- **Interno (30-90 s).** 0-8: la situación. Después, qué cambia (diagrama que se reorganiza) y, al final, una tarjeta
  por persona o repo. Voz mejor que párrafos. Claridad antes que espectáculo. No aplican cifras de redes.

## Presencia sin interfaz vistosa (terminal) [C]

1. **Llenar el cuadro:** la terminal no se enseña entera. Se recorta a las 4-8 líneas que importan, a 40 px o más.
2. **Cámara:** zoom a la línea, paneo a la siguiente, alejarse al acabar. [Screen Studio](https://screen.studio/) lo
   hace solo sobre capturas (macOS); en nuestro motor es un `transform` calculado en `seek(t)`.
3. **Profundidad:** la terminal como objeto con sombra e inclinación suave, capas a distinta distancia, desenfoque
   de lo que no toca (lo que hace Linear en «entornos»).
4. **Datos hechos forma:** cada proceso es un bloque cuyo tamaño es su memoria; cada prueba, un punto que se enciende;
   cada revisión, una compuerta que se cierra. Siempre junto a la salida real, sin inventar valores.
5. **Metáfora continua:** un objeto que cruza todo el vídeo (la rama como carril, el dial de Linear).
6. **Tipografía grande** como plano propio, 2-5 palabras, alternando con la interfaz; no titular fijo más caja.
7. **Grabaciones reproducibles:** [VHS](https://github.com/charmbracelet/vhs) genera el vídeo de una terminal desde un
   guion; sirve de material, no de montaje.
8. **Sonido sincronizado:** tecla, confirmación, error. Da cuerpo a cada cambio.
9. **Variar entre vídeos:** la marca fija color, letra y logotipo; la composición se elige por tipo (pantalla
   completa, objeto en espacio, pantalla partida, línea de tiempo, cifra gigante).

Transiciones, por orden de preferencia: movimiento de cámara; un elemento que viaja al plano siguiente; fundido
corto; corte seco al compás. Cada una debe significar algo; si no, sobra.

Cautela: cámara, desenfoques y degradados gastan bits, y Mastodon recorta a 1300 kbps. Mirar el vídeo ya subido [C].

## Accesibilidad y lectura

- No más de 3 destellos por segundo, con cuidado especial del rojo saturado
  ([WCAG 2.3.1](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html)). [C]: ninguno.
- En una web, un vídeo que arranca solo y dura más de 5 s junto a otro contenido necesita pausa o parada
  ([2.2.2](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html)): con controles y sin autoarranque.
- El paralaje y el movimiento no esencial pueden marear; la regla 2.3.3 trata de animaciones que dispara quien usa la
  página, no de vídeos ([2.3.3](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html)). [C]:
  zooms lentos, sin giros ni sacudidas.
- Mastodon no arranca solos los GIF animados por defecto, por accesibilidad
  ([preferencias](https://docs.joinmastodon.org/user/preferences/)). Poner siempre descripción al vídeo.
- Velocidad de lectura: 160-180 palabras por minuto, unos 0,33-0,375 s por palabra
  ([pautas de la BBC, resumidas](https://clevercast.com/bbc-subtitling-guidelines) [2]). `check` pide 0,3 (200 por
  minuto): **va algo rápido**. Propuesta [C]: 0,35 s y mínimo 1 s por rótulo.
- Subtítulos: máximo dos líneas, cada uno de 5/6 s a 7 s
  ([Netflix](https://partnerhelp.netflixstudios.com/hc/en-us/articles/215758617-Timed-Text-Style-Guide-General-Requirements)).
- Con voz, subtítulos; contraste de texto de 4,5:1 o más
  ([1.2.2](https://www.w3.org/WAI/WCAG22/Understanding/captions-prerecorded.html),
  [1.4.3](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html); estas dos páginas no se abrieron).

## Qué cambiar en la skill (propuesta [C])

1. `FORMAT.md`: quitar «todo lo demás se queda quieto» como norma; el texto que se lee, quieto; la escena puede moverse.
2. `FORMAT.md`: plano nuevo o movimiento de cámara cada 2-5 s; tope de palabras por tipo (tabla de arriba).
3. `TYPES.md`: cada tipo con su composición y sus transiciones; novedad hasta 30 s.
4. `check`: 0,35 s por palabra; avisar si dos planos seguidos repiten la misma composición.
5. Antes de cambiar la skill, rehacer **una** de las pruebas con la misma duración y esta puesta en escena, y
   comparar: separa lo que arregla el diseño de lo que arreglaría alargar.

## Sin comprobar

- Música y voz de los ejemplos (solo se sabe si hay pista de audio y su volumen).
- Páginas de X, Discord y el resumen de Lang: rechazaron la lectura; van como [2].
- Ejemplos públicos para taller, dato, comercial e interno; y ninguno en vertical o cuadrado.
- Si el mismo resultado vale para publicaciones normales: casi todos los datos son de anuncios.
