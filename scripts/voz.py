#!/usr/bin/env python3
"""Pide la locución de un vídeo a galivelop-voice-generator y, con lo entregado, saca los tiempos del vídeo.

    python3 scripts/voz.py pide <voz.json>
    python3 scripts/voz.py monta <voz.json> <carpeta-entrega> es=<pieza> [en=<pieza>] [--rehacer]

`pide` imprime la petición en Markdown. `monta` comprueba la entrega y escribe `<pieza>/video/voice.wav`, en la primera
pieza `video/cuts.js` y `video/onda.js`, y junto a voz.json un `guion-<idioma>.txt`; pide ffmpeg y ffprobe. Sin
`--rehacer` no pisa nada. El formato de voz.json y lo que se comprueba, en docs/voz.md.
Sale en 0 si va bien, aunque haya avisos, 1 si hay fallos y 2 si no puede leer las entradas.
"""
import array
import json
import math
import os
import re
import shlex
import sys
import tempfile
import unicodedata

from subtitulos import (SPLINTER, TOLERANCE, Failure, Unreadable, listen, parse_times, read, run_tool,
                        write)

# Como en subtitulos.py, los tiempos van en milisegundos enteros.
WORDS_PER_SECOND = 2.3   # para estimar, no para prometer
RATE = (1.5, 4.5)        # palabras por segundo de una frase fuera de las cuales se avisa
EDGE_ERROR = 250         # lo que un inicio o un fin declarado puede alejarse del sonido
PAUSE_ERROR = 300        # lo que una pausa puede apartarse de la pedida
SHORTEST_PAUSE = 100     # la de `silencedetect` en subtitulos.listen (d=0.1)
AUDIBLE = 100            # con menos sonido que esto, la frase está en silencio
HZ = 25                  # valores de la onda por segundo
OURS = ("libre", "fin")  # las marcas que ponemos nosotros
FIELDS = ("title", "voice", "tone", "pause", "tail", "phrases")
LANGUAGE = re.compile(r"[a-z]{2,3}")


def seconds(ms):
    """Los milisegundos como segundos, sin ceros de más: 4720 es `4.72` y 0 es `0`."""
    return f"{ms // 1000}.{ms % 1000:03}".rstrip("0").rstrip(".")


def spoken(text):
    """El texto tal como se lee: sin las marcas `|` de los subtítulos."""
    return " ".join(text.replace("|", " ").split())


def words(text):
    return sum(any(map(str.isalnum, word)) for word in spoken(text).split())


def unique(pairs):
    keys = [key for key, _ in pairs]
    repeated = next((key for key in keys if keys.count(key) > 1), None)
    if repeated is not None:
        raise Failure(f"voz.json: el campo «{repeated}» está repetido.")
    return dict(pairs)


def fields(value, where, required, optional=()):
    if not isinstance(value, dict):
        raise Failure(f"voz.json: {where} tiene que ser un objeto.")
    for key in value:
        if key not in required and key not in optional:
            raise Failure(f"voz.json: campo desconocido «{key}» en {where}.")
    for key in required:
        if key not in value:
            raise Failure(f"voz.json: falta «{key}» en {where}.")


def text_of(value, where):
    if not isinstance(value, str) or not spoken(value):
        raise Failure(f"voz.json: {where} tiene que ser un texto, y no vacío.")
    if any("\ud800" <= char <= "\udfff" for char in value):
        raise Failure(f"voz.json: {where} lleva un sustituto suelto (\\ud800 a \\udfff), que no es texto.")
    return " ".join(value.split())


def phrase_of(value, where):
    """El texto de una frase: un `|` separa dos trozos, así que no va en un extremo ni repetido."""
    text = text_of(value, where)
    if not all(part.strip() for part in text.split("|")):
        raise Failure(f"voz.json: {where} tiene un `|` sin texto a uno de sus lados.")
    return text


def milliseconds(value, where):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value < 3600:
        raise Failure(f"voz.json: {where} son segundos, de 0 a 3600.")
    return round(value * 1000)


