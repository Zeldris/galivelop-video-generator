#!/usr/bin/env python3
"""Pide a galivelop-image-generator las imágenes que le faltan a un vídeo y monta lo que entrega.

    python3 scripts/imagenes.py pide <pieza> [--piezas]
    python3 scripts/imagenes.py monta <pieza> <P-id> <carpeta-entrega> [--rehacer]

<pieza> es la carpeta de la pieza o su plan.json. `pide` imprime la petición en Markdown o, con `--piezas`, el JSON de
las piezas; no envía nada. `monta` comprueba la entrega y escribe el `file` de cada imagen; pide ffmpeg y ffprobe. Sin
`--rehacer` no pisa nada. Lo que se comprueba, en docs/imagenes.md.
Sale en 0 si va bien, aunque haya avisos, 1 si hay fallos y 2 si no puede leer las entradas.
"""
import hashlib
import json
import os
import re
import shutil
import struct
import sys
import tempfile
import unicodedata
import zlib

import plan as plans
from subtitulos import Failure, Unreadable, read, run_tool
from voz import check_outputs, write_all

DELIVERED = (".png", ".webp", ".jpg")
RATIO_ERROR = 0.01      # lo que la proporción puede apartarse de la pedida
# Una zona lisa: medido el 2026-12-24 en las láminas entregadas, lo liso venía con su color exacto. El margen es para
# una entrega con pérdidas o con algo de grano.
LEVELS = 8              # lo que un canal (de 0 a 255) puede apartarse del color
OUTLIERS = 0.001        # la parte de la zona que puede apartarse más
QUALITY = 90            # la del .webp de una ilustración; una captura va sin pérdidas, por su texto
PNG = b"\x89PNG\r\n\x1a\n"


def one_line(text):
    return " ".join(str(text).split())


def unique(pairs):
    keys = [key for key, _ in pairs]
    repeated = next((key for key in keys if keys.count(key) > 1), None)
    if repeated is not None:
        raise Failure(f"plan.json: el campo «{repeated}» está repetido.")
    return dict(pairs)


def load(argument):
    """La carpeta de la pieza, su plan.json, lo que dice y los avisos; con fallos en el plan, no sigue."""
    piece, source = plans.locate(argument)
    content = read(source)
    try:
        data = json.loads(content, object_pairs_hook=unique)
    except (ValueError, RecursionError) as error:
        raise Unreadable(f"{source} no es JSON: {error}") from None
    problems, warnings = plans.check_piece(data, piece)
    if problems:
        raise Failure("\n".join([f"{source} tiene fallos; arréglalos (scripts/plan.py):",
                                 *(f"- {problem}" for problem in problems)]))
    return piece, source, data, warnings


def pending(data):
    """Las imágenes que se piden, (id, imagen): primero las `first`, y cada grupo en el orden del plan."""
    found = [(name, image) for name, image in data["images"].items()
             if "ask" in image and image["source"].strip() == plans.PENDING]
    if not found:
        raise Failure("No hay nada que pedir: ninguna imagen del plan lleva `ask` con `source` en `pending`.")
    return sorted(found, key=lambda item: not item[1]["ask"].get("first"))


def percent(fraction):
    return f"{round(fraction * 100, 1):g}".replace(".", ",")


