#!/usr/bin/env python3
"""El Método (docs/metodo.md): lo que la persona comenta de una pieza, y las reglas que salen de ahí.

    python3 scripts/metodo.py apunta <pieza> "<lo que dijo>"
    python3 scripts/metodo.py pendientes [<pieza>]
    python3 scripts/metodo.py clasifica <C-N> general|proyecto|pieza|descartado ["<regla>" "<porqué>"]
    python3 scripts/metodo.py reglas <pieza>
    python3 scripts/metodo.py cumple <pieza> <C-N> "<cómo la cumple>"
    python3 scripts/metodo.py comprueba <pieza>

<pieza> es la carpeta de la pieza, dentro de content/proyectos/. Sale en 0 si va bien, 1 si la petición se rechaza o la
pieza no cumple (con el motivo) y 2 si no se pueden leer los argumentos o los archivos.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import marcador  # noqa: E402
from marcador import Rejected, Unreadable  # noqa: E402

SCOPES = ("general", "proyecto", "pieza")
KINDS = (*SCOPES, "descartado")
FIELDS = ("id", "date", "piece", "said")
ANSWERS = "metodo.json"
ID = re.compile(r"C-[1-9][0-9]{0,5}")


def records():
    return os.path.join(marcador.ROOT, "docs", "records", "metodo.json")


def read(path, empty):
    try:
        with open(path, encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return empty
    except (OSError, ValueError, RecursionError) as error:
        raise Unreadable(f"no se puede leer {path}: {error}") from error


def valid(comment):
    if not (isinstance(comment, dict) and all(isinstance(comment.get(key), str) for key in FIELDS)):
        return False
    if not ID.fullmatch(comment["id"]):
        return False
    kind = comment.get("kind")
    return kind is None or kind == "descartado" or (
        kind in SCOPES and all(isinstance(comment.get(key), str) and comment[key] for key in ("rule", "why")))


def load():
    data = read(records(), {"comments": []})
    if not (isinstance(data, dict) and isinstance(data.get("comments"), list) and all(map(valid, data["comments"]))):
        raise Unreadable(f"no se puede leer {records()}: no tiene la forma del Método.")
    return data


def key_of(argument):
    return marcador.piece_key(argument, mounted=False)


def answers_path(key):
    return os.path.join(marcador.folder_of(key), ANSWERS)


def answers(key):
    data = read(answers_path(key), {})
    if not (isinstance(data, dict) and all(isinstance(value, str) for value in data.values())):
        raise Unreadable(f"no se puede leer {answers_path(key)}: no tiene la forma {{\"C-1\": \"cómo\"}}.")
    return data


def said(value, what):
    value = " ".join(value.split())
    if not value:
        raise Rejected(f"falta {what}.")
    return value


def covers(piece, key):
    """Lo apuntado en una pieza vale también para sus carpetas de dentro (`en/`, `bocetos/c/`), que tienen su propio plan."""
    return f"{key}/".startswith(f"{piece}/")


def waiting(data, key=None):
    return [one for one in data["comments"] if one.get("kind") is None and (key is None or covers(one["piece"], key))]


def rules(data, key):
    """Las reglas que tocan a una pieza: las generales, las de su proyecto y las suyas."""
    project = key.split("/")[0]
    reach = {"general": lambda one: True, "proyecto": lambda one: one["piece"].split("/")[0] == project,
             "pieza": lambda one: covers(one["piece"], key)}
    return [one for one in data["comments"] if one.get("kind") in reach and reach[one["kind"]](one)]


def problems(key):
    """Lo que impide montar la pieza; vacío si nada."""
    data, given = load(), answers(key)
    found = [f"{one['id']} está sin clasificar: «{one['said']}»." for one in waiting(data, key)]
    return found + [f"no dice cómo cumple {one['id']}: {one['rule']}" for one in rules(data, key)
                    if not given.get(one["id"], "").strip()]


def inside(folder):
    """La clave de una carpeta si está dentro de content/proyectos/; si no, None."""
    try:
        return key_of(folder)
    except Rejected:
        return None


def next_id(data):
    return f"C-{1 + max((int(one['id'][2:]) for one in data['comments']), default=0)}"


def note(argument, words):
    key, words = key_of(argument), said(words, "lo que dijo la persona")
    data = load()
    name = next_id(data)
    data["comments"].append({"id": name, "date": marcador.today(), "piece": key, "said": words, "kind": None})
    marcador.save(data, records())
    print(f"{name} apuntado en {key}, sin clasificar.")


def classify(name, kind, rule="", why=""):
    data = load()
    comment = next((one for one in data["comments"] if one["id"] == name), None)
    if comment is None:
        raise Rejected(f"no hay ningún comentario {name}.")
    if kind not in KINDS:
        raise Rejected(f"clase desconocida: «{kind}». Las que hay: {', '.join(KINDS)}.")
    ruled = {"rule": said(rule, "la regla"), "why": said(why, "el porqué")} if kind in SCOPES else {}
    if ruled and comment.get("kind") and comment.get("rule") != ruled["rule"]:
        # Otra regla, otro número: lo que las piezas contestaron a la anterior no vale para esta.
        old, name = name, next_id(data)
        data["comments"].append({**{key: comment[key] for key in FIELDS}, "id": name})
        for key in ("rule", "why"):
            comment.pop(key, None)
        comment.update(kind="descartado", decided=marcador.today())
        comment = data["comments"][-1]
        print(f"{old}: descartado; la regla nueva es {name}.")
    for key in ("rule", "why", "decided"):
        comment.pop(key, None)
    comment.update(kind=kind, decided=marcador.today(), **ruled)
    marcador.save(data, records())
    print(f"{name}: {kind}.")


def fulfil(argument, name, how):
    key, how = key_of(argument), said(how, "cómo la cumple")
    if name not in {one["id"] for one in rules(load(), key)}:
        raise Rejected(f"{name} no es una regla de {key}.")
    marcador.save({**answers(key), name: how}, answers_path(key))
    print(f"{key}: apuntado cómo cumple {name}.")


def run(arguments):
    command, rest = (arguments[0], arguments[1:]) if arguments else ("", [])
    if command == "apunta" and len(rest) == 2:
        with marcador.alone():
            note(*rest)
    elif command == "clasifica" and len(rest) in (2, 4):
        with marcador.alone():
            classify(*rest)
    elif command == "cumple" and len(rest) == 3:
        with marcador.alone():
            fulfil(*rest)
    elif command == "pendientes" and len(rest) < 2:
        for one in waiting(load(), *map(key_of, rest)):
            print(f"{one['id']} · {one['date']} · {one['piece']} · «{one['said']}»")
    elif command == "reglas" and len(rest) == 1:
        for one in rules(load(), key_of(rest[0])):
            print(f"{one['id']} ({one['kind']}) {one['rule']} Porqué: {one['why']}")
    elif command == "comprueba" and len(rest) == 1:
        found = problems(key_of(rest[0]))
        if found:
            raise Rejected("no se monta todavía.\n" + "\n".join(f"- {line}" for line in found))
        print("Método: en regla.")
    else:
        raise Unreadable(__doc__.strip())


def main(argv):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    try:
        run(argv[1:])
    except (Rejected, Unreadable) as error:
        print(f"metodo: {error}", file=sys.stderr)
        return 1 if isinstance(error, Rejected) else 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
