# GVVideo, la app (GVV-56)

> **Estado:** borrador 3 (2027-01-01). La base viene de la persona (D-18) y lo de «Decidido» tiene su sí; lo marcado «propuesta» se concreta en el
> diseño del mando. Nada de esto está programado.

## La idea base, común a los generadores

Lo que ha pedido la persona el 2026-12-31. También se pide a música (`P-0j9ae4`) y a anime (`P-58kmp8`), que aún no tienen app, para que las tres salgan de la misma idea.

1. **Un ecosistema:** cada app hace su parte y las apps se comunican entre sí. Es lo más importante.
2. **Desacopladas:** cada una se instala y se usa sola. Lo que dependa de otra que no está se dice claro y no rompe lo demás.
3. **Tres formas de uso:** con agentes, sin ellos y con agentes locales.
4. **Peticiones a la vista:** las que llegan y las que se hacen, en qué punto está cada una, y gestionarlas desde la app.
5. **Trabajo en la propia app:** editar el encargo, ver los resultados, rechazar uno y pedir modificaciones.
6. **Validar con nota:** cuánto cumple el resultado lo que se pidió, la marca y las demás reglas.

## Qué nos llevamos del diseño de música (`P-0j9ae4`, leído y cerrado el 2027-01-02; propuesta)

- Avisar cuando un cambio del encargo obliga a volver a una fase anterior, antes de hacerlo.
- Comparar dos versiones siempre al mismo volumen: la más alta parece mejor sin serlo.
- Una bandeja con lo que espera una decisión de la persona.

## Decidido por la persona (2027-01-01, Q-84 a Q-87)

- **Se llama GVVideo**; su orden es `gvvideo`.
- **Primero, el mando:** peticiones, en qué punto está cada pieza, guiones y escenas, con aprobar, rechazar y pedir cambios. Justo después, el montaje a mano.
- **App e instalador, hechos con Freya**, como las demás apps de Galivelop (D-19; sustituye a «en el navegador», Q-85). Los dos AppImage van a la
  carpeta de apps del taller.
- **La nota:** un script comprueba lo medible, el agente propone una nota con sus motivos y la que vale es la de la persona.

## Lo propio de esta app

- **Guion:** leerlo, editarlo y ver qué cambia en los tiempos.
- **Escenas:** cada una con su vista previa, su estado y lo que le falta; aprobarla, rechazarla o pedir un cambio.
- **Piezas:** voz, música, imágenes, clips y efectos: a quién se pidió cada una, en qué punto está, si vale o se devuelve.
- **Montaje a mano:** montar escenas ya grabadas: colocarlas, recortarlas, ordenarlas y ajustar volúmenes, sin agente.
- **Validación:** el vídeo frente a la petición, la marca y la guía, con su nota y sus fallos.
- **Entrega:** el vídeo, la portada, los textos y los subtítulos, a quien los pidió o a una carpeta.

## Cómo se hace (propuesta)

- **Una sola capa por debajo.** Pantallas, órdenes y agentes llaman a las mismas funciones: lo que hace un agente se puede hacer a mano, y al revés.
- **Un agente propone y la persona confirma.** Sus propuestas esperan en una bandeja. Un modelo local usa esa misma bandeja; si no hay ninguno, el
  trabajo se hace en las pantallas.
- **Comunicación por `gvsd`, desde la app.** Hoy lo usa el agente a mano. Sin `gvsd` instalado, las piezas se añaden desde una carpeta y el vídeo se
  guarda en otra. Aceptar o rechazar una petición sigue siendo de la persona.
- **Estado legible por las demás apps:** un formato con versión, como el `gvig.status/1` de galivelop-image-generator, que crece sin romper lo anterior.
- **Lo medible de la nota:** duración, volumen, contraste, piezas que faltan y cada punto de la petición. En galivelop-image-generator la nota
  automática no distinguía lo bueno de lo malo: por eso decide la persona.
- **Nada atado a este equipo:** rutas, marca, modelos y generadores se configuran.

## Ventana e instalador (propuesta)

Contado a la persona el 2027-01-01, sin objeción suya. Sale de leer las otras apps del taller.

- **La ventana** es de Freya 0.4 con `freya-webview` y enseña el panel, que es una web local, como hace galivelop-social-manage. En Freya 0.5 ese
  componente no existe: habría que dibujar el mando y el montaje a mano con sus piezas nativas.
- **El motor va aparte.** Las órdenes y los agentes funcionan sin la ventana, y el panel también se puede abrir en un navegador.
- **El instalador** es de Freya 0.5: mira si están Python, Node, ffmpeg y Chromium, dice qué falta e instala el motor en la carpeta de la persona.
  Habla por JSON con un instalador en Python, como los de social-manage.
- **Salen** `GVVideo.AppImage` y `GVVideo-Instalador.AppImage`. La carpeta de destino se configura: no se escribe ninguna ruta de este equipo.
- **Aprobar se hace sobre imágenes o vídeo sacados con el motor**, nunca sobre la escena dibujada en la ventana: la ventana usa WebKit y el vídeo sale
  de Chromium, y pueden no verse igual.

Fallos que ya tuvieron las otras apps, para no repetirlos:

- Se compila en una caja con Ubuntu: lo compilado en Arch no arranca en SteamOS.
- Antes de lanzar Python se limpia el entorno que pone el AppImage.
- `AppRun` tiene que poder ejecutarlo cualquiera, no solo quien lo compiló.
- Ubuntu desde la 22.04 no trae `libfuse2` y SteamOS no trae `libappimage`: el instalador lo comprueba y escribe él los iconos.
- `appimagetool` se usa con su versión fijada.

## Qué hay ya hecho y sirve

El motor (`video.mjs`: comprobar, fotogramas y render) y los scripts de encargo, plan por escena, voz, imágenes, miniatura, subtítulos, Marcador y Método.
Falta: la capa común, las pantallas, la bandeja, `gvsd` desde la app, el montaje a mano y el instalador.

De galivelop-image-generator se copia: una sola capa para órdenes e interfaz, servicio local que se enciende cuando hace falta, `doctor` que dice qué falta e
instalación en la carpeta de la persona. **No lo tiene, y se diseña nuevo:** `gvsd` dentro de la app y la nota de «cumple el pedido».

## Siguiente paso

**Hecho el 1-01, por ver:** el prototipo del mando, `docs/plans/mando/prototipo.html` (se abre con doble clic; «Qué probar» lleva a los cinco recorridos), y
de dónde sale cada dato, `docs/plans/mando/notas.md`. Después: que la persona lo toque y responda Q-88 a Q-92, y con eso las historias de la primera versión.
