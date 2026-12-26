#!/usr/bin/env python3
"""Hace el .srt de un vídeo narrado con su guion, los tiempos de cada frase y el audio de la voz. Pide ffmpeg y ffprobe.

    python3 scripts/subtitulos.py <guion.txt> <tiempos.tsv> <voz.wav> <salida.srt> [--desde SEGUNDOS] [--rehacer]

guion.txt lleva una línea por frase del TSV; un `|` marca a mano dónde cambia el subtítulo, y en esa línea solo se
corta ahí. tiempos.tsv es el que entrega galivelop-voice-generator: `frase`, `inicio_s`, `fin_s`. `--desde` retrasa
todo (lo que va delante de la voz en el vídeo). Sin `--rehacer` no pisa una salida que ya existe.
Sale en 0 si lo escribe, aunque haya avisos, 1 si hay fallos y 2 si no puede leer las entradas.
"""
import math
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile

# Los tiempos van en milisegundos enteros, para que la misma entrada dé los mismos bytes.
LINE = 42           # caracteres por línea, dos líneas como mucho
CPS = 20            # caracteres por segundo que se pueden leer
MIN_MS = 1000       # lo mínimo en pantalla
GAP = 67            # dos fotogramas a 30 fps
EDGE = 70           # lo que un subtítulo entra en la pausa
NEAR = 1000         # hasta dónde se busca la pausa de un corte
TOLERANCE = 100     # lo que un tiempo del TSV puede pasar del final del audio
NOISE_BELOW = 25    # dB bajo la sonoridad integrada: lo que cuenta como silencio
PUNCTUATION_BONUS = 15  # caracteres de desequilibrio que se aceptan por partir la línea tras un signo
DANGLING_COST = 20  # y lo que cuesta acabar la primera línea en artículo o preposición
PAUSE_WEIGHT = 2    # milisegundos de distancia que compensa cada milisegundo de pausa
SHARE = 0.6         # de su parte proporcional de la frase: el mínimo legible de un subtítulo no pide más...
FLOOR_MS = 500      # ...ni baja de aquí, salvo que necesite menos
SPLINTER = 50       # silencios separados por menos son la misma pausa: un clic en medio
MEASURABLE = 400    # ebur128 no mide menos
TIMEOUT = 600
ABBREVIATIONS = {"Dr.", "Dra.", "Sr.", "Sra.", "EE.", "UU.", "núm.", "pág.", "Mr.", "Mrs.", "Ms."}
DANGLING = set("el la los las un una unos unas al del a ante bajo con contra de desde en entre hacia hasta para por "
               "según sin sobre tras the an of to in on at by for with from into about over under".split())
MIN_PART = 12       # una coma no deja suelto un trozo más corto que esto
HEADER = ["frase", "inicio_s", "fin_s"]
SENTENCE_END = re.compile(r"([.?!…]+)[\"'»”’)\]]*(?= )")
CLAUSE_END = re.compile(r"[,;:][\"'»”’)\]]*(?= )")


class Failure(Exception):
    """Las entradas se leen, pero no se puede hacer el .srt con ellas: sale en 1."""


class Unreadable(Exception):
    """No se puede leer una entrada: sale en 2."""


def wrap(text):
    """`text` en una o dos líneas de LINE como mucho, o None si no cabe."""
    if len(text) <= LINE:
        return [text]
    best = None
    for space in re.finditer(" ", text):
        first, second = text[:space.start()], text[space.end():]
        if len(first) > LINE or len(second) > LINE:
            continue
        bonus = PUNCTUATION_BONUS if first.rstrip("\"'»”’)]")[-1:] in tuple(",;:.?!…") else 0
        cost = abs(len(first) - len(second)) - bonus
        if first.split()[-1].lower() in DANGLING:
            cost += DANGLING_COST
        if best is None or cost < best[0]:
            best = (cost, [first, second])
    return best and best[1]


def sentences(text):
    """El texto partido en sus oraciones: un signo seguido de minúscula o el punto de una abreviatura no acaban una."""
    parts, start = [], 0
    for end in SENTENCE_END.finditer(text):
        word = text[:end.end(1)].split()[-1].lstrip("¿¡\"'«“‘([")
        if text[end.end() + 1:].lstrip("¿¡\"'«“‘([—-")[:1].islower() or word in ABBREVIATIONS:
            continue
        parts.append(text[start:end.end()].strip())
        start = end.end()
    return parts + [text[start:].strip()]


