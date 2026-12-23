#!/usr/bin/env python3
"""Comprueba el plan por escena de un vídeo (docs/guion-grafico.md): qué hay que arreglar y qué conviene mirar.

    python3 scripts/plan.py <pieza>

<pieza> es la carpeta de la pieza (se lee su plan.json) o el propio archivo .json, y entonces la pieza es su carpeta.
Sale en 0 si no hay fallos, aunque haya avisos, 1 si los hay y 2 si el plan no se puede leer.
"""
import json
import math
import os
import posixpath
import re
import sys
import unicodedata

ORIGINS = ("capture", "gvig", "montage")
PENDING = "pending"
IMAGES_DIR = "video/img"
KEYS = {"promise", "thumbnail", "scenes", "images"}
THUMBNAIL_KEYS = {"text", "shows"}
SCENE_KEYS = {"id", "from", "to", "adds", "shows", "why"}
IMAGE_KEYS = {"origin", "source", "file", "why", "repeat"}
SIBLING = re.compile(r"^\.\./\d+-[^/]+/.")  # otra pieza: las versiones de idioma comparten imágenes


def text(value):
    return isinstance(value, str) and bool(value.strip())


def number(value):
    return type(value) is int or (type(value) is float and math.isfinite(value))


def relative(path):
    """La ruta, normalizada y con `/`, relativa a la pieza; None si es absoluta o se sale a donde no puede."""
    path = unicodedata.normalize("NFC", path).replace("\\", "/")
    if path.startswith("/") or re.match(r"[A-Za-z]:", path):
        return None
    path = posixpath.normpath(path)
    if path in (".", "..") or (path.startswith("../") and not SIBLING.match(path)):
        return None
    return path


def check(plan, on_disk=(), exists=lambda path: False):
    """Los fallos y los avisos del plan, como dos listas de frases.

    `on_disk` son los archivos de video/img/ y `exists` dice si hay un archivo, las dos cosas con rutas relativas a la
    pieza y con `/`.
    """
    if not isinstance(plan, dict):
        return ["El plan tiene que ser un objeto JSON."], []
    out, warnings = [], []

    def unknown(thing, keys, where=""):
        warnings.extend(f"{where}`{key}` no está en el formato. ¿Era otro campo?" for key in sorted(set(thing) - keys))

    def cited(shows, where):
        """Los ids que cita un `shows`, sin repetir; apunta los que no valen."""
        if not isinstance(shows, list):
            out.append(f"{where}falta `shows`, la lista de ids de imágenes.")
            return []
        ids = []
        for image in shows:
            if not text(image):
                out.append(f"{where}`shows` solo lleva ids de imágenes, y hay «{image}».")
            elif image not in ids:
                ids.append(image)
                if isinstance(images, dict) and image not in images:
                    out.append(f"{where}cita la imagen «{image}», que no está en `images`.")
        return ids

    unknown(plan, KEYS)
    images = plan.get("images")
    if not text(plan.get("promise")):
        out.append("Falta `promise`: qué entiende o hace quien acaba el vídeo.")

    used = set()
    thumbnail = plan.get("thumbnail")
    if not (isinstance(thumbnail, dict) and thumbnail):
        out.append("Falta `thumbnail`: su `text` y sus `shows`.")
    else:
        unknown(thumbnail, THUMBNAIL_KEYS, "Miniatura: ")
        if not text(thumbnail.get("text")):
            out.append("Miniatura: falta `text`, lo que se lee en ella.")
        if thumbnail.get("shows") == []:
            out.append("Miniatura: `shows` está vacío.")
        else:
            used.update(cited(thumbnail.get("shows"), "Miniatura: "))

    scenes = plan.get("scenes")
    if not (isinstance(scenes, list) and scenes):
        out.append("Falta `scenes`: las escenas del vídeo.")
        scenes = []
    seen, times, appearances = set(), [], {}
    for n, scene in enumerate(scenes, 1):
        if not isinstance(scene, dict):
            out.append(f"Escena {n}: tiene que ser un objeto.")
            continue
        name = scene.get("id")
        where = f"Escena «{name}»: " if text(name) else f"Escena {n}: "
        unknown(scene, SCENE_KEYS, where)
        if not text(name):
            out.append(f"{where}falta `id`.")
        elif name in seen:
            out.append(f"Escena {n}: el id «{name}» está repetido.")
        else:
            seen.add(name)
        if not text(scene.get("adds")):
            out.append(f"{where}falta `adds`, qué aporta que no estaba.")
        start, end = scene.get("from"), scene.get("to")
        for key, value in (("from", start), ("to", end)):
            if not number(value):
                out.append(f"{where}falta `{key}`, en segundos.")
        if number(start) and start < 0:
            out.append(f"{where}`from` no puede ser menor que 0.")
        if number(start) and number(end):
            if end <= start:
                out.append(f"{where}`to` tiene que ser mayor que `from`.")
            else:
                times.append((start, end, name if text(name) else n))
        ids = cited(scene.get("shows"), where)
        if "why" in scene and not text(scene["why"]):
            out.append(f"{where}`why` está vacío o no es texto.")
        if scene.get("shows") == [] and not text(scene.get("why")):
            warnings.append(f"{where}es solo de texto, sin `why`.")
        for image in ids:
            appearances.setdefault(image, []).append(name if text(name) else n)

    latest = None  # (hasta dónde llega lo ya visto, la escena que llega ahí)
    for start, end, name in sorted(times, key=lambda scene: scene[:2]):
        if latest and start < latest[0]:
            out.append(f"Las escenas «{latest[1]}» y «{name}» se pisan.")
        elif latest and start > latest[0]:
            warnings.append(f"Hueco sin escena entre «{latest[1]}» y «{name}»: del segundo {latest[0]} al {start}.")
        if not latest or end > latest[0]:
            latest = (end, name)

    declared = set()
    if not (isinstance(images, dict) and images):
        out.append("Falta `images`: las imágenes, cada una con su id.")
        images = {}
    for name, image in images.items():
        where = f"Imagen «{name}»: "
        where_in = appearances.get(name, [])
        if name not in used and not where_in:
            warnings.append(f"{where}no la usa ninguna escena ni la miniatura.")
        if not isinstance(image, dict):
            out.append(f"{where}tiene que ser un objeto.")
            continue
        unknown(image, IMAGE_KEYS, where)
        if len(where_in) > 1 and not text(image.get("repeat")):
            warnings.append(f"{where}sale en {len(where_in)} escenas ({', '.join(map(str, where_in))}) sin `repeat`.")
        origin = image.get("origin")
        if not text(origin):
            out.append(f"{where}falta `origin`: {', '.join(ORIGINS)}.")
        elif origin not in ORIGINS:
            out.append(f"{where}origen desconocido «{origin}»; vale {', '.join(ORIGINS)}.")
        if not text(image.get("source")):
            out.append(f"{where}falta `source`.")
        elif image["source"].strip() == PENDING:
            warnings.append(f"{where}`source` está en `{PENDING}`.")
        if origin == "montage" and not text(image.get("why")):
            out.append(f"{where}falta `why`: por qué no es captura ni de `gvig`.")
        for key in ("why", "repeat"):
            if key in image and not text(image[key]) and not (key == "why" and origin == "montage"):
                out.append(f"{where}`{key}` está vacío o no es texto.")
        if "file" not in image:
            continue
        if not text(image["file"]):
            out.append(f"{where}`file` está vacío o no es texto.")
            continue
        path = relative(image["file"])
        if path is None:
            out.append(f"{where}`file` tiene que ser una ruta dentro de la pieza, o de otra pieza (`../NN-…/`), "
                       f"y es «{image['file']}».")
            continue
        declared.add(path)
        if not exists(path):
            warnings.append(f"{where}el archivo «{path}» aún no existe.")

    for path in sorted({unicodedata.normalize("NFC", path) for path in on_disk} - declared):
        out.append(f"«{path}» no lo declara ninguna imagen del plan.")
    return out, warnings


