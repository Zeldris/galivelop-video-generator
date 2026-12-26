#!/usr/bin/env python3
"""Comprueba un Encargo de vídeo (docs/encargo.md): qué falta para hacerlo y qué recomendamos, para contestarlo por gvsd.

Quien pide es el cliente: solo cuenta como falta lo que nadie más puede saber. Lo que se sale de nuestras guías se recomienda y se hace.

    python3 scripts/encargo.py <encargo.json>

Sale en 0 si se puede empezar, aunque haya recomendaciones, 1 si falta algo y 2 si el archivo no se puede leer.
"""
import json
import re
import sys

# tipo: (segundos mínimos, máximos, tamaños, destinos). Lo mismo que docs/video-guide.md y TYPES.md: lo compara un test.
SHORT_NETS = {"mastodon", "discord", "linkedin"}
WIDE, SQUARE, TALL, FINE = "1920x1080", "1080x1080", "1080x1920", "2560x1440"
TYPES = {
    "tutorial": (300, 720, {WIDE, FINE}, {"youtube"}),
    "guide": (900, 1800, {WIDE, FINE}, {"youtube"}),
    "long-demo": (180, 360, {WIDE, FINE}, {"youtube", "portal"}),
    "devlog": (300, 600, {WIDE, FINE}, {"youtube"}),
    "news": (120, 240, {WIDE, FINE}, {"youtube", "discord"}),
    "channel": (35, 95, {WIDE}, {"youtube"}),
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
SIZE = re.compile(r"^[1-9]\d*x[1-9]\d*$")
SOURCE = re.compile(r"^[\w.-]+/[\w.-]+@[0-9a-f]{7,40}:\S+$")
KEYS = {"type", "destinations", "size", "seconds", "languages", "voice", "audience", "message", "scenes", "facts",
        "call_to_action", "approved_by_person", "never", "notes"}
SCENE_KEYS = {"shows", "says", "screen", "facts"}
FACT_KEYS = {"id", "claim", "source"}


def text(value):
    return isinstance(value, str) and bool(value.strip())


def check(order):
    """Lo que falta (sin ello no se puede hacer) y lo que se recomienda (se hace igual), como dos listas de frases."""
    if not isinstance(order, dict):
        return ["El encargo tiene que ser un objeto JSON."], []
    out, advice = [], []

    def unknown(thing, keys, where=""):
        advice.extend(f"{where}`{key}` no está en el formato; lo leemos como nota. ¿Era otro campo?"
                      for key in sorted(set(thing) - keys))

    unknown(order, KEYS)
    kind = order.get("type")
    known = TYPES.get(kind) if isinstance(kind, str) else None
    if not text(kind):
        out.append(f"Falta `type`: uno de {', '.join(TYPES)}, u otro con su nombre.")
    elif not known:
        advice.append(f"`{kind}` no es un tipo de la guía: lo diseñamos a medida. Los que hay: {', '.join(TYPES)}.")

    seconds = order.get("seconds")
    seconds_ok = type(seconds) in (int, float) and seconds > 0
    if not seconds_ok:
        out.append("Falta `seconds`: la duración, en segundos.")
    destinations = order.get("destinations")
    destinations_ok = isinstance(destinations, list) and destinations and all(map(text, destinations))
    if not destinations_ok:
        out.append("Falta `destinations`: dónde se va a publicar.")
    size = order.get("size")
    size_ok = isinstance(size, str) and SIZE.match(size)
    if "size" in order and not size_ok:
        out.append("`size` tiene que ser «ancho x alto», por ejemplo `1920x1080`.")
    if known:
        low, high, sizes, places = known
        if seconds_ok and not low <= seconds <= high:
            advice.append(f"`seconds`: {seconds} s; para `{kind}` recomendamos de {low} a {high}.")
        if size_ok and size not in sizes:
            advice.append(f"`size`: {size}; para `{kind}` recomendamos {' o '.join(sorted(sizes))}.")
        if destinations_ok:
            for place in destinations:
                if place in places:
                    continue
                if kind == "commercial":  # regla de la persona, no una medida nuestra
                    out.append(f"Un comercial va solo a galivelop.com: para «{place}» tiene que decirlo la persona.")
                else:
                    advice.append(f"`{kind}` para «{place}»: lo solemos hacer para {', '.join(sorted(places))}.")

    voice = order.get("voice")
    if not isinstance(voice, bool):
        out.append("Falta `voice`: true si lleva voz, false si no.")
    elif not voice and known and kind in NEEDS_VOICE:
        advice.append(f"`{kind}` sin voz: recomendamos que la lleve.")

    languages = order.get("languages")
    if not (isinstance(languages, list) and languages and all(map(text, languages))):
        out.append("Falta `languages`: es, en u otros.")
        languages = []
    for language in sorted(set(languages) - LANGUAGES):
        advice.append(f"«{language}»: solo hemos hecho vídeos en es y en; comprobaremos la voz y las letras.")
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
        unknown(fact, FACT_KEYS, f"Hecho {n}: ")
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
        unknown(scene, SCENE_KEYS, f"Escena {n}: ")
        if not text(scene.get("shows")):
            out.append(f"Escena {n}: falta `shows`, lo que se ve.")
        for key in ("says", "screen"):
            texts = scene.get(key)
            if texts is None:
                continue
            if not isinstance(texts, dict):
                out.append(f"Escena {n}: `{key}` va por idioma, por ejemplo {{\"es\": \"…\"}}.")
                continue
            advice.extend(f"Escena {n}: `{key}` trae «{language}», que no está en `languages`: no saldrá en el vídeo. ¿Lo añadimos?"
                          for language in sorted(set(texts) - set(languages)))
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
                advice.append(f"El guion en «{language}» son {count} palabras, unos {count / WORDS_PER_SECOND:.0f} s de voz, "
                              f"más que los {seconds} s pedidos: el vídeo durará lo que la voz.")
    if order.get("approved_by_person") is not True:
        out.append("Falta `approved_by_person`: la persona tiene que haber aprobado el guion.")
    return out, advice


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
    problems, advice = check(order)
    print("Falta, y solo nos lo podéis decir vosotros:" if problems else "encargo OK")
    for n, problem in enumerate(problems, 1):
        print(f"{n}. {problem}")
    if advice:
        print("\nRecomendamos, pero lo hacemos como lo pedís:")
        print("\n".join(f"- {line}" for line in advice))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
