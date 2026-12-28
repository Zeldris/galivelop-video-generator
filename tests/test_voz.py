"""La locución: la petición y el montaje de lo entregado.

Casos límite de voz.json: no existe o no es JSON; campo repetido, desconocido o que falta (arriba y en una frase); idioma
mal escrito; texto vacío, solo `|`, o sin un idioma; primera frase sin marca; marca repetida, nuestra o que no vale en
JavaScript; frase sin marca; pausa o cola negativas, booleanas, no finitas o que no son número.
De la petición: los `|` no salen; las pausas distintas, por número de frase; la estimación no cuenta la pausa final.
De los cortes: la mitad de una pausa; `fin` hacia arriba sin coma flotante, también cuando ya es exacto; los TSV reales.
De la orden: idioma que falta, que sobra, repetido o sin `=`; dos idiomas en una pieza; pieza o carpeta que no existe.
De la entrega: cero o dos WAV o TSV; un idioma de más; filas de más o de menos; TSV pisado; un tiempo fuera del audio;
una frase o todo el audio en silencio; inicio o fin lejos del sonido; dos frases sin silencio; sonido sin declarar al
final; pausa o ritmo raros (avisos).
De la revisión: una frase de menos de 0,25 s o con una pausa larga junto a un borde; audio más largo que el vídeo; pausa
de menos de 0,1 s; `|` en un extremo o doble; salida que es una entrada u otra salida por un enlace; `--rehacer` en la
orden de subtítulos; temporal que sobra si no se puede apartar lo viejo; sustituto suelto en un texto.
De la salida: no pisa nada sin `--rehacer` y no escribe a medias; un fallo al escribir deja todo como estaba; la voz,
byte a byte; un idioma, sin `IDIOMA`; WAV estéreo, de 44,1 kHz y de 24 bits; el motor acepta cuts.js.
"""

import array
import contextlib
import functools
import io
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "tests")]
import media_tools  # noqa: E402
import voz  # noqa: E402

MISSING = next((f"no hay {tool}" for tool in ("ffmpeg", "ffprobe") if not shutil.which(tool)), "")
EXAMPLE = ROOT / "docs" / "examples" / "voz.json"
TIMES = [(0, 2000), (3200, 5200), (6400, 8000)]


def sample():
    return {"title": "Prueba", "voice": {"es": "lectora-es", "en": "reader"}, "tone": "tranquilo", "pause": 1.2,
            "tail": 8, "phrases": [{"mark": "uno", "es": "Hoy regamos las macetas | del patio.",
                                    "en": "Today we watered the plants."},
                                   {"es": "Luego barrimos las hojas secas.", "en": "Then we swept the dry leaves."},
                                   {"mark": "tres", "es": "Y ya está hecho.", "en": "And now it's done."}]}


def table(times):
    return "frase\tinicio_s\tfin_s\n" + "".join(f"{n}\t{a / 1000}\t{b / 1000}\n" for n, (a, b) in enumerate(times, 1))


def make_wav(path, sounds, total=8000, rate=24000, channels=1, width=2):
    """Un tono de 440 Hz en cada tramo (ms) de `sounds`, y silencio en lo demás."""
    Path(path).write_bytes(wav_bytes(tuple(sounds), total, rate, channels, width))


