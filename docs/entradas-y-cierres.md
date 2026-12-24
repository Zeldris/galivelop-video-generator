# Entradas y cierres de Galivelop para los vídeos (SM-124)

Pedido por la persona el 2026-12-22: todo vídeo lleva una entrada y un cierre de Galivelop, **una pareja por tipo**, según a dónde
lleva el vídeo. Se hacen y se montan **solo en este repo**, que es el que publica; los demás repos entregan la parte central.

**Hecho:** una cartela fija; cambian el color del borde y la línea del cierre. Cómo se pone y qué línea
lleva cada tipo: [`content/marca/cartela/`](../content/marca/cartela/README.md). Qué tipos la llevan y cuáles el faro:
[guía de vídeo](video-guide.md#entrada-y-cierre-por-tipo).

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

## Entrada y cierre nuevos del taller (GVV-29, en curso)

La herramienta que los pone sobre un vídeo terminado es [`content/marca/faro/`](../content/marca/faro/README.md).

La persona, el 2026-12-24, viendo la presentación: la cartela actual es «algo cutre» y quiere una entrada y un cierre mejores, con un
sonido corporativo, «por ejemplo gaviotas y el sonido del mar».

Decidido por la persona: el mar y el faro (Q-34), con la entrada al principio, también en la presentación (Q-33). La pareja vista vale
**para los vídeos del taller y para la presentación** (Q-35): «cada tipo de vídeo tendrá su intro». El reparto por tipo está en la
[guía de vídeo](video-guide.md#entrada-y-cierre-por-tipo). La imagen y el sonido aprobados están en `content/marca/faro/`.

Cómo es:

- El mundo es el de la presentación: mar grabado y faro. Entrada de unos 3 s: ola, destello del faro, «Galivelop».
  Cierre de unos 6 s: pasan las gaviotas, anochece y el haz del faro descubre el logo y el enlace; el mar se apaga.
- Sonido: una ola, una gaviota lejos y tres o cuatro notas propias; el cierre es el mismo motivo, más largo. Lo hace
  `galivelop-music-generator`; aquí no se fabrican efectos.
- Lo que falló en la primera prueba (`7d1938b`): competían con el vídeo y sus imágenes no casaban con las del proyecto. Por eso son
  cortos y se unen con una ola del color del proyecto.
- Recomendación, sin decidir: que las parejas de los demás tipos compartan el motivo sonoro y cambien la imagen.
- Van delante y detrás del vídeo, sin mover sus tiempos: la huella de la música de cada pieza no cambia.
- En la presentación, el cierre va dentro del vídeo y es más lento: del final de la voz al último fotograma hay 8 s, y el enlace se lee a
  los 4,1 s (en la pareja suelta, 6 s y 3,8 s). Su sonido se pide con esos tiempos.
- Todo render lleva su portada en el fotograma 0. Al poner la entrada delante, ese fotograma se ve como un destello: la ola destapa el
  fotograma 1 y en la unión el 0 se cambia por el 1.
- `gvsm` pidió para la presentación que los segundos 0 a 4 fueran algo nuestro funcionando, sin saludo ni logotipo (`P-k242e3`); la persona
  prefirió la entrada delante: hay que decírselo al entregar.
- **La dirección, en los dos** (la persona, 2026-12-24, `P-gh7ncq`): en la entrada, «galivelop.com» como marca de agua bajo el nombre; en el
  cierre, solo logo y enlace, que aparecen con la luz del faro. El enlace del cierre es el del taller en el idioma del vídeo:
  `galivelop.com/es/taller` en español y `galivelop.com/workshop` en inglés, porque `/workshop` se abre en inglés y no redirige.
  Vista y aprobada por la persona el 2026-12-24 («perfecto»).
- En la presentación, el cierre es su propio final, con ese mismo logo y enlace. `gvsm` pidió esos ocho segundos limpios para el botón de
  YouTube; el enlace va arriba a la izquierda y el botón cabe debajo: hay que decírselo al entregar.
- **En 3D, pedido** a `galivelop-anime-generator` el 2026-12-24 (`P-m0jhh7`): misma historia, tiempos y sonido, en planos sin texto con el haz y la ola aparte;
  los textos se montan aquí. Antes del render, la persona ve dos imágenes fijas y un previo. Mientras tanto se usa la pareja 2D.
