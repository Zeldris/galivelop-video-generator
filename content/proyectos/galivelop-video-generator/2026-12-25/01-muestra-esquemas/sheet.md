# Muestra: esquemas y datos animados

Internal: do not publish.

Prueba de las piezas de `diagram.js` (GVV-31, `docs/plans/esquemas.md`). `internal`, 24 s, 1920×1080, es. La ve la persona para
dar por buena la forma de moverse, no para publicarla.

- **Tema, duración y contenidos:** elegidos por el agente. Sin los tres enfoques de `gvv-guion-grafico`: es una prueba del motor.
- **Sonido:** solo la voz de la primera frase (0-4,2 s), porque la línea va con ella. El resto, en silencio, declarado en
  `video/sound.json`. Sin música.
- **Voz:** `video/voice.wav` no va en git. Se saca de la pieza `galivelop/2026-12-23/01-presentacion-es`, que solo está en este equipo:
  `ffmpeg -i <pieza>/audio/voz/presentacion-es.wav -t 4.4 -af "afade=t=out:st=4.3:d=0.1" video/voice.wav`.
  `video/voices.json` la lista, para que `video.mjs` compruebe que suena entera.

## Brand

Marca común de Galivelop: celeste `#1aa6df`, celeste hondo `#0072a8`, tinta `#13212b`, papel `#fbfcfd` con retícula de 24 px, chaflán de
28 px y nada redondeado (`Portal-Galivelop/docs/marca.md`). Big Shoulders Display y JetBrains Mono, con su licencia OFL en
`video/fonts/`.

## Verified facts

| Dato | Fuente |
|---|---|
| La línea de la voz | altura medida cada 20 ms en la frase 1, con `recursos/tono.py`, 2026-12-25; los huecos son pausas y consonantes sin altura clara |
| «Nueve frases, unas 7 teclas» y las nueve cifras | la misma medida: distancia en semitonos entre el 5 % y el 95 % de cada frase. Un semitono es una tecla de piano, contando blancas y negras. Van de 5,3 a 7,4; la mediana es 6,9 |
| «Así suena un pitido» | dibujo, no medida: un pitido tiene una sola altura, y por eso la línea queda plana. Conserva los huecos de la voz |
| «Eran un pitido» | la frase 1 de la presentación, ya aprobada para esa pieza |
| Imagen, Voz y Música los hacen otros programas, y aquí se monta | `AGENTS.md` y `docs/ddd.md` |
