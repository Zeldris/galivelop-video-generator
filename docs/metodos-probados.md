# Métodos probados

Formas de hacer un vídeo que ya han salido bien, para elegir al planear. **Son opciones, no reglas:** no todo vídeo se hace igual, y un método que encaja en uno puede
estropear otro (persona, 2027-01-01). Lo que una pieza tiene que cumplir está en [`metodo.md`](metodo.md).

- Al planear se mira si alguno encaja; si no, se prueba otra cosa, y si sale bien se apunta aquí.
- Cada método dice dónde se ha probado. Con un solo caso es una pista, no una costumbre.
- Ninguno pasa a ser regla para todos sin muchas piezas detrás y el sí de la persona.

## 1. Efectos que combinan con el dibujo

**Probado en:** una escena, la 9 de «Grito mi nombre» (Tarkor), en fotogramas. «Mucho mejor: ahora casan los efectos con la imagen y no destacan, sino que combinan» (2027-01-01).
Sin probar todavía: el paso de una luz pintada a otra y la escena en vídeo.

**Encaja cuando** hay un dibujo con acabado de pintura o de cine y los efectos (arena, polvo, piedra, luz) tienen que parecer parte de ese mundo.

**Puede no encajar cuando** el efecto tiene que destacar (un rótulo, un golpe de marca, un gráfico, una explicación), cuando el estilo es plano o de diseño, o cuando un cambio de
color brusco es justo lo que se cuenta.

**Cómo se hizo:**

1. **El dibujo, entero y sin tocar.** Gorhorn y la roca van en una sola imagen: no se mueve aparte, así que no se recorta. Las capas recortadas dejaban un cerco oscuro.
2. **Sin filtros encima.** Ni tinte, ni oscurecido, ni borde de luz por código: quitaban detalle y el color no nacía de la imagen.
3. **Los colores del efecto salen del dibujo.** El cielo y la arena, medidos en él; las lascas que saltan son trozos de su propia roca; el horizonte y el suelo que faltan, sacados
   de sus capas.
4. **El efecto pasa por detrás y por delante.** El nombre va detrás de Gorhorn y la arena cruza por delante: así está dentro de la escena y no pegado encima.
5. **Si cambia la luz, se pinta.** Se pide a galivelop-image-generator la misma escena con cada luz y aquí se funde despacio (pedido en `P-d9wve2`).
6. **Se compara a tamaño real** el original junto al montaje, antes de enseñarlo. En la escena 9, de la cabeza a la rodilla: PSNR de 51,7 dB sin la arena y 47,3 dB con ella.

**Lo que no salió bien:** el filo claro de las letras talladas, hecho por código con un color fijo, parece pegado; se han pedido pintadas.

## 2. Un solo viaje de cámara por una escena dibujada

**Probado en:** una escena, la 9 de «Grito mi nombre» (Tarkor), en un boceto en vídeo. La primera versión, con seis planos en 18 segundos, zooms y cortes de luz, se quedó en 2/10
(«las transiciones parecen parpadeos, va muy rápido»); el viaje de cámara se aprobó el 2027-01-01 (Q-98). La referencia es el vídeo del WoW que dio la persona.

**Encaja cuando** hay una escena con ambiente que recorrer, aunque sea con dibujos quietos, y la historia pide que se sienta como cine.

**Puede no encajar cuando** el vídeo va a golpe de ritmo o de música, compara cosas (antes y ahora), enseña una pantalla o necesita acercarse a un detalle para que se entienda.

**Cómo se hizo:**

1. **Un mundo más ancho que el cuadro.** La cámara lo recorre en una curva continua, sin paradas, en vez de saltar de plano en plano.
2. **Apenas se acerca.** El movimiento sale de desplazarse y de lo que se mueve en la escena, no de un zoom sobre un dibujo quieto.
3. **Se cambia de momento porque algo se mueve:** una ráfaga que tapa, una sombra que pasa, la propia cámara.
4. **Menos momentos y más largos:** cada uno dura lo que tarda en entenderse.
5. **Lo lejano se mueve menos que lo cercano,** y así el dibujo gana profundidad.