@functools.cache  # cada audio sintético se hace una vez para todas las pruebas
def wav_bytes(sounds, total, rate, channels, width):
    frames = bytearray()
    for i in range(total * rate // 1000):
        ms = i * 1000 / rate
        level = 0.3 * math.sin(2 * math.pi * 440 * i / rate) if any(a <= ms < b for a, b in sounds) else 0
        sample_ = round(level * (2 ** (8 * width - 1) - 1)).to_bytes(width, "little", signed=True)
        frames += sample_ * channels
    data = io.BytesIO()
    with wave.open(data, "wb") as file:
        file.setparams((channels, width, rate, 0, "NONE", ""))
        file.writeframes(bytes(frames))
    return data.getvalue()


class Folder(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)
        self.json = self.folder / "voz.json"
        self.save(sample())

    def save(self, data):
        self.json.write_text(json.dumps(data), encoding="utf-8")

    def run_main(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
                mock.patch.object(out, "reconfigure", create=True), mock.patch.object(err, "reconfigure", create=True):
            code = voz.main(["voz.py", *map(str, args)])
        return code, out.getvalue(), err.getvalue()


class Request(Folder):
    def test_the_example_becomes_a_request_without_ffmpeg(self):
        with mock.patch.object(voz, "run_tool", side_effect=AssertionError), \
                mock.patch.object(voz, "listen", side_effect=AssertionError):
            code, out, err = self.run_main("pide", EXAMPLE)
        self.assertEqual((code, err), (0, ""))
        for expected in ("# Locución: Cómo regamos el huerto de prueba", "- es: `lectora-es`", "- Tono: tranquilo",
                         "2. Los regamos cada mañana antes de que apriete el sol.",
                         "2. We water them every morning before the sun gets strong.", "Entre frases, 1.2 s",
                         "Tras la frase 1: 1 s.", "`como-regamos-el-huerto-de-en.wav`",
                         "`como-regamos-el-huerto-de-es.tiempos.tsv`", "`frase`, `inicio_s`, `fin_s`",
                         "modelo exacto y la receta", "oída o transcrita", "commit"):
            self.assertIn(expected, out)
        self.assertNotIn("|", out)
        self.assertNotIn("Tras la frase 2", out)

    def test_the_estimate_is_words_plus_the_pauses_between_phrases(self):
        data = sample()
        data["phrases"] = [{"mark": "a", "pause": 3, "es": "uno — " * 23, "en": "one"},
                           {"pause": 60, "es": "dos " * 23, "en": "two"}]
        self.save(data)
        out = self.run_main("pide", self.json)[1]
        self.assertIn("- es: unos 23 s", out)  # 46 palabras a 2,3 son 20 s, más 3; la última pausa no cuenta

    def test_a_bad_voz_json_says_what_is_wrong(self):
        def phrase(n, **changes):
            return lambda data: data["phrases"][n].update(changes)

        cases = [
            (lambda d: d.update(tono="x"), "campo desconocido «tono» en la raíz"),
            (lambda d: d.pop("tail"), "falta «tail»"),
            (phrase(1, fr="salut"), "campo desconocido «fr» en la frase 2"),
            (lambda d: d["phrases"][1].pop("en"), "falta «en» en la frase 2"),
            (phrase(0, es=" | "), "«es» de la frase 1"),
            (lambda d: d.update(voice={}), "«voice»"),
            (lambda d: d.update(voice={"Español": "x"}), "no es un idioma"),
            (lambda d: d.update(phrases=[]), "una frase o más"),
            (lambda d: d["phrases"][0].pop("mark"), "primera frase lleva siempre «mark»"),
            (phrase(2, mark="uno"), "«uno» de la frase 3 está repetida"),
            (phrase(2, mark="fin"), "es nuestra"),
            (phrase(2, mark="libre"), "es nuestra"),
            (phrase(2, mark="dos-b"), "no sirve como nombre de JavaScript"),
            (phrase(2, mark="__proto__"), "no sirve como nombre"),
            (phrase(2, mark=None), "no sirve como nombre"),
            (phrase(1, pause=-1), "«pause» de la frase 2 son segundos"),
            (lambda d: d.update(pause=True), "«pause» son segundos"),
            (lambda d: d.update(tail="8"), "«tail» son segundos"),
            (lambda d: d.update(tail=float("inf")), "«tail» son segundos"),
        ]
        for change, expected in cases:
            data = sample()
            change(data)
            self.save(data)
            with self.subTest(expected):
                code, out, err = self.run_main("pide", self.json)
                self.assertEqual((code, out), (1, ""))
                self.assertIn(expected, err)

    def test_what_would_fail_later_is_refused_at_once(self):
        def phrase(n, **changes):
            return lambda data: data["phrases"][n].update(changes)

        cases = [
            (phrase(0, pause=0.09), "tras la frase 1 se piden 0.09 s"),
            (lambda d: d.update(pause=0), "tras la frase 1 se piden 0 s"),
            (phrase(0, es="| Hola."), "«es» de la frase 1 tiene un `|` sin texto"),
            (phrase(1, en="Bye. |"), "«en» de la frase 2 tiene un `|` sin texto"),
            (phrase(2, es="Uno || dos"), "«es» de la frase 3 tiene un `|` sin texto"),
            (phrase(1, es="Hola \ud800"), "«es» de la frase 2 lleva un sustituto suelto"),
            (lambda d: d.update(title="\udfff"), "«title» lleva un sustituto suelto"),
        ]
        for change, expected in cases:
            data = sample()
            change(data)
            self.save(data)
            with self.subTest(expected):
                code, out, err = self.run_main("pide", self.json)
                self.assertEqual((code, out), (1, ""))
                self.assertIn(expected, err)

    def test_the_pause_after_the_last_phrase_does_not_count(self):
        data = sample()
        data["phrases"][2]["pause"] = 0
        data["phrases"][0]["pause"] = 0.1
        self.save(data)
        self.assertEqual(self.run_main("pide", self.json)[0], 0)

    def test_repeated_and_unreadable(self):
        self.json.write_text('{"title": "a", "title": "b"}', encoding="utf-8")
        code, _, err = self.run_main("pide", self.json)
        self.assertEqual(code, 1)
        self.assertIn("«title» está repetido", err)
        self.json.write_text("{", encoding="utf-8")
        for path, expected in ((self.json, "no es JSON"), (self.folder / "no.json", "no se puede leer")):
            code, _, err = self.run_main("pide", path)
            self.assertEqual(code, 2)
            self.assertIn(expected, err)

    def test_arguments_it_does_not_understand(self):
        for args in ((), ("pide",), ("pide", "a", "--x"), ("monta", "a", "b"), ("otra", "a")):
            with self.subTest(args):
                code, _, err = self.run_main(*args)
                self.assertEqual(code, 2)
                self.assertIn("voz.py monta", err)


class CutsFromTimes(unittest.TestCase):
    ES = [(0, 4220), (5220, 11040), (12240, 20440), (21640, 27640), (28840, 33910), (35110, 41080), (42280, 51160),
          (52360, 58920), (60120, 68140)]
    EN = [(0, 4840), (5840, 11130), (12330, 20240), (21440, 27290), (28490, 35130), (36330, 42930), (44130, 52180),
          (53380, 59580), (60780, 69050)]
    MARKS = "pitido escuchada consola tarkor intentos modelos persona programa marca".split()

    def marks(self, times, names, tail=8000):
        return voz.cuts([{"mark": name} for name in names], times, tail)

    def test_the_presentation_gives_the_numbers_made_by_hand(self):
        js = voz.cuts_js({"es": self.marks(self.ES, self.MARKS), "en": self.marks(self.EN, self.MARKS)})
        self.assertIn("  es: { pitido: 0, escuchada: 4.72, consola: 11.64, tarkor: 21.04, intentos: 28.24, "
                      "modelos: 34.51, persona: 41.68, programa: 51.76, marca: 59.52, libre: 68.14, fin: 76.2 },\n"
                      "  en: { pitido: 0, escuchada: 5.34, consola: 11.73, tarkor: 20.84, intentos: 27.89, "
                      "modelos: 35.73, persona: 43.53, programa: 52.78, marca: 60.18, libre: 69.05, fin: 77.1 },\n"
                      "}[IDIOMA];\n", js)

    def test_a_phrase_without_mark_stays_in_the_scene(self):
        self.assertEqual(self.marks(TIMES, ["a", None, "c"]), {"a": 0, "c": 5800, "libre": 8000, "fin": 16000})

    def test_the_end_rounds_up_to_a_tenth_and_not_past_an_exact_one(self):
        for libre, tail, fin in ((68140, 8000, 76200), (100, 200, 300), (8001, 8000, 16100), (1100, 2200, 3300)):
            with self.subTest(libre=libre, tail=tail):
                self.assertEqual(self.marks([(0, libre)], ["a"], tail)["fin"], fin)

    def test_one_language_needs_no_selector(self):
        js = voz.cuts_js({"es": {"a": 0, "libre": 5, "fin": 100}})
        self.assertIn("globalThis.CUTS = { a: 0, libre: 0.005, fin: 0.1 };\n", js)
        self.assertNotIn("IDIOMA", js + voz.wave_js({"es": [1.0]}))


@media_tools.requires(MISSING)
class Mount(Folder):
    def setUp(self):
        super().setUp()
        self.delivery = self.folder / "entrega"
        self.pieces = {language: self.folder / f"pieza-{language}" for language in ("es", "en")}
        for path in (self.delivery, *self.pieces.values()):
            path.mkdir()
        for language in ("es", "en"):
            self.deliver(language)

    def deliver(self, language, sounds=TIMES, times=TIMES, **audio):
        make_wav(self.delivery / f"x-{language}.wav", sounds, **audio)
        (self.delivery / f"x-{language}.tiempos.tsv").write_text(table(times), encoding="utf-8")

    def mount(self, *extra, pieces=None):
        pieces = pieces or [f"{language}={path}" for language, path in self.pieces.items()]
        return self.run_main("monta", self.json, self.delivery, *pieces, *extra)

    def written(self):
        found = [*self.folder.glob("guion-*"), *self.folder.glob("pieza-*/**/*"), *self.folder.glob("**/*.tmp")]
        return sorted(str(path.relative_to(self.folder)) for path in found)

    def fails(self, code, expected, *extra, **options):
        got, out, err = self.mount(*extra, **options)
        self.assertEqual((got, out), (code, ""), err)
        self.assertIn(expected, err)
        self.assertEqual(self.written(), [])

    def test_it_writes_everything(self):
        code, out, err = self.mount()
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(self.written(), ["guion-en.txt", "guion-es.txt", "pieza-en/video", "pieza-en/video/voice.wav",
                                          "pieza-en/video/voices.json", "pieza-es/video", "pieza-es/video/cuts.js",
                                          "pieza-es/video/onda.js", "pieza-es/video/voice.wav", "pieza-es/video/voices.json"])
        for language, piece in self.pieces.items():
            self.assertEqual((piece / "video" / "voice.wav").read_bytes(),
                             (self.delivery / f"x-{language}.wav").read_bytes())
        self.assertEqual((self.folder / "guion-es.txt").read_text(encoding="utf-8").splitlines()[0],
                         "Hoy regamos las macetas | del patio.")
        cuts = (self.pieces["es"] / "video" / "cuts.js").read_text()
        self.assertIn("es: { uno: 0, tres: 5.8, libre: 8, fin: 16 },", cuts)
        wave_js = (self.pieces["es"] / "video" / "onda.js").read_text()
        levels = json.loads(wave_js.split("NIVEL = ")[1].split("[IDIOMA]")[0])
        self.assertEqual((list(levels), len(levels["es"]), max(levels["es"])), (["es", "en"], 200, 1.0))
        self.assertEqual(levels["es"][60], 0.0)  # 2,4 s: en la pausa
        self.assertIn("es: la voz dura 8 s y el vídeo acaba en 16 s.", out)
        self.assertIn("scripts/subtitulos.py", out)
        self.assertNotIn("\n- ", out)

    def test_the_wave_is_the_rms_of_the_samples(self):
        path = self.folder / "v.wav"
        with wave.open(str(path), "wb") as file:
            file.setparams((1, 2, 100, 0, "NONE", ""))
            file.writeframes(array.array("h", [100] * 4 + [-50] * 4 + [30, 40]).tobytes())
        self.assertEqual(voz.wave_levels(str(path)), [1.0, 0.5, 0.354])

    def test_stereo_other_rates_and_depths_give_the_same_wave(self):
        path = self.folder / "v.wav"
        make_wav(path, [(0, 1000)], total=2000)
        expected = voz.wave_levels(str(path))
        for audio in ({"channels": 2}, {"rate": 44100}, {"width": 3}, {"rate": 22050, "channels": 2}):
            with self.subTest(**audio):
                make_wav(path, [(0, 1000)], total=2000, **audio)
                levels = voz.wave_levels(str(path))
                self.assertEqual(len(levels), 50)
                for got, want in zip(levels, expected):
                    self.assertAlmostEqual(got, want, delta=0.02)

    def test_one_language(self):
        data = sample()
        del data["voice"]["en"]
        for phrase in data["phrases"]:
            del phrase["en"]
        self.save(data)
        for path in self.delivery.glob("x-en*"):
            path.unlink()
        code, _, err = self.mount(pieces=[f"es={self.pieces['es']}"])
        self.assertEqual(code, 0, err)
        for name in ("cuts.js", "onda.js"):
            self.assertNotIn("IDIOMA", (self.pieces["es"] / "video" / name).read_text())

    def test_the_order_needs_each_language_once_in_its_own_piece(self):
        es, en = (f"{language}={path}" for language, path in self.pieces.items())
        for pieces, code, expected in (([es], 1, "Falta la pieza de: en"), ([es, en, f"fr={self.folder}"], 1, "«fr» no está"),
                                       ([es, es], 1, "dos veces"), ([es, f"en={self.pieces['es']}"], 1, "misma pieza"),
                                       ([es, str(self.pieces["en"])], 2, "no es <idioma>=<pieza>"),
                                       ([es, f"en={self.folder / 'no'}"], 2, "no existe la carpeta de la pieza")):
            with self.subTest(expected):
                self.fails(code, expected, pieces=pieces)

    def test_the_delivery_has_one_file_of_each(self):
        wav = self.delivery / "x-es.wav"
        shutil.copy(wav, self.delivery / "y-es.wav")
        self.fails(1, "y hay: x-es.wav, y-es.wav")
        (self.delivery / "y-es.wav").unlink()
        (self.delivery / "x-es.tiempos.tsv").rename(self.delivery / "otro.tsv")
        self.fails(1, "«*-es.tiempos.tsv» y hay: ninguno")
        (self.delivery / "otro.tsv").rename(self.delivery / "x-es.tiempos.tsv")
        (self.delivery / "x-fr.tiempos.tsv").write_text("x")
        self.fails(1, "x-fr.tiempos.tsv, de un idioma que no está")
        shutil.rmtree(self.delivery)
        self.fails(2, "no se puede leer la carpeta")

    def test_what_the_delivery_gets_wrong(self):
        def times(*rows):
            return {"times": list(rows)}

        cases = [
            (times(*TIMES[:2]), "la tabla tiene 2 filas y voz.json 3 frases"),
            (times((0, 2000), (1500, 5200), TIMES[2]), "es: TSV: la frase 2 se pisa"),
            (times(*TIMES[:2], (6400, 8500)), "frase 3: va de 6.4 a 8.5 s y el audio dura 8 s"),
            (times((0, 2000), (2200, 2900), TIMES[2]), "frase 2: de 2.2 a 2.9 s no suena nada"),
            (times((0, 2000), (3600, 5200), TIMES[2]), "frase 2: el inicio declarado es 3.6 s y el sonido empieza en 3.2 s"),
            (times((0, 1600), *TIMES[1:]), "frase 1: el fin declarado es 1.6 s y el sonido acaba en 2 s"),
            ({"sounds": [(0, 5200), TIMES[2]]}, "entre las frases 1 y 2 (de 2 a 3.2 s) no hay silencio"),
            ({"total": 10000, "sounds": [*TIMES, (9000, 9500)]}, "frase 3: el fin declarado es 8 s"),
            ({"sounds": []}, "está en silencio"),
        ]
        for changes, expected in cases:
            with self.subTest(expected):
                self.deliver("es", **changes)
                self.fails(1, expected)

    def test_odd_pauses_and_rhythm_are_told_and_it_goes_on(self):
        data = sample()
        data["phrases"][0]["pause"] = 0.5
        data["phrases"][2]["es"] = "Ya."
        self.save(data)
        code, out, err = self.mount()
        self.assertEqual((code, err), (0, ""))
        self.assertIn("- es, tras la frase 1 (2 s): pausa de 1.2 s y se pidió 0.5 s.", out)
        self.assertIn("- es, frase 3 (6.4 a 8 s): 0.6 palabras por segundo", out)
        self.assertNotIn("tras la frase 2", out)

    def test_nothing_is_overwritten_without_rehacer(self):
        guion = self.folder / "guion-en.txt"
        guion.write_text("mío")
        code, _, err = self.mount()
        self.assertEqual(code, 1)
        self.assertIn("guion-en.txt ya existe", err)
        self.assertEqual((self.written(), guion.read_text()), (["guion-en.txt"], "mío"))
        self.assertEqual(self.mount("--rehacer")[0], 0)
        self.assertNotEqual(guion.read_text(), "mío")

    def test_a_failed_write_leaves_everything_as_it_was(self):
        guion = self.folder / "guion-es.txt"
        guion.write_text("mío")
        real, calls = os.replace, []

        def replace(source, target):
            if str(target).endswith("guion-en.txt") and str(source).endswith(".tmp"):
                raise OSError("disco lleno")
            calls.append(target)
            real(source, target)

        with mock.patch.object(voz.os, "replace", replace):
            code, _, err = self.mount("--rehacer")
        self.assertEqual(code, 1)
        self.assertIn("disco lleno", err)
        self.assertTrue(calls)
        self.assertEqual((self.written(), guion.read_text()), (["guion-es.txt"], "mío"))

    def test_a_short_phrase_or_a_long_pause_inside_one_are_not_taken_for_the_gap(self):
        cases = {
            "frase de 0,22 s antes de una pausa larga": ([(0, 1500), (2500, 2720), (4220, 6000)],) * 2,
            "pausa interna larga junto al borde": ([(0, 1500), (1700, 1900), (2600, 4000), (4400, 6000)],
                                                   [(0, 1500), (1700, 4000), (4400, 6000)]),
        }
        for name, (sounds, times) in cases.items():
            with self.subTest(name):
                for language in ("es", "en"):
                    self.deliver(language, sounds=sounds, times=times)
                code, _, err = self.mount("--rehacer")
                self.assertEqual((code, err), (0, ""))

    def test_audio_longer_than_the_video_is_refused_with_the_tail_it_needs(self):
        data = sample()
        data["tail"] = 0
        self.save(data)
        self.deliver("es", sounds=[(0, 1000), (2000, 3000), (3500, 4000)],
                     times=[(0, 1000), (2000, 3000), (3500, 4000)], total=5500)
        self.fails(1, "es: el audio dura 5.5 s y el vídeo acabaría en 4 s: pon «tail» en 1.5 o más")

    def test_an_output_is_never_an_input(self):
        for name, source in (("guion-es.txt", self.json), ("guion-en.txt", self.delivery / "x-en.tiempos.tsv")):
            with self.subTest(source.name):
                link = self.folder / name
                link.symlink_to(source)
                before = source.read_bytes()
                code, _, err = self.mount("--rehacer")
                self.assertEqual(code, 1, err)
                self.assertIn(f"{link} es una de las entradas", err)
                self.assertEqual((link.is_symlink(), source.read_bytes()), (True, before))
                link.unlink()

    def test_two_outputs_are_never_the_same_file(self):
        (self.pieces["es"] / "video").mkdir()
        (self.pieces["en"] / "video").symlink_to(self.pieces["es"] / "video")
        code, _, err = self.mount()
        self.assertEqual(code, 1, err)
        self.assertIn("son el mismo archivo", err)
        self.assertEqual(list((self.pieces["es"] / "video").iterdir()), [])

    def test_the_subtitles_order_redoes_when_this_one_did(self):
        def orders(out):
            return [line for line in out.splitlines() if "subtitulos.py" in line]

        first = orders(self.mount()[1])
        again = orders(self.mount("--rehacer")[1])
        self.assertEqual(([line.endswith(" --rehacer") for line in first], again),
                         ([False, False], [f"{line} --rehacer" for line in first]))

    def test_no_temporary_is_left_if_the_old_file_cannot_be_set_aside(self):
        guion = self.folder / "guion-es.txt"
        guion.write_text("mío")
        real = os.replace

        def replace(source, target):
            if str(source) == str(guion):
                raise OSError("no se deja")
            real(source, target)

        with mock.patch.object(voz.os, "replace", replace):
            code, _, err = self.mount("--rehacer")
        self.assertEqual(code, 1)
        self.assertIn("no se deja", err)
        self.assertEqual((self.written(), guion.read_text()), (["guion-es.txt"], "mío"))

    @media_tools.requires("" if shutil.which("node") else "no hay node")
    def test_the_engine_takes_the_cuts(self):
        self.assertEqual(self.mount()[0], 0)
        engine = ROOT / ".claude/skills/gw-media-video/scripts/sound.mjs"
        script = ("const [engine, cuts] = process.argv.slice(1); globalThis.IDIOMA = 'en';"
                  "(0, eval)(require('fs').readFileSync(cuts, 'utf8'));"
                  "import(engine).then(({parseSound}) => console.log(JSON.stringify("
                  "parseSound('{\"silences\": [{\"from\": \"uno\", \"to\": \"tres\"}]}', CUTS, CUTS.fin))));")
        done = subprocess.run(["node", "-e", script, engine.as_uri(), str(self.pieces["es"] / "video" / "cuts.js")],
                              capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("5.8", done.stdout)
        self.assertNotIn("is not a mark", done.stdout)


if __name__ == "__main__":
    unittest.main()
