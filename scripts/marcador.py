#!/usr/bin/env python3
"""El Marcador (docs/marcador.md): rondas, notas y tabla de las Clases.

    python3 scripts/marcador.py ronda <pieza> "<qué hay que cambiar>"
    python3 scripts/marcador.py nota <pieza> [<pieza>…] --clases a,b --imagen N --movimiento N --sonido N|- --ritmo N
                                     --claridad N [--corrige]
    python3 scripts/marcador.py tabla

<pieza> es la carpeta de la pieza, dentro de content/proyectos/. Sale en 0 si va bien, 1 si la petición se rechaza (con
el motivo) y 2 si no se pueden leer los argumentos o los archivos.
"""
import contextlib
import datetime
import json
import math
import os
import sys
import tempfile
import unicodedata

try:
    import fcntl
except ImportError:  # Windows: sin bloqueo, dos órdenes a la vez pueden perder una
    fcntl = None

ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
CLASSES = ("esquemas", "trailer", "3d", "tutorial", "personaje")
GRADES = ("imagen", "movimiento", "sonido", "ritmo", "claridad")
MUTE = "sonido"  # la única nota que puede faltar: un vídeo que se publica mudo
STRONG = 4


class Rejected(Exception):
    """La petición no vale: sale con 1."""


class Unreadable(Exception):
    """Los argumentos o un archivo no se pueden leer: sale con 2."""


def projects():
    return os.path.join(ROOT, "content", "proyectos")


def records():
    return os.path.join(ROOT, "docs", "records", "marcador.json")


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")


def today():
    return datetime.date.today().isoformat()


def number(value):
    return type(value) is int or (type(value) is float and math.isfinite(value))


def piece_key(argument):
    """La ruta de la pieza, relativa a content/proyectos/, con `/` y en NFC."""
    real = os.path.realpath(argument)
    if not os.path.isdir(real):
        raise Rejected(f"«{argument}» no es una carpeta.")
    base = os.path.realpath(projects())
    if real == base or os.path.commonpath([base, real]) != base:
        raise Rejected(f"«{argument}» no está dentro de content/proyectos/.")
    if not os.path.isdir(os.path.join(real, "video")):
        raise Rejected(f"«{argument}» no tiene carpeta video/: no es una pieza.")
    return unicodedata.normalize("NFC", os.path.relpath(real, base).replace(os.sep, "/"))


def valid_video(video):
    if not isinstance(video, dict):
        return False
    pieces, rounds, grades = video.get("pieces"), video.get("rounds"), video.get("grades")
    approved, seconds = video.get("approved"), video.get("render_seconds")
    if not (isinstance(pieces, list) and pieces and all(isinstance(piece, str) for piece in pieces)):
        return False
    if not (isinstance(rounds, list) and all(isinstance(one, dict) and isinstance(one.get("date"), str)
                                             and isinstance(one.get("asked"), str) for one in rounds)):
        return False
    if not (isinstance(video.get("classes"), list) and isinstance(grades, dict)):
        return False
    if not (seconds is None or number(seconds)):
        return False
    if approved is None:
        return True
    return (isinstance(approved, str) and set(grades) == set(GRADES)
            and all(type(value) is int or (key == MUTE and value is None) for key, value in grades.items()))


@contextlib.contextmanager
def alone():
    """De leer a escribir, una orden cada vez: dos a la vez perderían lo que apunta una. Se suelta sola al salir."""
    folder = os.path.dirname(records())
    if fcntl is None:
        yield
        return
    try:
        os.makedirs(folder, exist_ok=True)
        handle = os.open(folder, os.O_RDONLY)  # la propia carpeta: no deja un archivo de bloqueo
    except OSError as error:
        raise Unreadable(f"no se puede abrir {folder}: {error}") from error
    try:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX)
        except OSError as error:
            raise Unreadable(f"no se puede bloquear {folder}: {error}") from error
        yield
    finally:
        os.close(handle)


def load():
    path = records()
    try:
        with open(path, encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError:
        return {"videos": []}
    except (OSError, ValueError, RecursionError) as error:
        raise Unreadable(f"no se puede leer {path}: {error}") from error
    if not (isinstance(data, dict) and isinstance(data.get("videos"), list) and all(map(valid_video, data["videos"]))):
        raise Unreadable(f"no se puede leer {path}: no tiene la forma del Marcador.")
    return data


def save(data):
    """Escribe entero o nada: un archivo temporal en la misma carpeta y `os.replace`."""
    path = records()
    temporary = None
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        handle, temporary = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".marcador-", suffix=".tmp")
        with open(handle, "w", encoding="utf-8", newline="\n") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)
            file.write("\n")
        os.chmod(temporary, 0o644)  # mkstemp lo crea solo para el usuario
        os.replace(temporary, path)
    except (OSError, ValueError) as error:
        if temporary and os.path.exists(temporary):
            os.remove(temporary)
        raise Unreadable(f"no se puede escribir {path}: {error}") from error


