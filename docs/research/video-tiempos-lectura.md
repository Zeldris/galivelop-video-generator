# Cuánto debe durar una escena con texto

Consultado el 2026-12-28. Marcas: **[L]** leí la fuente; **[S]** solo resumen o fuente secundaria; **[P]** propuesta mía; **[C]** costumbre, sin evidencia.

## Lo principal
- Los 0,3 s/palabra son el suelo orientativo de la BBC para subtítulos, y la propia BBC avisa de que contar solo palabras es "inaceptablemente burdo": pide más tiempo con gráficos, etiquetas (+1 s) y palabras difíciles.
- No he encontrado ningún estudio que fije el máximo de una escena de vídeo. El máximo de abajo es una propuesta.
- Ninguna norma citada está pensada para rótulos de motion graphics: son de subtítulos o de lectura de texto corrido. Se toman por analogía.

## 1. Velocidad de lectura

| Fuente | Cifra | ≈ s/palabra |
|---|---|---|
| [BBC Subtitle Guidelines v1.2.5, marzo 2026][bbc] [L, copia alojada fuera de la BBC] | 160-180 ppm; mínimo orientativo 0,3 s/palabra | 0,33-0,375 |
| [Netflix español][nes], actualizada 2026-05-12 [L] | máx. 17 cps adultos, 13 infantil; 42 caracteres/línea | ~0,33 |
| [Netflix inglés][nen], 2025-12-19 [L] | máx. 20 cps adultos, 17 infantil | ~0,28 |
| [Netflix general][ngen], cambios 2022-10-07 [L] | cada subtítulo entre 5/6 s y 7 s | - |
| UNE 153010 (2012; una fuente cita revisión de 2023) [S][une] | 15 cps de referencia; 1-6 s de media según [otra fuente secundaria][ue] | ~0,37 |
| [Brysbaert 2019][brys], 190 estudios [L] | lectura silenciosa en inglés 238 ppm (no ficción); en voz alta 183 ppm | 0,25 |
| Id., cinco estudios en español [S][ripoll] | 278 ppm (muestra pequeña) | 0,22 |

La conversión a s/palabra es mía y aproximada (depende de la longitud de las palabras). Conviene medir en **caracteres**, que sirve para los dos idiomas. Las velocidades de Netflix son **máximos**, y las de Brysbaert son lectura sin nada que compita.

**Seguimiento ocular**
- [Szarkowska y Gerber-Morón, PLOS ONE, 2018][plos] [L], a 12, 16 y 20 cps: la comprensión no cambió. Los hispanohablantes dedicaron a leer el 53 %, 62 % y 67 % del tiempo en pantalla (película en húngaro). A más velocidad queda menos para la imagen. A 12 cps hubo más relecturas, y con audio en inglés también más frustración.
- [Kruger, Wisniewska y Liao, 2022][kwl] [L, resumen], a 12, 20 y 28 cps: al subir la velocidad bajó la comprensión y quedaron más subtítulos sin terminar.
- "Regla de los 6 segundos" (dos líneas llenas, 6 s): su origen no está claro y [se ha puesto en duda][seis] [S]. [C]

## 2. Qué lo cambia

| Factor | Evidencia | Efecto |
|---|---|---|
| Imagen en movimiento o densa | [BBC][bbc] §4.3.4 [L]; [Liao et al. 2021][liao21] [S] | Dar más tiempo; no hay factor numérico |
| Voz que dice lo mismo | [Liao et al. 2022][liao22] [L, resumen]: con audio se depende menos del subtítulo (espectadores chinos) | El texto puede leerse en parte "de oído" |
| Sin sonido | [Szarkowska et al. 2024][mute] [L], a ~16,85 cps: 1253 ms leyendo frente a 996 ms; comprensión 77,7 % frente a 81,3 % | Unos +25 % de lectura: diseñar para sin sonido |
| Texto idéntico a la narración (aprendizaje) | [Adesope y Nesbit 2012][ades] [S]: mejor con términos clave que literal; [Yue et al. 2013][yue] [S]: el literal perjudica | Rótulo corto, no transcripción |
| Voz que dice otra cosa | No encontré estudio con cifra | No solapar texto largo con voz distinta [P] |
| Palabras difíciles, cifras | [BBC][bbc] §4.3 [L] | Más tiempo, sin cifra |
| Código | [Busjahn 2015][bus] [S]: se lee menos en línea recta que la prosa; fijaciones de ~351 ms y 37 % de regresiones (Busjahn 2011, citado por terceros) | Mucho más lento; no hay ppm fiable |
| Móvil | [NN/g, 2016-12-11][nng] [L]: comprensión igual; texto difícil, +30 ms/palabra | Poco efecto si la letra se lee. Sin estudio de subtítulos móvil frente a TV |

