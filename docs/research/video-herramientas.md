# SM-126: repos para más tipos de vídeo (lectura del 2026-12-22)

Solo lectura por `gh api` (README, LICENSE, árbol, algunos `package.json`). No se instaló ni ejecutó nada. «s/README» = solo lo dice su README.

**Conclusión:** conservar nuestro motor y tomar métodos. Falta sobre todo: capturar la aplicación real, locución larga y editar/subtitular.

## 1. Por tipo de `docs/video-guide.md`

| Tipo | Repo(s) | Qué tomar | Licencia | Requisito |
|---|---|---|---|---|
| Tutorial (web) | demo-video-skill | Playwright paso a paso, cámara, cursor y clics | MIT | Python, Pillow, Playwright, ffmpeg |
| Tutorial (escritorio) | openscreen (fork getopenscreen) | grabar pantalla con zoom | MIT | AppImage; PipeWire en Wayland (s/README) |
| Tutorial (terminal) | charmbracelet/vhs | guion `.tape` que da vídeo repetible | MIT | binario Linux, ffmpeg y ttyd |
| Guía completa | los de tutorial + ffmpeg-skill | capítulos sueltos, unir, sonoridad | MIT | Python, ffmpeg |
| Demo larga | demo-video-skill; openscreen | igual que tutorial | MIT | igual |
| Devlog | explainroo; archify | locución con escenas; diagramas animados | MIT; Apache-2.0 | Kokoro local (s/README); Node |
| Novedades | motion-skills (repo-launch-video) | cada dato en pantalla trazado a un archivo | MIT | Node |
| Presentación del canal | huashu-motion | reglas de dirección, ritmo medido (s/README) | MIT (GSAP y fuentes aparte) | Node >= 22 |
| Short | ffmpeg-skill | recorte 9:16 y subtítulos del largo | MIT | faster-whisper si se transcribe |
| Corto de redes | motor actual + huashu-motion, motion-skills (gráficas) | movimiento y datos animados | MIT | Node |
| Comercial | motor actual + huashu-motion | estructura de anuncio | MIT | Node |

## 2. Lista corta (en orden)

1. **surajshetty3416/demo-video-skill** (MIT, 9 estrellas, último push 2026-08-21).
   - Por qué: mismo enfoque que el nuestro (Playwright, un fotograma por paso, ffmpeg). Aporta captura real de una web con cámara, que no tenemos.
   - Riesgos: proyecto muy pequeño; trae un editor con servidor local y, s/README, una extensión de Chrome. Tomar solo captura y composición.
2. **getopenscreen/openscreen** (MIT, v2.5.0 2026-12-11, AppImage Linux).
   - Por qué: cubre aplicaciones de escritorio (Electron, Tauri), que Playwright no graba como ventana. Es herramienta, no método.
   - Riesgos: ofrece conectar su MCP al agente (no hacerlo sin revisar). Sin probar en la Deck ni en Gamescope; telemetría sin comprobar.
   - El original (siddharthvaddem/openscreen) está archivado.
3. **vincentsch/explainroo** (MIT, push 2026-11-30).
   - Por qué: vídeo explicado con voz Kokoro local, sin clave, sin GPU, Linux, sin telemetría (todo s/README). Para devlog y novedades.
   - Riesgos: descarga modelo y ONNX Runtime al instalar; ya tenemos generador de voz (gvoice), así que interesa el guion y la sincronía.
4. **kajisho5/ffmpeg-skill** (MIT).
   - Por qué: editar largos (cortar esperas, unir, sonoridad, subtítulos), 41 herramientas locales, sin claves (s/README). No tenemos edición.
   - Riesgos: `npx ffmpeg-skill setup` instala en `~/.claude`; trae MCP y `.claude/settings.json`. Copiar scripts concretos, no instalar.
5. **alchaincyf/huashu-motion** (MIT; GSAP con licencia propia; fuentes OFL).
   - Por qué: gramáticas de movimiento, cámara, gráficas y reglas de dirección; «señalar el fotograma» para corregir.
   - Riesgos: GSAP ya se descartó (prohíbe herramientas de animación sin código). Descarga muestras y modelos al primer uso (s/README).
6. **iart-ai/motion-skills** (MIT, 10 SKILL.md).
   - Por qué: guías de gráficas animadas, infografía y vídeo de lanzamiento con datos trazados.
   - Riesgos: empuja a su MCP remoto de pago y a claves opcionales (ElevenLabs, Gemini); usar solo los textos. `npx iart-motion` no.
