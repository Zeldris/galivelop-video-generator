#!/usr/bin/env python3
"""Pide a galivelop-image-generator las imágenes que le faltan a un vídeo y monta lo que entrega.

    python3 scripts/imagenes.py pide <pieza> [--piezas]
    python3 scripts/imagenes.py monta <pieza> <P-id> <carpeta-entrega> [--rehacer]

<pieza> es la carpeta de la pieza o su plan.json. `pide` imprime la petición en Markdown o, con `--piezas`, el JSON de
las piezas; no envía nada. `monta` comprueba la entrega y escribe el `file` de cada imagen; pide ffmpeg. Sin
`--rehacer` no pisa nada. Lo que se comprueba, en docs/imagenes.md.
Sale en 0 si va bien, aunque haya avisos, 1 si hay fallos y 2 si no puede leer las entradas.
"""
import hashlib
import json
import math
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
PNG_KEPT = (b"IHDR", b"PLTE", b"tRNS", b"IDAT", b"IEND")  # lo que es imagen; lo demás son datos de quien la hizo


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


def png_chunks(data):
    """Los trozos de un PNG, (tipo, cuerpo, el trozo entero)."""
    at = len(PNG)
    while data.startswith(PNG) and at + 8 <= len(data):
        length, kind = struct.unpack(">I4s", data[at:at + 8])
        yield kind, data[at + 8:at + 8 + length], data[at:at + 12 + length]
        at += 12 + length


def jpeg_segments(data):
    """Los segmentos de un JPG, (marca, cuerpo); el último es el de fin de imagen (0xD9) solo si está entero."""
    at = 2
    while at + 2 <= len(data) and data[at] == 0xff:
        marker = data[at + 1]
        if marker == 0xff:  # relleno
            at += 1
            continue
        if marker == 0xd9:
            yield marker, b""
            return
        if marker == 0x01 or 0xd0 <= marker <= 0xd7:  # marcas sin cuerpo
            at += 2
            continue
        end = at + 2 + int.from_bytes(data[at + 2:at + 4], "big")
        if end > len(data):
            return
        yield marker, data[at + 4:end]
        at = end
        if marker == 0xda:  # tras la cabecera van los datos, hasta la siguiente marca de verdad
            found = re.compile(rb"\xff[^\x00\xd0-\xd7\xff]").search(data, at)
            if not found:
                return
            at = found.start()


def cut_short(data):
    """Un JPG sin su fin de imagen: ffmpeg lo da por bueno y rellena lo que falta."""
    return data.startswith(b"\xff\xd8") and all(marker != 0xd9 for marker, _ in jpeg_segments(data))


def icc_profile(data):
    """El perfil ICC de un PNG, JPG o WebP, o None."""
    for kind, body, _ in png_chunks(data):
        if kind == b"iCCP":
            try:
                return zlib.decompressobj().decompress(body.partition(b"\0")[2][1:], 1 << 22)
            except zlib.error:
                return b""
    if data.startswith(b"\xff\xd8"):
        parts = sorted(body[12:] for marker, body in jpeg_segments(data)
                       if marker == 0xe2 and body.startswith(b"ICC_PROFILE\0"))
        return b"".join(part[2:] for part in parts) or None
    at = 12
    while data[:4] == b"RIFF" and data[8:12] == b"WEBP" and at + 8 <= len(data):
        kind, length = struct.unpack("<4sI", data[at:at + 8])
        if kind == b"ICCP":
            return data[at + 8:at + 8 + length]
        at += 8 + length + length % 2
    return None


def profile_name(profile):
    """El nombre que un perfil ICC se da a sí mismo."""
    try:
        for n in range(min(struct.unpack(">I", profile[128:132])[0], 1000)):
            tag, at, length = struct.unpack(">4sII", profile[132 + 12 * n:144 + 12 * n])
            if tag != b"desc":
                continue
            body = profile[at:at + length]
            if body[:4] == b"desc":
                return one_line(body[12:12 + struct.unpack(">I", body[8:12])[0]].split(b"\0")[0].decode("latin-1"))
            if body[:4] == b"mluc":
                size, start = struct.unpack(">II", body[20:28])
                return one_line(body[start:start + size].decode("utf-16-be", "replace"))
    except struct.error:
        pass
    return ""


def foreign_colors(data):
    """El perfil de color de la entrega si no es sRGB, o None."""
    for kind, body, _ in png_chunks(data):
        if kind == b"cICP":  # manda sobre el perfil ICC; 1 y 13 son las primarias y la curva de sRGB
            return None if body[:2] == b"\x01\x0d" else f"cICP {'/'.join(map(str, body[:2]))}"
    profile = icc_profile(data)
    if profile is None:
        return None
    name = profile_name(profile)
    return None if "srgb" in name.lower() else name or "sin nombre"


