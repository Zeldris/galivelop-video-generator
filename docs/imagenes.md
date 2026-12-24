# Imágenes: pedirlas y montarlas

`scripts/imagenes.py` pide a galivelop-image-generator (`gvig`) las imágenes que le faltan a un vídeo y monta lo que
entrega. Todo sale del `plan.json` de la pieza: `look` y `images.<id>.ask` ([formato](guion-grafico.md)).

## Las órdenes

```
python3 scripts/imagenes.py pide <pieza> > peticion.md
python3 scripts/imagenes.py pide <pieza> --piezas > piezas.json
gvsd send image-generator --type activo --title "Imágenes para un vídeo" --body-file peticion.md --pieces-file piezas.json
python3 scripts/imagenes.py monta <pieza> <P-id> <carpeta-entrega> [--rehacer]
```

`pide` saca las imágenes con `ask` y `source` en `pending`, con las `first` delante. No envía nada: tras el `gvsd send`, se
cambia `pending` por el `P-…` en el plan. Con fallos en el plan no pide; los avisos salen aparte, sin ir en la petición.

`monta` coge las imágenes con `ask` cuyo `source` empieza por ese `P-id`, busca de cada una un solo `<id>.png`, `.webp` o
`.jpg` en la carpeta y escribe su `file`, del mismo tamaño y sin metadatos (el PNG de `gvig` lleva el encargo en un texto
`gimg`): todas o ninguna, y sin `--rehacer` no pisa nada. Una ilustración en `.webp` va con calidad 90; una captura, sin
pérdidas. Vale una entrega parcial: las que faltan se listan. Al final imprime la tabla para `sheet.md`, con modelo y
semilla (de `gimg`; si no, «no consta») y el principio del sha256 del archivo entregado, para compararlo con el del hilo.

## Qué se comprueba

Falla si un archivo no se lee como imagen, si su proporción se aparta más de un 1 % de la pedida, si hay dos archivos para
una imagen o ninguno para todas, y si una salida es una entrada u otra salida. Avisa, sin fallar, si mide menos que lo
pedido y si una zona `flat` no es lisa o no es de su color: más del 0,1 % de sus píxeles se aparta más de 8 niveles (de 255)
en algún canal (medido el 2026-12-24 en láminas entregadas: lo liso venía con su color exacto); solo cuentan los píxeles
enteros dentro de la caja, y en uno transparente se mira su color oculto. Avisa también si la entrega trae un perfil de
color que no es sRGB: sale sin él y sin convertir. Ninguna imagen puede ir al `file` de otra del plan, y el de otra pieza
pide que esa pieza exista.

**Lo que ningún script comprueba:** si la imagen es buena y si es lo pedido. Hay que mirar cada una a su tamaño final.
