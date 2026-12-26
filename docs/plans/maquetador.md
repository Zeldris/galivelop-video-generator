# Plan: qué hace este repo como maquetador y diseñador de vídeos

> **Estado: aprobado por la persona el 2026-12-23.** Las tareas y su orden están en `docs/roadmap.md`.

`gvsm` decide qué se cuenta, escribe el guion, publica y mide. Aquí se diseña y se monta; lo que se genera se pide siempre a su repo:
- **Música y sonidos:** `galivelop-music-generator`.
- **Voces:** `galivelop-voice-generator`.
- **Imágenes:** `galivelop-image-generator`, también el fondo de las miniaturas.
- **3D y personajes:** `galivelop-anime-generator` (desde el 2026-12-24).

Cada función tendrá una orden, un archivo de entrada y una comprobación que falla sola.

## Funciones
1. **Recibir el encargo.** Formato cerrado: tipo, público, mensaje, guion, idiomas y destino. Lo que falta se pregunta; lo que se sale de la guía se recomienda y se hace. *Falta.*
2. **Diseñar antes de animar.** Estructura, planos, ritmo y sonido en un guion gráfico con fotogramas fijos, que tú apruebas. *Falta.*
3. **Reunir el material.** Pedir a cada generador lo suyo, con medidas y tiempos exactos, y comprobar lo que llega; capturar pantallas reales. Si algo falta, se espera o se dice: no se sustituye. *A medias: no se graba pantalla.*
4. **Montar la imagen.** Escenas, cámara, transiciones, rótulos y capas. *Hecho para vídeos animados; no corta grabaciones.*
5. **Dirigir y montar el sonido.** Decidir qué suena, cuándo y dónde hay silencio; pedirlo a `galivelop-music-generator` con los tiempos exactos; colocar lo que entregue y ajustar volúmenes. *Investigado; parado hasta tu visto bueno.*
6. **Subtítulos y capítulos.** Salen del guion y de los tiempos de la voz. *Falta.*
7. **Adaptar.** Vertical, cuadrado, otro idioma y cortos sacados de un largo. *Falta.*
8. **Comprobar.** Capas, textos, contraste, tamaño de letra, sonido y duración. *A medias: ya vigila capas y textos.*
9. **Entregar.** Vídeo, miniatura, subtítulos, capítulos y una ficha con el origen de cada pieza. *A medias.*
10. **Aprender.** Con las cifras que traiga `gvsm`, ajustar duración y ritmo de cada tipo. *Falta; `gvsm` aún no las recoge.*

## Tipos de vídeo, según cómo se hacen
- **Animado corto** (novedad, taller, dato, marca, comercial, corto de redes): funciones 1 a 5, 8 y 9. Es lo que ya sabemos hacer, salvo el sonido.
- **Narrado** (presentación del canal, devlog): lo anterior, más voz y subtítulos; el devlog, también capítulos.
- **Pantalla grabada** (tutorial, guía, demo larga, novedades largas): además, grabar, cortar esperas, acercar la imagen y capítulos. Es lo que más falta.
- **Derivado** (Short vertical, cuadrado, otro idioma): sale de un vídeo aprobado, con la función 7.

## Herramientas
- **Ya están:** nuestro motor (navegador y ffmpeg). Bastan para mezclar el sonido recibido, subtítulos, miniaturas, formatos y grabar aplicaciones web.
- **Se retira:** la música por código de nuestro motor en los vídeos nuevos. Los ya hechos no se tocan.
- **Terminal:** probar `vhs`, que graba desde un guion repetible. Hay que instalarlo.
- **Aplicaciones de escritorio:** probar `openscreen` en la Deck. Sin comprobar; no sería repetible, así que va al final.

## Orden
1. Sonido, formato del encargo y guion gráfico.
2. Subtítulos y miniatura. Con esto se hace la **presentación de Galivelop**, el primer vídeo del canal.
3. Comprobaciones que faltan, y vertical y cuadrado.
4. Grabar web y terminal, cortes y capítulos. Con esto se hace el primer tutorial.
5. Escritorio, cortos sacados de largos y ajustes con cifras.

## Decidido con la persona (2026-12-23)
1. **Guion de la presentación:** se pide a `gvsm` uno nuevo sobre Galivelop. «Soy fan de la simetría» (Tarkor) queda para después.
2. **Textos de YouTube:** `gvsm` escribe título y descripción; de aquí salen miniatura, subtítulos y capítulos.
3. **Música bajo la voz:** 18 LU por debajo, elegido de oído frente a 12; cada pieza puede cambiarlo.
