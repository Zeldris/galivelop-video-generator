# Roadmap

> Aprobado por la persona el 2026-12-24 (GVV-30, Q-40 a Q-49). El porqué de cada tarea está en `docs/research/`; el diseño, en `docs/ddd.md`, y las
> funciones del repo, en `docs/plans/maquetador.md`.

## Regla de versiones

Toda la línea `0.x` es **beta**: puede romper contratos. `1.0.0` es la primera versión final y estable.

## Cómo se avanza

- **La entrega con fecha va primero**, y cada versión estrena su mejora en un vídeo real (Q-43).
- **Si algo no está listo, pasa delante la versión siguiente** (Q-47). Lo que depende de otro repo no para a este.
- Se empieza por lo sencillo y la calidad sube midiéndola con el Marcador (`docs/ddd.md`, sección 8).

## `0.0.0` «Base» — el repo montado

| Id | Tarea | Estado |
|---|---|---|
| GVV-1 | Flujo de trabajo, skill de vídeo, piezas de prueba y `main` | hecho |
| GVV-2 | Investigación de campo y encaje con los demás repos | hecho |
## `0.1.0` «Primera entrega» — la presentación de Galivelop, pedida y entregada

| Id | Tarea | Estado |
|---|---|---|
| GVV-3 | Revisar `docs/ddd.md` con la persona | hecho el 2026-12-24: sin preguntas abiertas |
| GVV-15 | Montar música y sonidos de `galivelop-music-generator` | hecho el 2026-12-24: estrenado en la presentación (`P-h7jkhy`) |
| GVV-5 | Igualar el volumen del motor y de la guía (-14 LUFS) | hecho, con GVV-15 |
| GVV-4 | Formato cerrado del Encargo, que otro repo rellena al pedir por `gvsd` (`docs/encargo.md`) | hecho |
| GVV-28 | Método para llegar de la idea al guion gráfico, que aprenda de cada fallo sin limitar | hecho: el método, con su comprobador, usado en la presentación; avisado a gvsm (`A-ychfsp`) |
| GVV-9 | Guion gráfico con fotogramas fijos, para aprobar antes de animar | aprobado el 2026-12-24 (enfoque B); hecho el 2026-12-24 |
| GVV-29 | Entrada y cierre nuevos para los vídeos del taller y la presentación, con sonido de casa (mar, gaviotas) pedido a `galivelop-music-generator`: `docs/entradas-y-cierres.md` | hecho el 2026-12-26: en la presentación, aprobada el 2026-12-24, y en el vídeo del taller de Galivelop IG, con su música (`P-rcq2hn`), aprobado el 2026-12-26 (Q-57) |
| GVV-40 | Retirar la música por código (Q-6): ni el motor ni la cartela generan sonido; una pieza sin música de `galivelop-music-generator` se rechaza y se dice cómo pedirla | hecho |
| GVV-16 | Voz desde `galivelop-voice-generator`, con los tiempos de cada frase | hecho el 2026-12-24 (`scripts/voz.py`) |
| GVV-12 | Subtítulos `.srt` | hecho el 2026-12-24 (`scripts/subtitulos.py`) |
| GVV-14 | Imágenes desde `galivelop-image-generator`, y miniatura montada aquí | hecho (2026-12-24; `scripts/imagenes.py` y `scripts/miniatura.mjs`) |
| GVV-6 | Presentación de Galivelop, es y en (`P-k242e3`) | hecho el 2026-12-24: publicada |
| GVV-30 | Roadmap de la 0.0.0 a la 1.0.0 con la persona | hecho el 2026-12-24 |

**Se cierra** con la pareja de GVV-29 puesta en los vídeos del taller (Q-46) y con GVV-40. No espera al 3D ni a Tarkor.

## `0.2.0` «Movimiento» — esquemas que se mueven y ritmo de cine

