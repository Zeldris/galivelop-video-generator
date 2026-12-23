#!/usr/bin/env python3
"""Comprueba un Encargo de vídeo (docs/encargo.md) y dice, en una lista que se puede contestar por gvsd, qué falta.

    python3 scripts/encargo.py <encargo.json>

Sale en 0 si se puede empezar, 1 si falta algo y 2 si el archivo no se puede leer.
"""
import json
import re
import sys

# tipo: (segundos mínimos, máximos, tamaños, destinos). Lo mismo que docs/video-guide.md y TYPES.md: lo compara un test.
SHORT_NETS = {"mastodon", "discord", "linkedin"}
WIDE, SQUARE, TALL = "1920x1080", "1080x1080", "1080x1920"
TYPES = {
    "tutorial": (300, 720, {WIDE}, {"youtube"}),
    "guide": (900, 1800, {WIDE}, {"youtube"}),
    "long-demo": (180, 360, {WIDE}, {"youtube", "portal"}),
    "devlog": (300, 600, {WIDE}, {"youtube"}),
    "news": (120, 240, {WIDE}, {"youtube", "discord"}),
    "channel": (35, 45, {WIDE}, {"youtube"}),
    "short": (20, 45, {TALL}, {"youtube"}),
    "presentation": (30, 45, {WIDE, SQUARE}, {"web", "portal", "readme"}),
    "workshop": (20, 30, {WIDE, SQUARE}, SHORT_NETS | {"portal"}),
    "release": (15, 20, {WIDE, SQUARE}, SHORT_NETS),
    "demo": (20, 40, {WIDE, SQUARE}, SHORT_NETS | {"web", "portal"}),
    "figure": (10, 15, {WIDE, SQUARE}, SHORT_NETS),
    "commercial": (15, 25, {WIDE}, {"galivelop.com"}),
    "brand": (10, 20, {WIDE, SQUARE}, SHORT_NETS | {"web"}),
    "internal": (30, 90, {WIDE}, {"internal"}),
}
NEEDS_VOICE = {"tutorial", "guide", "long-demo", "devlog", "news", "commercial"}
LANGUAGES = {"es", "en"}
WORDS_PER_SECOND = 2.3
SOURCE = re.compile(r"^[\w.-]+/[\w.-]+@[0-9a-f]{7,40}:\S+$")
KEYS = {"type", "destinations", "size", "seconds", "languages", "voice", "audience", "message", "scenes", "facts",
        "call_to_action", "approved_by_person", "never", "notes"}


def text(value):
    return isinstance(value, str) and bool(value.strip())


