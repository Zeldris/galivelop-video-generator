# DDD: galivelop-video-generator

> **Estado:** borrador 1 (2026-12-22), escrito desde `galivelop-social-manage`. Lo decidido por la persona está en «Decisiones»; el resto es
> propuesta y se revisa aquí.

## 1. Propósito

Hacer los vídeos de los proyectos Galivelop, cortos y largos, con la marca de cada uno y **un mínimo de calidad**, y entregarlos al repo que los pide.
Este repo los **diseña y los monta**: estructura, planos, ritmo, rótulos, sonido y volúmenes. No decide qué se publica ni lo publica, y no genera
música, sonidos, voces, imágenes ni 3D: los pide. Sus diez funciones, con lo que falta de cada una, en `docs/plans/maquetador.md`.

**Además, será una app instalable** (D-18), como `galivelop-image-generator`: con agentes, sin ellos o con agentes locales. Hoy no lo es todavía: son
scripts y skills que usa un agente en este repo.

**Hecho cuando** otro repo pide un vídeo por `gvsd` y recibe el `.mp4` con su portada, sus textos y su hoja de datos, aprobado por la persona.

## 2. Lenguaje del dominio

| Término | Qué es |
|---|---|
| **Encargo** | Lo que se pide, con su guion aprobado. Llega por `gvsd` en el formato de `docs/encargo.md`; lo que falta se pregunta, y mientras se avanza en lo demás |
| **Tipo** | `workshop`, `release`, `demo`, `figure`, `commercial`, `brand`, `internal` (`TYPES.md` de la skill); los largos, en la guía de vídeo |
| **Clase** | Con qué técnica se cuenta: esquemas animados, tráiler, 3D, tutorial o personaje. Un vídeo tiene un Tipo y una o varias Clases |
| **Plano 3D** | Fotogramas con volumen, luz o personajes que entrega `galivelop-anime-generator`, sin texto y por capas; aquí se montan |
| **Marcador** | La tabla con la nota, las rondas y las horas de render de cada vídeo aprobado (sección 8) |
| **Pieza** | La carpeta de un vídeo: hoja, escenas, música, vídeo y portada |
| **Hoja** (`sheet.md`) | Datos comprobados, con su fuente, y la marca usada |
| **Escenas** (`video/index.html`) | Lo que se ve, animado y grabado con el navegador |
| **Partitura** (`video/score.mjs`) | La música por código, retirada (GVV-40): el motor y la Cartela rechazan la pieza que la tenga |
| **Guion gráfico** | Fotogramas fijos con el plan de planos, ritmo y sonido; se aprueba antes de animar |
| **Guion de sonido** (`video/sound.json`) | Qué suena en cada marca y qué silencios son a propósito |
| **Cartela** | Entrada y cierre fijos de Galivelop, puestos sobre el vídeo terminado |
| **Entrega** | Vídeo, portada y texto que vuelven al repo que lo pidió |

## 3. Recorrido

Encargo con su guion → Hoja con datos comprobados → Guion gráfico → visto bueno de la persona → contenidos (imagen, voz, música, sonidos y Planos 3D de sus
generadores) → Escenas → comprobación → render y mezcla → Cartela o faro → visto bueno de la persona → Entrega por `gvsd`

## 4. Invariantes

1. Ninguna frase ni cifra en pantalla sin su fila y su fuente en la Hoja.
2. La marca es la del repo del que trata el vídeo; manda sobre el gusto del agente.
3. Nunca en pantalla: clientes y empresas ajenas, correos, precios ni personas reales. Los modelos y herramientas que usamos y nombra el guion no son empresas ajenas.
4. No se entrega nada que la persona no haya visto y aprobado.
5. Este repo no publica en ninguna red.
6. Un contenido que falta se pide o se dice; no se sustituye por algo parecido.
7. `commercial` va solo a galivelop.com, nunca a redes ni al Portal.
8. Lo creativo se decide con la persona de una cosa en una.
9. Aquí no se genera música, sonidos, voces, imágenes ni 3D: se piden a su repo con medidas y tiempos exactos. Lo que se anima en 2D (rótulos,
   esquemas, datos) sí se hace aquí.
