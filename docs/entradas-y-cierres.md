# Entradas y cierres de Galivelop para los vídeos (SM-124)

Pedido por la persona el 2026-12-22: todo vídeo lleva una entrada y un cierre de Galivelop, **una pareja por tipo**, según a dónde
lleva el vídeo. Se hacen y se montan **solo en este repo**, que es el que publica; los demás repos entregan la parte central.

**Hecho:** una cartela fija, igual para todos los tipos; cambian el color del borde y la línea del cierre. Cómo se pone y qué línea
lleva cada tipo: [`content/marca/cartela/`](../content/marca/cartela/README.md).

**Tabla aprobada por la persona el 2026-12-22** («me vale»); el aspecto distinto por tipo que también traía se descartó después:

| Tipo | Lleva a |
|---|---|
| comercial | galivelop.com |
| presentación | página del proyecto en el Portal |
| taller | diario del Portal |
| novedad | repo o descarga del proyecto |
| demo | repo o guía del proyecto |
| dato | la medida, en el Portal |
| marca | ninguna oferta |
| interno | no se publica |

La portada es la del proyecto, no la entrada. Si el vídeo ya cierra con su dirección, el cierre de Galivelop no la repite.

## Primera prueba, descartada (2026-12-22)

La persona vio las parejas de comercial y demo y no le encajan: el vídeo ya entra y sale con algo propio, así que la entrada y el
cierre animados compiten con él, y sus imágenes no casan con las del proyecto. Pide **una vista más estática, fácil de conectar**
con cualquier vídeo. Se quitó del repo; está en el historial (`7d1938b`).

**Lo que vale, aprobado por la persona el 2026-12-22** («vale esta perfecto») tras verlo en la demo de GVTerm ([`content/marca/cartela/`](../content/marca/cartela/README.md)): una cartela fija, sin arte ni escena (fondo oscuro de empresa, logo y nombre; en el cierre,
una línea según el tipo), que se retira con un solo movimiento y destapa el primer fotograma del vídeo, y vuelve igual sobre el
último. El color del proyecto va solo en el borde de esa transición. Sin melodía propia: suena la música del vídeo.
