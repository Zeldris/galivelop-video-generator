<!-- galivelop-workflow v0.11.0 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/0.1.0-ddd` (sale de `v/0.1.0`) |
| **Fase / tarea** | 0.1.0: sin tarea a medias; GVV-9, GVV-12, GVV-14 y GVV-16, cerradas; plan general aprobado en `docs/plans/maquetador.md` |
| **Último punto estable** | La fusión de las imágenes y la miniatura (GVV-14), `537b579`, revisada |
| **Siguiente paso** | **GVV-30, sesión de diseño del roadmap, de la 0.0.0 a la 1.0.0, en curso** (ronda 1 preguntada: Q-40 a Q-45, en `docs/questions.md`; al responder, ronda 2: orden de versiones y qué cierra la 1.0.0. Investigación de 3D encargada: `docs/research/video-3d.md`) (la pide la persona, 2026-12-24; Opus, esfuerzo alto; skills `grilling` y `domain-modeling`): dejar claro qué quiere que sea este repo; más mejoras y una versión propia para animación, 3D (por ejemplo, Blender: no está instalado) y piezas de alto nivel, sin dejar de cumplir las entregas. Sale de `docs/roadmap.md`, que está atrasado (GVV-6: la presentación ya es pública). Después, **GVV-29**. Tarkor (`P-d71x96`, sin aceptar): esperar el guion de la persona y `gvsm`; no montar el borrador 4. Q-37, abierta. No borrar `content/proyectos/galivelop/2026-12-23/entrega/` (Q-14). `P-aaxqv7`: `gvsd close` cuando su repo haga `gvsd deliver`. |
| **Check** | `python3 -B -m unittest discover -s tests`, `python3 .claude/gw/scripts/config.py validate`: verde (207 pruebas, unos 12 min con el equipo cargado) |

## Decisiones de la persona (2026-12-22)

- La regla «Nunca en pantalla» dice «clientes y empresas ajenas», sin nombres de empresas; el historial de git no se reescribe.
- `main` se crea esta vez sin retro; la primera retro completa, en el PR `v/0.1.0` → `main`.

- **2026-12-23: quien pide un vídeo es el cliente.** Se construye todo lo que pide, o mejor, sin perder nada; nuestras guías recomiendan y no ponen
  topes. Los modelos y herramientas que usamos no son «empresas ajenas». Aplicado en `scripts/encargo.py`, `docs/encargo.md`, la guía y el DDD.

## Avisos por gvsd

Enviados el 2026-12-22, sin respuesta aún: A-93ev87, A-xwfb4k, A-cc9kjv, A-akg0nq, A-zqcq88, A-w1g6v3, A-a6nkty, A-1vgrkf (social), A-brrnen (imagen), A-9z2d9s (música), A-ftk5n0 (voz).

Recibido el 2026-12-23: A-56q3cg (`gvrun`, turnos de GPU y CPU), visto. **Aplicado con el sí de la persona:** `checkWrapper` en `.claude/gw.json` pide turno
de CPU para el check, y `AGENTS.md` dice que el `check` y el `render` de un vídeo van con `gvrun hold cpu --app gvvideo`. Un `push` puede esperar turno.

## Para la próxima publicación

El primer commit: flujo, skill de vídeo, piezas de prueba y licencias.

## Hecho (5 últimas)

1. 2026-12-24 — GVV-14: `scripts/imagenes.py` pide a `gvig` las imágenes del plan y monta la entrega comprobada (`docs/imagenes.md`); `scripts/miniatura.mjs` saca la miniatura en cada idioma y comprueba texto, tamaño y contraste (`docs/miniatura.md`). Probadas juntas con una pieza de mentira, no con una petición real a `gvig`. Revisado: 23 hallazgos, arreglados; los leves, en pendientes.
2. 2026-12-24 — GVV-16: `scripts/voz.py pide` escribe la petición de la locución y `monta` comprueba la entrega y saca `voice.wav`, `cuts.js`, `onda.js` y el guion de los subtítulos (`docs/voz.md`). Con la voz de la presentación da los mismos cortes y la misma onda que los hechos a mano. Revisado: 9 hallazgos, arreglados. Sin arreglar, dos avisos menores: el `pause` de la última frase se ignora sin decirlo, y una carpeta de entrega cuyo nombre empieza por `--` saca la ayuda.
3. 2026-12-24 — GVV-12: `scripts/subtitulos.py` hace el `.srt` con el guion, los tiempos por frase y las pausas reales de la voz; `|` en el guion marca un cambio a mano. Con la presentación, los comienzos quedan a 150 ms o menos de los hechos a mano. Revisado: 6 hallazgos, arreglados.
4. 2026-12-24 — GVV-3: Q-4 y Q-5 respondidas por la persona (D-9 y D-10 de docs/ddd.md): los vídeos se piden solo por gvsd y los terminados van fuera de git.
5. 2026-12-24 — GVV-9: música de la presentación (P-h7jkhy, cerrada) montada y aprobada por la persona el 2026-12-24. Va 15 LU bajo la voz. El crédito del piano, en los dos share.md, es obligatorio al publicar. El audio no se sube a git ni se publica suelto. Para cambiar solo el sonido basta mix sobre media/video.mp4, que es el vídeo sin la entrada.

## Pendiente

Lo pendiente está en el archivo de `pendingFile` (`.claude/gw.json`; por defecto `docs/records/pending.md`): decisiones de la persona que bloquean algo, problemas conocidos, ideas sin planificar. Se añade y se quita allí; `handoff.py move-pending` rehace esta línea y `handoff.py add-pending "texto"` añade sin leer el archivo.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `python3 -B -m unittest discover -s tests`, `python3 .claude/gw/scripts/config.py validate`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
