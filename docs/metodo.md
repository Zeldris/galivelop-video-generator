# El Método

Lo que la persona comenta de una pieza se guarda aquí, en el repo, y se convierte en reglas que la siguiente pieza tiene que cumplir. Nació el
2026-12-31 (GVV-55): los comentarios se perdían de una sesión a otra. Es también la prueba de la petición `P-q8zmda` a galivelop-workflow.

```
python3 scripts/metodo.py apunta <pieza> "<lo que dijo>"
python3 scripts/metodo.py pendientes [<pieza>]
python3 scripts/metodo.py clasifica <C-N> general|proyecto|pieza|descartado ["<regla>" "<porqué>"]
python3 scripts/metodo.py reglas <pieza>
python3 scripts/metodo.py cumple <pieza> <C-N> "<cómo la cumple>"
python3 scripts/metodo.py comprueba <pieza>
```

Los comentarios y sus reglas están en `docs/records/metodo.json`; cómo cumple cada pieza, en su `metodo.json`. Solo los escribe el script.

## Cuándo

1. **Al comentar la persona una pieza** (guion, dibujo, muestra o montaje): `apunta` antes de tocar nada, con sus palabras y un comentario por idea.
   También lo que le gusta, si sirve para repetirlo. El repo es público: sin clientes, correos, precios ni personas. Si el vídeo ya estaba montado, además `marcador.py ronda`.
2. **Al aprobar, rechazar o entregar la pieza:** se le enseña la lista de `pendientes` con una propuesta para cada uno, y responde por número. Solo
   entonces `clasifica`: el agente propone, no decide.
3. **Antes de planear la siguiente:** `reglas`, y con `cumple` se dice qué se hará en esta pieza para cada una. «Se cumple» no vale: se dice cómo.
4. **Antes de montar:** `comprueba`. Sale en 1 si queda un comentario de la pieza sin clasificar o una regla sin respuesta. `scripts/plan.py` lo mira también.

## Hasta dónde llega una regla

| Clase | Vale para |
|---|---|
| `general` | todos los vídeos |
| `proyecto` | las piezas de la misma carpeta de `content/proyectos/` |
| `pieza` | solo esa, con sus carpetas de dentro (`en/`, `bocetos/c/`): cada una con su plan responde en su `metodo.json` |
| `descartado` | ninguna; queda lo que se dijo |

**Ante la duda, la clase más corta** (persona, 2027-01-01): no todo se hace de la misma forma. El agente propone `pieza` o `proyecto`; `general`, solo cuando la persona lo dice. Lo
que ha salido bien y puede servir a otros vídeos va a [`metodos-probados.md`](metodos-probados.md), como opción y con cuándo encaja.

Si una regla ya decidida se cambia por otra, `clasifica` le da un número nuevo y descarta el anterior: lo que las piezas contestaron a la vieja no
vale para la nueva. Cambiar solo su clase conserva el número.

Una regla que se pueda medir pasa a ser una comprobación del motor o de `scripts/plan.py`. El script comprueba que hay respuesta, no que sea buena:
eso lo ve quien revisa el plan.