| Id | Tarea | Estado |
|---|---|---|
| GVV-31 | Esquemas y datos animados: piezas del motor para diagramas, cifras y gráficas que cambian con el tiempo | hecho el 2026-12-25 (`docs/plans/esquemas.md`); muestra vista por la persona (Q-56) |
| GVV-32 | Tráiler: cámara, profundidad por capas, ambiente y cortes a ritmo de la música | en marcha: hechos los pasos 1 a 5 (`docs/plans/trailer.md`); la muestra espera `P-s2q7pr` y `P-a3dayv` |
| GVV-33 | Vídeo de Tarkor (`P-d71x96`) | aceptado el 2026-12-24, con guion nuevo («Grito mi nombre», objetivo 14 de enero): espera sus materiales |
| GVV-34 | Marcador: un script apunta rondas de corrección y horas de render, y guarda la nota de la persona (`docs/marcador.md`) | hecho el 2026-12-25 (`scripts/marcador.py`); estrenado con la presentación, 7/10 |
| GVV-41 | Clip «It drew a coin», 26 s, en, sin voz, Mastodon y Discord (`P-7yh927`) | hecho: entregado el 2026-12-25, con música; 6/10 |
| GVV-42 | «La cola de la fragua», 32 s, Mastodon y YouTube (`P-d7sjvz`) | guion nuevo del 2026-12-29 en `docs/plans/la-cola-de-la-fragua.md`, con textos finales de social (30-12); sale el 2 de febrero; bocetos con el sí de la persona (30-12); piezas pedidas |
| GVV-43 | «La voz que se comía los finales» (título aprobado el 2026-12-29; antes, «La misma voz, otra receta»), unos 45 s, LinkedIn y Short vertical (`P-fvh06d`) | guion nuevo aprobado el 2026-12-26; enfoque A elegido (Q-65), plan por escena hecho, imágenes pedidas (`P-vshj44`); entrega antes del 25 de enero; espera los audios |
| GVV-45 | Bitácora sin los avisos de `gvsd` ya cerrados, que pasan a `docs/records/` (retro de la 0.1.0, P2) | hecho el 2026-12-27 (`docs/records/avisos-2026-12.md`) |
| GVV-46 | Segunda copia de los vídeos aprobados en la SD, con huellas comparadas y sin borrar nada (retro de la 0.1.0, P3; A-ft2drk) | hecho el 2026-12-27 (`scripts/copia.py`, `docs/copia.md`) |
| GVV-47 | Motivo animado de la marca de Galivelop Evaluator, en un párrafo (`P-cj8xxg`) | hecho (2026-12-26; `docs/motivos.md`) |
| GVV-48 | «It drew a coin» en español, clip y portada para YouTube (`P-2tbqrk`) | aceptada el 2026-12-27; rótulos aprobados (Q-68); montado el 2026-12-27; **descartado**: petición retirada; la persona: el vídeo era malo y repetía el tema de uno anterior |
| GVV-49 | Muestra de 8-10 s de «Ecos de Tarkor», escena 3: dibujo fijo con movimiento leve (`P-eard6s`) | cerrada el 2026-12-29 (`P-eard6s`). La base para dibujos fijos: movimiento lento, sin cortes ni ampliar el dibujo; animarlos es de anime-generator |
| GVV-50 | Intro animada de Tarkor (`P-rnqzpa`), en dos duraciones con las mismas piezas: **primero la corta, 3-4 s**, para el capítulo 1 de «Ecos de Tarkor», con principio y final en negro limpio; la larga, 6-8 s, sin prisa | aceptada el 2026-12-27; necesidades de las piezas dichas en su hilo; espera las piezas |
| GVV-51 | Guía de Galivelop-workflow para YouTube, ES y EN, 85 s, para el 29 de diciembre (`P-58ed0n`) | aceptada el 2026-12-27; **va primero**; narración en `P-txdf92` |
| GVV-52 | Clip «Just louder», 20 s, en inglés, para Mastodon y Discord (19 de enero; entrega antes del 15) (`P-t0fjhk`) | hecho: entregado y cerrado por social-manage el 2026-12-28 |
| GVV-54 | Vídeo de GVTerm, «tres preguntas desde la terminal», unos 60 s, ES y EN, LinkedIn y YouTube (`P-3kv1vz`) | aceptada el 2026-12-30 (Q-74); para que la vea la persona el 22 de enero, sale el 28; detrás de Tarkor |
| GVV-55 | Retro de pieza: lo que comenta la persona se apunta, se clasifica con ella y obliga a la siguiente pieza (`docs/metodo.md`; prueba de `P-q8zmda`) | en marcha desde el 2026-12-31: herramienta hecha; falta clasificar el primer caso (Q-81) y ver si funciona en la siguiente pieza |