10. **Quien pide es el cliente** (la persona, 2026-12-23): se construye todo lo que pide, o mejor, sin perder nada. Nuestras guías recomiendan;
    no le ponen topes. Si algo no se puede hacer, se dice con la mejor alternativa. Las reglas de la persona siguen valiendo.

## 5. Alcance

- **Dentro:** vídeos cortos y largos, captura de pantallas reales, mezcla y volúmenes, montaje de portada y miniatura, cartela, subtítulos y capítulos;
  la skill `gw-media-video` y su motor.
- **Fuera:** música y sonidos (`galivelop-music-generator`), voz (`galivelop-voice-generator`), imágenes (`galivelop-image-generator`), 3D, personajes y
  efectos visuales (`galivelop-anime-generator`); guion, título y descripción, calendario, publicación,
  comentarios y perfil del canal (`galivelop-social-manage`).

## 6. Relación con otros repos

- `galivelop-social-manage`: primer cliente. Pide vídeos, los publica y trae las cifras de cómo funcionan.
- Generadores de música, voz, imagen y animación: les pide los contenidos. El motor, el aspecto y las versiones de cada uno se deciden en su repo.
- Los repos de los que trata cada vídeo: se leen sus datos y su `docs/marca.md`; no se modifican.
- La skill `gw-media-video` 0.3.1 se envió el 2026-12-22 a 17 repos y a gw (ids en `docs/records/pending.md` de `galivelop-social-manage`, que sigue
  siendo quien los cierra). Desde ahora, su original es el de aquí.
- `gvsd`: dado de alta como `video-generator`, suscrito a los generadores de imagen, música, voz y animación.

## 7. Lo que se ha traído

Mismas rutas que en `galivelop-social-manage`.