7. **heygen-com/hyperframes** (Apache-2.0, muy activo).
   - Por qué: referencia de método (HTML a vídeo, reverse-any-video, style-sampling). No sustituir nuestro motor.
   - Riesgos: **telemetría activada por defecto** (PostHog; se apaga con `DO_NOT_TRACK` o `HYPERFRAMES_NO_TELEMETRY`); usa GSAP;
     Node >= 22.19; empuja a su nube. En la prueba de la lista de abajo fue el más lento (23,5 min).

Aviso sobre estrellas: hyperframes (112k) y archify (113k) tienen unos 250 observadores; parecen infladas. No se han usado como criterio.

La lista awesome-claude-video-skills dice (su README, prueba del 2026-10-11) que 16 skills hicieron un anuncio de 15 s y que Claude sin skill
también pasó las cuatro comprobaciones; varias salieron «casi como sin skill». Probar antes de adoptar. Su «filtro de seguridad» no se verificó.

## 3. Descartados

- remotion: gratis para particulares, entidades sin ánimo de lucro y empresas de hasta 3 empleados, también con uso comercial; el resto, licencia de empresa. Exige React.
- video-shotcraft: Apache-2.0, pero depende de Remotion 4.0.484 (sus fichas de planos se pueden leer como inspiración).
- onetake: PolyForm Noncommercial. No sirve para galivelop.com.
- anything2explainer: PolyForm Noncommercial; el uso comercial de la herramienta pide permiso. Además, sobre Remotion.
- video-talkcraft: PolyForm Noncommercial; su voz por defecto pide clave de Fish Audio.
- lemo-opuscar: textos (los STYLE.md y la skill) en CC BY-NC 4.0; el código es MIT; partes de terceros con licencia propia.
- demodsl: licencia propia (reserva el uso comercial como API/MCP a un tercero); 5 estrellas, sin ventaja clara.
- openmotion: nube, OAuth y MCP remoto como camino principal; enorme (18.840 archivos), con `install.sh` y `.mcp.json`.
- html-video: envoltorio sobre hyperframes y Remotion; nada propio que falte. Último push 2026-11-17.
- bang-motion: MIT, pero apunta a After Effects y generación por MCP externo; poco que añadir a huashu/motion-skills.
- anidoodle: Apache-2.0, arte dibujado a mano; bonito, ningún tipo de la guía lo pide. Guardar para marca.
- explainer-video (doorlessai): MIT, catálogo de «estilos de canales virales»; imita canales ajenos y lleva publicidad de servicios.
- stickman-video-director: MIT; monigotes para canales sin cara, no es nuestro tono; audio con archivo de licencias aparte.
- video-docs-builder: MIT, 25 estrellas; demo-video-skill cubre lo mismo más simple. Ideas de sincronizar voz y pasos, sí.
- supercut: MIT; lanzamientos (ya cubierto); su modo automático pide clave de LLM (`record`/`render` no). Reserva tras demo-video-skill.
- agent-screenplay: MIT, grabación lista; `init` instala servidor MCP en los agentes y baja Chromium. Alternativa a mirar si falla la 1.
- Recordly: AGPL-3.0; AppImage Linux válida como herramienta, pero openscreen es MIT. Segunda opción de grabador.
- Cap: AGPL-3.0 (partes MIT); orientado a macOS/Windows y nube.
- obs-studio: GPL-2.0, fiable para grabar (Flatpak), sin zoom automático; respaldo si openscreen no captura.
- asciinema + agg: GPL-3.0, solo grabación de terminal; vhs es repetible por guion.
- motion-canvas: MIT, casi parado (último commit 2026-07-02, el anterior 2025-02).
- manim: MIT; pycairo y manimpango pueden exigir compilar en SteamOS; solo para matemáticas.
- fframes: MIT, Rust; compilar en SteamOS y reescribir escenas sin ganancia clara.
- slidev: MIT; diapositivas, justo lo que se quiere evitar.
- auto-editor: Unlicense, binario Linux x86_64; no descartado del todo: útil si hay voz grabada con silencios. Nuestros cortes salen del guion.
- whisper.cpp: MIT; la última versión no publica binario Linux y la Deck no tiene cómo compilar cómodo. Ver faster-whisper.
- claude-code-video-toolkit: MIT, pide nube con GPU para voz e imagen y se apoya en Remotion.
- archify: no está en la lista corta, pero sirve puntualmente para diagramas en devlog (Apache-2.0, exporta vídeo s/README).

## 4. Orden de prueba propuesto (cada una, media jornada como mucho, en una carpeta aparte)

