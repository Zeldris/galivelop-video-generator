# «La voz que se comía los finales» (en montaje)

Tarea GVV-43, petición `P-fvh06d`. 41,92 s, 1920×1080, español; el vertical y el orden de publicación, al final. **No es una entrega.**
El guion y los tiempos por escena, en `plan.json`; las reglas del Método respondidas, en `metodo.json`.

## Estado

| Escena | Tramo (s) | Cómo está |
|---|---|---|
| 1 | 0–5,94 | montada |
| 2 | 5,94–13,89 | **por montar**: espera el guion con la frase nueva (`P-fvh06d`). Ya suenan la grabación de «antes» y la línea 2 |
| 3 | 13,89–20,94 | montada: las 24 lecturas de antes, «5 de 24» |
| 4 | 20,94–30,26 | montada: las 24 de ahora, «17 de 24» |
| 5 | 30,26–34,27 | **por montar**: el mismo guion. Ya suena la grabación de «ahora» |
| 6 | 34,27–41,92 | montada, con el sitio de la boya libre |

Falta además el mar definitivo y la boya (`P-vshj44`), la música y los efectos (sin pedir), y que la persona lo vea. Mientras, el cartel de arriba
a la derecha dice qué es provisional.

## Cómo se hace

- `python3 video/datos.py` mide los audios y escribe `cuts.js`, `datos.js`, `voice.wav`, `voices.json` y `sound.json`. No se editan a mano.
- `video/montaje.js` dibuja las escenas y lleva los subtítulos (`SUBS`). Todo se calcula por segundo: ninguna animación depende de la anterior.
- Las formas de onda salen de los audios reales; no son decorativas. Corte, clic y tono se marcan donde los midió el filtro (`video/criba.txt`).
- La prueba de la onda que aprobó la persona el 2026-12-31, en `pruebas/onda-aprobada.html`.
- Los audios no se suben al repo, que es público (`.gitignore` de la carpeta).

## Verified facts

| En pantalla o en la voz | Fuente |
|---|---|
| «5 de 24» y «17 de 24» | las 48 lecturas vueltas a pasar por el filtro el 2027-01-01: `video/criba.txt`. Cortes, tono y clics, de ahí; la nota de calidad de las semillas 7 y 11 está aparte (`parejas/verif/` de voice), así que contar líneas del archivo no da el total: lo cuenta y lo exige `datos.py`. Falta DNSMOS en todas. Los mismos números que dio galivelop-voice-generator |
| Las siete que fallan ahora lo hacen por clics | la misma criba |
