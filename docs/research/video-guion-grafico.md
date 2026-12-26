# De la idea al guion gráfico: cómo lo hacen otros (GVV-28)

Consultado el 2026-12-23. La propuesta que sale de aquí está en [`docs/plans/guion-grafico.md`](../plans/guion-grafico.md).

Marcas: **[L]** página o PDF abierto · **[R]** solo resumen o extracto del buscador (abrir antes de citarlo como hecho) ·
**[Op]** opinión o propuesta mía. No repite `video-presentacion.md`, `video-campo-2026-12.md` ni `video-guide.md`.

## 1. Pasos y puntos de aprobación

**Comprobado**
- Un estudio de vídeos explicativos (Demo Duck, sin fecha) [L]: brief (firman todos) → **concepto** (varias ideas, se elige en una
  reunión) → guion → storyboard en boceto → style frames («un par») → voz → animación → sonido. Cada paso caro va tras aprobar
  el barato. No dice cuántos conceptos enseña. <https://demoduck.com/animation-process/>
- El animatic (bocetos con tiempos y voz) es donde se descubren fallos de guion antes de animar [R]. <https://boords.com/blog/the-seven-steps-of-animation-production>
- Pixar: rollos de storyboard revisados en ciclos; el grupo crítico («Braintrust») diagnostica y **no manda**; el director decide
  (Catmull, 2014) [R; la página dio 403]. <https://www.fastcompany.com/3027135/inside-the-pixar-braintrust>
- **Alternativas en paralelo** (Dow y otros, TOCHI 2010) [L]: 33 novatos, anuncios, mismos 6 prototipos y misma crítica. Hacer 3,
  recibir crítica, hacer 2 y el final dio más clics (44 frente a 26, p<0,05), mejores notas de expertos y diseños más variados que
  de uno en uno. Nadie del grupo paralelo reaccionó mal a la crítica; casi la mitad del serie, sí. Límite: una tarea, muestra
  pequeña; en otro experimento del equipo (tarea física) no hubo diferencia [R].
  <https://hci.stanford.edu/publications/2010/parallel-prototyping/ParallelPrototyping2010-submitted.pdf>
- Con un LLM, las variantes pedidas de una vez se parecen (colapso de modo). Pedir que reparta probabilidades entre opciones
  («verbalized sampling», Zhang y otros, 2025-10) mejora la diversidad [R]. <https://arxiv.org/abs/2510.01171>
- Ideas sugeridas por IA mejoran cada historia pero hacen que se parezcan entre sí (Doshi y Hauser, Sci. Adv., 2024-07) [R].
  <https://pubmed.ncbi.nlm.nih.gov/38996021/>

**No encontrado:** un orden único del sector (storyboard y style frames se ordenan distinto según el estudio) ni la norma de
«tres enfoques» en fuente primaria.

## 2. Título y miniatura

**Comprobado**
- Guía interna de MrBeast (filtrada, 2024-09; auténtica según la prensa, no oficial) [L]: el título y la miniatura fijan la
  expectativa; quien produce **tiene que conocerlos antes** («¿cómo vas a empezar el vídeo si no sabes qué espera quien mira?»).
  La miniatura es «componente crítico»: si promete algo, el vídeo lo tiene que dar.
  <https://gwern.net/doc/economics/advertising/2024-mrbeast-howtosucceedinmrbeastproduction.pdf>
- YouTube, ayuda [L]: hasta 3 títulos/miniaturas en prueba, gana el **tiempo de visualización**, hasta 2 semanas, puede salir sin
  diferencia clara; no en Shorts. <https://support.google.com/youtube/answer/16391400>
- YouTube, consejos [L]: miniatura simple y grande (se ve en muchos tamaños), título exacto, comprobar que representan el vídeo.
  <https://support.google.com/youtube/answer/12340300>

**Opinión ajena:** diseñar 3 miniaturas y 10-30 títulos antes de grabar (blogs de vidIQ y creadores) [R].
**No encontrado:** ningún estudio que compare diseñar antes frente a después; ni una prueba documentada de que se entiendan solas.
Con pocas visitas la prueba de YouTube no resolverá [Op]: hay que probar antes, fuera.

## 3. Del error a la mejora sin ahogar

**Comprobado**
- Evals de agentes (Anthropic, 2026-01-09) [L]: separar **capacidad** («qué puede hacer», con margen de mejora) de **regresión**
  («sigue haciendo lo de antes», cerca del 100 %); empezar con 20-50 casos sacados de fallos reales; calificar el resultado y no
  el camino; juez calibrado con personas y con salida «no lo sé»; leer las transcripciones; la batería es algo vivo con dueño.
  <https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents>
