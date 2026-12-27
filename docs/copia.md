# La segunda copia

Los vídeos, las músicas, las voces y las piezas sin publicar no están en git: viven solo en este equipo. `scripts/copia.py` guarda otra copia en la
tarjeta SD (GVV-46).

```
python3 scripts/copia.py               copia lo que falte o haya cambiado
python3 scripts/copia.py --comprueba   no escribe: dice qué falta o no coincide
```

- **Cuándo:** al aprobar un vídeo, después de su `nota`, y al cerrar una versión.
- **Qué entra:** todo lo que git no tiene de `content/` y `encargos/`, también `video/work/`, donde hay montajes que no se pueden rehacer solos.
- **Qué no entra:** los cambios sin commit de archivos que git ya sigue (para eso está el commit) y, avisando y con salida 1, los enlaces y las carpetas
  con su propio git.
- **Dónde:** `/run/media/deck/SD128/galivelop/galivelop-video-generator/copias/actual/`, con las mismas rutas que aquí. Otra tarjeta, con `GVV_SD`.
- **No borra nada.** Lo que cambia deja su versión anterior en `copias/anteriores/<fecha>/`; lo que se borra aquí sigue en la copia. Vaciar esas
  carpetas lo decide la persona.
- **Huellas:** cada archivo se lee de vuelta de la tarjeta y se compara con el original antes de darlo por copiado.
- **Para sin escribir** si la tarjeta no está puesta o la ruta lleva al disco interno, si no cabe con margen, si no hay nada que copiar o si ya hay
  otra copia en marcha.
- **Recuperar:** se copia a mano el archivo desde `actual/` a la misma ruta del repo.

La tarjeta va dentro del mismo equipo: protege de un fallo del disco, no de perder la Deck.
