---
name: gvv-guion-grafico
description: Lleva un vídeo de la idea al guion gráfico que aprueba la persona, con tres enfoques, miniatura, plan por escena y lectores en frío. Úsala al empezar cualquier vídeo antes de animar, cuando pidan un guion gráfico, un storyboard, una miniatura o enfoques para un vídeo, o cuando la persona rechace un guion gráfico.
---

# gvv-guion-grafico

Va antes de `gw-media-video`: esta skill decide qué se ve; aquella lo monta. El texto lo escribe `gvsm`; si una escena no funciona con él,
se le devuelve con una propuesta.

Lee [`docs/guion-grafico.md`](../../../docs/guion-grafico.md): los pesos de las reglas, el formato del plan y los casos. Cada caso es un fallo que ya
ocurrió.

## 1. La promesa

Lee antes la columna «A mejorar» de `python3 scripts/marcador.py tabla`: es lo que la persona echó en falta en los anteriores.
Lee también las reglas que ya dio, con `python3 scripts/metodo.py reglas <pieza>`, y apunta con `cumple` qué harás con cada una ([`docs/metodo.md`](../../../docs/metodo.md)).
Mira si encaja algún método de [`docs/metodos-probados.md`](../../../docs/metodos-probados.md): son opciones, no reglas.

Escribe en una frase qué entiende o hace quien acaba el vídeo, y para quién es. Si presenta algo, la frase dice para qué sirve, no solo qué hace. Sale del encargo; si no está, se propone y la persona la
confirma. Va en `promise` del plan.

Hecho cuando la frase cuenta el vídeo entero, no su arranque.

## 2. Tres enfoques

1. Reparte tres ejes que lleven a vídeos distintos de verdad (por ejemplo: una historia, una metáfora, una demostración) a tres subagentes que no
   se ven entre sí. Cada uno recibe la promesa, el texto y los hechos comprobados, y devuelve en diez líneas: la idea visual, qué se ve en cada
   tramo, qué imagen lo sostiene, y la miniatura (imagen y de 2 a 4 palabras que completan el título).
2. Pide a `gvig`, en una sola petición (skill `gvsd-send`), una imagen rápida por miniatura. Las escenas van en boceto, rotuladas como boceto.
3. Pasa cada miniatura, sola y a tamaño de móvil (336 px de ancho), por un lector **vistazo**; después se le da el título. Compara lo que cree que es el vídeo con la
   promesa. Si no coincide, cambia la miniatura y repite con un lector nuevo.
4. Enseña los tres juntos, con el mismo formato, lo que entendió cada lector, lo bueno, lo malo y tu recomendación.

Hecho cuando la persona ha elegido uno o una mezcla, con los tres delante.

## 3. El plan por escena

Escribe `plan.json` en la carpeta de la pieza y pásale `python3 scripts/plan.py <pieza>`. Decide el origen de cada imagen antes de montar nada: captura real para
lo que existe, `gvig` para lo que hay que ilustrar y montaje propio solo para lo que es dato, texto o interfaz nuestra. A cada imagen que haya que pedir a `gvig` ponle `ask`; lo común a todas va en `look`.

Hecho cuando sale sin fallos y no queda más aviso que el del material por pedir o por llegar: una imagen que se repite lleva su motivo en `repeat`, y
una escena solo de texto, en `why`.

## 4. El material

Pide todo lo que falta en una petición por repo, con lo que más tarda primero. Las imágenes de `gvig` se piden con `scripts/imagenes.py pide` y, al llegar,
se montan con `scripts/imagenes.py monta` ([`docs/imagenes.md`](../../../docs/imagenes.md)). Mira cada imagen al llegar, a su tamaño final.

Hecho cuando cada imagen del plan existe, la has mirado y es la que dice su origen.

## 5. El guion gráfico montado

1. Monta los fotogramas fijos con `gw-media-video` (`stills`) y repite `scripts/plan.py`, que ahora compara el plan con los archivos.
2. Monta la miniatura en `video/miniatura.html` y sácala con `node scripts/miniatura.mjs <pieza>` ([`docs/miniatura.md`](../../../docs/miniatura.md)). Pasa
   `video/work/miniatura-movil.jpg` por un lector **vistazo** nuevo.
3. Pasa los fotogramas, sin guion, por un lector **sin sonido**, que dice también qué le ofrece el vídeo; si hay dudas, añade otros. Arregla lo que falle.
   Pasa también los fotogramas con el texto que se oye por un lector **de fuera**: alguien que no trabaja en nada parecido. Tiene que decir qué es, para qué
   sirve y a quién. Si no sabe el para qué, o lo adivina, no se anima: se devuelve el texto a `gvsm` con una propuesta.
4. Repasa los casos de `docs/guion-grafico.md` uno a uno, y di también qué se puede quitar.
5. Enseña a la persona el guion gráfico, la miniatura, lo que dijeron los lectores y lo que te has saltado, con su porqué.

Lo que comente se apunta en el momento con `python3 scripts/metodo.py apunta <pieza> "<sus palabras>"`; al aprobar o rechazar, se le enseña la lista
de `pendientes` con una propuesta para cada uno y se clasifica con su respuesta.

Hecho cuando la persona lo aprueba y `python3 scripts/metodo.py comprueba <pieza>` sale en regla. Solo entonces se anima.

## Los lectores

Subagentes `Explore`, `sonnet` con esfuerzo bajo, cada uno con una sola pregunta. Tipos y encargo: `docs/lectores.md` de
`galivelop-social-manage`. Reciben solo el archivo, en una carpeta aparte y con un nombre que no diga nada, y pueden contestar «no lo sé».
Detectan fallos; elegir y aprobar es de la persona.

## Cuando algo falla

Un fallo que ve la persona, un lector o tú se apunta como caso en `docs/guion-grafico.md` en el mismo commit que lo arregla. Se convierte en lo primero que
sirva de esta lista: comprobación en `scripts/plan.py`, pregunta a un lector, frase de esta skill.
