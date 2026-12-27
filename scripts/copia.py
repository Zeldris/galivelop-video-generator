#!/usr/bin/env python3
"""Segunda copia, en la tarjeta SD, de lo que git no guarda (docs/copia.md).

    python3 scripts/copia.py               copia lo que falte o haya cambiado, y compara huellas
    python3 scripts/copia.py --comprueba   no escribe: dice qué falta o no coincide

Entra lo que git no tiene de content/ y encargos/. No borra nada, ni aquí ni en la tarjeta: si un archivo cambió, la
versión anterior pasa a anteriores/<fecha>/. La tarjeta es /run/media/deck/SD128, u otra en GVV_SD.

Sale en 0 si todo está copiado y comprobado, 1 si algo falta o no coincide y 2 si no se puede empezar.
"""
import contextlib
import datetime
import fcntl
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile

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


def device(path):
    return os.stat(path).st_dev


def store():
    """La tarjeta y la carpeta de la copia. Si no está puesta, la copia acabaría en el disco interno sin que se note."""
    card = os.path.realpath(os.environ.get("GVV_SD") or CARD)
    if not os.path.ismount(card):
        raise Stopped(f"la tarjeta no está montada en «{card}». No se ha copiado nada.")
    base = os.path.join(card, PLACE)
    nearest = os.path.join(base, "actual")
    while not os.path.lexists(nearest):
        nearest = os.path.dirname(nearest)
    if card == os.sep or device(card) == device(ROOT) or device(os.path.realpath(nearest)) != device(card):
        raise Stopped(f"«{base}» no está en otra tarjeta, sino en el disco interno. No se ha copiado nada.")
    return card, base


@contextlib.contextmanager
def alone(card):
    """Una copia cada vez. El bloqueo va en la propia carpeta de la tarjeta: no crea ningún archivo."""
    handle = os.open(card, os.O_RDONLY)
    try:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise Stopped("ya hay otra copia en marcha. Espera a que acabe.") from None
        yield
    finally:
        os.close(handle)


def sources():
    """Lo que git no tiene, ignorado o no, relativo a la raíz del repo, y los avisos de git."""
    done = subprocess.run(["git", "ls-files", "--others", "-z", "--", *FOLDERS], cwd=ROOT, capture_output=True)
    if done.returncode:
        raise Stopped(f"git no puede listar los archivos: {os.fsdecode(done.stderr).strip()}")
    names = sorted(os.fsdecode(name) for name in done.stdout.split(b"\0") if name)
    if not names:
        raise Stopped("aquí no hay nada que copiar. ¿Es el árbol de trabajo principal?")
    # Una carpeta que git no puede abrir sale solo como aviso, con el código en 0.
    return names, os.fsdecode(done.stderr).splitlines()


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
    handle, partial = tempfile.mkstemp(prefix=".gvv-", suffix=".tmp", dir=os.path.dirname(target))
    try:
        found = hashlib.sha256()
        with open(handle, "wb") as copy, open(source, "rb") as origin:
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
        os.remove(partial)
        raise
    return partial


def place(partial, target, kept):
    """Pone el archivo comprobado en su sitio. Lo que hubiera pasa a `kept`, y vuelve si algo falla."""
    moved = False
    try:
        if os.path.lexists(target):
            os.makedirs(os.path.dirname(kept), exist_ok=True)
            os.rename(target, kept)
            moved = True
        os.replace(partial, target)
    except BaseException:
        if moved:
            os.rename(kept, target)
        os.remove(partial)
        raise
    return moved


def state(source, target):
    original = digest(source)
    if not os.path.lexists(target):
        return "falta en la copia"
    try:
        return "igual" if digest_from_card(target) == original else "la copia es distinta"
    except OSError as error:  # se rehace: el original se acaba de leer bien
        return f"la copia no se puede leer ({error.strerror})"


def copy_all(only_check):
    card, base = store()
    with alone(card):
        return copy_into(card, base, only_check)


def copy_into(card, base, only_check):
    current = os.path.join(base, "actual")
    older = os.path.join(base, "anteriores", stamp())
    names, warnings = sources()
    wrong = [f"git no ha podido mirarlo todo: {line}" for line in warnings]
    pending, same, needed = [], 0, 0
    for name in names:
        source, target = os.path.join(ROOT, name), os.path.join(current, name)
        if os.path.islink(source) or not os.path.isfile(source):
            wrong.append(f"{name}: es un enlace o una carpeta con su propio git, y no se copia")
            continue
        try:
            found = state(source, target)
            size = os.path.getsize(source)
        except OSError as error:
            wrong.append(f"{name}: {error}")
            continue
        if found == "igual":
            same += 1
        elif only_check:
            wrong.append(f"{name}: {found}")
        else:
            pending.append((name, source, target))
            needed += size

    if pending and shutil.disk_usage(card).free < needed + MARGIN:
        raise Stopped(f"no cabe: hacen falta {needed / 1e6:.0f} MB y dejar {MARGIN / 1e6:.0f} MB libres. "
                      "No se ha copiado nada.")

    copied = replaced = 0
    for name, source, target in pending:
        try:
            replaced += place(write(source, target), target, os.path.join(older, name))
            copied += 1
        except OSError as error:
            wrong.append(f"{name}: {error}")
    if copied:
        os.sync()  # también los nombres nuevos, por si se saca la tarjeta

    print(f"copia: {same} ya estaban iguales, {copied} copiados y comprobados ({needed / 1e6:.0f} MB), en {current}")
    if replaced:
        print(f"copia: {replaced} habían cambiado o no se leían; su versión anterior está en {older}")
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
