# DDD: galivelop-video-generator

> **Estado:** borrador 1 (2026-12-22), escrito desde `galivelop-social-manage`. Lo decidido por la persona está en «Decisiones»; el resto es
> propuesta y se revisa aquí.

## 1. Propósito

Hacer los vídeos de los proyectos Galivelop, cortos y largos, con la marca de cada uno y **un mínimo de calidad**, y entregarlos al repo que los pide.
Este repo los genera; no decide qué se publica ni lo publica.

**Hecho cuando** otro repo pide un vídeo por `gvsd` y recibe el `.mp4` con su portada, sus textos y su hoja de datos, aprobado por la persona.

## 2. Lenguaje del dominio

| Término | Qué es |
|---|---|
| **Encargo** | Lo que se pide: tema, tipo, destino, idioma y duración. Llega por `gvsd` |
| **Tipo** | `workshop`, `release`, `demo`, `figure`, `commercial`, `brand`, `internal` (`TYPES.md` de la skill); los largos, en la guía de vídeo |
| **Pieza** | La carpeta de un vídeo: hoja, escenas, música, vídeo y portada |
| **Hoja** (`sheet.md`) | Datos comprobados, con su fuente, y la marca usada |
| **Escenas** (`video/index.html`) | Lo que se ve, animado y grabado con el navegador |
| **Partitura** (`video/score.mjs`) | La música por código, el método actual |
| **Cartela** | Entrada y cierre fijos de Galivelop, puestos sobre el vídeo terminado |
| **Entrega** | Vídeo, portada y texto que vuelven al repo que lo pidió |

## 3. Recorrido

Encargo → Hoja con datos comprobados → contenidos (imagen, voz y música de sus generadores) → Escenas → comprobación → render → Cartela →
visto bueno de la persona → Entrega por `gvsd`

## 4. Invariantes

1. Ninguna frase ni cifra en pantalla sin su fila y su fuente en la Hoja.
2. La marca es la del repo del que trata el vídeo; manda sobre el gusto del agente.
3. Nunca en pantalla: clientes y empresas ajenas, correos, precios ni personas reales.
4. No se entrega nada que la persona no haya visto y aprobado.
5. Este repo no publica en ninguna red.
6. Un contenido que falta se pide o se dice; no se sustituye por algo parecido.
7. `commercial` va solo a galivelop.com, nunca a redes ni al Portal.
8. Lo creativo se decide con la persona de una cosa en una.

## 5. Alcance

- **Dentro:** vídeos cortos y largos, portada, cartela, subtítulos y el texto que acompaña a cada vídeo; la skill `gw-media-video` y su motor.
- **Fuera:** música (`galivelop-music-generator`), voz (`galivelop-voice-generator`), imágenes (`galivelop-image-generator`); calendario, publicación,
  comentarios y perfil del canal (`galivelop-social-manage`).

## 6. Relación con otros repos

- `galivelop-social-manage`: primer cliente. Pide vídeos, los publica y trae las cifras de cómo funcionan.
- Generadores de música, voz e imagen: les pide los contenidos.
- Los repos de los que trata cada vídeo: se leen sus datos y su `docs/marca.md`; no se modifican.
- La skill `gw-media-video` 0.3.1 se envió el 2026-12-22 a 17 repos y a gw (ids en `docs/records/pending.md` de `galivelop-social-manage`, que sigue
  siendo quien los cierra). Desde ahora, su original es el de aquí.
- `gvsd`: dado de alta como `video-generator`, suscrito a los generadores de imagen, música y voz.

## 7. Lo que se ha traído

Mismas rutas que en `galivelop-social-manage`.

| Ruta | Qué es |
|---|---|
| `.claude/skills/gw-media-video/` | La skill y su motor (`video.mjs`, `kit.js`, `synth.mjs`), con los créditos y la licencia de brag |
| `.claude/gw/gw-media-video.md` | La nota del proyecto: destinos, marca común, rutas y qué no sale nunca |
| `content/marca/cartela/` | La Cartela aprobada. Solo 1920×1080 y sin voz |
| `content/proyectos/**` | Cuatro piezas de prueba sin publicar. La de estilo aprobado: `galivelop-terminal/2026-12-22/02-demo-barras` |
| `docs/video-guide.md`, `docs/entradas-y-cierres.md` | Tipos, medidas y reglas; qué entrada y cierre lleva cada tipo |
| `docs/research/video-*.md` | Herramientas, marca por repo, motor de movimiento y tipos |
| `tests/` | Pruebas de la cartela y del motor: `python3 -m unittest discover -s tests` |
| `encargos/` | Los Encargos. Solo en local, fuera de git: llevan notas internas |

Necesita node, ffmpeg y Playwright con Chromium; este se toma de `../galivelop` (`GW_PLAYWRIGHT_DIR`).

## 8. Hitos

1. **Vídeo de apertura del canal**, en español e inglés. Lo primero es cerrar con la persona la idea del ecosistema.
2. **Primer tutorial largo**, de prueba (SM-126): guion aprobado, pantalla real, voz, subtítulos y miniatura. Por elegir, voz y aplicación.
3. **Música de fuera:** que una Pieza admita un audio de `galivelop-music-generator` en lugar de la Partitura.
4. **Cartela cuadrada y vertical**, y mezcla con voz.

## 9. Preguntas abiertas

1. Cerrada por D-4.
2. ¿Los vídeos terminados se guardan en git o fuera? Hoy, fuera.
3. ¿La Partitura por código se retira cuando haya música de su generador?
4. ¿Cómo piden los demás repos un vídeo: solo por `gvsd`, o siguen teniendo su copia de la skill?

## Decisiones

- **D-1** (persona, 2026-12-22): los vídeos se generan en este repo. `galivelop-social-manage` queda como community manager.
- **D-2** (persona, 2026-12-22): la Cartela y el estilo de `02-demo-barras`, aprobados.
- **D-3** (persona, 2026-12-22): la música va en su propio repo y los repos se comunican por `gvsd`.
- **D-4** (persona, 2026-12-22): repo público con la licencia dual del taller; `encargos/` queda fuera de git. Prefijo del repo: `gvv` (`gvvg` es el de voces).