def load(path):
    """voz.json comprobado, con las pausas y la cola en milisegundos."""
    text = read(path)
    try:
        data = json.loads(text, object_pairs_hook=unique)
    except (ValueError, RecursionError) as error:
        raise Unreadable(f"{path} no es JSON: {error}") from None
    fields(data, "la raíz", FIELDS)
    voice = data["voice"]
    if not isinstance(voice, dict) or not voice:
        raise Failure("voz.json: «voice» es un objeto con la voz de cada idioma.")
    for language, name in voice.items():
        if not LANGUAGE.fullmatch(language):
            raise Failure(f"voz.json: «{language}» no es un idioma: dos o tres letras minúsculas.")
        voice[language] = text_of(name, f"«voice.{language}»")
    general = milliseconds(data["pause"], "«pause»")
    if not isinstance(data["phrases"], list) or not data["phrases"]:
        raise Failure("voz.json: «phrases» es una lista con una frase o más.")
    phrases, marks = [], set()
    for n, phrase in enumerate(data["phrases"], 1):
        where = f"la frase {n}"
        fields(phrase, where, tuple(voice), ("mark", "pause"))
        mark = phrase.get("mark")
        if "mark" in phrase:
            if not isinstance(mark, str) or not mark.isidentifier() or mark == "__proto__":
                raise Failure(f"voz.json: la marca «{mark}» de {where} no sirve como nombre de JavaScript.")
            if mark in OURS:
                raise Failure(f"voz.json: la marca «{mark}» de {where} es nuestra: usa otro nombre.")
            if mark in marks:
                raise Failure(f"voz.json: la marca «{mark}» de {where} está repetida.")
            marks.add(mark)
        elif n == 1:
            raise Failure("voz.json: la primera frase lleva siempre «mark».")
        phrases.append({"mark": mark,
                        "pause": milliseconds(phrase["pause"], f"«pause» de {where}") if "pause" in phrase else general,
                        "text": {language: phrase_of(phrase[language], f"«{language}» de {where}")
                                 for language in voice}})
    for n, phrase in enumerate(phrases[:-1], 1):  # la última no separa nada
        if phrase["pause"] < SHORTEST_PAUSE:
            raise Failure(f"voz.json: tras la frase {n} se piden {seconds(phrase['pause'])} s y una pausa de menos de "
                          f"{seconds(SHORTEST_PAUSE)} s no se oye como silencio.")
    return {"title": text_of(data["title"], "«title»"), "voice": voice, "tone": text_of(data["tone"], "«tone»"),
            "pause": general, "tail": milliseconds(data["tail"], "«tail»"), "phrases": phrases}


def slug(title):
    plain = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode().lower()
    return "-".join(re.findall(r"[a-z0-9]+", plain)[:5]) or "voz"


def request(data):
    """La petición de locución, en Markdown."""
    phrases, voice, general, name = data["phrases"], data["voice"], data["pause"], slug(data["title"])
    lines = [f"# Locución: {data['title']}", "", "## Voz y tono", ""]
    lines += [f"- {language}: `{who}`" for language, who in voice.items()]
    lines += [f"- Tono: {data['tone']}", "", "## Frases"]
    for language in voice:
        lines += ["", f"### {language}", ""]
        lines += [f"{n}. {spoken(phrase['text'][language])}" for n, phrase in enumerate(phrases, 1)]
    lines += ["", "## Pausas", "", f"- Entre frases, {seconds(general)} s de silencio."]
    lines += [f"- Tras la frase {n}: {seconds(phrase['pause'])} s."
              for n, phrase in enumerate(phrases[:-1], 1) if phrase["pause"] != general]
    lines += ["", f"## Duración estimada (a {WORDS_PER_SECOND} palabras por segundo más las pausas; no es un compromiso)", ""]
    pauses = sum(phrase["pause"] for phrase in phrases[:-1]) / 1000
    for language in voice:
        total = sum(words(phrase["text"][language]) for phrase in phrases) / WORDS_PER_SECOND + pauses
        lines.append(f"- {language}: unos {round(total)} s")
    lines += ["", "## Entrega", "", "Por idioma, un solo WAV que empiece en el segundo 0 y su tabla de tiempos:", ""]
    lines += [f"- `{name}-{language}.wav` y `{name}-{language}.tiempos.tsv`" for language in voice]
    lines += ["",
              "- La tabla, separada por tabuladores, con la cabecera `frase`, `inicio_s`, `fin_s` y una fila por frase.",
              "- El modelo exacto y la receta.",
              "- Cada toma, oída o transcrita antes de entregar.",
              "- La ruta de los archivos y el commit."]
    return "\n".join(lines) + "\n"


