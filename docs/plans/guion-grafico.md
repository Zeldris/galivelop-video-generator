# Método del guion gráfico (GVV-28)

**Estado: aprobado por la persona el 2026-12-23** (Q-17 a Q-26 en [`docs/questions.md`](../questions.md)). El método vive en la skill
[`gvv-guion-grafico`](../../.claude/skills/gvv-guion-grafico/SKILL.md) y sus reglas y casos, en [`docs/guion-grafico.md`](../guion-grafico.md). Aquí queda por qué es así.

## Lo que pide la persona (2026-12-23)

Un método para generar guiones gráficos que no limite, que siempre tenga margen de mejora y que marque una línea para que no se
repitan los fallos que se vayan encontrando.

## Punto de partida

`galivelop-social-manage` ya tiene un método para crear piezas (`docs/metodo.md`) y una guía de lectores en frío
(`docs/lectores.md`): opciones distintas antes de elegir, reglas con peso (fija, orientación, hipótesis), una tabla de lo aprendido y
lectores sin contexto con una sola pregunta. Con la presentación se aplicó al texto y no a la imagen: la miniatura no pasó por
ningún lector y el guion gráfico se diseñó aquí sin seguirlo.

**Propuesta:** no crear un segundo método. Se sigue el suyo y aquí se añade lo que falta para la imagen.

## La primera prueba con lectores

Los lectores fueron dos subagentes (`sonnet`, esfuerzo bajo), no personas: 2,5 de 5 la miniatura y 2 de 5 los fotogramas. El de los
fotogramas vio una hoja reducida y sin voz: sus quejas de letra ilegible y de que falta contexto pesan menos.

## Pasos aprobados

1. **Encargo:** para quién es y qué tiene que entender, en una frase. Es la promesa del vídeo.
2. **Tres enfoques** distintos de verdad, en boceto y hechos por separado, cada uno con su miniatura. Un lector dice de qué va viendo
   solo la miniatura y se compara con la promesa. La persona elige o mezcla.
3. **Plan por escena:** qué aporta, qué se ve, de dónde sale cada imagen (captura real, gvig o montaje nuestro) y en qué escenas se
   repite. Un script avisa de imágenes repetidas o sin origen.
4. **Material:** se pide y se comprueba antes de montar.
5. **Guion gráfico montado:** lo ve un lector sin sonido, se corrige y lo aprueba la persona.

**Obligatorio:** verdad, privacidad, que se lea bien y lo que decida la persona. El resto se salta diciendo por qué.

**Aprender:** cada fallo se convierte primero en un script; si pide criterio, en un caso que se vuelve a probar; una regla escrita es
lo último. La lista se pasa al final, no mientras se idea, y es corta. Cada regla lleva el fallo y la fecha que la motivaron; cada
cinco vídeos se mira cuál quitar.

**Los lectores detectan, no aprueban:** un modelo favorece lo que reconoce como suyo y puede acertar sin seguir el orden del vídeo.
Fuentes: [`docs/research/video-guion-grafico.md`](../research/video-guion-grafico.md).

## Decisiones de la segunda ronda

- Skill propia, y no dentro de `gw-media-video`, que usan otros proyectos (Q-22).
- Un plan por escena que se comprueba solo: imagen sin origen, fallo; imagen repetida, aviso (Q-23).
- Se estrena con la presentación desde el paso 2: tres enfoques nuevos con el texto aprobado; del guion gráfico parado se aprovechan capturas y datos (Q-24).
- Una imagen rápida de gvig por miniatura y las escenas en boceto; lo definitivo, solo del enfoque elegido (Q-25).
- Al terminar la prueba, un aviso a `gvsm` con lo aprendido (Q-26).
- La presentación se queda solo en el equipo de la persona hasta publicar el vídeo (Q-14).
