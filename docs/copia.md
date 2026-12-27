# La segunda copia

Los vídeos, las músicas, las voces y las piezas sin publicar no están en git: viven solo en este equipo. `scripts/copia.py` guarda otra copia en la
tarjeta SD (GVV-46).

```
python3 scripts/copia.py               copia lo que falte o haya cambiado
python3 scripts/copia.py --comprueba   no escribe: dice qué falta o no coincide
```

- **Cuándo:** al aprobar un vídeo, después de su `nota`, y al cerrar una versión.
- **Qué entra:** todo lo que git no tiene de `content/` y `encargos/`, también `video/work/`, donde hay montajes que no se pueden rehacer solos.
- **Dónde:** `/run/media/deck/SD128/galivelop/galivelop-video-generator/copias/actual/`, con las mismas rutas que aquí. Otra tarjeta, con `GVV_SD`.
- **No borra nada.** Lo que cambia deja su versión anterior en `copias/anteriores/<fecha>/`; lo que se borra aquí sigue en la copia. Vaciar esas
  carpetas lo decide la persona.
- **Huellas:** cada archivo se lee de vuelta de la tarjeta y se compara con el original antes de darlo por copiado.
- **Sin la tarjeta puesta, para:** si no, la «copia» acabaría en el mismo disco. También para si no cabe con 500 MB de margen.
- **Recuperar:** se copia a mano el archivo desde `actual/` a la misma ruta del repo.

La tarjeta va dentro del mismo equipo: protege de un fallo del disco, no de perder la Deck.