def cuts(phrases, times, tail):
    """Las marcas del vídeo, {nombre: milisegundos}: cada una en la mitad de la pausa anterior a su frase."""
    marks = {}
    for i, (phrase, (start, _)) in enumerate(zip(phrases, times)):
        if phrase["mark"] is not None:
            marks[phrase["mark"]] = (times[i - 1][1] + start) // 2 if i else 0
    marks["libre"] = times[-1][1]
    marks["fin"] = -(-(marks["libre"] + tail) // 100) * 100  # hacia arriba a 0,1 s, sin coma flotante
    return marks


def check(language, phrases, times, duration, silences):
    """Los fallos y los avisos de la entrega de un idioma."""
    errors, warnings = [], []
    if len(times) != len(phrases):
        return [f"{language}: la tabla tiene {len(times)} filas y voz.json {len(phrases)} frases."], []
    for n, (start, end) in enumerate(times, 1):
        if end > duration + TOLERANCE:
            errors.append(f"{language}, frase {n}: va de {seconds(start)} a {seconds(end)} s y el audio dura "
                          f"{seconds(duration)} s.")
    if errors:
        return errors, []
    for n, (start, end) in enumerate(times, 1):
        quiet = sum(max(0, min(end, last) - max(start, first)) for first, last in silences)
        if min(end, duration) - start - quiet < AUDIBLE:
            errors.append(f"{language}, frase {n}: de {seconds(start)} a {seconds(end)} s no suena nada.")
    if errors:
        return errors, []
    # Dónde suena de verdad cada frase: el principio y el final del audio y, entre dos, el silencio que más cubre el
    # hueco declarado (o el más cercano a él); solo a igualdad, el más largo.
    starts = [next((last for first, last in silences if first <= SPLINTER), 0)]
    ends = []
    for n in range(1, len(times)):
        before, after = times[n - 1][1], times[n][0]
        between = [pause for pause in silences
                   if pause[1] > before - EDGE_ERROR and pause[0] < after + EDGE_ERROR
                   and pause[0] > 0 and pause[1] < duration]
        if not between:
            errors.append(f"{language}: entre las frases {n} y {n + 1} (de {seconds(before)} a {seconds(after)} s) "
                          "no hay silencio.")
            first, last = before, after
        else:
            # Lo que comparten con el hueco; negativo, lo que los separa de él.
            first, last = max(between, key=lambda pause: (min(pause[1], after) - max(pause[0], before),
                                                          pause[1] - pause[0]))
        ends.append(first)
        starts.append(last)
    ends.append(next((first for first, last in silences if last >= duration - SPLINTER), duration))
    for n, (declared, real) in enumerate(zip(times, zip(starts, ends)), 1):
        for name, said, heard in zip(("inicio", "fin"), declared, real):
            if abs(said - heard) > EDGE_ERROR:
                verb = "empieza" if name == "inicio" else "acaba"
                errors.append(f"{language}, frase {n}: el {name} declarado es {seconds(said)} s y el sonido {verb} en "
                              f"{seconds(heard)} s.")
    for n, (phrase, (start, end)) in enumerate(zip(phrases, times), 1):
        rate = words(phrase["text"][language]) * 1000 / (end - start)
        if not RATE[0] <= rate <= RATE[1]:
            warnings.append(f"{language}, frase {n} ({seconds(start)} a {seconds(end)} s): {rate:.1f} palabras por "
                            "segundo; ¿es esa frase?")
        if n < len(times) and abs(times[n][0] - end - phrase["pause"]) > PAUSE_ERROR:
            warnings.append(f"{language}, tras la frase {n} ({seconds(end)} s): pausa de {seconds(times[n][0] - end)} s "
                            f"y se pidió {seconds(phrase['pause'])} s.")
    return errors, warnings


def wave_levels(path):
    """El RMS de la voz, HZ valores por segundo desde el 0, con el máximo en 1."""
    source = "file:" + os.path.abspath(path)
    probe = run_tool("ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=sample_rate,channels",
                     "-of", "json", source)
    try:
        stream = json.loads(probe.stdout)["streams"][0]
        rate, channels = int(stream["sample_rate"]), int(stream["channels"])
    except (ValueError, KeyError, IndexError):
        raise Unreadable(f"no se sabe la frecuencia o los canales de {path}.") from None
    samples = array.array("h")
    with tempfile.TemporaryDirectory() as folder:
        raw = os.path.join(folder, "voz.pcm")
        # Sin remuestrear ni mezclar: los canales entran juntos en la misma ventana.
        run_tool("ffmpeg", "-hide_banner", "-nostdin", "-i", source, "-map", "0:a:0", "-c:a", "pcm_s16le",
                 "-f", "s16le", raw)
        with open(raw, "rb") as file:
            samples.frombytes(file.read())
    if sys.byteorder == "big":
        samples.byteswap()
    frames, levels = len(samples) // channels, []
    for i in range(math.ceil(frames * HZ / rate)):
        window = samples[i * rate // HZ * channels:(i + 1) * rate // HZ * channels]
        levels.append((sum(x * x for x in window) / len(window)) ** 0.5)
    top = max(levels, default=0)
    if not top:
        raise Failure(f"La voz {path} está en silencio.")
    return [round(level / top, 3) for level in levels]


def cuts_js(marks):
    """cuts.js, con `marks` como {idioma: {marca: milisegundos}}."""
    def table(of):
        return "{ " + ", ".join(f"{name}: {seconds(at)}" for name, at in of.items()) + " }"

    head = ("// Generado por scripts/voz.py desde los tiempos de la voz entregada, en segundos. Cada escena empieza en "
            "la mitad de\n// la pausa anterior a su frase; `libre` es el final de la voz; `fin`, el del vídeo.\n")
    if len(marks) == 1:
        return head + f"globalThis.CUTS = {table(next(iter(marks.values())))};\n"
    rows = "".join(f"  {language}: {table(of)},\n" for language, of in marks.items())
    return head + "globalThis.CUTS = {\n" + rows + "}[IDIOMA];\n"


def wave_js(levels):
    """onda.js, con `levels` como {idioma: [niveles]}."""
    head = f"// Generado por scripts/voz.py: nivel real (RMS) de toda la voz entregada, {HZ} valores por segundo.\n"
    if len(levels) == 1:
        return head + f"globalThis.NIVEL = {json.dumps(next(iter(levels.values())))};\n"
    return head + f"globalThis.NIVEL = {json.dumps(levels)}[IDIOMA];\n"


def delivery(folder, languages):
    """{idioma: (wav, tsv)} de la carpeta de la entrega."""
    try:
        names = sorted(name for name in os.listdir(folder) if not name.startswith("."))
    except OSError as error:
        raise Unreadable(f"no se puede leer la carpeta {folder}: {error}") from None
    for name in names:
        extra = re.fullmatch(r".*-([a-z]{2,3})\.tiempos\.tsv", name)
        if extra and extra[1] not in languages:
            raise Failure(f"La entrega trae {name}, de un idioma que no está en «voice».")
    found = {}
    for language in languages:
        files = []
        for ending in (f"-{language}.wav", f"-{language}.tiempos.tsv"):
            matches = [name for name in names
                       if name.endswith(ending) and os.path.isfile(os.path.join(folder, name))]
            if len(matches) != 1:
                what = ", ".join(matches) or "ninguno"
                raise Failure(f"En {folder} tiene que haber un solo «*{ending}» y hay: {what}.")
            files.append(os.path.join(folder, matches[0]))
        found[language] = tuple(files)
    return found


def check_outputs(outputs, inputs):
    """Ninguna salida es una entrada ni el mismo archivo que otra, aunque se llegue por un enlace."""
    real = {}
    for path in outputs:
        other = real.setdefault(os.path.realpath(path), path)
        if other != path:
            raise Failure(f"{other} y {path} son el mismo archivo: cada salida necesita el suyo.")
        if os.path.exists(path) and any(os.path.samefile(path, source) for source in inputs):
            raise Failure(f"La salida {path} es una de las entradas.")


def write_all(outputs, replace):
    """Escribe todos los {ruta: datos} o ninguno; sin `replace`, no pisa nada."""
    for path in outputs:
        if os.path.isdir(path):
            raise Failure(f"no se puede escribir {path}: es una carpeta.")
        if not replace and os.path.lexists(path):
            raise Failure(f"{path} ya existe: con --rehacer se escribe encima.")
    made, temporaries, staged, done, finished = [], [], {}, [], False

    def beside(path):
        handle, name = tempfile.mkstemp(dir=os.path.dirname(path) or ".", suffix=".voz.tmp")
        temporaries.append(name)
        os.close(handle)
        return name

    try:
        for path, data in outputs.items():
            parent = os.path.dirname(path) or "."
            if not os.path.isdir(parent):
                os.mkdir(parent)
                made.append(parent)
            staged[path] = beside(path)
            write(staged[path], data, True, ".voz.tmp")
        for path, temporary in staged.items():
            old = None
            if os.path.lexists(path):
                old = beside(path)
                os.replace(path, old)
            done.append((path, old))
            os.replace(temporary, path)
        finished = True
    except OSError as error:
        raise Failure(f"no se puede escribir la salida: {error}") from None
    finally:
        if not finished:
            for path, old in reversed(done):
                if old:
                    os.replace(old, path)
                elif os.path.lexists(path):
                    os.remove(path)
        for leftover in temporaries:
            if os.path.lexists(leftover):
                os.remove(leftover)
        if not finished:
            for folder in reversed(made):
                os.rmdir(folder)


def pieces_of(arguments_, languages):
    """{idioma: carpeta de la pieza}, en el orden de la orden."""
    pieces = {}
    for argument in arguments_:
        language, equals, piece = argument.partition("=")
        if not equals or not piece:
            raise Unreadable(f"«{argument}» no es <idioma>=<pieza>.")
        if language in pieces:
            raise Failure(f"El idioma «{language}» está dos veces en la orden.")
        if language not in languages:
            raise Failure(f"El idioma «{language}» no está en «voice».")
        if not os.path.isdir(piece):
            raise Unreadable(f"no existe la carpeta de la pieza {piece}.")
        if any(os.path.samefile(piece, other) for other in pieces.values()):
            raise Failure(f"Dos idiomas van a la misma pieza, {piece}: se pisaría voice.wav.")
        pieces[language] = piece
    missing = [language for language in languages if language not in pieces]
    if missing:
        raise Failure(f"Falta la pieza de: {', '.join(missing)}.")
    return pieces


def mount(path, folder, arguments_, replace):
    """Comprueba la entrega, escribe lo del vídeo y devuelve las líneas que se imprimen."""
    data = load(path)
    languages, phrases = list(data["voice"]), data["phrases"]
    pieces = pieces_of(arguments_, languages)
    files = delivery(folder, languages)
    errors, warnings, marks, levels, lengths = [], [], {}, {}, {}
    for language in languages:
        voice, table = files[language]
        try:
            times = parse_times(read(table))
            duration, silences = listen(voice)
        except Failure as error:
            errors.append(f"{language}: {error}")
            continue
        failed, told = check(language, phrases, times, duration, silences)
        errors += failed
        warnings += told
        if failed:
            continue
        marks[language], lengths[language] = cuts(phrases, times, data["tail"]), duration
        if duration > marks[language]["fin"]:
            enough = -(-(duration - marks[language]["libre"]) // 100) * 100
            errors.append(f"{language}: el audio dura {seconds(duration)} s y el vídeo acabaría en "
                          f"{seconds(marks[language]['fin'])} s: pon «tail» en {seconds(enough)} o más.")
    if errors:
        raise Failure("\n".join(errors))
    outputs = {}
    for language in languages:
        voice = files[language][0]
        levels[language] = wave_levels(voice)
        try:
            with open(voice, "rb") as file:
                outputs[os.path.join(pieces[language], "video", "voice.wav")] = file.read()
            # La entrega es una sola grabación: video.mjs comprueba que en el vídeo suena entera.
            outputs[os.path.join(pieces[language], "video", "voices.json")] = b'["voice.wav"]\n'
        except OSError as error:
            raise Unreadable(f"no se puede leer {voice}: {error}") from None
    first, beside = next(iter(pieces.values())), os.path.dirname(path)
    outputs[os.path.join(first, "video", "cuts.js")] = cuts_js(marks)
    outputs[os.path.join(first, "video", "onda.js")] = wave_js(levels)
    scripts = {language: os.path.join(beside, f"guion-{language}.txt") for language in languages}
    for language, script in scripts.items():
        outputs[script] = "".join(phrase["text"][language] + "\n" for phrase in phrases)
    check_outputs(outputs, [path, *(name for pair in files.values() for name in pair)])
    write_all(outputs, replace)
    lines = [f"{language}: la voz dura {seconds(lengths[language])} s y el vídeo acaba en {seconds(marks[language]['fin'])} s."
             for language in languages]
    lines += [f"- {warning}" for warning in warnings]
    lines.append("Subtítulos:")
    for language, piece in pieces.items():
        command = ["python3", "scripts/subtitulos.py", scripts[language], files[language][1],
                   os.path.join(piece, "video", "voice.wav"), os.path.join(piece, f"subtitulos-{language}.srt")]
        lines.append("  " + shlex.join(command + ["--rehacer"] * replace))
    return lines


def main(argv):
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors="replace")
    try:
        order, rest = (argv[1:2] or [""])[0], argv[2:]
        replace = "--rehacer" in rest
        paths = [arg for arg in rest if arg != "--rehacer"]
        unknown = any(arg.startswith("--") for arg in paths)
        if order == "pide" and len(rest) == 1 and not unknown:
            print(request(load(paths[0])), end="")
        elif order == "monta" and len(paths) >= 3 and not unknown:
            print("\n".join(mount(paths[0], paths[1], paths[2:], replace)))
        else:
            print(__doc__.strip(), file=sys.stderr)
            return 2
    except Unreadable as error:
        print(f"voz: {error}", file=sys.stderr)
        return 2
    except Failure as error:
        print(f"voz: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