1. demo-video-skill: un tutorial de 60 s de una página propia (`gvsm serve`), sin datos personales. Revisar antes `compositor.py` y `editor/`.
2. openscreen AppImage: 1 min de una ventana de escritorio en modo escritorio; mirar audio, Wayland, zoom y si hace peticiones de red.
3. ffmpeg-skill: unir ambas capturas, cortar esperas, -14 LUFS, subir `.srt` sacado del guion.
4. explainroo frente a nuestro motor + gvoice: el mismo devlog de 60 s; quedarse con lo que se vea mejor.
5. huashu-motion y motion-skills: solo leer reglas y portar 2 o 3 piezas a `kit.js` (con su crédito en `CREDITS.md`).

Antes de ejecutar cualquiera: fijar commit, leer scripts de instalación, hooks y MCP, `DO_NOT_TRACK=1`, sin claves en el entorno.

## 5. Fuentes (leídas el 2026-12-22; commit leído / fecha de último push)

Cada entrada es `https://github.com/<repo>`, commit y fecha.

- zhuyansen/awesome-claude-video-skills b6138719a2 / 2026-12-22; surajshetty3416/demo-video-skill ebcaa98528 / 2026-08-21
  getopenscreen/openscreen 211cfab73c / 2026-12-22; vincentsch/explainroo 5dbd3af80c / 2026-11-30; kajisho5/ffmpeg-skill 6e452fe4f3 / 2026-12-22
  alchaincyf/huashu-motion eae3d7ff71 / 2026-12-10; iart-ai/motion-skills eaa73411fc / 2026-12-09; heygen-com/hyperframes 72f5a62bae / 2026-12-22
  remotion-dev/remotion 777b161e6c / 2026-12-22; Vincentwei1021/video-shotcraft ea1eaab4ed / 2026-12-21
  Vincentwei1021/anything2explainer 2380a4d964 / 2026-12-21; Vincentwei1021/video-talkcraft 60ddf8da23 / 2026-12-21
  feitangyuan/onetake 10ca725efa / 2026-12-03; lemomo-ai/lemo-opuscar 439b98af08 / 2026-11-26; nexu-io/openmotion 056d8855a7 / 2026-12-22
  nexu-io/html-video ae9a8cd3a7 / 2026-11-17; bangtutorial/bang-motion c1aa65e921 / 2026-09-15; alexgreensh/anidoodle 4c782c8919 / 2026-12-07
  doorlessai/explainer-video 54a75ec737 / 2026-12-20; doorlessai/stickman-video-director fe587eb7ff / 2026-12-21
  tt-a1i/archify bca5338f3e / 2026-12-22; tecnomanu/video-docs-builder 3c2ba3a204 / 2026-09-28; Co-Messi/supercut a06aa22a34 / 2026-10-10
  Fran-cois/demodsl abb4e006bb / 2026-11-25; gmpetrov/agent-screenplay d3446197df / 2026-12-15; webadderallorg/Recordly d6efddf035 / 2026-12-20
  CapSoftware/Cap e22d354101 / 2026-12-22; siddharthvaddem/openscreen ca8104c279 / 2026-10-17; obsproject/obs-studio 8057a2e642 / 2026-12-19
  charmbracelet/vhs 7952ba1889 / 2026-12-16; asciinema/asciinema -(no_leído) / 2026-12-04; asciinema/agg -(no_leído) / 2026-10-27
  motion-canvas/motion-canvas 7b91435c30 / 2026-07-02; ManimCommunity/manim a3176232eb / 2026-12-22; dmtrKovalenko/fframes 71b9259bde / 2026-12-22
  slidevjs/slidev d6246eaf50 / 2026-12-21; WyattBlue/auto-editor 8f4e1655fd / 2026-12-22; ggml-org/whisper.cpp c331e9ca30 / 2026-12-11
  digitalsamba/claude-code-video-toolkit b8e01af0c2 / 2026-12-22

## 6. Sin verificar

- Nada ejecutado: ni calidad visual, ni tiempos, ni que funcionen en SteamOS (tampoco Kokoro, AppImages, ttyd).
- No se leyó el código: llamadas de red, telemetría (salvo el ajuste de hyperframes) y scripts de instalación quedan por revisar.
- Licencias de dependencias, fuentes, música y muestras: solo por encima. La de asciinema/agg, solo por la API de GitHub.
- La FAQ de Remotion no se releyó hoy; se leyó su `LICENSE.md` (anuncia cambios en la versión 5.0).