def fit(text):
    """Los trozos de una oración que caben en dos líneas: por una coma o, si no, por un espacio cerca de la mitad."""
    if wrap(text):
        return [text]
    spaces = [space.start() for space in re.finditer(" ", text)]
    if not spaces:
        raise Failure(f"«{text}» tiene más de {LINE} caracteres sin un espacio: no cabe en una línea.")

    def longest(at):
        return max(at, len(text) - at - 1)

    commas = [end.end() for end in CLAUSE_END.finditer(text)
              if min(end.end(), len(text) - end.end() - 1) >= MIN_PART]
    at = min(commas or spaces, key=longest)
    return fit(text[:at]) + fit(text[at + 1:])


def split_line(line, number):
    """Los subtítulos de la línea `number` del guion."""
    line = " ".join(line.split())
    if "|" in line:
        parts = [part.strip() for part in line.split("|")]
        if not all(parts):
            raise Failure(f"Frase {number}: hay un `|` sin texto a uno de sus lados.")
    else:
        parts = [piece for sentence in sentences(line) for piece in fit(sentence)]
    for part in parts:
        long = next((word for word in part.split() if len(word) > LINE), None)
        if long:
            raise Failure(f"Frase {number}: la palabra «{long}» tiene más de {LINE} caracteres.")
        if not wrap(part):
            raise Failure(f"Frase {number}: «{part}» no cabe en dos líneas de {LINE}: pon otro `|`.")
    return parts


def script_lines(text):
    return [line for line in text.lstrip("\ufeff").splitlines() if line.strip()]


def parse_times(text):
    """Las filas del TSV como (inicio, fin) en milisegundos."""
    rows = [line.rstrip().split("\t") for line in text.lstrip("\ufeff").splitlines() if line.strip()]
    if not rows or rows[0] != HEADER:
        raise Unreadable("el TSV no empieza por la cabecera `frase`, `inicio_s`, `fin_s`, separadas por tabuladores.")
    times = []
    for n, row in enumerate(rows[1:], 1):
        try:
            number, start, end = int(row[0]), float(row[1]), float(row[2])
            if len(row) != 3 or not (math.isfinite(start) and math.isfinite(end)):
                raise ValueError
        except (ValueError, IndexError):
            raise Unreadable(f"la fila {n} del TSV no son un número de frase y dos tiempos en segundos.") from None
        if number != n:
            raise Failure(f"TSV: la fila {n} lleva el número {number}: van de 1 en adelante, sin saltos.")
        start, end = round(start * 1000), round(end * 1000)
        if start < 0 or end <= start:
            raise Failure(f"TSV: en la frase {n}, el inicio tiene que ser 0 o más y menor que el fin.")
        if times and start < times[-1][1]:
            raise Failure(f"TSV: la frase {n} se pisa con la anterior o va antes.")
        times.append((start, end))
    return times


def parse_silences(log, duration):
    """Las pausas que cuenta `silencedetect`, como (inicio, fin) en milisegundos; las separadas por un clic, juntas."""
    found, start = [], None
    for kind, value in re.findall(r"silence_(start|end): (-?[\d.]+(?:e-?\d+)?)", log):
        at = min(max(round(float(value) * 1000), 0), duration)
        if kind == "start":
            start = at
        elif start is not None:
            found.append((start, at))
            start = None
    if start is not None:
        found.append((start, duration))
    joined = []
    for pause in found:
        if joined and pause[0] - joined[-1][1] < SPLINTER:
            joined[-1] = (joined[-1][0], pause[1])
        else:
            joined.append(pause)
    return joined


def boundary(at):
    """Dónde acaba un subtítulo y empieza el siguiente en una pausa (inicio, fin) o en un instante, a GAP o más."""
    first, last = (at[0] + EDGE, at[1] - EDGE) if isinstance(at, tuple) else (at, at)
    if last - first < GAP:
        first = (first + last) // 2 - GAP // 2
        last = first + GAP
    return first, last


