"""El Método (GVV-55, docs/metodo.md): todo en una carpeta temporal, sin node."""

import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import marcador  # noqa: E402
import metodo  # noqa: E402
import plan  # noqa: E402


class Stream(io.StringIO):
    def reconfigure(self, **_):
        """Como la consola de verdad, que `main` ajusta."""


class Method(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.records = self.tmp / "docs/records/metodo.json"
        for name, value in (("ROOT", str(self.tmp)), ("today", lambda: "2026-12-31")):
            patch = mock.patch.object(marcador, name, value)
            patch.start()
            self.addCleanup(patch.stop)
        self.one, self.two, self.other = map(self.piece, ("tarkor/01-grito", "tarkor/02-dado", "galivelop/01-guia"))

    def piece(self, name):
        folder = self.tmp / "content/proyectos" / name
        folder.mkdir(parents=True)
        return str(folder)

    def run_it(self, *args, module=metodo):
        out, err = Stream(), Stream()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = module.main(["x.py", *args])
        return code, out.getvalue(), err.getvalue()

    def passes(self, *args):
        code, out, err = self.run_it(*args)
        self.assertEqual(code, 0, err)
        return out

    def fails(self, expected, needle, *args):
        before = self.records.read_bytes() if self.records.is_file() else None
        code, _, err = self.run_it(*args)
        self.assertIn(needle, err)
        self.assertEqual(code, expected, err)
        self.assertEqual(self.records.read_bytes() if self.records.is_file() else None, before)

    def ruled(self, kind):
        self.passes("apunta", self.one, "demasiadas ondas")
        self.passes("clasifica", "C-1", kind, "Sin ondas", "tapan el dibujo")

    def test_a_piece_without_rules_is_free(self):
        self.assertIn("en regla", self.passes("comprueba", self.one))

    def test_a_comment_blocks_its_piece_until_it_is_sorted(self):
        self.passes("apunta", self.one, " demasiadas \n ondas ")
        self.assertIn("«demasiadas ondas»", self.passes("pendientes"))
        self.assertEqual(self.passes("pendientes", self.two), "")
        self.fails(1, "C-1 está sin clasificar", "comprueba", self.one)
        self.passes("comprueba", self.two)
        self.passes("clasifica", "C-1", "descartado")
        self.passes("comprueba", self.one)

    def test_each_scope_reaches_its_pieces(self):
        for kind, reached in (("general", (True, True, True)), ("proyecto", (True, True, False)),
                              ("pieza", (True, False, False))):
            with self.subTest(kind=kind):
                shutil.rmtree(self.records.parent, ignore_errors=True)
                self.ruled(kind)
                for piece, reach in zip((self.one, self.two, self.other), reached):
                    self.assertEqual("Sin ondas" in self.passes("reglas", piece), reach)
                    if reach:
                        self.fails(1, "no dice cómo cumple C-1: Sin ondas", "comprueba", piece)
                    else:
                        self.passes("comprueba", piece)

    def test_a_piece_that_says_how_is_free_and_the_next_one_is_not(self):
        self.ruled("proyecto")
        self.passes("cumple", self.one, "C-1", "se mueve la arena")
        self.passes("comprueba", self.one)
        self.fails(1, "no dice cómo cumple C-1", "comprueba", self.two)

    def test_numbers_go_on_and_a_rule_can_be_sorted_again(self):
        self.ruled("proyecto")
        self.assertIn("C-2", self.passes("apunta", self.one, "otra cosa"))
        self.passes("clasifica", "C-1", "descartado")
        self.assertNotIn("Sin ondas", self.passes("reglas", self.one))

    def test_what_is_said_of_a_piece_reaches_the_folders_inside(self):
        inner, twin = self.piece("tarkor/01-grito/en"), self.piece("tarkor/01-grito-2")
        self.passes("apunta", self.one, "demasiadas ondas")
        self.assertIn("C-1", self.passes("pendientes", inner))
        self.fails(1, "C-1 está sin clasificar", "comprueba", inner)
        self.passes("comprueba", twin)
        self.passes("clasifica", "C-1", "pieza", "Sin ondas", "tapan el dibujo")
        self.fails(1, "no dice cómo cumple C-1: Sin ondas", "comprueba", inner)
        self.passes("comprueba", twin)

    def test_an_answer_does_not_serve_for_another_rule(self):
        self.ruled("proyecto")
        self.passes("cumple", self.one, "C-1", "se mueve la arena")
        self.passes("clasifica", "C-1", "general", "Sin  ondas", "tapan el dibujo")
        self.passes("comprueba", self.one)
        self.assertIn("C-2", self.passes("clasifica", "C-1", "proyecto", "Nunca azul", "no es la marca"))
        self.fails(1, "no dice cómo cumple C-2: Nunca azul", "comprueba", self.one)
        self.assertNotIn("Sin ondas", self.passes("reglas", self.one))
        self.passes("clasifica", "C-1", "proyecto", "Nunca verde", "no es la marca")
        self.fails(1, "no dice cómo cumple C-3: Nunca verde", "comprueba", self.one)

    def test_wrong_requests_write_nothing(self):
        self.passes("apunta", self.one, "demasiadas ondas")
        for code, needle, *args in (
                (1, "falta lo que dijo", "apunta", self.one, "  "),
                (1, "no está dentro de content/proyectos/", "apunta", str(self.tmp), "x"),
                (1, "no hay ningún comentario C-9", "clasifica", "C-9", "descartado"),
                (1, "clase desconocida", "clasifica", "C-1", "otra"),
                (1, "falta la regla", "clasifica", "C-1", "general"),
                (1, "falta el porqué", "clasifica", "C-1", "general", "Sin ondas", " "),
                (1, "C-1 no es una regla", "cumple", self.one, "C-1", "así"),
                (2, "scripts/metodo.py apunta", "nada")):
            with self.subTest(args=args):
                self.fails(code, needle, *args)

    def test_a_broken_record_is_not_taken_as_empty(self):
        self.records.parent.mkdir(parents=True)
        for content in ("{", "[]", '{"comments": [{"id": "x", "date": "", "piece": "", "said": ""}]}',
                        '{"comments": [{"id": "C-1", "date": "", "piece": "", "said": "", "kind": "general"}]}'):
            with self.subTest(content=content):
                self.records.write_text(content, encoding="utf-8")
                self.fails(2, "no se puede leer", "comprueba", self.one)

    def test_the_plan_does_not_pass_without_the_rules(self):
        value = json.loads((ROOT / "docs/examples/plan.json").read_text(encoding="utf-8"))
        images = Path(self.two) / "video/img"
        images.mkdir(parents=True)
        for image in value["images"].values():
            if image.get("file"):
                (Path(self.two) / image["file"]).write_bytes(b"x")
        (Path(self.two) / "plan.json").write_text(json.dumps(value), encoding="utf-8")
        self.assertEqual(self.run_it(self.two, module=plan)[0], 0)
        self.ruled("proyecto")
        code, out, _ = self.run_it(self.two, module=plan)
        self.assertEqual(code, 1)
        self.assertIn("1. Método (`scripts/metodo.py`): no dice cómo cumple C-1: Sin ondas\n", out)
        self.passes("cumple", self.two, "C-1", "se mueve la arena")
        self.assertEqual(self.run_it(self.two, module=plan)[0], 0)
        self.records.write_text("{", encoding="utf-8")
        self.assertEqual(self.run_it(self.two, module=plan)[0], 2)


if __name__ == "__main__":
    unittest.main()