def files_on_disk(piece):
    """Los archivos de <pieza>/video/img/, sin los ocultos, como rutas relativas a la pieza y con `/`."""
    found = []
    for folder, folders, names in os.walk(os.path.join(piece, *IMAGES_DIR.split("/"))):
        folders[:] = [name for name in folders if not name.startswith(".")]
        found += [os.path.relpath(os.path.join(folder, name), piece).replace(os.sep, "/")
                  for name in names if not name.startswith(".")]
    return found


def main(argv):
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors="replace")  # una consola que no sabe escribir un carácter no tumba el programa
    if len(argv) == 2 and not os.path.isdir(argv[1]) and not argv[1].lower().endswith(".json"):
        print(f"plan: «{argv[1]}» no es una carpeta ni un archivo .json.", file=sys.stderr)
        return 2
    if len(argv) != 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    if os.path.isdir(argv[1]):
        piece, source = argv[1], os.path.join(argv[1], "plan.json")
    else:
        piece, source = os.path.dirname(argv[1]) or ".", argv[1]
    try:
        with open(source, encoding="utf-8-sig") as file:
            plan = json.load(file)
    except (OSError, ValueError, RecursionError) as error:
        print(f"plan: no se puede leer {source}: {error}", file=sys.stderr)
        return 2
    def exists(path):  # un nombre con tilde puede estar en el disco en cualquiera de las dos formas
        return any(os.path.isfile(os.path.join(piece, *unicodedata.normalize(form, path).split("/")))
                   for form in ("NFC", "NFD"))

    problems, warnings = check(plan, files_on_disk(piece), exists)
    print("Hay que arreglar:" if problems else "plan OK")
    for n, problem in enumerate(problems, 1):
        print(f"{n}. {problem}")
    if warnings:
        print("\nAvisos, no impiden seguir:")
        print("\n".join(f"- {line}" for line in warnings))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
