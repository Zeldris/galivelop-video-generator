# De la idea al guion gráfico

Reglas, formato del plan y casos del método. Los pasos están en la skill
[`gvv-guion-grafico`](../.claude/skills/gvv-guion-grafico/SKILL.md); por qué es así, en [`docs/plans/guion-grafico.md`](plans/guion-grafico.md).

## Cuánto pesa cada regla

| Peso | Qué es | Se puede saltar |
|---|---|---|
| **Fija** | verdad, privacidad, que se lea bien en un móvil, y lo que decidió la persona | no; lo suyo solo lo cambia ella |
| **Orientación** | algo que funcionó o que evita un caso de abajo | sí, diciendo por qué al enseñar el guion gráfico |
| **Hipótesis** | criterio nuestro sin prueba | sí, y conviene probar lo contrario |

El método es orientación. Si saltarse algo sale bien, se cambia el método.

## El plan por escena: `plan.json`

Uno por vídeo, en la carpeta de la pieza; las versiones en otros idiomas comparten el de la primera. Ejemplo:
[`examples/plan.json`](examples/plan.json). Se comprueba con `python3 scripts/plan.py <pieza>`.

| Campo | Qué es |
|---|---|
| `promise` | Qué entiende o hace quien acaba el vídeo, en una frase |
| `thumbnail` | `text` (lo que se lee en ella; o por idioma, `{"es": "…", "en": "…"}`) y `shows` (ids de imágenes) |
| `look` | Opcional: lista de textos con lo común a todas las ilustraciones (estilo, colores, qué no puede salir) |
| `scenes[]` | `id`, `from` y `to` en segundos, `adds` (qué aporta que no estaba) y `shows` (ids de imágenes; vacío si es solo texto, con `why`: el motivo) |
| `images.<id>` | `origin`, `source`, y, según el caso, `file`, `why`, `repeat` y `ask` |

| `origin` | Para qué | `source` | Además |
|---|---|---|---|
| `capture` | algo que existe: una pantalla, un programa, un resultado | de dónde se sacó | |
| `gvig` | una ilustración | la petición de `gvsd`, o `pending` hasta pedirla | |
| `montage` | dato, texto o interfaz nuestra dibujada con código | el archivo que la dibuja | `why`: por qué no es captura ni de `gvig` |

- `file`: ruta dentro de la pieza, o de otra pieza del mismo día (`../NN-…/`), cuando la imagen es un archivo. Mientras no exista, es un aviso.
- `repeat`: por qué sale en más de una escena a propósito.
- `ask`: lo que se pide a `gvig` (una ilustración o una captura de su programa), con [`imagenes.py`](imagenes.md): `what`,
  `size` (`"1344x756"`), `first` (opcional: se hace antes) y `flat` (opcional: zonas lisas, `{"box": [x0, y0, x1, y1], "color": "#fbfcfd"}`, de 0 a 1).
  Con `ask`, `file` acaba en `.webp` o `.png` y el id lleva minúsculas, cifras, `.`, `_` y `-` (64 como mucho, empezando por minúscula o cifra).

**Son fallo:** un campo que falta o vacío, una imagen citada y no definida, un origen desconocido, un `montage` sin `why`, un `ask` mal escrito o en un `montage`, escenas
que se pisan y un archivo de `video/img/` que ninguna imagen del plan declara.

**Son aviso:** una imagen en más de una escena sin `repeat`, una escena solo de texto sin `why`, un hueco entre escenas, una imagen definida que nadie usa,
un `source` en `pending`, una ilustración de `gvig` pendiente sin `ask` (no saldrá en la petición) o que pide más de
1.048.576 píxeles (el tope de gvig, perfil `steam-deck-libre`, visto el 2026-12-24: la entregará menor; se puede pedir), un
`file` que aún no existe y dos imágenes con el mismo `file` (`imagenes.py monta` no escribe encima del de otra).

## Casos

| Fecha | Caso | Quién lo vio | Qué lo para ahora |
|---|---|---|---|
| 2026-12-23 | El agente dibujó una consola en vez de pedirla a `gvig`; parecía una plantilla genérica | la persona, un lector | `plan.py`: origen obligatorio y `why` en lo dibujado aquí |
| 2026-12-23 | La miniatura solo contaba el arranque: se entendía una avería | la persona, un lector | la promesa y el lector de vistazo (pasos 1 y 2) |
| 2026-12-23 | El dibujo de la miniatura decía una cosa y su texto, otra | un lector | lector de vistazo |
| 2026-12-23 | Llegó una sola propuesta acabada, sin alternativas | la persona | tres enfoques (paso 2) |
| 2026-12-23 | La misma imagen salía en cuatro escenas | el agente, un lector | `plan.py`: aviso de imagen repetida |
| 2026-12-23 | Sin sonido no se sabía de qué iba hasta la mitad del vídeo | un lector | lector sin sonido (paso 5) |
| 2026-12-23 | Una escena era solo texto sobre algo que nadie había presentado | el agente, un lector | `plan.py`: aviso de escena solo de texto; lector sin sonido |
| 2026-12-23 | «Habla y dibuja» se leía como una orden: tres lectores creyeron que hablas tú y la consola dibuja | tres lectores | lector de vistazo, con el título después: si el malentendido sigue, se cambia el texto |
| 2026-12-24 | La voz invitaba a probar el programa, pero en pantalla solo salían su nombre y sus requisitos: sin sonido no se sabía qué hacer | un lector | lector sin sonido: también dice qué le ofrece el vídeo |
| 2026-12-25 | La presentación, ya publicada: gente de fuera del oficio entendía que hacemos voces e iconos, pero no para qué. El texto cuenta el cómo, no dice el para qué y no se presenta hasta el minuto 1:04 | el público, por la persona | la promesa dice para qué sirve (paso 1); lector de fuera (paso 5) |

**Cada cinco vídeos** se mira qué caso no ha vuelto a salir o ya lo cubre otro, y se quita. Próxima vez: al quinto vídeo hecho con el método.