| Ruta | Qué es |
|---|---|
| `.claude/skills/gw-media-video/` | La skill y su motor (`video.mjs`, `kit.js`, `sound.mjs`), con los créditos y la licencia de brag |
| `.claude/gw/gw-media-video.md` | La nota del proyecto: destinos, marca común, rutas y qué no sale nunca |
| `content/marca/cartela/` | La Cartela aprobada. Solo 1920×1080 y sin voz |
| `content/marca/faro/` | La entrada y el cierre del faro (GVV-29); qué tipos los llevan, en [`video-guide.md`](video-guide.md#entrada-y-cierre-por-tipo). Solo 1920×1080 a 30 imágenes por segundo; la entrada sola, también en vertical y cuadrado |
| `content/proyectos/**` | Cuatro piezas de prueba sin publicar. La de estilo aprobado: `galivelop-terminal/2026-12-22/02-demo-barras` |
| `docs/video-guide.md`, `docs/entradas-y-cierres.md` | Tipos, medidas y reglas; qué entrada y cierre lleva cada tipo |
| `docs/research/video-*.md` | Herramientas, marca por repo, motor de movimiento y tipos |
| `tests/` | Pruebas de la cartela y del motor: `python3 -B .claude/gw/scripts/test-run.py tests --jobs 3` (una sola: `python3 -B -m unittest tests.<archivo>`) |
| `encargos/` | Los Encargos. Solo en local, fuera de git: llevan notas internas |

Necesita node, ffmpeg y Playwright con Chromium; este se toma de `../galivelop` (`GW_PLAYWRIGHT_DIR`).

## 8. Versiones y Marcador

Las versiones, hasta la 1.0.0, en `docs/roadmap.md`.

**Marcador:** al aprobar un vídeo, la persona pone una nota general del 1 al 10 y dice qué mejoraría; el repo apunta las rondas de corrección y
las horas de render. Una Clase es **fuerte** con un 8 o más en dos vídeos seguidos (D-15). Un vídeo de varias Clases cuenta para todas.

## 9. Preguntas abiertas

1. Cerrada por D-4.
2. Cerrada por D-10.
3. Cerrada por D-7.
4. Cerrada por D-9.

## Decisiones

- **D-1** (persona, 2026-12-22): los vídeos se generan en este repo. `galivelop-social-manage` queda como community manager.
- **D-2** (persona, 2026-12-22): la Cartela y el estilo de `02-demo-barras`, aprobados.
- **D-3** (persona, 2026-12-22): la música va en su propio repo y los repos se comunican por `gvsd`.
- **D-4** (persona, 2026-12-22): repo público con la licencia dual del taller; `encargos/` queda fuera de git. Prefijo del repo: `gvv` (`gvvg` es el de voces).
- **D-5** (persona, 2026-12-23): este repo maqueta y diseña; el guion, el título y la descripción los escribe `galivelop-social-manage`.
- **D-6** (persona, 2026-12-23): música y sonidos, voces e imágenes se piden siempre a sus generadores.
- **D-7** (persona, 2026-12-23): la Partitura por código deja de usarse en vídeos nuevos; las piezas hechas no se tocan. Retirada
  del motor el 2026-12-24 (Q-6, GVV-40): la música la hace `galivelop-music-generator`.
- **D-8** (persona, 2026-12-23): el primer vídeo del canal es la presentación de Galivelop, con guion nuevo; la historia de Tarkor va después.
- **D-9** (persona, 2026-12-24, Q-4): los demás repos piden los vídeos solo por `gvsd`. Su copia de la skill queda para piezas propias sencillas, sin Entrega de
  este repo.
- **D-10** (persona, 2026-12-24, Q-5): los vídeos terminados van fuera de git; en git, las fuentes y la hoja.
- **D-11** (persona, 2026-12-24, Q-40 y Q-41; **lo de «no un programa», sustituido por D-18**): este repo es el estudio de vídeo de Galivelop, no un programa para gente de fuera. Se prueban todas las
  Clases y se ve en cuáles es fuerte.
- **D-12** (persona, 2026-12-24, Q-42): el 3D y los personajes van en `galivelop-anime-generator`, repo público que la persona trabaja en su propia sesión.
- **D-13** (persona, 2026-12-24, Q-43 a Q-47): la entrega con fecha va primero, cada versión se estrena en un vídeo real y, si algo no está listo, pasa
  delante la siguiente.
- **D-14** (persona, 2026-12-24, Q-48 y Q-49): el Marcador mide la calidad, y la 1.0.0 pide un vídeo aprobado de cada Clase y al menos tres fuertes.
- **D-15** (persona, 2026-12-25, Q-55): una sola nota general del 1 al 10, con lo que hay que mejorar, en vez de cinco del 1 al 5. El 8 para «fuerte» es el
  equivalente del 4 de antes.
- **D-16** (persona, 2026-12-25): los vídeos se tienen que entender sin ser del oficio: qué es, para qué sirve y a quién. Regla 10 de `docs/video-guide.md`.
- **D-17** (persona, 2026-12-31): los efectos visuales (polvo, piedras, brasas, arena…) también se piden a `galivelop-anime-generator`. Aquí se propone, se
  dirige y se encaja o devuelve cada pieza; la persona da ideas y aprueba. Un boceto hecho aquí solo sirve para explicar la idea.
- **D-18** (persona, 2026-12-31; sustituye a D-11 y a Q-40): el repo acaba siendo una **app instalable**, como `galivelop-image-generator`, para
  cualquiera y no solo para los vídeos de la persona. Se usa de tres formas con el mismo resultado: **con agentes, sin ellos y con agentes
  locales**. El diseño es la tarea GVV-56.
- **D-19** (persona, 2027-01-01): GVVideo lleva **app e instalador hechos con Freya**, como las demás apps del taller, y los dos AppImage van a la
  carpeta común de apps. Sustituye a abrirse en el navegador (Q-85). Cómo se monta por dentro, en `docs/plans/app.md`.