def check(order):
    """Los problemas del Encargo, como frases; lista vacía si se puede empezar."""
    if not isinstance(order, dict):
        return ["El encargo tiene que ser un objeto JSON."]
    out = [f"`{key}` no existe en el formato: ¿está mal escrito?" for key in sorted(set(order) - KEYS)]
    kind = order.get("type")
    known = TYPES.get(kind) if isinstance(kind, str) else None
    if not known:
        out.append(f"`type` tiene que ser uno de: {', '.join(TYPES)}.")

    seconds = order.get("seconds")
    seconds_ok = type(seconds) in (int, float) and seconds > 0
    if not seconds_ok:
        out.append("Falta `seconds`: la duración, en segundos.")
    destinations = order.get("destinations")
    destinations_ok = isinstance(destinations, list) and destinations and all(map(text, destinations))
    if not destinations_ok:
        out.append("Falta `destinations`: dónde se va a publicar.")
    if known:
        low, high, sizes, places = known
        if seconds_ok and not low <= seconds <= high:
            out.append(f"`seconds`: {seconds} s no encaja en `{kind}`, que va de {low} a {high}.")
        if "size" in order and order["size"] not in list(sizes):
            out.append(f"`size` para `{kind}`: {' o '.join(sorted(sizes))}.")
        if destinations_ok:
            for place in destinations:
                if place not in places:
                    out.append(f"`{kind}` no va a «{place}»; puede ir a: {', '.join(sorted(places))}.")

    voice = order.get("voice")
    if not isinstance(voice, bool):
        out.append("Falta `voice`: true si lleva voz, false si no.")
    elif not voice and known and kind in NEEDS_VOICE:
        out.append(f"`{kind}` lleva voz: `voice` tiene que ser true.")

    languages = order.get("languages")
    if not (isinstance(languages, list) and languages and all(isinstance(x, str) and x in LANGUAGES for x in languages)):
        out.append("Falta `languages`: es, en o los dos.")
        languages = []
    for key, what in (("audience", "a quién habla"), ("message", "la idea que tiene que quedar"),
                      ("call_to_action", "qué se pide al final, o «nada»")):
        if not text(order.get(key)):
            out.append(f"Falta `{key}`: {what}.")

    facts = order.get("facts")
    ids = set()
    if not isinstance(facts, list):
        out.append("Falta `facts`: los hechos que se afirman, con su fuente (lista vacía si no se afirma ninguno).")
        facts = []
    for n, fact in enumerate(facts, 1):
        fact = fact if isinstance(fact, dict) else {}
        if not (text(fact.get("id")) and text(fact.get("claim"))):
            out.append(f"Hecho {n}: faltan `id` o `claim`.")
        elif fact["id"] in ids:
            out.append(f"Hecho {n}: el id «{fact['id']}» está repetido.")
        else:
            ids.add(fact["id"])
        if not (isinstance(fact.get("source"), str) and SOURCE.match(fact["source"])):
            out.append(f"Hecho {n}: `source` tiene que ser «dueño/repo@commit:ruta».")

    scenes = order.get("scenes")
    if not (isinstance(scenes, list) and scenes):
        out.append("Falta `scenes`: el guion, escena por escena.")
        scenes = []
    words = dict.fromkeys(languages, 0)
    for n, scene in enumerate(scenes, 1):
        scene = scene if isinstance(scene, dict) else {}
        if not text(scene.get("shows")):
            out.append(f"Escena {n}: falta `shows`, lo que se ve.")
        for key in ("says", "screen"):
            texts = scene.get(key)
            if texts is None:
                continue
            if not isinstance(texts, dict):
                out.append(f"Escena {n}: `{key}` va por idioma, por ejemplo {{\"es\": \"…\"}}.")
                continue
            for language in languages:
                if not text(texts.get(language)):
                    out.append(f"Escena {n}: falta `{key}` en «{language}».")
                elif key == "says":
                    words[language] += len(texts[language].split())
        if voice is False and scene.get("says"):
            out.append(f"Escena {n}: tiene `says`, pero el vídeo va sin voz.")
        used = scene.get("facts", [])
        for fact in used if isinstance(used, list) else [used]:
            if fact not in list(ids):
                out.append(f"Escena {n}: usa el hecho «{fact}», que no está en `facts`.")
    if voice is True and scenes and seconds_ok:
        for language, count in words.items():
            if not count:
                out.append(f"El vídeo lleva voz y ninguna escena tiene `says` en «{language}».")
            elif count / WORDS_PER_SECOND > seconds:
                out.append(f"El guion en «{language}» no cabe: {count} palabras son unos "
                           f"{count / WORDS_PER_SECOND:.0f} s de voz, y el vídeo dura {seconds}.")
    if order.get("approved_by_person") is not True:
        out.append("Falta `approved_by_person`: la persona tiene que haber aprobado el guion.")
    return out


def main(argv):
    if len(argv) != 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as file:
            order = json.load(file)
    except (OSError, ValueError) as error:
        print(f"encargo: no se puede leer {argv[1]}: {error}", file=sys.stderr)
        return 2
    problems = check(order)
    if not problems:
        print("encargo OK")
        return 0
    print("Antes de empezar falta:\n")
    print("\n".join(f"{n}. {problem}" for n, problem in enumerate(problems, 1)))
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