def folder_of(key):
    """La carpeta de una pieza apuntada; en el disco, el nombre puede estar en NFC o en NFD."""
    for form in ("NFC", "NFD"):
        folder = os.path.join(projects(), *unicodedata.normalize(form, key).split("/"))
        if os.path.isdir(folder):
            break
    return folder


def piece_seconds(key):
    """Los segundos de render de una pieza; None si no está medida."""
    path = os.path.join(folder_of(key), "video", "renders.jsonl")
    try:
        with open(path, "rb") as file:
            lines = file.read().split(b"\n")
    except FileNotFoundError:
        return None
    except OSError as error:
        raise Unreadable(f"no se puede leer {path}: {error}") from error
    found = []
    for n, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            seconds = json.loads(line.decode("utf-8"))["seconds"]
            if not (number(seconds) and seconds >= 0):
                raise ValueError("`seconds` no es un número de segundos")
        except (ValueError, KeyError, TypeError, RecursionError) as error:
            raise Unreadable(f"no se puede leer {path}, línea {n}: {error}") from error
        found.append(seconds)
    return sum(found) if found else None


def render_seconds(pieces):
    """El total de las piezas medidas (None si no hay ninguna) y las piezas sin medir."""
    each = {piece: piece_seconds(piece) for piece in pieces}
    measured = [seconds for seconds in each.values() if seconds is not None]
    total = round(sum(measured), 1) if measured else None
    return total, [piece for piece, seconds in each.items() if seconds is None]


def corrected_seconds(video, pieces):
    """El total al corregir una nota. Los registros solo crecen: si las piezas que ya estaban suman menos que lo guardado,
    falta alguno y vale lo guardado. Devuelve también si ha pasado eso."""
    again, unmeasured = render_seconds(video["pieces"])
    saved = video["render_seconds"]
    lost = saved is not None and (again is None or again < saved)
    added, more = render_seconds([piece for piece in pieces if piece not in video["pieces"]])
    known = [seconds for seconds in (saved if lost else again, added) if seconds is not None]
    return round(sum(known), 1) if known else None, unmeasured + more, lost


def find(data, key):
    return next((video for video in data["videos"] if key in video["pieces"]), None)


def new_video(pieces):
    return {"pieces": pieces, "rounds": [], "approved": None, "classes": [], "grades": {}, "render_seconds": None}


def mean(grades):
    """La media, truncada a dos decimales: un 3,996 no se enseña como 4,00."""
    given = [value for value in grades.values() if value is not None]
    hundredths = sum(given) * 100 // len(given)
    return f"{hundredths // 100},{hundredths % 100:02d}"


def good(grades):
    given = [value for value in grades.values() if value is not None]
    return sum(given) >= STRONG * len(given)


def duration(seconds):
    if seconds is None:
        return "sin medir"
    hours, minutes = divmod(int(seconds / 60 + 0.5), 60)
    if hours:
        return f"{hours} h {minutes:02d} min"
    return f"{minutes} min" if minutes else "menos de 1 min"


def add_round(argument, asked):
    asked = asked.strip()
    if not asked:
        raise Rejected("la ronda necesita decir qué hay que cambiar.")
    key = piece_key(argument)
    data = load()
    video = find(data, key)
    if video is None:
        video = new_video([key])
        data["videos"].append(video)
    video["rounds"].append({"date": today(), "asked": asked})
    save(data)
    print(f"Ronda {len(video['rounds'])} apuntada en {key}.")


def grade(name, value):
    if name == MUTE and value == "-":
        return None
    if value not in ("1", "2", "3", "4", "5"):
        other = " o «-»" if name == MUTE else ""
        raise Rejected(f"--{name} es un entero del 1 al 5{other}, no «{value}».")
    return int(value)


def parse_classes(value):
    classes = [one.strip() for one in value.split(",")]
    for n, one in enumerate(classes):
        if one not in CLASSES:
            raise Rejected(f"clase desconocida: «{one}». Las que hay: {', '.join(CLASSES)}.")
        if one in classes[:n]:
            raise Rejected(f"clase repetida: «{one}».")
    return classes


