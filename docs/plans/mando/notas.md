# El mando de GVVideo: prototipo para decidir las pantallas

Tarea GVV-56. `prototipo.html` se abre con doble clic y es **desechable**: datos inventados, nada se guarda, y su código no
pasa a la app. Contesta a: ¿qué pantallas tiene el mando y qué se hace en cada una? Es una sola propuesta, no tres
variantes, porque así se pidió. La barra negra de abajo no es de la app: simula situaciones y guarda los cinco recorridos.

## Pantallas y de dónde sale cada dato hoy

| Pantalla | Qué se hace | De dónde sale hoy | Qué falta |
|---|---|---|---|
| Inicio, «Te toca a ti» | Ver lo que espera una decisión, por fecha, y qué frena cada vídeo | Repartido: `gvsd inbox --json`, `plan.json` de cada pieza, `docs/handoff.md` | Una orden que lo junte, con formato versionado; el estado por escena no se guarda en ningún sitio |
| Peticiones | Aceptar, rechazar, responder, comprobar, cerrar, devolver | `gvsd` (`show`, `accept`, `reject`, `reply`, `close`, `return`), `scripts/encargo.py` | Enlazar cada petición con su escena; medir lo que llega contra lo pedido |
| Un vídeo | Tira de escenas, guion, piezas, aprobar o pedir un cambio | `scripts/plan.py` y `plan.json` (tiempos), `scripts/voz.py`, `scripts/imagenes.py`, `video.mjs stills` | Recalcular tiempos al editar (la cuenta de 2,3 palabras por segundo ya está en `encargo.py`); guardar aprobaciones |
| Validar y entregar | Puntos medidos, nota propuesta, nota de la persona | `video.mjs check`, `scripts/encargo.py`, `scripts/marcador.py`, `scripts/miniatura.mjs`, `scripts/subtitulos.py` | Un resultado por punto que se pueda leer; la propuesta de nota del agente |
| Propuestas | Aceptar, cambiar o descartar lo que propone quien ayuda | No existe | La bandeja entera |
| Reglas | Decidir hasta dónde llega cada comentario | `scripts/metodo.py` (`apunta`, `clasifica`), `docs/records/metodo.json` | Solo la pantalla |
| ¿Quién te ayuda? | Agente, modelo local o a mano | No existe | El ajuste y el conector del modelo local |

- **Aceptar una propuesta y hacerlo a mano llaman a la misma acción.** Por eso «a mano» pierde la bandeja, pero ninguna función.
- **Sin gvsd:** los encargos se abren y las piezas se añaden desde una carpeta; lo que habría que pedir se copia como texto.
- **El montaje a mano** entraría en el botón «Montarla» de la escena: hoy la monta el agente; después abriría ahí el editor.

## Descartado

- **Un panel de cifras al abrir:** no dice qué hacer. Lo sustituye una lista de decisiones, con la primera en grande.
- **Una línea de tiempo con pistas:** es el montaje a mano, que viene después, y asusta a quien no es técnico.
- **Una columna por estado (tablero):** esconde el orden de las escenas, que es lo que se entiende de un vídeo.
- **La nota propuesta ya marcada:** se aprobaría sin mirar. Se ve cuál es, pero hay que elegir la propia.
- **Un chat con el agente:** mezcla pedir con decidir. Cada propuesta sale además junto a la escena o petición de que trata.

## Flojo o sin probar

- Las duraciones salen de la fórmula; con la voz grabada mandará la real. No hay sonido: «Oír» solo avisa.
- «Ver el vídeo entero» va acelerado si pasa de 24 s, y las miniaturas son dibujos: con fotogramas oscuros costará más leer la tira.
- No lo ha usado nadie que no sepa del proyecto, ni se ha probado con lector de pantalla ni dentro de la ventana de Freya.
- Con más de unas diez escenas la tira se queda estrecha: habrá que agrupar o ampliar.
- `docs/marcador.md` dice que el agente no propone la nota. Eso cambió con Q-87: hay que corregirlo al construir esta pantalla.

## Decisiones para la persona

1. **¿Un cambio de guion vuelve a quien pidió el vídeo?** Recomiendo avisarle siempre y esperar su sí solo si cambia lo que dice
   la voz o el rótulo. En el prototipo solo se le avisa, con una casilla marcada.
2. **¿Hace falta contestar «sí» o «no» a cada punto de Validar?** Recomiendo que sea opcional, como está: la obligatoria es la nota.
3. **¿Se puede aprobar un vídeo con algo medido que no cumple?** Recomiendo que sí, avisando y dejándolo apuntado.
4. **¿«Rechazar» una escena es distinto de «Pedir un cambio»?** Recomiendo que sí: el cambio la retoca; el rechazo pide otra idea.
5. **¿El color de GVVideo es el naranja `#c2410c`?** Recomiendo que sí: ninguna otra app de la familia lo usa. Es provisional.