def request(data):
    """La petición, en Markdown."""
    wanted = pending(data)
    lines = ["# Imágenes para un vídeo", "", "## Para qué", "",
             f"Al acabar el vídeo: {one_line(data['promise'])}"]
    if data.get("look"):
        lines += ["", "## Común a todas las ilustraciones", ""]
        lines += [f"- {one_line(line)}" for line in data["look"]]
    first = [name for name, image in wanted if image["ask"].get("first")]
    if first and len(first) < len(wanted):
        lines += ["", "## Orden", "",
                  f"Primero {', '.join(f'`{name}`' for name in first)}: entregadlas y parad ahí hasta que contestemos "
                  "por este hilo. Después, las demás."]
    lines += ["", "## Imágenes"]
    for name, image in wanted:
        ask = image["ask"]
        width, height = plans.size(ask["size"])
        lines += ["", f"### {name} ({width}x{height})", "", one_line(ask["what"])]
        if ask.get("flat"):
            lines += ["", "Zonas lisas, de un solo color, porque encima va texto o montaje:", ""]
            for zone in ask["flat"]:
                x0, y0, x1, y1 = zone["box"]
                lines.append(f"- de izquierda a derecha del {percent(x0)} al {percent(x1)} % y de arriba abajo del "
                             f"{percent(y0)} al {percent(y1)} %, en `{zone['color']}`")
    lines += ["", "## Entrega", "",
              "- Un archivo por pieza, llamado `<id>.png`, todos en una carpeta de este equipo.",
              "- De cada una: el modelo, la semilla y en qué se aparta de lo pedido.",
              "- Si el tamaño no sale bien, uno menor de la misma proporción, y decidlo.",
              "- Nada de esto en un repo público hasta que salga el vídeo."]
    return "\n".join(lines) + "\n"


def pieces(data):
    """El array de `gvsd send --pieces-file`."""
    return [{"key": name, "description": one_line(image["ask"]["what"]), "format": "png",
             "width": plans.size(image["ask"]["size"])[0], "height": plans.size(image["ask"]["size"])[1]}
            for name, image in pending(data)]


def delivered(folder, names):
    """{id: archivo} de lo que hay en la carpeta de la entrega; sin los ocultos."""
    try:
        files = sorted(name for name in os.listdir(folder)
                       if not name.startswith(".") and os.path.isfile(os.path.join(folder, name)))
    except OSError as error:
        raise Unreadable(f"no se puede leer la carpeta {folder}: {error}") from None
    found = {}
    for name in names:
        matches = [file for file in files
                   if os.path.splitext(file)[0] == name and os.path.splitext(file)[1].lower() in DELIVERED]
        if len(matches) > 1:
            raise Failure(f"En {folder} hay más de un archivo para «{name}»: {', '.join(matches)}. Deja uno.")
        if matches:
            found[name] = os.path.join(folder, matches[0])
    return found


def ffmpeg(*arguments):
    return run_tool("ffmpeg", "-hide_banner", "-nostdin", "-v", "error", "-xerror", "-y", *arguments)


