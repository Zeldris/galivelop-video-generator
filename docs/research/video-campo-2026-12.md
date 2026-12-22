# Investigación de campo: qué falta o ha cambiado en vídeo por código (2026-12-22)

Complementa a `video-herramientas.md`, `video-motor-movimiento.md`, `video-por-tipo.md` y `video-marca-por-repo.md`; no los repite.
Nada se instaló ni ejecutó (salvo `ffmpeg -h`). Licencia, fecha y estado de repos: API de GitHub ese día.
**[2]** fuente secundaria o extracto del buscador. **[SV]** sin verificar. **[P]** propuesta nuestra.

## 1. Lo primero: desajustes en lo propio (comprobado en el código)

- `video.mjs` normaliza a **−16 LUFS, −1,5 dBTP** en una pasada y codifica AAC a **192k**; `video-guide.md` pide **−14 LUFS, −1 dBTP, 384k**.
- `check` mira lectura, encuadre, solapes y desbordes; **no** mira contraste, tamaño mínimo de letra, zonas seguras, destellos ni sonoridad.
  Además solo revisa lo marcado con `data-read` (`.claude/skills/gw-media-video/scripts/video.mjs`).

## 2. Motores de vídeo por código y skills para agentes

| Proyecto | Licencia | Estado | Para nosotros |
|---|---|---|---|
| [Remotion](https://github.com/remotion-dev/remotion/blob/main/LICENSE.md) | propia, no libre | activo | Sigue descartado |
| [Motion Canvas](https://github.com/motion-canvas/motion-canvas) | MIT | último push 2026-07-02 | Descartado |
| [Revideo](https://github.com/midrender/revideo) | MIT | último push 2026-07-15 | Motion Canvas con render sin interfaz; su equipo está en otro producto [2] ([reseña](https://glidezo.com/motion-canvas)) |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | Apache-2.0 | activo | Referencia de [determinismo](https://hyperframes.mintlify.app/concepts/determinism) (§6) |
| [video-use](https://github.com/browser-use/video-use) | MIT | push 2026-10-08 | Método: pide visto bueno al plan antes de cortar y se autoevalúa en cada corte (hasta 3 veces). Transcribe con ElevenLabs (nube): no usar eso |
| [OpenMontage](https://github.com/OpenMontageInc/OpenMontage) | **AGPL-3.0** | activo | Puertas de aprobación por fase [2] ([reseña](https://pinggy.io/blog/openmontage_agentic_video_production/)); no copiar código |

Conclusión [P]: no hay motivo para cambiar de motor; sí para copiar dos métodos: aprobar antes de gastar y revisar fotogramas en cada transición.

## 3. Captura de terminal y pantalla (lo nuevo sobre VHS)

[VHS](https://github.com/charmbracelet/vhs/blob/main/README.md) (MIT; necesita ffmpeg y [ttyd](https://github.com/tsl0922/ttyd), MIT):
- `Output carpeta/` saca **secuencia PNG**, que entra directa en la escena como clip con cámara y marca.
- `Output x.ascii` sirve de **prueba de referencia**: un `diff` dice si la demo cambió con la versión nueva, sin mirar el vídeo.
- `Wait /regex/` espera a que salga algo, en vez de pausas a ojo; `Require` falla pronto si falta un programa.

[P] Para terminal, VHS antes que [asciinema](https://github.com/asciinema/asciinema) (GPL-3.0) + xterm.js. No está instalado ninguno. [SV] que ttyd y VHS corran bien en SteamOS.

## 4. Voz, alineado y subtítulos

- [whisper.cpp](https://github.com/ggml-org/whisper.cpp) (MIT) **ya está compilado en esta máquina** por `galivelop-voice-generator` (carpeta de motores vista, no ejecutado).
  Matiza lo dicho en `video-herramientas.md`: la v1.9.6 sigue [sin binarios](https://github.com/ggml-org/whisper.cpp/releases/latest), pero compilar ya está resuelto.
- Sus tiempos por palabra (DTW) son aproximados [2] ([informe](https://github.com/semanticvideo/svp/pull/146)). El texto ya lo tenemos: basta **alinear**, no transcribir.
- [P] Vía simple: el generador de voz entrega **un audio por frase**; el `.srt` sale de las duraciones, sin modelo. Es lo primero que probar.
- Si hace falta palabra a palabra: [ctc-forced-aligner](https://github.com/MahmoudAshraf97/ctc-forced-aligner) (BSD-2; licencia de sus pesos [SV]),
  [WhisperX](https://github.com/m-bain/whisperX) (BSD-2, pide PyTorch), [MFA](https://github.com/MontrealCorpusTools/Montreal-Forced-Aligner) (MIT).
  Descartados: [stable-ts](https://github.com/jianfch/stable-ts) (MIT, **archivado**), [aeneas](https://github.com/readbeyond/aeneas) (AGPL-3.0).
- Grabar los subtítulos en la imagen para redes y dar `.srt` aparte en YouTube. El ffmpeg de la Deck trae `subtitles`/`ass` ([filtros](https://ffmpeg.org/ffmpeg-filters.html#subtitles-1)).

## 5. Comprobaciones automáticas de calidad

| Qué | Cómo | Fuente |
|---|---|---|
| Sonoridad y pico | `ebur128=peak=true` sobre el `.mp4` final; `loudnorm` en dos pasadas [P] | [ebur128](https://ffmpeg.org/ffmpeg-filters.html#ebur128-1), [loudnorm](https://ffmpeg.org/ffmpeg-filters.html#loudnorm) |
| Objetivo | EBU R 128 es −23 LUFS (emisión); en plataformas se usan −16 a −14 [2] | [EBU R128 s2](https://tech-qual.ebu.ch/publications/r128s2), [resumen](https://en.wikipedia.org/wiki/EBU_R_128) |
| Destellos | filtro `photosensitivity` (está instalado; `bypass=1` y leer lo que detecta [SV]) más la regla de 3 por segundo | [filtro](https://ffmpeg.org/ffmpeg-filters.html#photosensitivity), [WCAG 2.3.1](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html) |
| Contraste | en `check`, calcular 4,5:1 de cada `data-read`, o pasar la regla `color-contrast` de [axe-core](https://github.com/dequelabs/axe-core/blob/develop/doc/rule-descriptions.md) (MPL-2.0); sobre imagen marca «revisar» | [WCAG 1.4.3](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) |
| Legibilidad en móvil | fallar si un `data-read` mide menos de 40 px sobre 1920 (regla propia) y hoja de fotogramas a 390 px de ancho [P] | `video-guide.md` |
| Zonas seguras 9:16 | márgenes por destino en `check`. Partida: arriba 288, abajo 672, izquierda 48, derecha 192 [2][SV] | [terceros](https://dev.to/amit_tripathi_6dfab6fde49/1080x1920-safe-zones-for-youtube-shorts-reels-and-tiktok-exact-pixels-pixel-loss-math-and-fof); la [ayuda de Google](https://support.google.com/google-ads/answer/9128498) (anuncios) solo lo dibuja |
| Negro o congelado | `blackdetect`, `freezedetect` | [filtros](https://ffmpeg.org/ffmpeg-filters.html#freezedetect) |

## 6. Reproducibilidad y caché

- HyperFrames captura con `HeadlessExperimental.beginFrame`, fija Chromium, fuentes y ffmpeg (Docker) y usa `--font-render-hinting=none`,
  `--disable-lcd-text`, `--force-color-profile=srgb` ([documentación](https://hyperframes.mintlify.app/concepts/determinism)). [P] Probar esas tres banderas.
- [P] Guardar en la Hoja versiones (Chromium, ffmpeg, commit del motor) y sha256 de cada entrada.
- [P] Caché por **hash** de escenas + recursos + motor: si no cambió, no se renderiza; la música o la voz solas se remezclan sin recapturar (`-c:v copy`).
  Caché por tramos solo si los largos tardan demasiado. No se encontró herramienta que lo dé hecho.

## 7. Plataformas, miniaturas y retención

- YouTube [«Probar y comparar»](https://support.google.com/youtube/answer/13861714): títulos y miniaturas en largos, gana el **tiempo de visualización**;
  **no** en Shorts; solo en Studio de escritorio. [P] Entregar 2-3 miniaturas y títulos en los largos.
- Shorts: mirar «visto frente a deslizado» contra la propia tendencia; YouTube no publica umbrales [2] ([guía](https://1of10.com/blog/youtube-shorts-analytics/)).
- LinkedIn, páginas: 3 s-10 min, hasta 5 GB, 1:2,4 a 2,4:1, 10-60 fps ([ayuda](https://www.linkedin.com/help/linkedin/answer/a1311816)). En publicaciones, `.srt` y 4:5 recomendado [2] ([guía](https://capsai.co/blogs/linkedin-video-captions)).
- X: 140 s sin Premium, hasta 4 h con él ([ayuda](https://help.x.com/en/using-x/premium-longer-videos), leída solo como extracto [2]). `.srt` en publicaciones normales [SV].
- UE: el art. 50 del Reglamento de IA (transparencia de audio y vídeo sintéticos) se aplica desde el 2026-08-02 [2]
  ([guía](https://artificialintelligenceact.eu/transparency-rules-article-50/), [código de buenas prácticas](https://digital-strategy.ec.europa.eu/en/policies/code-practice-ai-generated-content)).
  [SV] qué obliga a un taller que usa voz generada: [P] anotar en la Hoja cada contenido generado y decirlo en `share.md`.

## 8. Guion, aprobación y pedidos desde otros repos [P]

- **Guion gráfico antes de animar:** un `storyboard` con un fotograma fijo por escena, su frase y su segundo (amplía `stills`). Visto bueno ahí; hoy llega al final (en largos, `video-guide.md` ya pide aprobar el guion).
- **Ficha de revisión** junto al vídeo: resultado de cada comprobación de §5, hoja de fotogramas y portada. La persona juzga lo que la máquina no.
- **Encargo con esquema** (tema, tipo, destino, idioma, duración, repo y commit): validarlo al recibirlo y contestar qué falta.

## 9. Vídeo generado por IA en local

- [stable-diffusion.cpp](https://github.com/leejet/stable-diffusion.cpp) (MIT, Vulkan) lista Wan 2.1/2.2 y LTX. En Vulkan con 16 GB se ha informado de un
  [fallo](https://github.com/leejet/stable-diffusion.cpp/issues/1976) que rompe vídeo y no imagen [2], sin saber si ya está arreglado [SV]: habría que fijar versión.
- Referencia en APU mejor (Radeon 890M, 64 GB): Wan 2.2 5B, 832×480, 49 fotogramas en unos 65 s [2][SV] ([repo](https://github.com/laurentvv/generator-assets/blob/main/README.md)).
  La Deck (8 núcleos, 14 GiB visibles compartidos, unos 30 GB de disco libres) queda muy por debajo.
- Licencias: [Wan 2.2](https://github.com/Wan-Video/Wan2.2) Apache-2.0; pesos de LTX-2.x con [licencia propia](https://ltx.io/model/license)
  (gratis bajo 10 M$ de ingresos, prohíbe competir con su autor) [2], aunque su código en GitHub figure Apache-2.0.
- **Veredicto [P]:** no como parte del motor. Como mucho una prueba nocturna de fondo de 2-3 s con Wan 5B, pedida al generador de imágenes. Antes, paralaje sobre imagen fija.

## 10. Mejoras e ideas, por prioridad

Esfuerzo: B (horas), M (un día o dos), A (más). «DDD» = sección de `docs/ddd.md`.

| # | Qué | Valor | Esf. | DDD |
|---|---|---|---|---|
| 1 | Igualar sonoridad y audio del motor a la guía (o la guía al motor) y medir el resultado | Alto | B | §3, §7 |
| 2 | `check`: tamaño mínimo, contraste, destellos, negro/congelado | Alto | M | §1 (mínimo de calidad), §3 |
| 3 | Guion gráfico con visto bueno antes de animar | Alto | B | §3, §4 (inv. 4 y 8), §2 |
| 4 | Ficha de revisión automática con cada entrega | Alto | B | §2 (Entrega), §3 |
| 5 | Subtítulos `.srt` desde la voz por frases; grabados para redes | Alto | M | §5, §8 (hito 2) |
| 6 | Capturas con VHS: clip PNG y golden `.ascii` | Alto | M | §3, §8 (hito 2) |
| 7 | Variantes 9:16 y 1:1 con zonas seguras por destino | Alto | M | §8 (hito 4) |
| 8 | Encargo con esquema validado | Medio | B | §2, §3, §9 (preg. 4) |
| 9 | Versiones y hashes en la Hoja; no renderizar lo que no cambió; remezclar sin recapturar | Medio | M | §4, §7 |
| 10 | 2-3 miniaturas y títulos por largo para «Probar y comparar» | Medio | B | §2 (Entrega), §5 |
| 11 | Marca de contenido generado en Hoja y `share.md` | Medio | B | §4 |
| 12 | Idea: «vídeo de versión» automático desde el changelog y una cinta VHS, pedido al publicar | Alto | A | §1, §6 |
| 13 | Idea: versión GIF/WebM corta de cada demo para el README del repo que la pide | Medio | B | §5, §6 |
| 14 | Alineado palabra a palabra (subtítulos animados) | Bajo | M | §5 |
| 15 | Prueba nocturna de vídeo generado | Bajo | A | §6 |

## No comprobado

Nada probado en ejecución; las páginas de ayuda de X y el PDF de EBU rechazaron la lectura directa; las zonas seguras hay que mirarlas en un móvil.
