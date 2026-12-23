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
- Revisión del sonido, leve 10 (GVV-4): `scripts/encargo.py` no avisa de una clave mal escrita dentro de `scenes` o `facts`, y ese trozo de guion se pierde.
- Revisión del sonido, leve 11 (GVV-4): `scripts/encargo.py` y `docs/encargo.md` rechazan 2560×1440, que `docs/video-guide.md` permite en vídeos largos con texto pequeño.
- La cartela no sabe montar una pieza con `music.*` o `voice.*`, y las piezas nuevas llevan siempre `music.*`: hace falta antes de entregar la primera (GVV-6).
