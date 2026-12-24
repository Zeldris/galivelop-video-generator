# Roadmap

> Reparto por versiones aprobado por la persona el 2026-12-22 y reordenado el 2026-12-23 según `docs/plans/maquetador.md`. El porqué de cada tarea está en `docs/research/` y el diseño en `docs/ddd.md`.

## Regla de versiones

Toda la línea `0.x` es **beta**: puede romper contratos. `1.0.0` es la primera versión final y estable.

## `0.0.0` «Base» — el repo montado

| Id | Tarea | Estado |
|---|---|---|
| GVV-1 | Flujo de trabajo, skill de vídeo, piezas de prueba y `main` | hecho |
| GVV-2 | Investigación de campo y encaje con los demás repos | hecho |

## `0.1.0` «Primera entrega» — la presentación de Galivelop, pedida y entregada

| Id | Tarea | Estado |
|---|---|---|
| GVV-3 | Revisar `docs/ddd.md` con la persona | hecho el 2026-12-24: sin preguntas abiertas |
| GVV-15 | Montar música y sonidos de `galivelop-music-generator` | motor hecho (`sound.json`, `brief`, `mix`); la primera, pedida para la presentación (`P-h7jkhy`) |
| GVV-5 | Igualar el volumen del motor y de la guía (-14 LUFS) | hecho, con GVV-15 |
| GVV-4 | Formato cerrado del Encargo, que otro repo rellena al pedir por `gvsd` (`docs/encargo.md`) | hecho |
| GVV-28 | Método para llegar de la idea al guion gráfico, que aprenda de cada fallo sin limitar | hecho el método, con su comprobador; falta probarlo con la presentación y avisar a gvsm |
| GVV-9 | Guion gráfico con fotogramas fijos, para aprobar antes de animar | aprobado el 2026-12-24 (enfoque B); hecho el 2026-12-24 |
| GVV-29 | Entrada y cierre nuevos para los vídeos del taller y la presentación, con sonido de casa (mar, gaviotas) pedido a `galivelop-music-generator`: `docs/entradas-y-cierres.md` | en curso: en la presentación, con su sonido, aprobada por la persona el 2026-12-24; falta en los vídeos del taller |
| GVV-16 | Voz desde `galivelop-voice-generator`, con los tiempos de cada frase | hecho el 2026-12-24 (`scripts/voz.py`) |
| GVV-12 | Subtítulos `.srt` | hecho el 2026-12-24 (`scripts/subtitulos.py`) |
| GVV-14 | Imágenes desde `galivelop-image-generator`, y miniatura montada aquí | hecho (2026-12-24; `scripts/imagenes.py` y `scripts/miniatura.mjs`) |
| GVV-6 | Presentación de Galivelop, es y en | en curso, desde los tres enfoques |

## `0.2.0` «Comprobado» — lo que hoy se mira a ojo lo mira un script

| Id | Tarea | Estado |
|---|---|---|
| GVV-7 | Comprobar contraste, tamaño de letra, zonas seguras y destellos | pendiente |
| GVV-8 | Hallazgos leves de la primera revisión (`docs/records/pending.md`) | pendiente |
| GVV-13 | Variantes 9:16 y 1:1 | pendiente |

## `0.3.0` «Tutoriales» — pantalla grabada

| Id | Tarea | Estado |
|---|---|---|
| GVV-18 | Capturas de terminal reproducibles | pendiente |
| GVV-23 | Capturas de aplicaciones web, con cámara y ratón | pendiente |
| GVV-24 | Cortes, esperas recortadas y capítulos | pendiente |
| GVV-19 | Primer tutorial largo, con voz y subtítulos | pendiente |

## `0.4.0` «Trazable»

| Id | Tarea | Estado |
|---|---|---|
| GVV-10 | Hoja de revisión con candidatas, descartes con motivo y elegido | pendiente |
| GVV-11 | Manifiesto por vídeo: commit de las fuentes, marca, imágenes, voz y música | pendiente |
| GVV-17 | Cola de render y turno de GPU | pendiente |

## `0.5.0` «Más alcance»

| Id | Tarea | Estado |
|---|---|---|
| GVV-25 | Grabar aplicaciones de escritorio en la Deck | pendiente |
| GVV-26 | Cortos sacados de un largo | pendiente |
| GVV-27 | Ajustar duración y ritmo de cada tipo con las cifras que traiga `galivelop-social-manage` | pendiente |

## `1.0.0` «Estable»

| Id | Tarea | Estado |
|---|---|---|
| GVV-20 | Contrato del Encargo y de la Entrega documentado y probado por un test | pendiente |
| GVV-21 | Al menos dos repos han pedido y recibido vídeos aprobados | pendiente |
| GVV-22 | Sin hallazgos graves ni medios abiertos | pendiente |
