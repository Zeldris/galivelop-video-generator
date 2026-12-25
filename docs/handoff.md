<!-- galivelop-workflow v0.11.0 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/0.2.0-esquemas` (sale de `claude/0.2.0-marcador`, esta de `claude/0.2.0-moneda`, y esta de `claude/0.1.0-ddd`, que espera la música de GVV-29) |
| **Fase / tarea** | 0.1.0: falta GVV-29, a la espera de su música. Roadmap hasta la 1.0.0, aprobado (GVV-30, `docs/roadmap.md`) |
| **Último punto estable** | La fusión de GVV-31, `c85c546`, revisada y con el check completo en verde |
| **En curso** | **GVV-41, el final de «It drew a coin»** (2026-12-25). Hecho: ronda 1 apuntada; los textos nuevos de social-manage (escenas 1, 2 y 5 y portada, en `P-7yh927`); la base A-5 de `P-b9n7r3` montada con `video/music.sh` (fuera la segunda frase igual); cortes nuevos en `cuts.js` (3,4, 7,6, 12,2, 15,1 y 21,5; la moneda vuelve en 17); ficha, texto alternativo y crédito del piano en `media/entrega/`. Lector en frío, 3/5: no le bastaban 3,4 s para el segundo golpe de la escena 5; ahora son 4,5. Renderizado así y con el `check` en verde (sin segundo lector). Falta: que la persona lo vea y lo oiga (`media/entrega/it-drew-a-coin.mp4`), y con su sí: `gvsd deliver`, avisar a música de los cortes en `P-b9n7r3` y la nota del Marcador. Antes de publicar, mirar que Reputación siga con el emoji. Entrega antes del 9 de enero. El mudo anterior, en `~/.cache/gvv-push-tmp/moneda-mudo/`. |
| **Siguiente paso** | Acabar GVV-41 (arriba). Después, cerrar la 0.1.0. **GVV-29:** la herramienta del faro, terminada; el vídeo del taller espera su música (`P-rcq2hn`): al llegar, render y faro. Mientras no llegue, el diseño de GVV-32 (tráiler: cámara, capas y cortes a ritmo; Q-47: pasa delante lo que no depende de nadie). Después, llevar `v/0.1.0` a `main` con sus tres fases y el sí de la persona. Luego la 0.2.0. `galivelop-anime-generator` lo trabaja la persona en su sesión: aquí no se toca; pedida allí la pareja en 3D (`P-m0jhh7`). No borrar `entrega/` (Q-14) ni `marca/` (`P-m0jhh7`) de `content/proyectos/galivelop/2026-12-23/`. `P-aaxqv7`: `gvsd close` cuando su repo entregue. |
| **Check** | `python3 -B -m unittest discover -s tests`, `python3 .claude/gw/scripts/config.py validate`: verde sobre `c85c546` |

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

Pedido el 2026-12-24: P-rcq2hn (música), la del vídeo del taller de Galivelop IG, 25 s, huella `c4b9baf6` (GVV-29).

Aceptadas por la persona el 2026-12-24 («revisa el inbox y acepta las peticiones»), de `galivelop-social-manage`: P-7yh927 (GVV-41), P-d7sjvz (GVV-42), P-fvh06d (GVV-43) y
P-d71x96 (GVV-33, Tarkor, guion nuevo; sin montar hasta que lleguen los materiales). Contestado en los cuatro hilos qué hace falta de los materiales. P-ghffwg (música de Tarkor),
entregada, comprobada y cerrada: Q-37, retirarla, ya no aplica.

Vistos el 2026-12-24: A-ptd5yz (el faro en 3D es la 0.1.0 de `galivelop-anime-generator`, sin fecha) y A-ft2drk (lo generado y pesado, a `/run/media/deck/SD128/galivelop/<repo>/`).

Recibido el 2026-12-23: A-56q3cg (`gvrun`, turnos de GPU y CPU), visto. **Aplicado con el sí de la persona:** `checkWrapper` en `.claude/gw.json` pide turno
de CPU para el check, y `AGENTS.md` dice que el `check` y el `render` de un vídeo van con `gvrun hold cpu --app gvvideo`. Un `push` puede esperar turno.

## Para la próxima publicación

El primer commit: flujo, skill de vídeo, piezas de prueba y licencias.

## Hecho (5 últimas)

1. 2026-12-25 — GVV-31: esquemas y datos animados. `diagram.js` añade a `window.kit` trazo, enlaces, recorridos, barras y líneas (`FORMAT.md`, `docs/plans/esquemas.md`). Revisado: 1 grave y 3 medios, arreglados. La muestra interna gustó a la persona (Q-56).
2. 2026-12-25 — GVV-34: el Marcador. `scripts/marcador.py` apunta rondas y una nota general del 1 al 10 (D-15) y saca la tabla; `video.mjs render` apunta lo que tarda en `video/renders.jsonl` (`docs/marcador.md`). Revisado: 8 hallazgos; los 2 medios, arreglados; los 6 leves, en pendientes.
3. 2026-12-25 — GVV-40: fuera la música por código. El motor y la cartela rechazan `video/score.mjs`; la cartela monta la música que se le pasa (quinto argumento), medida en lo que suena, y sin ella solo acepta una pieza muda. La imagen de la cartela no cambia ni un fotograma. Revisado: 1 hallazgo, arreglado.
4. 2026-12-24 — GVV-30: roadmap de la 0.0.0 a la 1.0.0 en dos rondas con la persona (Q-40 a Q-49; D-11 a D-14). El 3D sale a un repo nuevo, `galivelop-anime-generator`.
5. 2026-12-24 — GVV-14: `scripts/imagenes.py` pide a `gvig` las imágenes del plan y monta la entrega comprobada (`docs/imagenes.md`); `scripts/miniatura.mjs` saca la miniatura en cada idioma y comprueba texto, tamaño y contraste (`docs/miniatura.md`). Probadas juntas con una pieza de mentira, no con una petición real a `gvig`. Revisado: 23 hallazgos, arreglados; los leves, en pendientes.

## Pendiente

Lo pendiente está en el archivo de `pendingFile` (`.claude/gw.json`; por defecto `docs/records/pending.md`): decisiones de la persona que bloquean algo, problemas conocidos, ideas sin planificar. Se añade y se quita allí; `handoff.py move-pending` rehace esta línea y `handoff.py add-pending "texto"` añade sin leer el archivo.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `python3 -B -m unittest discover -s tests`, `python3 .claude/gw/scripts/config.py validate`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