def add_grade(arguments, options, correct):
    classes = parse_classes(options["clases"])
    grades = {name: grade(name, options[name]) for name in GRADES}
    keys = []
    for argument in arguments:
        key = piece_key(argument)
        if key in keys:
            raise Rejected(f"la pieza {key} está dos veces.")
        keys.append(key)
    data = load()
    involved = [video for video in data["videos"] if set(keys) & set(video["pieces"])]
    graded = [video for video in involved if video["approved"] is not None]
    if not correct and graded:
        raise Rejected(f"{', '.join(graded[0]['pieces'])} ya tiene nota; para cambiarla, --corrige.")
    if correct and not graded:
        raise Rejected("no hay nota que corregir: quita --corrige.")
    if len(graded) > 1:
        raise Rejected("hay piezas que ya tienen nota en otro vídeo: " + " / ".join(", ".join(v["pieces"]) for v in graded)
                       + ".")
    pieces = []
    for video in involved:
        pieces += [piece for piece in video["pieces"] if piece not in pieces]
    pieces += [key for key in keys if key not in pieces]
    lost = False
    if graded:
        total, unmeasured, lost = corrected_seconds(graded[0], pieces)
    else:
        total, unmeasured = render_seconds(pieces)
    merged = new_video(pieces)
    merged["rounds"] = sorted((one for video in involved for one in video["rounds"]), key=lambda one: one["date"])
    merged.update(approved=graded[0]["approved"] if graded else now(), classes=classes, grades=grades,
                  render_seconds=total)
    position = data["videos"].index(involved[0]) if involved else len(data["videos"])
    data["videos"] = [video for video in data["videos"] if video not in involved]
    data["videos"].insert(position, merged)
    save(data)
    print(f"Nota {'corregida' if correct else 'apuntada'} en {', '.join(pieces)}: media {mean(grades)}, "
          f"{len(merged['rounds'])} rondas, render {duration(total)}.")
    if lost:
        print("Los registros de render suman menos que lo guardado: se queda el total que había.")
    elif total is not None and unmeasured:
        print(f"Sin medir, no entran en el total: {', '.join(unmeasured)}.")


def cell(value):
    return " ".join(str(value).splitlines()).replace("\\", "\\\\").replace("|", "\\|")


def row(values):
    return "| " + " | ".join(map(cell, values)) + " |"


def table(data):
    header = ["Vídeo", "Clases", *(name.capitalize() for name in GRADES), "Media", "Rondas", "Render"]
    lines = [row(header), row(["---"] * len(header))]
    for video in data["videos"]:
        approved = video["approved"] is not None
        grades = [video["grades"].get(name) if approved else None for name in GRADES]
        # Sin nota aún no hay total guardado: se suma lo que haya.
        seconds = video["render_seconds"] if approved else render_seconds(video["pieces"])[0]
        lines.append(row([", ".join(video["pieces"]), ", ".join(map(str, video["classes"])) or "—",
                          *("—" if value is None else value for value in grades),
                          mean(video["grades"]) if approved else "sin nota", len(video["rounds"]), duration(seconds)]))
    lines += ["", row(["Clase", "Estado"]), row(["---", "---"])]
    for name in CLASSES:
        last = sorted((v for v in data["videos"] if v["approved"] is not None and name in v["classes"]),
                      key=lambda video: video["approved"])[-2:]
        strong = len(last) == 2 and all(good(video["grades"]) for video in last)
        lines.append(row([name, "fuerte" if strong else "en pruebas"]))
    return "\n".join(lines)


def usage(reason=""):
    return Unreadable((f"{reason}\n\n" if reason else "") + __doc__.strip())


def parse_grade_arguments(arguments):
    """Las piezas, las opciones con valor y si va --corrige."""
    pieces, options, correct = [], {}, False
    left = list(arguments)
    while left:
        argument = left.pop(0)
        if not argument.startswith("--"):
            pieces.append(argument)
            continue
        if argument == "--corrige":
            correct = True
            continue
        name, equals, value = argument[2:].partition("=")
        if name != "clases" and name not in GRADES:
            raise usage(f"opción desconocida: {argument}")
        if name in options:
            raise usage(f"--{name} está dos veces.")
        if not equals:
            if not left or left[0].startswith("--"):
                raise usage(f"--{name} necesita un valor.")
            value = left.pop(0)
        options[name] = value
    missing = [f"--{name}" for name in ("clases", *GRADES) if name not in options]
    if missing:
        raise usage(f"faltan {', '.join(missing)}.")
    if not pieces:
        raise usage("falta la pieza.")
    return pieces, options, correct


def run(arguments):
    command, rest = (arguments[0], arguments[1:]) if arguments else ("", [])
    if command == "ronda" and len(rest) == 2:
        with alone():
            add_round(*rest)
    elif command == "nota":
        request = parse_grade_arguments(rest)
        with alone():
            add_grade(*request)
    elif command == "tabla" and not rest:
        print(table(load()))
    else:
        raise usage()


def main(argv):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    try:
        run(argv[1:])
    except Rejected as error:
        print(f"marcador: {error}", file=sys.stderr)
        return 1
    except Unreadable as error:
        print(f"marcador: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
