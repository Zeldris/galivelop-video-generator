<!-- galivelop-workflow v0.11.0 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/0.2.0-esquemas`, ya con `main` (`v0.1.0`) dentro |
| **Fase / tarea** | **0.1.0, cerrada el 2026-12-26:** en `main` (`eca2f68`, PR 4) y etiquetada `v0.1.0`, con el sí de la persona y el CI en verde. Retro aprobada (Q-58): GVV-44, GVV-45, GVV-46 y el comienzo de GVV-8. Toca la 0.2.0 (`docs/roadmap.md`) |
| **Último punto estable** | `main` en `eca2f68`, con el CI en verde |
| **En curso** | **GVV-32**: Q-60 a Q-64 contestadas (todo a) y plan en `docs/plans/trailer.md`. Hechos y revisados los pasos 1 (`layers`, `push`), 2 (`ambient`, `light`), 3 (el pulso), 4 (`clips.json`, `clip` y la espera de imágenes) y 5 (la guía, `TRAILER.md` en la skill), ya en esta rama y comparados con el plan: 1 medio y 3 leves, arreglados (una toma que acaba ya no deja un hueco sin avisar; y cada fotograma se repinta entero, porque Chrome no repinta lo que se mueve una fracción mínima de píxel y el resultado dependía de cuántas páginas lo sacaban: un 23 % más por fotograma). Falta el 6, la muestra, que espera `P-s2q7pr` (el faro en 4 capas, a `image-generator`: aceptada el 2026-12-26) y `P-a3dayv` (música de 18 s, a `music-generator`: vista, sin aceptar). Presupuesto de compactaciones: 2. **GVV-47**, entregada (`P-cj8xxg`; falta que Evaluator la cierre). **GVV-41**, entregada y con nota (6/10; `P-7yh927`, falta que social-manage la cierre). Propuestas W1 a W3, avisadas al flujo (`A-40w13f`) |
| **Siguiente paso** | **GVV-43** (`P-fvh06d`): guion gráfico con `gvv-guion-grafico`, paso 2: tres enfoques hechos por separado (una historia, una metáfora, una demostración); la persona elige uno y se escribe `plan.json`. **GVV-42** (`P-d7sjvz`): contestado el 2026-12-27, plan en `docs/plans/solo-cambia-la-musica.md`; falta que social-manage diga si pide la figura que lleva la fragua. GVV-32, paso 6, cuando lleguen `P-s2q7pr` y `P-a3dayv` (esta la acepta la persona en su repo). GVV-33 (Tarkor, `P-d71x96`): guion aprobado, no se monta hasta que lleguen los dibujos y la voz |
| **Check** | `python3 -B -m unittest discover -s tests`, `python3 .claude/gw/scripts/config.py validate`: verde en el CI sobre `eca2f68` |

- `galivelop-anime-generator` lo trabaja la persona en su sesión: aquí no se toca; pedida allí la pareja en 3D (`P-m0jhh7`).
- No borrar `entrega/` (Q-14) ni `marca/` (`P-m0jhh7`) de `content/proyectos/galivelop/2026-12-23/`. `P-aaxqv7`: `gvsd close` cuando su repo entregue.
- El vídeo del taller (GVV-29), solo en este equipo: `content/proyectos/galivelop-image-generator/2026-12-22/01-video-taller/video/work/taller-ig-faro.mp4`.
- La pieza de GVV-41 está en `content/proyectos/tarkor/2026-12-25/01-una-moneda/`, solo en este equipo (`.git/info/exclude`).
- Con `/tmp` por encima del 70 %, check y subida con `TMPDIR=~/.cache/gvv-push-tmp`: si no, fallan las pruebas del faro por cuota (2026-12-25).
- Al recibir cambios sobre un vídeo ya montado, antes de tocar nada: `python3 scripts/marcador.py ronda` (`docs/marcador.md`).

## Decisiones de la persona (2026-12-22)

- La regla «Nunca en pantalla» dice «clientes y empresas ajenas», sin nombres de empresas; el historial de git no se reescribe.
- `main` se crea esta vez sin retro; la primera retro completa, en el PR `v/0.1.0` → `main`.

- **2026-12-23: quien pide un vídeo es el cliente.** Se construye todo lo que pide, o mejor, sin perder nada; nuestras guías recomiendan y no ponen
  topes. Los modelos y herramientas que usamos no son «empresas ajenas». Aplicado en `scripts/encargo.py`, `docs/encargo.md`, la guía y el DDD.

## Avisos por gvsd

Enviados el 2026-12-22, sin respuesta aún: A-93ev87, A-xwfb4k, A-cc9kjv, A-akg0nq, A-zqcq88, A-w1g6v3, A-a6nkty, A-1vgrkf (social), A-brrnen (imagen), A-9z2d9s (música), A-ftk5n0 (voz).

Enviado el 2026-12-24: A-ychfsp (social), el método del guion gráfico (GVV-28).

Enviado el 2026-12-25, con el sí de la persona: A-713vqs (social), la crítica del público a la presentación y revisar si se entienden sin ser del oficio los guiones de
GVV-33, GVV-41, GVV-42 y GVV-43. Contestan en el hilo de cada petición; un cambio de texto en GVV-42 o GVV-43 vuelve a pasar por la persona.

Enviado el 2026-12-25, con el sí de la persona: A-80y2gp (música), cómo ha quedado cortada la base A de `P-b9n7r3` en GVV-41. En el hilo de esa petición no podemos escribir.

Enviado el 2026-12-25, con el sí de la persona: A-bh9b7j (social), su crítica a GVV-41, y propuestas en P-d7sjvz (GVV-42: voz en la escena 5 y otras escenas al final) y P-fvh06d
(GVV-43: que lo narre la misma voz ya mejorada). Esperar su respuesta antes de montar; si no contestan, vale el guion aprobado. Un texto cambiado vuelve a la persona.

Visto el 2026-12-25: los cuatro guiones de A-713vqs están contestados. En P-d71x96 la persona aprobó el rótulo nuevo de la escena 2; P-d7sjvz (GVV-42) y P-fvh06d (GVV-43)
traen `approved_by_person: true` y el encargo cambiado: leerlos antes de empezar.

Pedido el 2026-12-24: P-rcq2hn (música), la del vídeo del taller de Galivelop IG, 25 s, huella `c4b9baf6` (GVV-29).

Aceptadas por la persona el 2026-12-24 («revisa el inbox y acepta las peticiones»), de `galivelop-social-manage`: P-7yh927 (GVV-41), P-d7sjvz (GVV-42), P-fvh06d (GVV-43) y
P-d71x96 (GVV-33, Tarkor, guion nuevo; sin montar hasta que lleguen los materiales). Contestado en los cuatro hilos qué hace falta de los materiales. P-ghffwg (música de Tarkor),
entregada, comprobada y cerrada: Q-37, retirarla, ya no aplica.

Vistos el 2026-12-24: A-ptd5yz (el faro en 3D es la 0.1.0 de `galivelop-anime-generator`, sin fecha) y A-ft2drk (lo generado y pesado, a `/run/media/deck/SD128/galivelop/<repo>/`).

Recibido el 2026-12-23: A-56q3cg (`gvrun`, turnos de GPU y CPU), visto. **Aplicado con el sí de la persona:** `checkWrapper` en `.claude/gw.json` pide turno
de CPU para el check, y `AGENTS.md` dice que el `check` y el `render` de un vídeo van con `gvrun hold cpu --app gvvideo`. Un `push` puede esperar turno.

Visto el 2026-12-26: A-d4458a (imagen), Fable para trabajo creativo, confirmado aquí por la persona: `.claude/gw/gw-selector.md`.
En P-d71x96 (Tarkor), aprobada la voz en inglés; sigue sin montarse hasta que lleguen el encargo y los materiales. P-d7sjvz y P-fvh06d recogen
nuestras propuestas del 2026-12-25 en sus guiones nuevos.

Visto el 2026-12-26: A-f0bgmp (anime), temporales de sesión movidos a la SD. Nada que rescatar: `claude/0.1.0-sonido` ya está en `main` y el commit suelto del clon de
GVV-40 era un apaño de una prueba.

## Para la próxima publicación

El primer commit: flujo, skill de vídeo, piezas de prueba y licencias.

## Hecho (5 últimas)

1. 2026-12-25 — GVV-41: «It drew a coin», 26 s, entregado en `P-7yh927` con los textos nuevos de social-manage y la base A-5 cortada a medida. Lector en frío, 3/5; tras él, el segundo golpe de la escena 5 pasó de 3,4 a 4,5 s, sin otro lector. Antes del 12 de enero hay que mirar que Reputación siga con el emoji.
2. 2026-12-25 — GVV-31: esquemas y datos animados. `diagram.js` añade a `window.kit` trazo, enlaces, recorridos, barras y líneas (`FORMAT.md`, `docs/plans/esquemas.md`). Revisado: 1 grave y 3 medios, arreglados. La muestra interna gustó a la persona (Q-56).
3. 2026-12-25 — GVV-34: el Marcador. `scripts/marcador.py` apunta rondas y una nota general del 1 al 10 (D-15) y saca la tabla; `video.mjs render` apunta lo que tarda en `video/renders.jsonl` (`docs/marcador.md`). Revisado: 8 hallazgos; los 2 medios, arreglados; los 6 leves, en pendientes.
4. 2026-12-25 — GVV-40: fuera la música por código. El motor y la cartela rechazan `video/score.mjs`; la cartela monta la música que se le pasa (quinto argumento), medida en lo que suena, y sin ella solo acepta una pieza muda. La imagen de la cartela no cambia ni un fotograma. Revisado: 1 hallazgo, arreglado.
5. 2026-12-24 — GVV-30: roadmap de la 0.0.0 a la 1.0.0 en dos rondas con la persona (Q-40 a Q-49; D-11 a D-14). El 3D sale a un repo nuevo, `galivelop-anime-generator`.

## Pendiente

Lo pendiente está en el archivo de `pendingFile` (`.claude/gw.json`; por defecto `docs/records/pending.md`): decisiones de la persona que bloquean algo, problemas conocidos, ideas sin planificar. Se añade y se quita allí; `handoff.py move-pending` rehace esta línea y `handoff.py add-pending "texto"` añade sin leer el archivo.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `python3 -B -m unittest discover -s tests`, `python3 .claude/gw/scripts/config.py validate`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
