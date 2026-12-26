# Sonido y mezcla determinista (lectura del 2026-12-23)

Sirve a `docs/plans/sonido-y-montaje.md` (GVV-15, GVV-5, GVV-7). Pruebas con **ffmpeg n8.1.2** y señales sintéticas.
**Oficial** = lo dice quien manda en la plataforma o la norma; **tercero** = medido o contado por otros; **nuestro** = decisión sin estudio detrás.

## Qué cambiar del plan

1. **Quitar `sidechaincompress`, no solo por «reaccionar tarde»: no es determinista.** En 20 ejecuciones salieron 4 audios
   distintos; las muestras comunes coinciden, pero **se recorta el final** un trozo que cambia (hasta unos 0,8 s de 16 s con el
   filtro solo). Con la orden actual del motor (con `amix` y `loudnorm`), 12 pasadas dieron 16,000, 15,999 y 15,957 s.
2. **Quitar `loudnorm` del todo** y usar ganancia fija medida antes, más limitador. Misma sonoridad, sin modo dinámico posible.
3. **Volumen final:** mantener −14 LUFS ±1, pero anotar que es medición de terceros, no una regla publicada por YouTube.
4. **Pico:** limitar a −1,5 dB sobremuestreado y **exigir ≤ −1 dBTP medido en el MP4 ya codificado**, no en el WAV.
5. **Música bajo la voz:** 18 LU es prudente y sale medido (18,3). El estudio solo pide 10 o más; los 20 dB de WCAG no se
   aplican a vídeo. Q-9 (oír 12 y 18) sigue siendo buena idea.