def pixels(path, folder):
    """El ancho, el alto y los píxeles RGB de la imagen."""
    source, raw = "file:" + os.path.abspath(path), os.path.join(folder, "imagen.rgb")
    try:
        probe = run_tool("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                         "-of", "csv=p=0", source)
        width, height = map(int, probe.stdout.strip().split(",")[:2])
        ffmpeg("-i", source, "-map", "0:v:0", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", raw)
        with open(raw, "rb") as file:
            data = file.read()
    except (Unreadable, ValueError, OSError):
        data = None
    if data is None or len(data) != width * height * 3:
        raise Failure(f"{path} no se puede leer como imagen: ¿está entero y es un png, webp o jpg?")
    return width, height, data


def flatness(data, width, height, zone):
    """Lo que se aparta una zona de su color, en una frase, o None si es lisa."""
    x0, y0, x1, y1 = zone["box"]
    left, top = min(int(x0 * width), width - 1), min(int(y0 * height), height - 1)
    right, bottom = max(round(x1 * width), left + 1), max(round(y1 * height), top + 1)
    color = bytes.fromhex(zone["color"][1:])
    rows = [data[(y * width + left) * 3:(y * width + right) * 3] for y in range(top, bottom)]
    channels = [b"".join(row[channel::3] for row in rows) for channel in range(3)]
    far = [channel.translate(bytes(abs(value - wanted) for value in range(256)))
           for channel, wanted in zip(channels, color)]
    worst = bytes(map(max, *far))
    outside = [i for i, distance in enumerate(worst) if distance > LEVELS]
    if len(outside) <= OUTLIERS * len(worst):
        return None
    name = (f"la zona lisa de {percent(x0)}-{percent(x1)} % de ancho y {percent(y0)}-{percent(y1)} % de alto, "
            f"pedida en {zone['color']}")
    median = bytes(sorted(channel)[len(channel) // 2] for channel in channels)
    if max(abs(a - b) for a, b in zip(median, color)) > LEVELS:
        return f"{name}, no es de su color: lo que más se ve es #{median.hex()}."
    across = right - left
    xs, ys = [left + i % across for i in outside], [top + i // across for i in outside]
    return (f"{name}, no es lisa: el {percent(len(outside) / len(worst))} % se aparta hasta {max(worst)} niveles de "
            f"255, entre el {percent(min(xs) / width)} y el {percent((max(xs) + 1) / width)} % de ancho y el "
            f"{percent(min(ys) / height)} y el {percent((max(ys) + 1) / height)} % de alto.")


def recipe(data):
    """El modelo y la semilla que gvig guarda en el texto `gimg` de un PNG; «no consta» si no están."""
    found, at = {}, len(PNG)
    while data.startswith(PNG) and at + 8 <= len(data):
        length, kind = struct.unpack(">I4s", data[at:at + 8])
        body = data[at + 8:at + 8 + length]
        at += 12 + length
        if kind not in (b"tEXt", b"zTXt", b"iTXt") or not body.startswith(b"gimg\0"):
            continue
        rest = body[5:]
        try:
            if kind == b"zTXt":
                rest = zlib.decompressobj().decompress(rest[1:], 1 << 20)
            elif kind == b"iTXt":
                packed, rest = rest[0], rest[2:].split(b"\0", 2)[2]
                if packed:
                    rest = zlib.decompressobj().decompress(rest, 1 << 20)
            value = json.loads(rest.decode("utf-8", "replace"))
            found = value if isinstance(value, dict) else {}
        except (ValueError, IndexError, RecursionError, zlib.error):
            pass

    def cell(key):
        value = found.get(key)
        if isinstance(value, bool) or not isinstance(value, (str, int)) or not one_line(value):
            return "no consta"
        return one_line(value).replace("|", "\\|")

    return cell("model"), cell("seed")


def converted(source, target, lossless, folder):
    """Los bytes de `source` en el formato de `target`, del mismo tamaño y sin metadatos."""
    extension = os.path.splitext(target)[1].lower()
    output = os.path.join(folder, "salida" + extension)
    codec = (["-c:v", "libwebp", "-lossless", "1"] if lossless else ["-c:v", "libwebp", "-quality", str(QUALITY)]) \
        if extension == ".webp" else ["-c:v", "png"]
    try:
        # `metadata=mode=delete` quita los textos del PNG, que -map_metadata deja pasar al fotograma.
        ffmpeg("-i", "file:" + os.path.abspath(source), "-map", "0:v:0", "-frames:v", "1", "-vf",
               "metadata=mode=delete", "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:v", "+bitexact",
               *codec, output)
        with open(output, "rb") as file:
            return file.read()
    except (Unreadable, OSError) as error:
        raise Failure(f"no se puede convertir {source} a {extension}: {error}") from None


def target_of(piece, file):
    """Dónde se escribe un `file` del plan, con el nombre que ya tenga en el disco."""
    path = plans.relative(file)
    for form in ("NFC", "NFD"):
        found = os.path.join(piece, *unicodedata.normalize(form, path).split("/"))
        if os.path.lexists(found):
            return found
    return os.path.join(piece, *path.split("/"))


def make_folders(piece, outputs):
    """Crea las carpetas de la pieza que falten y las devuelve, para quitarlas si no se escribe."""
    made, root = [], os.path.abspath(piece)
    for path in outputs:
        missing, folder = [], os.path.dirname(os.path.abspath(path))
        while folder.startswith(root + os.sep) and not os.path.lexists(folder):
            missing.append(folder)
            folder = os.path.dirname(folder)
        for folder in reversed(missing):
            try:
                os.mkdir(folder)
            except OSError as error:
                raise Failure(f"no se puede crear la carpeta {folder}: {error}") from None
            made.append(folder)
    return made


def mount(argument, request_id, folder, replace):
    """Comprueba la entrega, escribe las imágenes y devuelve las líneas que se imprimen."""
    piece, source, data, _ = load(argument)
    mine = re.compile(re.escape(request_id) + r"(?![\w-])")
    wanted = {name: image for name, image in data["images"].items()
              if "ask" in image and mine.match(image["source"].strip())}
    if not wanted:
        raise Failure(f"Ninguna imagen del plan con `ask` tiene un `source` que empiece por {request_id}: cambia "
                      "`pending` por el id de la petición.")
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            raise Unreadable(f"{tool} no está instalado.")
    files = delivered(folder, wanted)
    missing = [name for name in wanted if name not in files]
    if not files:
        raise Failure(f"En {folder} no está ninguna de las pedidas: {', '.join(f'{name}.png' for name in missing)}.")
    errors, warnings, outputs = [], [], {}
    rows = ["| imagen | petición | archivo | medida | modelo | semilla | sha256 |", "|---|---|---|---|---|---|---|"]
    with tempfile.TemporaryDirectory() as temporary:
        for name, path in files.items():
            image, ask = wanted[name], wanted[name]["ask"]
            try:
                with open(path, "rb") as file:
                    original = file.read()
            except OSError as error:
                raise Unreadable(f"no se puede leer {path}: {error}") from None
            try:
                width, height, raw = pixels(path, temporary)
            except Failure as error:
                errors.append(str(error))
                continue
            asked_width, asked_height = plans.size(ask["size"])
            if abs(width * asked_height / (height * asked_width) - 1) > RATIO_ERROR:
                errors.append(f"«{name}»: mide {width}x{height} y se pidió {asked_width}x{asked_height}: la proporción "
                              "no es la pedida. Pídela otra vez o cambia `ask.size`.")
                continue
            if width < asked_width or height < asked_height:
                warnings.append(f"«{name}»: mide {width}x{height}, menos que los {asked_width}x{asked_height} pedidos "
                                f"({percent(1 - width / asked_width)} % menos de ancho).")
            for zone in ask.get("flat", []):
                told = flatness(raw, width, height, zone)
                if told:
                    warnings.append(f"«{name}»: {told}")
            target = target_of(piece, image["file"])
            if target in outputs:
                raise Failure(f"Dos imágenes van al mismo archivo, {target}: cada una necesita su `file`.")
            outputs[target] = converted(path, target, image["origin"] == "capture", temporary)
            model, seed = recipe(original)
            rows.append(f"| {name} | {request_id} | `{plans.relative(image['file'])}` | {width}x{height} | {model} | "
                        f"{seed} | `{hashlib.sha256(original).hexdigest()[:12]}` |")
    if errors:
        raise Failure("\n".join(errors))
    check_outputs(outputs, [source, *files.values()])
    made, written = make_folders(piece, outputs), False
    try:
        write_all(outputs, replace)
        written = True
    finally:
        if not written:
            for new in reversed(made):
                os.rmdir(new)
    lines = ["Para sheet.md:", "", *rows]
    if missing:
        lines += ["", f"Faltan en la entrega: {', '.join(missing)}."]
    if warnings:
        lines += ["", "Avisos:", *(f"- {warning}" for warning in warnings)]
    return lines + ["", "Mira cada imagen a su tamaño final: ningún script dice si es buena ni si es lo pedido."]


def main(argv):
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors="replace")
    try:
        order, rest = (argv[1:2] or [""])[0], argv[2:]
        flags = [arg for arg in rest if arg.startswith("--")]
        paths = [arg for arg in rest if not arg.startswith("--")]
        if order == "pide" and len(paths) == 1 and set(flags) <= {"--piezas"}:
            _, _, data, warnings = load(paths[0])
            if "--piezas" in flags:
                print(json.dumps(pieces(data), ensure_ascii=False, indent=2))
            else:
                print(request(data), end="")
            for warning in warnings:
                print(f"imagenes: aviso: {warning}", file=sys.stderr)
        elif (order == "monta" and len(paths) == 3 and set(flags) <= {"--rehacer"}
              and re.fullmatch(r"P-[A-Za-z0-9]+", paths[1])):
            print("\n".join(mount(*paths, replace=bool(flags))))
        else:
            print(__doc__.strip(), file=sys.stderr)
            return 2
    except Unreadable as error:
        print(f"imagenes: {error}", file=sys.stderr)
        return 2
    except Failure as error:
        print(f"imagenes: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
