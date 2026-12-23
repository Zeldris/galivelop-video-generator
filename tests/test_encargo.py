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
        found = self.problems(**changes)
        self.assertEqual(len(found), 1, found)
        self.assertIn(expected, found[0])

    def test_example_passes(self):
        self.assertEqual(encargo.check(EXAMPLE), [])

    def test_each_missing_field_is_named(self):
        for key in ("type", "seconds", "destinations", "voice", "languages", "audience", "message", "call_to_action",
                    "scenes", "approved_by_person"):
            with self.subTest(key):
                self.only(f"`{key}`", **{key: None})

    def test_type_rules(self):
        self.only("no encaja en `demo`", seconds=90)
        self.only("no va a «youtube»", destinations=["youtube"])
        self.only("`size` para `demo`", size="1080x1920")
        self.only("no va a «discord»", type="commercial", voice=True, seconds=20, destinations=["discord"],
                  scenes=[{"shows": "x", "says": {"es": "hola"}}])
        self.only("lleva voz", type="commercial", seconds=20, destinations=["galivelop.com"])

    def test_misspelt_key(self):
        self.only("`publico` no existe", publico="todos")

    def test_facts_and_scenes(self):
        fact = EXAMPLE["facts"][0]
        self.only("`source`", facts=[{**fact, "source": "README.md"}])
        self.only("repetido", facts=[fact, fact])
        self.only("usa el hecho «otro»", scenes=[{"shows": "x", "facts": ["otro"]}])
        self.only("falta `shows`", scenes=[{"screen": {"es": "x"}}])
        self.only("falta `screen` en «en»", languages=["es", "en"], scenes=[{"shows": "x", "screen": {"es": "x"}}])
        self.only("va sin voz", scenes=[{"shows": "x", "says": {"es": "hola"}}])

    def test_voice_has_to_fit(self):
        def said(count):
            return [{"shows": "x", "says": {"es": "palabra " * count}}]
        self.assertEqual(self.problems(voice=True, scenes=said(50)), [])
        self.only("no cabe", voice=True, scenes=said(70))
        self.only("ninguna escena tiene `says`", voice=True, scenes=[{"shows": "x"}])

    def test_odd_values_are_reported_not_raised(self):
        for odd in ([], {}, 3, "x", True):
            for key in EXAMPLE:
                with self.subTest(key=key, odd=odd):
                    self.assertIsInstance(self.problems(**{key: odd}), list)
            for key in ("shows", "says", "screen", "facts"):
                self.assertIsInstance(self.problems(voice=True, scenes=[{"shows": "x", key: odd}]), list)
            for key in ("id", "claim", "source"):
                self.assertTrue(self.problems(facts=[{**EXAMPLE["facts"][0], key: odd}]) or odd == "x")
        self.assertEqual(len(encargo.check([])), 1)

    def test_ranges_match_the_guides(self):
        seen = {}
        for line in (ROOT / "docs/video-guide.md").read_text(encoding="utf-8").splitlines():
            name = re.match(r"\| \*\*(.+?)\*\*", line)
            if name and name[1] in GUIDE_NAMES:
                length = cells(line)[2]
                nums = [int(n) for n in re.findall(r"\d+", length.split(";")[0])]
                seen[GUIDE_NAMES[name[1]]] = tuple(n * (60 if "min" in length else 1) for n in nums)
        # La presentación del canal se escribe «45 s (35 s sin voz)».
        seen["channel"] = tuple(sorted(seen["channel"]))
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
        bad = run(json.dumps({**EXAMPLE, "seconds": 90}))
        self.assertEqual(bad.returncode, 1)
        self.assertIn("1. `seconds`: 90 s", bad.stdout)
        broken = run("{")
        self.assertEqual(broken.returncode, 2)
        self.assertIn("no se puede leer", broken.stderr)


if __name__ == "__main__":
    unittest.main()