- Postmortem sin culpa: causas del sistema, acciones con prioridad, y «un postmortem sin revisar es como si no existiera» (Google SRE, 2016) [L].
  <https://sre.google/sre-book/postmortem-culture/>
- Crítica ordenada (Liz Lerman) [L]: lo que funciona → preguntas del autor → preguntas neutras → opiniones pidiendo permiso.
  <https://lizlerman.com/critical-response-process/>
- **Listas, a favor:** usadas para **verificar al final**, redujeron errores de expertos leyendo electrocardiogramas sin más carga
  (Sibbald y otros, 2013) [R]; ayudan más a novatos [R]. <https://pmc.ncbi.nlm.nih.gov/articles/PMC4564443>
- **En contra:** la lista quirúrgica obligatoria en 101 hospitales de Ontario no redujo mortalidad ni complicaciones (Urbach y
  otros, NEJM, 2014) [R]: imponerla no basta. <https://pubmed.ncbi.nlm.nih.gov/24620866/>
- **Modelos y muchas instrucciones:** con 500 a la vez, el mejor cumplió el 68 % y pesan más las primeras (IFScale, 2025-07) [R].
  <https://arxiv.org/abs/2507.11538>
- **Retirar:** las personas tienden a arreglar añadiendo y pasan por alto quitar, salvo que se les recuerde (Adams y otros,
  Nature, 2021-04) [R]. <https://www.nature.com/articles/s41586-021-03380-y>

**No encontrado:** estudios de listas frente a creatividad, ni un método probado para caducar reglas de diseño.

## 4. Pruebas baratas y la IA como espectador

**Comprobado**
- Prueba de 5 segundos: mide primera impresión, no usabilidad ni comprensión compleja (Gronier, J. Usability Studies, 2016) [R]; el
  tiempo de exposición debe ajustarse al estímulo (Kuric y otros, 2024) [R].
  <https://uxpajournal.org/wp-content/uploads/sites/7/pdf/JUS_Gronier_Nov2016.pdf>
- Juez LLM: sesgo de posición (Zheng y otros, 2023-06) [R] <https://arxiv.org/abs/2306.05685>; prefiere lo que reconoce como suyo
  (Panickssery y otros, 2024-04) [L] <https://arxiv.org/abs/2404.13076>; en multimodales, sesgo de longitud mayor que el de posición [R]
  <https://arxiv.org/abs/2604.18164>.
- Modelo como «espectador» de vídeo: muchos aciertan igual con los fotogramas **barajados** (2025-05) [L]: que conteste bien no
  prueba que haya seguido la historia. <https://arxiv.org/abs/2505.14321>
- Juez visual frente a personas: acuerdo κ≈0,51 contra κ≈0,84 entre personas, en otra tarea (anotar bocetos) [R]. <https://arxiv.org/abs/2604.22875>
- Participantes simulados: demasiado positivos, literales, inventan; los disfraces de persona cambian poco [R]. <https://arxiv.org/pdf/2605.18302>

**No encontrado:** validación de la prueba sin sonido o de enseñar un storyboard sin contexto; ni de un LLM juzgando miniaturas o
guiones gráficos.

## Método que se desprende [Op]

1. **Brief** de media página: para quién, qué debe entender o hacer, promesa en una frase, qué no puede faltar. Aprueba la persona.
2. **3 enfoques distintos** en 5 líneas cada uno, escritos por agentes separados o con ejes forzados (historia, metáfora, demostración),
   cada uno con título y miniatura en boceto. La persona elige o mezcla.
3. **Título y 2-3 miniaturas** antes del guion; prueba: un agente limpio (y la persona) dice de qué va viendo solo eso, y se compara
   con la promesa. La miniatura representa el vídeo entero, no sus primeros segundos.
4. **Guion y storyboard en boceto** con tabla de recursos: por cada imagen, quién la hace (generador, captura, código) y en qué
   escenas sale. Un script marca imágenes repetidas y recursos sin origen (errores ya vistos: imagen a mano, repetición).
5. **1-2 style frames** y después **animatic**; se aprueba antes de animar.
6. **Errores:** primero script; si pide criterio, un caso en una batería de regresión (ejemplo del fallo y qué se esperaba); solo
   en último caso una regla en la guía. La lista se pasa **al final**, por un revisor limpio, no mientras se idea; corta (unas 7).
7. **Caducidad:** cada regla lleva el fallo y la fecha que la motivaron; cada 5 vídeos se revisa y se quita la que no haya saltado
   o ya cubra un script. Toda retro propone también qué quitar. El creador puede saltarse una regla diciendo por qué.
8. **Juez IA:** contexto limpio, sin saber cuál es suyo, orden alternado, respuesta «no lo sé»; sirve para detectar fallos, no para
   elegir ni aprobar. Calibrarlo con lo que la persona corrige.
