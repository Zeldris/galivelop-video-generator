# Cómo encaja este repo con los demás

> Estudio del 2026-12-22, de solo lectura sobre los repos hermanos. Son propuestas, sin decidir.

## Con quién comparte trabajo

| Repo | Relación | Qué acordar |
|---|---|---|
| `galivelop-social-manage` | Primer cliente: vídeo de apertura (es/en, unos 60 s, sin voz) y primer tutorial largo | Formato del Encargo; qué se hace con las peticiones de montar la skill en otros repos |
| `galivelop-image-generator` | Proveedor de imágenes, portadas y miniaturas, y modelo a seguir | Proyecto propio en `gvig`, tamaños, salida PNG, turno de GPU |
| `galivelop-music-generator` | Proveedor de música; aún no ha entregado audio | Que nos cuente como cliente y que la entrega llegue aquí |
| `galivelop-voice-generator` | Proveedor de narración (`gvoice`, por CLI) | Audio troceado por frases, para los tiempos de los subtítulos |

## Quién puede necesitar vídeos

- **Claro:** social-manage, terminal, Portal-Galivelop.
- **Probable:** image-generator, workflow, ade, shared-dealer, marketplace, voice-generator, music-generator, World-Maker-Fantasy.
- **Más adelante:** galivelop (web; hoy sin vídeo propio, y es el único destino del comercial), worlds, watch.
- **Sin señal:** artifacts, forge, models, runtime, model-creator.

## Qué copiar del generador de imágenes

1. **Encargo cerrado** con esquema JSON y clave idempotente (tipo, tema, idioma y formato).
2. **Candidatas:** varios intentos, los descartados con su motivo y uno elegido, que se puede deshacer.
3. **Borrador antes del render final:** fotogramas fijos, para aprobar antes de animar.
4. **Manifiesto** junto a la Pieza: commit de las fuentes, versión de la marca, semillas de imagen, voz y música; avisa si la marca cambia.
5. **Cola persistente** y cerrojo de GPU para el render y la narración.
6. **Contrato documentado y probado por un test.**

Con medida: empezar por el Encargo y el manifiesto, sin copiar el servicio web.

## Qué compartir en lugar de duplicar

La marca (`marca.json` y `docs/marca.md`, sin un tercer formato), las imágenes y su composición de texto, el cerrojo de GPU, `gvsd` y las fuentes.

## Choques a resolver

- La marca común de la nota de vídeo y las hojas de estilo del generador de imágenes no dan los mismos colores ni tipografías. Propuesta: manda el
  `docs/marca.md` del repo del que trata el vídeo, y la Hoja apunta su commit.
- El código `gvvg` es del generador de voces; este repo es `gvv`.
