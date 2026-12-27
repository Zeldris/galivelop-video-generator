#!/usr/bin/env python3
"""Segunda copia, en la tarjeta SD, de lo que git no guarda (docs/copia.md).

    python3 scripts/copia.py               copia lo que falte o haya cambiado, y compara huellas
    python3 scripts/copia.py --comprueba   no escribe: dice qué falta o no coincide

Entra lo que git no tiene de content/ y encargos/. No borra nada, ni aquí ni en la tarjeta: si un archivo cambió, la
versión anterior pasa a anteriores/<fecha>/. La tarjeta es /run/media/deck/SD128, u otra en GVV_SD.

Sale en 0 si todo está copiado y comprobado, 1 si algo falta o no coincide y 2 si no se puede empezar.
"""
import datetime
import hashlib
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
CARD = "/run/media/deck/SD128"
PLACE = os.path.join("galivelop", "galivelop-video-generator", "copias")
FOLDERS = ("content", "encargos")
BLOCK = 1 << 20
MARGIN = 500 * 1000 * 1000  # la tarjeta la usan más repos: no se deja llena


class Stopped(Exception):
    """No se puede empezar: sale con 2."""


def stamp():
    return datetime.datetime.now().strftime("%Y-%m-%d-%H%M%S-%f")


def store():
    card = os.environ.get("GVV_SD") or CARD
    # Sin la tarjeta puesta, la carpeta acabaría en el disco interno y parecería una copia.
    if not os.path.ismount(card):
        raise Stopped(f"la tarjeta no está montada en «{card}». No se ha copiado nada.")
    return os.path.join(card, PLACE)


def sources():
    """Lo que git no tiene, ignorado o no, relativo a la raíz del repo."""
    done = subprocess.run(["git", "ls-files", "--others", "-z", "--", *FOLDERS], cwd=ROOT, capture_output=True)
    if done.returncode:
        raise Stopped(f"git no puede listar los archivos: {os.fsdecode(done.stderr).strip()}")
    return sorted(os.fsdecode(name) for name in done.stdout.split(b"\0") if name)


def digest(path):
    found = hashlib.sha256()
    with open(path, "rb") as file:
        while block := file.read(BLOCK):
            found.update(block)
    return found.hexdigest()


def digest_from_card(path):
    """La huella de lo que hay en la tarjeta, no de lo que Linux aún guarda en memoria."""
    if hasattr(os, "posix_fadvise"):
        with open(path, "rb") as file:
            os.posix_fadvise(file.fileno(), 0, 0, os.POSIX_FADV_DONTNEED)
    return digest(path)


def write(source, target):
    """Copia a un archivo temporal junto al destino y devuelve su ruta, ya comprobada."""
    os.makedirs(os.path.dirname(target), exist_ok=True)
    partial = target + ".gvv-tmp"
    try:
        found = hashlib.sha256()
        with open(source, "rb") as origin, open(partial, "wb") as copy:
            while block := origin.read(BLOCK):
                found.update(block)
                copy.write(block)
            copy.flush()
            os.fsync(copy.fileno())
        shutil.copystat(source, partial)
        if digest_from_card(partial) != found.hexdigest():
            raise OSError("lo escrito en la tarjeta no coincide con el original")
        if digest(source) != found.hexdigest():
            raise OSError("el original ha cambiado mientras se copiaba: repite la orden")
    except BaseException:
        if os.path.exists(partial):
            os.remove(partial)
        raise
    return partial


def state(source, target):
    if not os.path.lexists(target):
        return "falta"
    return "igual" if digest(source) == digest_from_card(target) else "distinto"


def copy_all(only_check):
    base = store()
    current = os.path.join(base, "actual")
    older = os.path.join(base, "anteriores", stamp())
    wrong, pending, same = [], [], 0
    for name in sources():
        source, target = os.path.join(ROOT, name), os.path.join(current, name)
        if os.path.islink(source) or not os.path.isfile(source):
            wrong.append(f"{name}: es un enlace o una carpeta con su propio git, y no se copia")
            continue
        try:
            found = state(source, target)
        except OSError as error:
            wrong.append(f"{name}: {error}")
            continue
        if found == "igual":
            same += 1
        elif only_check:
            wrong.append(f"{name}: {'falta en la copia' if found == 'falta' else 'la copia es distinta'}")
        else:
            pending.append((name, source, target, found))

    needed = sum(os.path.getsize(source) for _, source, _, _ in pending)
    if pending and shutil.disk_usage(os.environ.get("GVV_SD") or CARD).free < needed + MARGIN:
        raise Stopped(f"no cabe: hacen falta {needed / 1e6:.0f} MB y dejar {MARGIN / 1e6:.0f} MB libres. "
                      "No se ha copiado nada.")

    copied = replaced = 0
    for name, source, target, found in pending:
        try:
            partial = write(source, target)
            if found == "distinto":
                kept = os.path.join(older, name)
                os.makedirs(os.path.dirname(kept), exist_ok=True)
                os.rename(target, kept)
                replaced += 1
            os.replace(partial, target)
            copied += 1
        except OSError as error:
            wrong.append(f"{name}: {error}")

    print(f"copia: {same} ya estaban iguales, {copied} copiados y comprobados ({needed / 1e6:.0f} MB), en {current}")
    if replaced:
        print(f"copia: {replaced} habían cambiado; su versión anterior está en {older}")
    for line in wrong:
        print(f"copia: {line}", file=sys.stderr)
    return 1 if wrong else 0


def main(argv):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    if argv[1:] not in ([], ["--comprueba"]):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        return copy_all(only_check=bool(argv[1:]))
    except Stopped as error:
        print(f"copia: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
