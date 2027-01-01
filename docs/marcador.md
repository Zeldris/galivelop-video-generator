# El Marcador

Dice en qué Clases somos fuertes y a qué coste (`docs/ddd.md`, sección 8; D-14). Los datos están en `docs/records/marcador.json`, que solo escribe
`scripts/marcador.py`. El repo es público: en una ronda o en `--mejorar` no se escriben clientes, correos, precios ni personas.

```
python3 scripts/marcador.py ronda <pieza> "<qué hay que cambiar>"
python3 scripts/marcador.py nota <pieza> [<pieza>…] --clases esquemas,trailer --nota 7 [--mejorar "<qué falta>"] [--corrige]
python3 scripts/marcador.py tabla
```

`<pieza>` es la carpeta de la pieza, dentro de `content/proyectos/`.

## Qué se apunta y cuándo

- **Ronda:** cada vez que la persona, o quien pidió el vídeo, ve un vídeo ya montado (también el mudo) y pide cambios. Una por vez que lo ve, no una
  por cambio. Los cambios al guion gráfico no cuentan: para eso está. Se apunta al recibirlos, antes de tocar nada.
- **Nota:** al aprobar el vídeo final. Una sola, general, del 1 al 10 y sin decimales. El agente puede proponer una con sus motivos (Q-87); la que se guarda es la de la persona.
  `--mejorar` guarda en una frase lo que dijo que falta, y se lee antes de empezar el siguiente vídeo. Con `--corrige` se cambia una nota ya puesta; sin él, se rechaza. La fecha de aprobación no cambia,
  las horas de render nunca bajan de lo ya guardado, y se pueden añadir piezas olvidadas que aún no tengan nota.
- **Varias piezas, un vídeo:** los idiomas y los formatos del mismo montaje van juntos en una sola `nota`. Se suman sus rondas y sus renders, y desde
  entonces cualquiera de esas carpetas es ese vídeo. Una pieza que ya tiene nota en otro vídeo se rechaza.
- **Clases:** `esquemas`, `trailer`, `3d`, `tutorial` y `personaje`. Una o varias.

## Las horas de render

`video.mjs render` añade una línea a `<pieza>/video/renders.jsonl` cada vez que acaba, bien o mal:
`{"at": "2026-12-25T13:00:00.000Z", "seconds": 812.4, "ok": true}`. `at` es cuando empezó y `seconds`, lo que tardó, sin la espera del turno de
`gvrun`. Si no puede escribirla, avisa y el render sigue valiendo.

`nota` suma esas líneas y guarda el total. Una pieza sin ese archivo sale «sin medir», nunca con cero. **No se cuenta:** un render matado a medias,
`mix`, `check`, `stills`, la Cartela, el faro ni la miniatura, ni los renders anteriores a esta orden (GVV-34).
Tampoco se apuntaron las rondas de antes: la presentación de Galivelop sale con 0 y «sin medir» por eso, no porque no las hubiera.

## Cuándo una Clase es fuerte

Cuando los **dos últimos** vídeos aprobados de esa Clase tienen cada uno un 8 o más. Es el estado de hoy: un vídeo flojo la
quita, y vuelven a hacer falta dos. En cualquier otro caso, «en pruebas».

La tabla enseña cada vídeo con su nota, sus rondas, su render y lo que hay que mejorar, también los que tienen rondas y aún no tienen nota, y después cada Clase
con su estado.