**Se cierra** con el vídeo de Tarkor aprobado y su nota en el Marcador.

## `0.3.0` «Comprobado» — lo que hoy se mira a ojo lo mira un script

| Id | Tarea | Estado |
|---|---|---|
| GVV-7 | Comprobar contraste, tamaño de letra, zonas seguras y destellos | pendiente |
| GVV-44 | Pruebas por módulos y en paralelo, con tope de procesos (retro de la 0.1.0, P1) | hecho (2026-12-31; diez pasadas en verde) |
| GVV-8 | Hallazgos leves de las revisiones (`docs/records/pending.md`). Primero, los 4 de `scripts/imagenes.py` (retro de la 0.1.0, P4) | pendiente |
| GVV-13 | Variantes 9:16 y 1:1 | pendiente |
| GVV-56 | Diseño de la app instalable (D-18): uso con agentes, sin ellos y con agentes locales; qué hace cada pantalla y cada orden, de dónde salen las piezas si no están los demás generadores, y en qué versión entra cada parte | pendiente: se decide con la persona (Q-83) |

**Se cierra** con un vídeo real entregado también en vertical, con todas las comprobaciones pasadas.

## `0.4.0` «Volumen» — el 3D de `galivelop-anime-generator`, montado aquí

| Id | Tarea | Estado |
|---|---|---|
| GVV-35 | Montar Planos 3D: pedirlos, comprobar la entrega y componer sus capas (fondo, haz, ola y máscara) con textos y sonido | pendiente |
| GVV-36 | Entrada y cierre del taller en 3D | pendiente: pedidos el 2026-12-24 (`P-m0jhh7`) |
| GVV-37 | Un objeto o la marca en 3D dentro de un vídeo real | pendiente |

**Se cierra** con un vídeo del taller con la entrada y el cierre en 3D, aprobado.

## `0.5.0` «Tutoriales» — pantalla grabada

| Id | Tarea | Estado |
|---|---|---|
| GVV-18 | Capturas de terminal reproducibles | pendiente |
| GVV-23 | Capturas de aplicaciones web, con cámara y ratón | pendiente |
| GVV-25 | Grabar aplicaciones de escritorio en la Deck | pendiente |
| GVV-24 | Cortes, esperas recortadas y capítulos | pendiente |
| GVV-19 | Primer tutorial largo, con voz y subtítulos | pendiente |

**Se cierra** con el primer tutorial largo aprobado.

## `0.6.0` «Personajes» — el primero que actúa

| Id | Tarea | Estado |
|---|---|---|
| GVV-38 | Pedir y montar un personaje de `galivelop-anime-generator` que actúe con los tiempos de la voz | pendiente: depende de ese repo |

**Se cierra** con un vídeo real con un personaje, aprobado.

## `0.7.0` «Taller en orden» — de qué salió cada vídeo, y sacar más de cada uno

| Id | Tarea | Estado |
|---|---|---|
| GVV-10 | Hoja de revisión con candidatas, descartes con motivo y elegido | pendiente |
| GVV-11 | Manifiesto por vídeo: commit de las fuentes, marca, imágenes, voz, música y Planos 3D | pendiente |
| GVV-17 | Cola de render y turno de GPU | pendiente |
| GVV-26 | Cortos sacados de un largo | pendiente |
| GVV-27 | Ajustar duración y ritmo de cada tipo con las cifras que traiga `galivelop-social-manage` | pendiente |

**Se cierra** con un vídeo que se puede volver a sacar solo con su manifiesto.

## `1.0.0` «Estable»

| Id | Tarea | Estado |
|---|---|---|
| GVV-39 | Un vídeo real aprobado de cada Clase (esquemas, tráiler, 3D, tutorial y personaje), con al menos tres Clases fuertes en el Marcador | pendiente |
| GVV-20 | Contrato del Encargo y de la Entrega documentado y probado por un test | pendiente |
| GVV-21 | Al menos dos repos han pedido y recibido vídeos aprobados | pendiente |
| GVV-22 | Sin hallazgos graves ni medios abiertos | pendiente |
| GVV-57 | La app instalada en un equipo limpio hace un vídeo entero de las tres formas de D-18, sin este repo ni sus rutas | pendiente: depende de GVV-56 |

La Clase que no llegue a fuerte sale marcada «en pruebas» y no bloquea la versión (Q-49).