## 3. El exceso
- Subtítulos lentos: relecturas y, a veces, frustración ([PLOS 2018][plos]). La BBC [L] avisa de que un subtítulo que se queda se vuelve a leer, y pide no colgar más de 1,5 s tras el habla.
- [Guo, Kim y Rubin, 2014][guo] [L], 6,9 millones de sesiones de cursos: la mediana de visionado no pasa de 6 min, y en general los narradores rápidos retuvieron más (con excepción en vídeos de 6-12 min). Habla de vídeo entero y voz, no de escenas.
- [WCAG 2.2, 2.2.2][wcag] [L]: los 5 s son para poder pausar movimiento automático en una web. **No** es un tiempo de lectura.
- Más cortes suben la atención, pero con contenido intenso pueden empeorar el recuerdo (línea de [Lang et al.][lang]) [S, muy secundaria].
- "Cambia algo cada 3-5 s" y "la espera se nota a los N segundos" en una escena: **[C]**, sin estudio que yo haya encontrado.

## 4. Apreciar un elemento sin texto
- Reconocer de qué va una imagen es muy rápido (por encima del azar con 13 ms: [Potter et al. 2014][potter] [S], con [fallo de réplica a 27 ms][mag]). Eso es detectar, no apreciar.
- En un museo, mediana de 17 s ante un cuadro ([Smith y Smith 2001][smith] [S]): mirada libre, no vale para vídeo.
- **No hay cifra aplicable.** Los 1-3 s de abajo son [P].

## Propuesta de fórmula [P]

```
L   = caracteres / v          v = 15 cps (es), 17 cps (en)
                              términos técnicos, comandos, cifras: sus caracteres cuentan doble
min = E + 0,5 + L × k + V     (nunca menos de 2 s)
max = el mayor de (min × 1,4) y (min + 1,5 s)
```

| Símbolo | Valor |
|---|---|
| E | lo que tarda la animación en dejar el texto **completo y quieto**; no cuenta como lectura |
| 0,5 s | encontrar el texto |
| k | 1 fondo quieto; 1,25 fondo en movimiento o vertical denso |
| V | 0 solo texto; 1 s por elemento nuevo que hay que ver (tope 3 s). Si aparecen después del texto, se suman igual |

- **Voz que dice lo mismo:** min = el mayor de la fórmula y (fin de la voz + 0,5 s); max = fin de la voz + 1,5 s, salvo que el min sea mayor.
- **Voz que dice otra cosa:** rótulo de 6 palabras como mucho, o leer primero y hablar después.
- **Código:** resaltar la línea que importa y contar solo esa (doble); el resto es decorado. Si hay que leerlo entero, 2-3 s por línea [P, a calibrar].
- **Escena larga:** por encima de 7 s, algo debe cambiar (revelar por partes), y cada parte se calcula con la fórmula.
- **Bilingüe:** si es el mismo vídeo en dos idiomas, calcular cada uno.

Ejemplo: 12 palabras, 66 caracteres, español, fondo quieto, sin imagen, E = 0,4 s: min = 0,4 + 0,5 + 4,4 = **5,3 s**; max = **7,4 s**. Con 0,3 s/palabra salían 3,6 s. El 1,4, el 1,25 y el 0,5 son míos, sin estudio detrás.

