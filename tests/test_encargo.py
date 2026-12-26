import copy
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import encargo  # noqa: E402

EXAMPLE = json.loads((ROOT / "docs/examples/encargo.json").read_text(encoding="utf-8"))
GUIDE_NAMES = {"Tutorial": "tutorial", "Guía completa": "guide", "Demo larga": "long-demo", "Devlog": "devlog",
               "Novedades": "news", "Presentación del canal": "channel", "Short": "short", "Comercial": "commercial"}


def cells(line):
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


class Encargo(unittest.TestCase):
    def problems(self, **changes):
        order = copy.deepcopy(EXAMPLE)
        for key, value in changes.items():
            if value is None:
                order.pop(key, None)
            else:
                order[key] = value
        return encargo.check(order)

    def only(self, expected, **changes):
        """Falta una sola cosa, y es esa."""
        found, _ = self.problems(**changes)
        self.assertEqual(len(found), 1, found)
        self.assertIn(expected, found[0])

    def advises(self, expected, **changes):
        """No falta nada: se hace como se pide y solo se recomienda eso."""
        found, advice = self.problems(**changes)
        self.assertEqual(found, [])
        self.assertEqual(len(advice), 1, advice)
        self.assertIn(expected, advice[0])

    def test_example_passes(self):
        self.assertEqual(encargo.check(EXAMPLE), ([], []))

    def test_each_missing_field_is_named(self):
        for key in ("type", "seconds", "destinations", "voice", "languages", "audience", "message", "call_to_action",
                    "scenes", "approved_by_person"):
            with self.subTest(key):
                self.only(f"`{key}`", **{key: None})

    def test_our_guides_advise_and_never_reject(self):
        self.advises("para `demo` recomendamos de 20 a 40", seconds=90)
        self.advises("`demo` para «youtube»", destinations=["youtube"])
        self.advises("para `demo` recomendamos 1080x1080 o 1920x1080", size="1080x1920")
        self.advises("recomendamos que la lleve", type="commercial", seconds=20, destinations=["galivelop.com"])
        self.advises("lo diseñamos a medida", type="tráiler")
        self.advises("«gl»", languages=["gl"], scenes=[{"shows": "x"}])

    def test_the_rule_of_the_person_about_commercials_stays(self):
        self.only("tiene que decirlo la persona", type="commercial", voice=True, seconds=20, destinations=["discord"],
                  scenes=[{"shows": "x", "says": {"es": "hola"}}])

    def test_sizes(self):
        self.only("`size`", size="grande")
        self.assertEqual(self.problems(type="tutorial", voice=True, seconds=400, size="2560x1440", destinations=["youtube"],
                                       scenes=[{"shows": "x", "says": {"es": "hola"}}]), ([], []))

    def test_nothing_of_the_request_is_lost(self):
        self.advises("`publico` no está en el formato", publico="todos")
        self.advises("Escena 1: `dice` no está en el formato", scenes=[{"shows": "x", "dice": {"es": "hola"}}])
        self.advises("Hecho 1: `nota` no está en el formato", facts=[{**EXAMPLE["facts"][0], "nota": "x"}])
        self.advises("Escena 1: `screen` trae «en», que no está en `languages`",
                     scenes=[{"shows": "x", "screen": {"es": "a", "en": "b"}}])
        self.advises("Escena 1: `says` trae «en», que no está en `languages`", voice=True,
                     scenes=[{"shows": "x", "says": {"es": "a", "en": "b"}}])

    def test_facts_and_scenes(self):
        fact = EXAMPLE["facts"][0]
        self.only("`source`", facts=[{**fact, "source": "README.md"}])
        self.only("repetido", facts=[fact, fact])
        self.only("usa el hecho «otro»", scenes=[{"shows": "x", "facts": ["otro"]}])
        self.only("falta `shows`", scenes=[{"screen": {"es": "x"}}])
        self.only("falta `screen` en «en»", languages=["es", "en"], scenes=[{"shows": "x", "screen": {"es": "x"}}])
        self.only("va sin voz", scenes=[{"shows": "x", "says": {"es": "hola"}}])

    def test_a_long_script_makes_a_longer_video(self):
        def said(count):
            return [{"shows": "x", "says": {"es": "palabra " * count}}]
        self.assertEqual(self.problems(voice=True, scenes=said(50)), ([], []))
        self.advises("el vídeo durará lo que la voz", voice=True, scenes=said(70))
        self.only("ninguna escena tiene `says`", voice=True, scenes=[{"shows": "x"}])

    def test_odd_values_are_reported_not_raised(self):
        for odd in ([], {}, 3, "x", True):
            for key in EXAMPLE:
                with self.subTest(key=key, odd=odd):
                    self.assertIsInstance(self.problems(**{key: odd}), tuple)
            for key in ("shows", "says", "screen", "facts"):
                self.assertIsInstance(self.problems(voice=True, scenes=[{"shows": "x", key: odd}]), tuple)
            for key in ("id", "claim", "source"):
                self.assertTrue(self.problems(facts=[{**EXAMPLE["facts"][0], key: odd}])[0] or odd == "x")
        self.assertEqual(len(encargo.check([])[0]), 1)

    def test_ranges_match_the_guides(self):
        seen = {}
        for line in (ROOT / "docs/video-guide.md").read_text(encoding="utf-8").splitlines():
            name = re.match(r"\| \*\*(.+?)\*\*", line)
            if name and name[1] in GUIDE_NAMES:
                length = cells(line)[2]
                nums = [int(n) for n in re.findall(r"\d+", length.split(";")[0])]
                seen[GUIDE_NAMES[name[1]]] = tuple(n * (60 if "min" in length else 1) for n in nums)
        types = (ROOT / ".claude/skills/gw-media-video/TYPES.md").read_text(encoding="utf-8").split("## Rhythm")[0]
        for line in types.splitlines():
            name = re.match(r"\| `([\w-]+)`", line)
            if name:
                seen[name[1]] = tuple(int(n) for n in re.findall(r"\d+", cells(line)[2]))
        self.assertEqual(seen, {kind: rule[:2] for kind, rule in encargo.TYPES.items()})

    def test_command(self):
        def run(content):
            with tempfile.NamedTemporaryFile("w", suffix=".json", encoding="utf-8") as file:
                file.write(content)
                file.flush()
                return subprocess.run([sys.executable, "-B", ROOT / "scripts/encargo.py", file.name],
                                      capture_output=True, text=True)
        good = run(json.dumps(EXAMPLE))
        self.assertEqual((good.returncode, good.stdout), (0, "encargo OK\n"))
        advised = run(json.dumps({**EXAMPLE, "seconds": 90}))
        self.assertEqual(advised.returncode, 0)
        self.assertRegex(advised.stdout, r"^encargo OK\n\nRecomendamos, pero lo hacemos como lo pedís:\n- `seconds`: 90 s")
        bad = run(json.dumps({**EXAMPLE, "audience": ""}))
        self.assertEqual(bad.returncode, 1)
        self.assertIn("1. Falta `audience`", bad.stdout)
        broken = run("{")
        self.assertEqual(broken.returncode, 2)
        self.assertIn("no se puede leer", broken.stderr)


if __name__ == "__main__":
    unittest.main()
