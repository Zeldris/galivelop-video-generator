# Pendiente

Lo que queda abierto; la bitácora solo apunta aquí. Se añade y se quita en este archivo.

## Pendiente

- Revisión, menor 5: `video.mjs:67` (`page.route`) no bloquea WebSockets, aunque el código y `FORMAT.md` dicen que la red está bloqueada.
- Revisión, menor 6: `AGENTS.md`, `REVIEW.md` y `docs/handoff.md` listan dos órdenes de check y `.claude/gw.json` tiene tres.
- Revisión, menor 7: `.claude/gw/gw-media-video.md` remite la marca de GVSocial a «el de este repo» y `docs/entradas-y-cierres.md` dice que este repo publica.
- Revisión, menor 8: `docs/ddd.md:18` lista siete tipos de vídeo y `TYPES.md` tiene ocho (falta presentación).
- Revisión del sonido, leve 7: `sound.mjs`, `prepare`: si la voz suma menos de 0,4 s, la distancia con la música no se mide de verdad: rechaza música buena o da por buena una mala. Ampliar el tramo a 0,4 s.
- Revisión del sonido, leve 8: `video.mjs`, `covers`: no ve un `::before` o `::after` del `body`. Mirarlo, o decirlo en «Not checked» de `FORMAT.md`.
- Revisión del sonido, leve 9: `FPS` está repetido en `sound.mjs` y `video.mjs`.
- La cartela no sabe montar una pieza con `voice.*` (GVV-6).
- Revisión del plan por escena, leve: `scripts/plan.py`, `files_on_disk`: no entra en una subcarpeta enlazada de `video/img/`, así que sus archivos sin declarar no se ven.
- Revisión de la miniatura, leve: `scripts/miniatura.mjs`, `writeAll`: si falla la escritura dice «todo queda como estaba», pero deja creada la carpeta `media/` vacía.
- Revisión de la miniatura, leve: `tests/test_miniatura.py`: falta el caso de `zoom` (sigue en verde al quitarlo del script), y el `timeout` de `subprocess.run` mata solo a node, no a su grupo de procesos (`start_new_session` y `killpg`).
- `tests/test_miniatura.py` es lo más lento del check (140-250 s con el equipo cargado): recortar casos o medir los idiomas en paralelo.
- Miniatura: un borde que tape el relleno de la letra pasa sin aviso (`docs/miniatura.md`, «Lo que no se comprueba»).
- Revisión de las imágenes, leve: `scripts/imagenes.py pide`: los textos del plan van sin escapar al principio de línea (`~~~`, tres acentos graves, `<!--`, `# Entrega`) y pueden romper el Markdown de la petición.
- Revisión de las imágenes, leve: `scripts/imagenes.py monta`: un PNG animado o un MP4 llamado `a.png` se monta con su primer fotograma sin aviso, y un WebP animado se rechaza con «¿está entero?».
- Revisión de las imágenes, leve: `scripts/imagenes.py`, `target_of`: si la carpeta (`días`) existe en NFD y el archivo es nuevo, se crea otra al lado en NFC.
- Revisión de las imágenes, leve: `scripts/imagenes.py`: al fallar una conversión el mensaje dice «no puede leer el audio». Pasa con más de 16383 px de ancho en WebP, y `plan.py` acepta 17000.
- Imágenes: con calidad 90, `#fbfcfd` sale `#f9fafd` y `#13212b` sale `#12202c`: podría notarse la costura contra un fondo del color exacto. Mirarlo en la próxima ilustración con zona lisa.
- El check toma Playwright de `../galivelop/node_modules`: si otra sesión reinstala allí los paquetes a mitad de la tanda, fallan de golpe las pruebas de vídeo con «Playwright not found» (pasó el 2026-12-24). Se evita con una copia de `playwright` y `playwright-core` en otra carpeta y `GW_PLAYWRIGHT_DIR`.
- Liberar disco: lo pesado de este repo ya tiene copia en la SD (`scripts/copia.py`, GVV-46), pero sigue también aquí. Qué se borra de aquí lo decide la persona (A-ft2drk; no `entrega/` ni `marca/`, Q-14 y `P-m0jhh7`).
- Revisión del faro, leve: `faro.mjs`: dos subtítulos idénticos seguidos se rechazan diciendo que hay alguno vacío o mal escrito, que no es la causa; y un texto que empieza por un rango de tiempos completo también se rechaza.
- Ningún documento dice con qué se monta la entrada sola de la presentación, sin su cierre (GVV-29).
- `ffmpeg` abortó una vez (código 134) al crear los vídeos de prueba con la máquina cargada (2026-12-24); no se ha repetido.
- Flujo: `ci-status.py --failed` no pudo leer un registro con secuencias de escape, y el `pre-commit` mete el ledger en el commit y lo deja otra vez modificado.
- Revisión de GVV-40, leve: la cartela solo rechaza la música muda entera; un tramo largo en silencio dentro de ella pasa sin aviso.
- Revisión de GVV-40, leve: con `video/score.mjs`, la cartela manda a `video.mjs brief`, que pide la duración del vídeo y no la del montaje (2,7 s más): la música llega corta y se rechaza.
- Revisión de cierre de la 0.1.0, leve: `scripts/encargo.py`: `"facts": null` en una escena se contesta como «usa el hecho «None»».
- Revisión de cierre de la 0.1.0, leve: `scripts/encargo.py`: un tipo que no es de la guía y sin `size` pasa sin preguntar el tamaño, aunque `docs/encargo.md` dice «sin él, el normal del tipo» y ahí no hay tipo.
- Revisión del Marcador, leve: `video.mjs`, `logRender`: si una línea de `renders.jsonl` se corta (disco lleno), la siguiente se pega a ella y `nota` sale en 2 hasta arreglarlo a mano. Empezar con salto de línea si el archivo no acaba en uno.
- Revisión del Marcador, leve: `scripts/marcador.py`, `table`: un `renders.jsonl` ilegible de una pieza sin nota tumba la tabla entera. Poner «ilegible» en su celda y avisar.
- Revisión del Marcador, leve: `scripts/marcador.py`, `load`: acepta la misma pieza en dos vídeos (posible al resolver a mano una fusión), y una Clase saldría fuerte con uno solo.
- Revisión del Marcador, leve: `scripts/marcador.py`, `folder_of`: una ruta con un tramo en NFC y otro en NFD sale «sin medir».
- Revisión del Marcador, leve: `video.mjs`, `playwright`: sin Playwright, el render fallido no se apunta (`die` en vez de `fail`).
- Revisión del Marcador, leve: falta un caso en el que `save` no pueda escribir. Y la tabla enseña un total parcial de render como si fuera completo.
- Revisión de los esquemas, leve: `diagram.js`, `along`: rechaza `<img>` y `<svg>` en línea diciendo que no se pueden mover, y sí se mueven. Mientras, se meten en un `div`.
- Revisión de los esquemas, leve: `diagram.js`: `ease: 'out'`, `[null]` o `sides: 'lr'` dan un `TypeError` sin causa clara, y una opción mal escrita (`gpa: 50`) o un `ease` que no devuelve número pasan en silencio.
- `video.mjs check`: el mensaje de un error de la página no dice en qué segundo ocurrió.
- Revisión del pulso, leve: `sound.mjs`, `unstruck`: un golpe que entra sobre una base fuerte se avisa en falso (2 de las 5 marcas de la música del taller), y sin aviso no queda probado que el golpe esté (entre el 14 y el 23 % de los instantes de una música real pasan por ataque). Medir por bandas de frecuencia; se decide con la música de la muestra (GVV-32).
- Revisión de las capas, leve: `trailer.js`, `layers`: una capa en `direction: rtl` con `left`, `right` y `width` a la vez se coloca mal sin error; un mundo oculto cuesta 11-12 ms por fotograma en el caso más cargado; `covers` repite a mano los 28 px de `kit.show`.
- Revisión de las capas, leve: `tests/test_trailer.py`: sin prueba propia el error de 3D, `push` cuando no hay nada que ver y un `object-position` que no se sabe leer.
- Revisión del ambiente, leve: `tests/test_trailer.py`: las pruebas siguen en verde si a la niebla se le quita el desfase por nudo o el grano, si `crowd` pierde el último elemento a medias, o sin `willReadFrequently`.
- Ambiente (GVV-32, 2026-12-26): a 1920x1080 y `amount: 1`, con la máquina cargada, polvo 8 ms por fotograma, lluvia 14, chispas 21 y niebla 25. Solo alarga el render; bajarlo si molesta.
- Revisión de los clips, leve: `video.mjs`: una toma más ancha que su caja no da píxeles idénticos entre renders (5 de 54 fotogramas, hasta 7 niveles de 255); con `width` igual a la caja, ninguno. Explicado en `TRAILER.md`.
- Revisión de los clips, leve: `video.mjs`: un `seek` que alterna dos imágenes ya cargadas según el número de llamada pasa `check` sin error. Ninguna pieza lo hace.
- Revisión de los clips, leve: `video.mjs`, regla 7: un degradado, un fondo con `url()` o un `<canvas>` opacos encima de la toma o del aviso no cuentan como tapar.
- Revisión de los clips, leve: `tests/test_clips.py`: sin prueba propia `tpad`, la duración del flujo, `decoding`, `loading`, la segunda llamada con la imagen ya completa, la subida de `VERSION` y que volver atrás en la toma no pida aviso.
- Clips (GVV-32, 2026-12-26): sin probar con grabaciones de OBS ni de móvil, ni `mix` y `brief` con clips. Con una toma real de 2560x1440, 5 s a 1920x1080: render de 52 s con ella y 14 s sin ella.
- Cierre del tráiler (GVV-32, 2026-12-26), leve: `trailer.js`: `push` acepta en silencio una opción mal escrita; `ambient` y `clip` la rechazan.
- Muestra del tráiler (GVV-32): con capas de 3840 px en un cuadro de 1920, la cámara no baja de 768 px de ancho para el faro (profundidad 1) ni de 1114 para las rocas a 0,7: en el plano de la linterna, las rocas se quitan o llevan `data-soft`.
- Revisión del hueco de las tomas, leve: `video.mjs`, `gap`: si `kit.wipe` esconde una toma `data-fill` que aún corre, el error culpa al clip.
- Hueco de las tomas: uno más corto que 0,1 s pasa `check` y lo para `render`, que mira cada fotograma. No sale ningún vídeo con él.
- Revisión de la segunda copia, leve: `scripts/copia.py` no guarda huellas en la tarjeta: lo borrado aquí ya no se vuelve a comprobar allí, y si las dos copias difieren no se sabe cuál se estropeó. Hacerlo antes de borrar nada de aquí.
- Revisión de la segunda copia, leve: si una carpeta de la copia pasa a llamarse como un archivo antiguo, esa ruta da error en cada ejecución hasta apartarlo a mano.
- Revisión de la segunda copia, leve: `docs/copia.md` repite a mano la ruta de la tarjeta (`CARD` y `PLACE` de `scripts/copia.py`), sin prueba que las compare.
