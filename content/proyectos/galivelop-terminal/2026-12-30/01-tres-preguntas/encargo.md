# «GVTerm: tres preguntas desde la terminal» (GVV-54, `P-3kv1vz`)

1920×1080, unos 60 s, español e inglés, con miniatura por idioma y subtítulos. LinkedIn (28 de enero) y YouTube; la persona lo ve el 22.
Guion aprobado por la persona el 2026-12-30: `galivelop-social-manage`, rama `claude/0.9.0-sm119`, `content/marca/youtube/guion-gvterm.md`.

**Promesa:** quien trabaja con Claude Code acaba pensando «puedo trabajar en la terminal sin ir a ciegas», y sabe cómo probarlo.

| # | Se ve, según el guion | Voz ES | Voz EN |
|---|---|---|---|
| 1 | Dos cifras grandes, una tras otra: «1 VS Code: 1,2 a 1,4 GB» y «6 proyectos en terminal: 1 GB» | Un solo VS Code con Claude me gastaba más de un giga de memoria. Seis proyectos en la terminal, cada uno con su Claude Code, gastaban uno al abrirlos. | A single VS Code with Claude took over a gigabyte of memory. Six projects in the terminal, each with its own Claude Code, took one when freshly opened. |
| 2 | Terminal con solo el prompt; encima, tres preguntas: ¿qué rama?, ¿qué modelo?, ¿cuánto contexto queda? | La memoria se arregló. Pero dejé de ver lo que el editor me decía sin preguntar. | Memory was sorted. But I stopped seeing what the editor told me without asking. |
| 3 | La misma terminal: se escribe `/gvterm` y se abre el panel, en la vista General | Así que hice GVTerm, un añadido para Claude Code. Tiene cinco vistas y te enseño tres. La primera: ¿cómo va todo? | So I built GVTerm, an add-on for Claude Code. It has five views, and I'll show you three. First: how is everything going? |
| 4 | Vista Sesión | ¿Por dónde voy? El proyecto, la rama, la tarea, qué modelo me contesta y cuánto le queda a la conversación. | Where am I? The project, the branch, the task, which model is answering and how much of the conversation is left. |
| 5 | Vista Procesos, con agentes y órdenes en marcha | ¿Qué está corriendo por detrás? Los agentes y las órdenes que dejé trabajando, y cuánto llevan. | What's running in the background? The agents and commands I left working, and for how long. |
| 6 | «8 sesiones: 1,4 GB», con «Steam Deck, 29 de diciembre» | ¿Y cuánto pesa? Con ocho sesiones abiertas, uno coma cuatro gigas, contando terminales, Claude Code y el panel. | And how heavy is it? With eight sessions open: one point four gigabytes, counting terminals, Claude Code and the panel. |
| 7 | Las dos órdenes de instalación, escritas y ejecutadas | Para probarlo son dos órdenes. Y es código abierto. | To try it, it's two commands. And it's open source. |
| 8 | El panel abierto; la dirección del repositorio | ¿Qué echas de menos tú cuando cierras el editor? | What do you miss when you close the editor? |

Órdenes de la escena 7: `claude plugin marketplace add Zeldris/galivelop-terminal` y `claude plugin install gvterm@gvterm`.

## Condiciones

- Capturas reales de GVTerm 1.6.0 con un proyecto de prueba: ni nombres de repos privados, ni clientes, correos o rutas. Cifras y paneles, sin dibujar ni retocar.
- Letra grande, legible en móvil; una cosa resaltada cada vez; sin tono de alarde (la persona rechazó así el anterior).
- La narración manda en los tiempos. Voz en `P-tzyh4v` y música en `P-knz35d` (15 de enero).
- Un lector casi lo deja en la escena 5: por tercera vez, pregunta y lista. Los enfoques tienen que resolverlo.
- Las cifras de la 1 y la 6 son medidas distintas; no se comparan entre sí. Los 1,4 GB se midieron con GVTerm 1.5.1.
- Solapa en parte con `../../2026-12-22/` (vista Procesos, sin publicar; la primera, «pobre»): no repetir sus barras.

## Cómo grabar: probado el 2026-12-30 (Claude Code 2.1.358, GVTerm 1.6.0)

- Repo de prueba con un `unittest` que tarda 200 s, `claude --model haiku --strict-mcp-config` en un `tmux` propio y con
  `XDG_STATE_HOME` de prueba; `tmux capture-pane -e` guarda el panel y `bocetos/c/capturas/ansi2png.py` lo pasa a HTML y `foto.mjs`, a imagen, recortando sin redibujar.
- **A 60 columnas** se leen los dos paneles enteros. A 100, Sesión se corta («sin … », «ritmo: no ll…»); a 140 la captura no salió.
- **Los dólares se quedan fuera encuadrando:** en Procesos son la última columna; en Sesión, la última fila visible a 60. También salen en el
  aviso que aparece al terminar un agente («terminado (3m37, $0.01)»): no puede entrar en cuadro.
- **El cambio de `●` a `✓` se ve en directo** (`capturas/serie-020` y `serie-022`). Al terminar algo, la tabla reajusta sus columnas (nombres más cortos).
- Nombres de agente de 17 letras o menos. Debajo salen procesos del equipo (`gvig`, rutas de `/home`): se recortan o se graba en un contenedor.
- La captura salió en 256 colores: para la final hacen falta los exactos del Tema. No se probó `/gvterm-lang en`, que puede tocar la configuración de la persona.

## Leído en el código, sin probar

- `/gvterm general|sesion|procesos` (en inglés, `overview|session|processes`), `/gvterm-lang es|en`.
- No hay modo demo. Para no enseñar nada privado: `HOME`, `XDG_STATE_HOME` y `CLAUDE_CONFIG_DIR` de prueba, repo de prueba sin
  `.claude/gw.json`, y sin `gvsd`, `gvrun` ni `gvig` a mano; mejor en un contenedor.
- Las órdenes de instalación cogen la rama `main`, no la etiqueta: grabar mientras `main` sea la 1.6.0.