def block_times(parts, start, end, pauses):
    """Los [inicio, fin, con_pausa] de los subtítulos de una frase; `con_pausa` habla del corte con el que empieza.

    Cada corte va a una pausa de dentro de la frase, en orden y sin repetir, a NEAR como mucho de su sitio
    proporcional al texto. Manda, por este orden: que cada subtítulo tenga un mínimo legible, gastar las más pausas y
    que estén cerca y sean largas. El corte que se queda sin pausa cae en su sitio proporcional, o justo detrás del
    anterior.
    """
    total = sum(map(len, parts))
    inside = [pause for pause in pauses if pause[0] > start and pause[1] < end]
    # El mínimo de cada uno: lo que pide para leerse, sin pasar de lo que la frase le puede dar.
    floors = [min(max(MIN_MS, len(part) * 1000 // CPS),
                  max(int(SHARE * (end - start) * len(part) / total), FLOOR_MS)) for part in parts]
    # (pausas gastadas, inicio del último subtítulo) -> ((lo que falta para los mínimos, cortes sin pausa, coste), cortes)
    best = {(0, start): ((0, 0, 0), [])}
    for i in range(1, len(parts)):
        place = start + (end - start) * sum(map(len, parts[:i])) // total
        after = {}
        for (used, since), ((short, missed, away), cuts) in best.items():
            first, last = boundary(max(place, since + 2 * GAP))
            options = [(used, missed + 1, away, (first, last, False))]
            for j in range(used, len(inside)):
                distance = abs(sum(inside[j]) // 2 - place)
                first, last = boundary(inside[j])
                if distance <= NEAR and first - since >= GAP and last < end:
                    cost = distance - PAUSE_WEIGHT * (inside[j][1] - inside[j][0])
                    options.append((j + 1, missed, away + cost, (first, last, True)))
            for spent, without, cost, cut in options:
                lacking = short + max(0, floors[i - 1] - (cut[1] - GAP - since))
                if i == len(parts) - 1:
                    lacking += max(0, floors[i] - (end - cut[1]))
                state, value = (spent, cut[1]), (lacking, without, cost)
                if state not in after or value < after[state][0]:
                    after[state] = (value, cuts + [cut])
        best = after
    times = [[start, end, True]]
    for first, last, paused in min(best.values(), key=lambda value: value[0])[1]:
        times[-1][1] = first
        times.append([last, end, paused])
    return times


def make(lines, times, pauses, duration):
    """Los subtítulos, como (inicio, fin, líneas), y los avisos."""
    if not lines:
        raise Failure("El guion está vacío.")
    if len(lines) != len(times):
        raise Failure(f"El guion tiene {len(lines)} líneas y el TSV {len(times)} frases: tienen que ser las mismas.")
    if times[-1][1] > duration + TOLERANCE:
        raise Failure(f"El TSV acaba en {times[-1][1] / 1000} s y el audio dura {duration / 1000} s.")
    subtitles, warnings = [], []
    for n, (line, (start, end)) in enumerate(zip(lines, times), 1):
        parts = split_line(line, n)
        for part, (first, last, paused) in zip(parts, block_times(parts, start, end, pauses)):
            if subtitles:
                subtitles[-1][1] = min(subtitles[-1][1], first - GAP)
            if not paused:
                warnings.append(f"Subtítulo {len(subtitles) + 1}: sin pausa cerca; su comienzo es proporcional al texto.")
            subtitles.append([first, last, wrap(part)])
    for n, subtitle in enumerate(subtitles):
        start, end, text = subtitle
        if end <= start:
            raise Failure(f"Subtítulo {n + 1} («{' '.join(text)}»): no le queda tiempo; une cortes o revisa el TSV.")
        chars = sum(map(len, text))
        needed = start + max(MIN_MS, math.ceil(chars * 1000 / CPS))
        if end >= needed:
            continue
        limit = subtitles[n + 1][0] - GAP if n + 1 < len(subtitles) else max(duration, end)
        subtitle[1] = end = max(end, min(needed, limit))
        if chars * 1000 > CPS * (end - start):
            warnings.append(f"Subtítulo {n + 1}: {chars * 1000 / (end - start):.1f} caracteres por segundo, más de {CPS}.")
        if end - start < MIN_MS:
            warnings.append(f"Subtítulo {n + 1}: solo {(end - start) / 1000:.2f} s en pantalla.")
    return [tuple(subtitle) for subtitle in subtitles], warnings


def stamp(ms):
    seconds, ms = divmod(ms, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02},{ms:03}"


def render(subtitles, offset=0):
    return "\n".join(f"{n}\n{stamp(start + offset)} --> {stamp(end + offset)}\n" + "\n".join(text) + "\n"
                     for n, (start, end, text) in enumerate(subtitles, 1))


def kill(process):
    """Mata la herramienta y lo que haya lanzado; donde no hay grupos de procesos, solo a ella."""
    if not hasattr(os, "killpg"):
        process.kill()
        return
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass


def run_tool(*command):
    try:
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="replace",
                                   start_new_session=True)
        try:
            out, err = process.communicate(timeout=TIMEOUT)
        except BaseException:  # también Ctrl-C, que no llega a otra sesión
            kill(process)
            process.communicate()
            raise
    except (OSError, subprocess.TimeoutExpired) as error:
        raise Unreadable(f"no se puede ejecutar {command[0]}: {error}") from None
    done = subprocess.CompletedProcess(command, process.returncode, out, err)
    if done.returncode:
        last = (done.stderr.strip().splitlines() or ["sin mensaje"])[-1]
        raise Unreadable(f"{command[0]} no puede leer el audio: {last}")
    return done


def listen(path):
    """La duración de la voz y sus pausas, en milisegundos."""
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            raise Unreadable(f"{tool} no está instalado.")
    if not os.path.isfile(path):
        raise Unreadable(f"no existe el audio {path}.")
    source = "file:" + os.path.abspath(path)
    probe = run_tool("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", source)
    try:
        duration = round(float(probe.stdout.strip()) * 1000)
    except (ValueError, OverflowError):
        raise Unreadable(f"no se sabe cuánto dura {path}.") from None

    def ffmpeg(audio_filter):
        return run_tool("ffmpeg", "-hide_banner", "-nostdin", "-nostats", "-i", source, "-map", "0:a:0",
                        "-af", audio_filter, "-f", "null", "-").stderr

    found = re.findall(r"\bI:\s+(-?[\d.]+|-inf) LUFS", ffmpeg("ebur128"))
    loudness = float(found[-1]) if found else -math.inf
    if not loudness > -70:
        if duration < MEASURABLE:
            raise Failure(f"La voz {path} es demasiado corta para medirla: dura {duration / 1000} s.")
        raise Failure(f"La voz {path} está en silencio.")
    log = ffmpeg(f"silencedetect=noise={loudness - NOISE_BELOW:.1f}dB:d=0.1")
    return duration, parse_silences(log, duration)


def read(path):
    try:
        with open(path, encoding="utf-8-sig") as file:
            return file.read()
    except (OSError, UnicodeError) as error:
        raise Unreadable(f"no se puede leer {path}: {error}") from None


def write(path, data, replace, suffix=".srt.tmp"):
    """Escribe `data` (texto o bytes) entero o nada; sin `replace`, no pisa lo que haya."""
    temporary = None
    try:
        handle, temporary = tempfile.mkstemp(dir=os.path.dirname(path) or ".", suffix=suffix)
        with os.fdopen(handle, "wb") as file:
            file.write(data if isinstance(data, bytes) else data.encode("utf-8"))
        mask = os.umask(0)
        os.umask(mask)
        os.chmod(temporary, 0o666 & ~mask)
        if not replace and os.path.lexists(path):
            raise Failure(f"{path} ya existe: con --rehacer se escribe encima.")
        os.replace(temporary, path)
    except OSError as error:
        raise Failure(f"no se puede escribir {path}: {error}") from None
    finally:
        if temporary and os.path.exists(temporary):
            os.remove(temporary)


def arguments(argv):
    """Las cuatro rutas, el desfase en milisegundos y si se rehace; None si no se entienden."""
    paths, offset, replace = [], 0, False
    rest = iter(argv)
    for arg in rest:
        if arg == "--rehacer":
            replace = True
        elif arg == "--desde" or arg.startswith("--desde="):
            value = arg.partition("=")[2] if "=" in arg else next(rest, "")
            try:
                seconds = float(value)
            except ValueError:
                seconds = math.nan
            if not (math.isfinite(seconds) and seconds >= 0):
                raise Unreadable(f"--desde pide segundos, 0 o más, y es «{value}».")
            offset = round(seconds * 1000)
        elif arg.startswith("--"):
            return None
        else:
            paths.append(arg)
    return (paths, offset, replace) if len(paths) == 4 else None


def main(argv):
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors="replace")  # una consola que no sabe escribir un carácter no tumba el programa
    try:
        parsed = arguments(argv[1:])
        if not parsed:
            print(__doc__.strip(), file=sys.stderr)
            return 2
        (script, table, voice, output), offset, replace = parsed
        lines, times = script_lines(read(script)), parse_times(read(table))
        if os.path.exists(output):
            if any(os.path.exists(path) and os.path.samefile(path, output) for path in (script, table, voice)):
                raise Failure(f"La salida {output} es una de las entradas.")
            if not replace:
                raise Failure(f"{output} ya existe: con --rehacer se escribe encima.")
        duration, pauses = listen(voice)
        subtitles, warnings = make(lines, times, pauses, duration)
        write(output, render(subtitles, offset), replace)
    except Unreadable as error:
        print(f"subtitulos: {error}", file=sys.stderr)
        return 2
    except Failure as error:
        print(f"subtitulos: {error}", file=sys.stderr)
        return 1
    print(f"{len(subtitles)} subtítulos, de {stamp(subtitles[0][0] + offset)} a {stamp(subtitles[-1][1] + offset)}")
    for warning in warnings:
        print(f"- {warning}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
