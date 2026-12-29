# Plan: «Solo cambia la música» (GVV-42, `P-d7sjvz`)

> **Estado: se puede empezar a montar (2026-12-29); lo que falta está en la bitácora.** Guion aprobado por la persona el 2026-12-26; está entero en el hilo de `gvsd`. Se publica el 26 de
> enero de 2027 y la persona lo ve el 22.

La misma escena tres veces, idéntica, y solo cambia la música. Dibujo, movimiento y frase tienen que coincidir fotograma a fotograma.

## Qué falta y cuándo llega

| Material | Petición | Fecha |
|---|---|---|
| La frase de la fragua | `P-hwnbx4` | 12 de enero |
| La línea de narración | `P-hwnbx4` | 18 de enero |
| Tres músicas de 8 s | `P-bmtc0n` | 18 de enero |
| Las notas de cada música, con su tiempo | `P-qazc24` | 18 de enero |
| El roce y el encaje del cartón (dos efectos) | `P-xdmjw5` | 18 de enero |
| El taller por capas | `P-9nygag` | 20 de enero |
| El organillo: la máquina primero; luego ventana, cartón y mano | `P-fnrhza` | 20 de enero (la máquina, mejor antes del 12) |
| **Quien lleva la fragua, que es quien habla: no está pedido** | dicho a social-manage el 2026-12-27 | sin fecha |

## Qué se ve (elegido por la persona, Q-67)

La escena vive en la ventana de un organillo y la música es el cartón con notas que pasa por debajo; una mano lo cambia. Plan por escena en `plan.json` de la
pieza; los cambios sobre el boceto, al final de `enfoques/b/enfoque.md`.

## Cómo se monta (probado con una maqueta de formas sencillas, 2026-12-27)

- **Una sola escena y tres copias.** Cada copia se dibuja con su propio reloj, `u = t - vuelta · L`, y nunca con `t`. `L` es un número entero de
  fotogramas (1/30 s). `layers`, `light` y `ambient` reciben `u`, con la misma `seed`. Comparados 8 instantes de las tres vueltas: iguales píxel a píxel.
- **Las tres a la vez:** cada copia va en una caja de 1920x1080 con `overflow: hidden` que se encoge con `transform`. La que crece lleva el `z-index` mayor.
- **`data-fill`, solo a cuadro completo:** en una copia encogida el motor lo rechaza, porque no llena el cuadro. Se quita al encoger y se pone al volver.
- **La música:** las tres pistas se unen en un `video/music.wav`, con el silencio de la escena 4 declarado en `sound.json`. `margin` irá por debajo de 18,
  porque la música es la protagonista; el valor lo elige la persona de oído.

## Tiempos provisionales, hasta medir la voz

Vueltas de 7 s con la frase hacia el segundo 3,4; 2,5 s las tres juntas; 8 s el final. Total, 31,5 s. Al llegar la voz se da el segundo exacto en
el hilo de `P-d7sjvz`, para quien hace la música.

## Pasos

1. Al llegar la voz: medirla, cerrar los tiempos y avisar. Montar todo con un boceto en el sitio de los dibujos.
2. Al llegar la música: unirla y mezclar.
3. Al llegar las capas: cambiarlas, comparar otra vez las tres vueltas, lectores y enseñárselo a la persona.