def pixels(path, data, folder):
    """El ancho, el alto y los píxeles RGB de la imagen, ya girada como pida su EXIF."""
    frame = os.path.join(folder, "imagen.ppm")
    try:
        if cut_short(data):
            raise Failure("cortado")
        # El PPM lleva la medida del fotograma que sale, no la que guarda el archivo.
        ffmpeg("-i", "file:" + os.path.abspath(path), "-map", "0:v:0", "-frames:v", "1", "-pix_fmt", "rgb24",
               "-c:v", "ppm", "-f", "image2", "-update", "1", frame)
        with open(frame, "rb") as file:
            _, width, height, _, raw = re.split(rb"\s", file.read(), maxsplit=4)
        os.remove(frame)
        width, height = int(width), int(height)
    except (Failure, Unreadable, ValueError, OSError):
        raise Failure(f"{path} no se puede leer como imagen: ¿está entero y es un png, webp o jpg?") from None
    return width, height, raw


def span(start, end, size):
    """Los píxeles que caen enteros dentro; si la caja no llega a uno, el de su principio."""
    first, past = math.ceil(start * size - 1e-6), math.floor(end * size + 1e-6)
    if past > first:
        return first, past
    first = min(int(start * size), size - 1)
    return first, first + 1


def flatness(data, width, height, zone):
    """Lo que se aparta una zona de su color, en una frase, o None si es lisa."""
    x0, y0, x1, y1 = zone["box"]
    (left, right), (top, bottom) = span(x0, x1, width), span(y0, y1, height)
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
    found = {}
    for kind, body, _ in png_chunks(data):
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
            data = file.read()
        if extension != ".png":
            return data
        # El EXIF pasa al PNG por más que se pida lo contrario: solo quedan los trozos de la imagen.
        return PNG + b"".join(whole for kind, _, whole in png_chunks(data) if kind in PNG_KEPT)
    except (Unreadable, OSError) as error:
        raise Failure(f"no se puede convertir {source} a {extension}: {error}") from None


def on_disk(folder, name):
    """`folder/name`, con el nombre en la forma (NFC o NFD) que ya tenga en el disco."""
    for form in ("NFC", "NFD"):
        found = os.path.join(folder, unicodedata.normalize(form, name))
        if os.path.lexists(found):
            return found
    return os.path.join(folder, name)


def target_of(piece, file):
    """La carpeta de la pieza donde cae un `file` del plan (esta u otra) y la ruta en que se escribe."""
    parts = plans.relative(file).split("/")
    root = piece
    if parts[0] == "..":
        root, parts = on_disk(os.path.join(piece, ".."), parts[1]), parts[2:]
    path = os.path.join(root, *parts)
    for form in ("NFC", "NFD"):
        found = os.path.join(root, *unicodedata.normalize(form, "/".join(parts)).split("/"))
        if os.path.lexists(found):
            path = found
            break
    return root, path


def same_file(one, other):
    return os.path.realpath(one) == os.path.realpath(other) or (
        os.path.exists(one) and os.path.exists(other) and os.path.samefile(one, other))


def make_folders(targets):
    """Crea las carpetas que falten dentro de cada pieza y las devuelve, para quitarlas si no se escribe."""
    made = []
    for root, path in targets:
        missing, folder = [], os.path.dirname(path)
        while len(folder) > len(root) and not os.path.lexists(folder):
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
    if not shutil.which("ffmpeg"):
        raise Unreadable("ffmpeg no está instalado.")
    files = delivered(folder, wanted)
    missing = [name for name in wanted if name not in files]
    if not files:
        raise Failure(f"En {folder} no está ninguna de las pedidas: {', '.join(f'{name}.png' for name in missing)}.")
    errors, warnings, outputs, roots = [], [], {}, []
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
                width, height, raw = pixels(path, original, temporary)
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
            profile = foreign_colors(original)
            if profile:
                warnings.append(f"«{name}»: trae un perfil de color que no es sRGB ({profile}) y sale sin él, sin "
                                "convertir los colores: se verá distinta. Pídela en sRGB.")
            root, target = target_of(piece, image["file"])
            if not os.path.isdir(root):
                errors.append(f"«{name}»: su `file` es de otra pieza que no existe, {os.path.normpath(root)}.")
                continue
            for other, its in data["images"].items():
                if other != name and "file" in its and same_file(target, target_of(piece, its["file"])[1]):
                    raise Failure(f"«{name}» y «{other}» van al mismo archivo, {target}: cada una necesita su `file`.")
            roots.append((root, target))
            outputs[target] = converted(path, target, image["origin"] == "capture", temporary)
            model, seed = recipe(original)
            rows.append(f"| {name} | {request_id} | `{plans.relative(image['file'])}` | {width}x{height} | {model} | "
                        f"{seed} | `{hashlib.sha256(original).hexdigest()[:12]}` |")
    if errors:
        raise Failure("\n".join(errors))
    check_outputs(outputs, [source, *files.values()])
    made, written = make_folders(roots), False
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
