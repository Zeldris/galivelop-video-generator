# Locución: pedirla y montarla

`scripts/voz.py` escribe la petición para galivelop-voice-generator, comprueba lo que entrega y saca de ahí los
tiempos del vídeo: la misma voz manda en los cortes y en la onda, sin copiar números a mano.

## `voz.json`

Lo escribe quien monta, uno por vídeo, con uno o más idiomas. Ejemplo: [`examples/voz.json`](examples/voz.json).

- `title`, `tone`: título y tono de la petición.
- `voice`: la voz de cada idioma (`es`, `en`…). Dice qué idiomas hay.
- `pause`: segundos de silencio entre frases, 0,1 o más. `tail`: segundos de vídeo tras la voz.
- `phrases`: en orden, cada una con el texto en cada idioma y, si hace falta:
  - `mark`: la escena que empieza con esa frase. La primera la lleva siempre; sin ella, la frase sigue en la escena
    anterior. Vale como nombre de JavaScript, no se repite y no es `libre` ni `fin`.
  - `pause`: el silencio que va detrás de esa frase, si no es el general.
  - Un `|` en el texto marca dónde cortar el subtítulo; no sale en la petición. No va al principio, al final ni doble.

Un campo desconocido, repetido o que falta es un fallo.

## Las dos órdenes

```
python3 scripts/voz.py pide <voz.json>
python3 scripts/voz.py monta <voz.json> <carpeta-entrega> es=<pieza> [en=<pieza>] [--rehacer]
```

`pide` imprime la petición, lista para `gvsd send voice-generator --type activo`.

`monta` busca en la carpeta un solo `*-<idioma>.wav` y un solo `*-<idioma>.tiempos.tsv` por idioma y, si todo vale,
escribe (todo o nada; sin `--rehacer` no pisa nada):

- `<pieza>/video/voice.wav` de cada idioma, copia exacta.
- En la primera pieza de la orden, `video/cuts.js` (`CUTS`) y `video/onda.js` (`NIVEL`, RMS a 25 valores por segundo),
  compartidos por los idiomas y elegidos con `IDIOMA`, que define la página. Con un solo idioma no hace falta.
- Junto a `voz.json`, `guion-<idioma>.txt`, para los [subtítulos](video-guide.md). La orden para hacerlos sale al final.

Cada escena empieza en la mitad de la pausa anterior a su frase; `libre` es el fin de la última frase y `fin`, `libre`
más `tail`, redondeado hacia arriba a 0,1 s.

## Qué se comprueba

Falla (con la frase y los segundos) si las filas no son tantas como las frases, un tiempo sale del audio, una frase está
en silencio, su inicio o su fin se alejan más de 0,25 s de donde suena, o no hay silencio entre dos frases; si el audio
dura más que el vídeo (`fin`), diciendo el `tail` que hace falta; y si una salida es una entrada u otra salida. Avisa, sin
fallar, si una pausa se aparta más de 0,3 s de la pedida o el ritmo de una frase sale de 1,5 a 4,5 palabras por segundo.

**Lo que ningún script comprueba:** si suena bien, si dice el texto y si la voz y el tono son los pedidos. Eso lo juzga
la persona, escuchándola.