## Cómo calibrar con una persona [P]
1. Tres escenas reales: solo texto, texto con imagen en movimiento, y código o diagrama.
2. Cada una en tres duraciones: **A** = 0,8 × min, **B** = min, **C** = max. En móvil, a tamaño real, sin pausar.
3. Ver algo por segunda vez acelera la lectura: preparar tres textos equivalentes (mismos caracteres) y dar a cada duración uno distinto. Así cada visionado es el primero.
4. Orden al azar y sin decir cuál es cuál. Tras cada una: ¿terminaste de leer? ¿qué decía? ¿viste la imagen? ¿corta, bien o larga?
5. Después, el clip con la misma escena a las tres duraciones seguidas, solo para juzgar el ritmo.
6. Ajustar: si no termina en B, bajar v en 1-2 cps; si B le parece larga, subirlo; si C le parece bien, dejar el 1,4; si le parece larga, 1,2.
7. Apuntar los valores y repetir con el siguiente vídeo. Una persona que conoce el proyecto lee más rápido que un espectador nuevo: si es posible, probar también con alguien de fuera.

[bbc]: https://wallspace.studio/docs/matt-architecture/BBC%20Subtitle%20Guidelines%20v1.2.5%20March%202026.pdf
[nes]: https://partnerhelp.netflixstudios.com/hc/en-us/articles/217349997-Castilian-Latin-American-Spanish-Timed-Text-Style-Guide
[nen]: https://partnerhelp.netflixstudios.com/hc/en-us/articles/217350977-English-Timed-Text-Style-Guide
[ngen]: https://partnerhelp.netflixstudios.com/hc/en-us/articles/215758617
[une]: https://core.ac.uk/download/148663927.pdf
[ue]: https://universidadeuropea.com/blog/subtitulado-sordos/
[brys]: https://doi.org/10.1016/j.jml.2019.104047
[ripoll]: https://ojs.ehu.eus/index.php/psicodidactica/article/view/23345
[plos]: https://pmc.ncbi.nlm.nih.gov/articles/PMC6007935
[kwl]: https://www.cambridge.org/core/journals/applied-psycholinguistics/article/why-subtitle-speed-matters-evidence-from-word-skipping-and-rereading/A7DB0CBF5910353143738CF9C1721317
[seis]: https://benjamins.com/catalog/tcb.00022.sza
[liao21]: https://scholars.hkbu.edu.hk/en/publications/using-eye-movements-to-study-the-reading-of-subtitles-in-video/
[liao22]: https://www.cambridge.org/core/journals/applied-psycholinguistics/article/impact-of-audio-on-the-reading-of-intralingual-versus-interlingual-subtitles-evidence-from-eye-movements/25E571F737EBCB68FF992910E54949E7
[mute]: https://pmc.ncbi.nlm.nih.gov/articles/PMC11458047/
[ades]: https://rex.libraries.wsu.edu/esploro/outputs/journalArticle/Verbal-Redundancy-in-Multimedia-Learning-Environments/99900601157101842
[yue]: https://sites.lifesci.ucla.edu/psych-bjorklab/wp-content/uploads/sites/13/2016/07/YueBjorkBjork2013_redundancy.pdf
[bus]: https://huang.isis.vanderbilt.edu/cs8395-f23/paper/linear-order-eye.pdf
[nng]: https://www.nngroup.com/articles/mobile-content/
[guo]: https://up.csail.mit.edu/other-pubs/las2014-pguo-engagement.pdf
[wcag]: https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html
[lang]: https://wikidocs.net/461491
[potter]: https://pubmed.ncbi.nlm.nih.gov/24374558/
[mag]: https://findanexpert.unimelb.edu.au/scholarlywork/1053561-failure-to-detect-meaning-in-rsvp-at-27-ms-per-picture
[smith]: https://researchwith.montclair.edu/en/publications/time-spent-viewing-art-and-reading-labels/