6. **AAC a 384 kbps** (la guía y YouTube lo dicen; el motor usa 192k).
7. **Listas de edición:** YouTube pide [«No Edit Lists»](https://support.google.com/youtube/answer/1722171) y el MP4 de
   ffmpeg suele llevar una por el AAC. Probar `-use_editlist 0` y comprobar el desfase (no probado aquí).
8. **Niveles de partida:** la música real de la prueba 5-7 mide −14,2 LUFS y −1,7 dBTP; se nivela siempre midiendo, sin dar por hecho −14.

## 1. Volumen final y pico

| Dato | Valor | Clase |
|---|---|---|
| Sonoridad que publica YouTube para subir | **ninguna** en sus [ajustes recomendados](https://support.google.com/youtube/answer/1722171) | oficial (ausencia) |
| Referencia de reproducción de YouTube | −14 LUFS | [tercero, 2019](https://www.meterplugs.com/blog/2019/09/18/youtube-changes-loudness-reference-to-14-lufs.html) |
| Baja lo que se pasa; no sube lo que se queda corto | sí | [tercero, 2017](https://productionadvice.co.uk/stats-for-nerds/) |
| Audio de subida | AAC-LC u Opus, 48 kHz, estéreo 384 kbps | [oficial](https://support.google.com/youtube/answer/1722171) |
| Pico real en PCM | −1 dBTP; −2 en MPEG-1 L2 y AC-3 (no habla de AAC) | [EBU Tech 3343](https://tech.ebu.ch/docs/tech/tech3343.pdf) |
| Pico para AAC y Vorbis | −1 dBTP; −2 si el máster pasa de −14 LUFS | [Spotify, oficial de Spotify](https://support.spotify.com/us/artists/article/loudness-normalization/) |

La radiodifusión europea usa −23 LUFS, y en streaming admite [−20 a −16 como paso intermedio](https://tech.ebu.ch/docs/r/r128s2v2_0.pdf)
(EBU R 128 s2). AES propone para audio por internet −18 voz y −16 música ([contado por un tercero](https://productionadvice.co.uk/td1008/);
es [TD1008](https://www.aes.org/technical/documentDownloads.cfm?docID=731), sustituida por AES77, y es de solo audio).

## 2. Cuánto baja la música con la voz

| Fuente | Valor | Cómo se midió | A quién aplica |
|---|---|---|---|
| [Torcoli y otros, JAES 2019](https://cris.fau.de/publications/234640600) (Fraunhofer y Salford) | voz sobre música **≥ 10 LU**; sobre ambiente ≥ 15 LU | escucha con 22 personas de oído normal; los no expertos quieren 4 LU más que los expertos | locución de documental de TV |
| [Resti, Torcoli y otros, QoMEX 2023](https://arxiv.org/pdf/2305.19100) | la preferencia varía mucho (rango intercuartil medio 5,7 LU) y depende del tipo de fondo | escucha con diálogo separado de la mezcla | TV |
| [WCAG, técnica G56](https://www.w3.org/WAI/WCAG21/Techniques/general/G56) | **20 dB** | media RMS o dB(A), no LUFS; se admiten ruidos sueltos de 1-2 s | accesibilidad |
| [WCAG 1.4.7](https://www.w3.org/WAI/WCAG22/Understanding/low-or-no-background-audio.html) | 20 dB, sin fondo o fondo apagable | nivel **AAA** | **solo contenido de solo audio**, no la pista de un vídeo |
| [EBU R 128 s4](https://tech.ebu.ch/docs/r/r128s4.pdf) | programa menos diálogo ≤ 5 LU | sonoridad BS.1770 | cine y series; **no** es la distancia música-voz |

En R 128, s2, s4 y Tech 3343 no encontré ninguna cifra de música bajo la voz.

**Tiempos.** Torcoli describe bajada, adelanto antes de la voz, espera y subida, pero **no pude abrir el PDF** (403). Un extracto
del buscador da 10-17 LU en documentales y rampas de 200-500 ms; sin verificar, no usar como prueba. **Nuestro**, a juzgar de oído:
bajada de 0,3 s que acaba cuando empieza la voz, 0,5 s de espera y subida de 0,5 s, y unir tramos de voz separados menos de 1,5 s.

## 3. Método determinista con ffmpeg

### `loudnorm`: cuándo cae en dinámico

Según [`af_loudnorm.c` n8.1.2](https://github.com/FFmpeg/FFmpeg/blob/n8.1.2/libavfilter/af_loudnorm.c) y la
[documentación](https://ffmpeg.org/ffmpeg-filters.html#loudnorm), el modo lineal (`linear=true`, por defecto) exige a la vez:

- las cuatro medidas `measured_I`, `measured_TP`, `measured_LRA`, `measured_thresh` (sin ellas, una pasada = dinámico);
- `measured_TP + (I − measured_I) ≤ TP`;
- `measured_LRA ≤ LRA`;
- y `measured_LRA` y `measured_I` distintas de 0 (una señal estable con LRA 0 cae en dinámico: comprobado).

Excepción: una entrada de menos de 3 s se trata siempre en lineal. En dinámico trabaja a 192 kHz. **Dos pasadas no garantizan lineal**:
con picos altos cae a dinámico sin fallar; solo se ve en `print_format=summary`. La ganancia fija propia hace lo mismo que el
modo lineal sin esa trampa.

### Receta propuesta

Medir con `ebur128` voz (`IV`) y música (`IM`). Voz a −16 (`GV = −16 − IV`); música en pausas 6 LU por debajo de la voz
(`GP = −22 − IM`); al hablar baja `D = margen − 6` dB más (12 para un margen de 18). Sumar en coma flotante, medir la suma
(`I`) y aplicar `G = −14 − I` con limitador. Grafo probado (voz en 2-6 y 10-14 s de un vídeo de 16 s):

```
[0:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,volume=${GV}dB:precision=float,apad=whole_dur=16[v];
[1:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,asetnsamples=n=480,volume=${GP}dB:precision=float,
 volume='pow(10,-12*min(1,0+clip(min((t-1.7)/0.3,(6.5-t)/0.5),0,1)+clip(min((t-9.7)/0.3,(14.5-t)/0.5),0,1))/20)':eval=frame:precision=float[m];
[v][m]amix=inputs=2:duration=shortest:normalize=0[a]
```

```sh
ffmpeg -i voice.wav -i music.wav -/filter_complex graph.txt -map '[a]' -t 16 -c:a pcm_f32le -bitexact pre.wav
ffmpeg -i pre.wav -af "volume=${G}dB:precision=float,aresample=192000,alimiter=limit=-1.5dB:attack=5:release=50:level=false:latency=true,aresample=48000" -c:a pcm_s24le -bitexact mix.wav
```

- `asetnsamples=n=480` hace que la ganancia cambie cada 10 ms; sin él va a saltos del tamaño del bloque de entrada.
- `alimiter` necesita `level=false` (por defecto reescala a 0 dB) y `latency=true` (si no, retrasa el audio)
  ([documentación](https://ffmpeg.org/ffmpeg-filters.html#alimiter)). Limita muestras, **no pico real**: de ahí el sobremuestreo 4x y medir después.
- `apad` siempre con `whole_dur`: sin fin, una rama que no alimenta la salida dejó ffmpeg colgado.

### Medidas

| Prueba | Resultado |
|---|---|
| Entradas: voz −27,9 LUFS, música −10,3 | `GV` +11,9, `GP` −11,7, `G` +3,8 |
| Salida | **−14,0 LUFS**, pico real −3,3 dBFS (en esta señal el limitador no actuó) |
| Con voz: voz / música (antes de `G`) | −15,7 / −34,0 → **18,3 LU**; en pausa −22,0 |
| Receta completa, 20 veces | **1 solo resultado** (byte a byte) |
| MP4 con `-bitexact`, 2 veces, `-threads 4` | mismo SHA-256 |
| `sidechaincompress` solo, 20 veces | 4 resultados (con `-filter_complex_threads 1` también) |
| Motor actual (audio), 20 veces | 4 resultados |
| `loudnorm` una pasada / dos (lineal), 2 veces | iguales entre sí; −14,0 (dinámico) y −13,8 |
| AAC 128k/192k/384k sobre la mezcla | −14,1 / −14,0 / −14,0; pico −3,4 / −3,4 / −3,3 |
| AAC sobre ruido limitado a muestra (caso extremo) | WAV +1,3 dBTP → AAC hasta +2,0; con limitador 4x a −1, el WAV queda en −0,6 |

Orden de medida: `ffmpeg -nostats -i X -af ebur128=peak=true:framelog=quiet -f null -`. «Determinista» vale con la misma versión
de ffmpeg y la misma máquina; entre máquinas o versiones no se probó.

## 4. Detección por script

Umbrales **nuestros**. Se miden sobre las pistas ya niveladas (voz y música por separado) y sobre el MP4 final.

| Fallo | Cómo | Falla si | Límite |
|---|---|---|---|
| Silencio sin declarar | `silencedetect=noise=-50dB:d=0.5` sobre la mezcla | un tramo no cae dentro de uno declarado (±0,3 s) | mira amplitud, no sonoridad; una cola larga puede contar. Probado: hueco 7-8,5 → 7,08-8,53 |
| Música corta | `ffprobe -show_entries format=duration` y `silencedetect` al final | dura menos que el vídeo − 0,05 s, o calla antes del final sin declararlo | la duración sola no ve un relleno de ceros |
| Música cerca de la voz | en cada stem, `atrim` de cada tramo y `concat`, y luego `ebur128` (no `aselect`: en ffmpeg 8.0.1 deja pasar todo sin avisar; comprobado el 2026-12-23) | voz − música < margen − 1 LU | es una media; para picos, `ebur128=metadata=1,ametadata=print:key=lavfi.r128.M` (cada 100 ms, ventana de 400 ms) |
| Volumen final | `ebur128=peak=true` sobre el MP4 | I fuera de −14 ±1, o pico > −1 dBTP | el medidor tiene tolerancia; sonoridad integrada de menos de unos segundos no es fiable |
| Recorte del final | comparar duración del audio con la del vídeo | difieren más de un fotograma | cubre el fallo de `sidechaincompress` |

Ninguno dice si la música es bonita, si la voz se entiende o si hay enmascaramiento por frecuencias.

## 5. Diseño de sonido en un vídeo corto y calmado

**No encontré estudios** sobre cuándo callar la música o su relación con los cortes en vídeo corto. Todo esto es costumbre del oficio:

- El silencio es un recurso de subrayado; usar pocos y declarados ([guía de «spotting»](https://www.artofcomposing.com/how-to-spot-a-film)).
  Los dos del plan (tras «detrás» y antes de la cita) encajan.
- Las marcas siguen ideas, no cada corte: la música cambia en los giros del relato (**nuestro**, ya lo hace el plan).
- Final: que la última nota caiga donde acaba el texto y se apague sola, sin fundido forzado
  ([costumbre](https://blog.mediamusicnow.co.uk/2026/03/26/editing-music-for-video/)). Inicio: entrada limpia en el segundo 0 (**nuestro**).
- **Dos músicas:** no hace falta componer dos. Una sola composición con pistas separadas: sin voz, todo, y la mezcla a −14; con
  voz, quitar o suavizar la melodía y bajar. Pedir otra solo si de oído la melodía pelea con la voz (**nuestro**).

## 6. Qué debe llevar una petición de música

- Duración exacta del vídeo en segundos; el archivo dura eso, cola incluida.
- Marcas en segundos (salidas de `cuts.js`), qué pasa en cada una y cuáles son exactas, con tolerancia (±0,2 s, **nuestro**).
- Silencios declarados con inicio y fin, y si la nota se apaga sola o corta.
- Carácter: tempo, compás, instrumentos, lo prohibido (batería, golpes, efectos), intensidad por tramo.
- Cola: en qué segundo suena la última nota y que haya caído por debajo de −50 dB al final.
- Tramos con voz, para que ahí no haya melodía protagonista.
- Formato: WAV estéreo 48 kHz, sin limitar, pico −1 dBTP o menos; sonoridad declarada (el montaje la renivela).
- Pistas separadas (melodía, arpegio, resto) del mismo largo y origen, y que sumadas den la mezcla.
- Identificador de la versión de marcas, para que `check` rechace música hecha con otras.

## Sin comprobar

- El PDF de Torcoli 2019 (tiempos y práctica en documentales) y el texto de AES TD1008 / AES77.
- La referencia de YouTube hoy: las medidas de terceros son de 2017 y 2019.
- La receta con la voz real (no hay ninguna en el repo): con sus picos el limitador puede actuar y dejar la sonoridad algo por
  debajo de −14; el `check` lo vería.
- El efecto de `-use_editlist 0`, y todo en otra versión de ffmpeg u otra máquina.
