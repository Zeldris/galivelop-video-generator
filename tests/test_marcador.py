"""El Marcador (GVV-34, docs/marcador.md): todo en una carpeta temporal, sin node."""

import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import threading
import time
import unicodedata
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import marcador  # noqa: E402


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.projects = self.tmp / "content" / "proyectos"
        self.projects.mkdir(parents=True)
        self.records = self.tmp / "docs" / "records" / "marcador.json"
        self.clock = iter(f"2026-12-25T10:00:{n:02d}.000000Z" for n in range(60))
        self.day = "2026-12-25"
        for name, value in (("ROOT", str(self.tmp)), ("now", lambda: next(self.clock)), ("today", lambda: self.day)):
            patch = mock.patch.object(marcador, name, value)
            patch.start()
            self.addCleanup(patch.stop)

    def piece(self, name="tarkor/01-moneda", renders=()):
        folder = self.projects / name
        (folder / "video").mkdir(parents=True, exist_ok=True)
        if renders:
            (folder / "video" / "renders.jsonl").write_text(
                "".join(json.dumps({"at": "2026-12-25T13:00:00.000Z", "seconds": s, "ok": ok}) + "\n"
                        for s, ok in renders), encoding="utf-8")
        return str(folder)

    def run_marcador(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = marcador.main(["marcador.py", *args])
        return code, out.getvalue(), err.getvalue()

    def passes(self, *args):
        code, out, err = self.run_marcador(*args)
        self.assertEqual(code, 0, err)
        return out

    def fails(self, expected, needle, *args):
        before = self.records.read_bytes() if self.records.is_file() else None
        code, _, err = self.run_marcador(*args)
        self.assertIn(needle, err)
        self.assertEqual(code, expected, err)
        self.assertEqual(self.records.read_bytes() if self.records.is_file() else None, before)

    def options(self, grades="4 4 4 4 4", classes="esquemas"):
        names = ("imagen", "movimiento", "sonido", "ritmo", "claridad")
        return ["--clases", classes, *(x for name, value in zip(names, grades.split()) for x in (f"--{name}", value))]

    def grade(self, *pieces, grades="4 4 4 4 4", classes="esquemas", extra=()):
        return self.passes("nota", *pieces, *self.options(grades, classes), *extra)

    def videos(self):
        return json.loads(self.records.read_text(encoding="utf-8"))["videos"]

    def state(self, name):
        return next(line for line in self.passes("tabla").splitlines() if line.startswith(f"| {name} |"))


class Pieces(Case):
    def test_a_round_is_stored_under_the_relative_path(self):
        piece = self.piece()
        self.passes("ronda", piece, "  más lento  ")
        self.passes("ronda", os.path.relpath(piece), "más grande")
        self.assertEqual(self.videos(), [{"pieces": ["tarkor/01-moneda"], "rounds": [
            {"date": "2026-12-25", "asked": "más lento"}, {"date": "2026-12-25", "asked": "más grande"}],
            "approved": None, "classes": [], "grades": {}, "render_seconds": None}])
        text = self.records.read_text(encoding="utf-8")
        self.assertIn("más lento", text)
        self.assertTrue(text.endswith("}\n"))
        self.assertEqual([p.name for p in self.records.parent.iterdir()], ["marcador.json"])

    def test_an_empty_round_is_rejected(self):
        self.fails(1, "decir qué hay que cambiar", "ronda", self.piece(), "  \n ")

    def test_what_is_not_a_piece_is_rejected(self):
        outside = self.tmp / "outside"
        (outside / "video").mkdir(parents=True)
        (self.projects / "link").symlink_to(outside)
        (self.projects / "empty").mkdir()
        self.piece()
        for needle, argument in (("no es una carpeta", str(self.projects / "nope")),
                                 ("no está dentro", str(outside)),
                                 ("no está dentro", str(self.projects / "link")),
                                 ("no está dentro", str(self.projects / "tarkor" / ".." / ".." / ".." / "outside")),
                                 ("no está dentro", str(self.projects)),
                                 ("no tiene carpeta video/", str(self.projects / "empty"))):
            with self.subTest(argument):
                self.fails(1, needle, "ronda", argument, "x")
        self.assertFalse(self.records.exists())

    def test_the_key_is_nfc(self):
        self.passes("ronda", self.piece(unicodedata.normalize("NFD", "a/pié"), [(60, True)]), "x")
        self.assertEqual(self.videos()[0]["pieces"], [unicodedata.normalize("NFC", "a/pié")])
        self.assertIn("| 1 min |", self.passes("tabla"))


class Grades(Case):
    def test_a_grade_sums_every_render_of_the_piece(self):
        self.grade(self.piece(renders=[(100.25, True), (20, False)]), grades="4 5 - 4 5")
        video, = self.videos()
        self.assertEqual(video["render_seconds"], 120.2)
        self.assertEqual(video["approved"], "2026-12-25T10:00:00.000000Z")
        self.assertEqual(video["grades"], {"imagen": 4, "movimiento": 5, "sonido": None, "ritmo": 4, "claridad": 5})
        self.assertIn("| 4 | 5 | — | 4 | 5 | 4,50 | 0 | 2 min |", self.passes("tabla"))

    def test_without_renders_it_is_unmeasured_never_zero(self):
        piece = self.piece()
        self.assertIn("render sin medir", self.grade(piece))
        self.assertIsNone(self.videos()[0]["render_seconds"])
        self.assertIn("| sin medir |", self.passes("tabla"))
        (Path(piece) / "video" / "renders.jsonl").write_text("\n", encoding="utf-8")
        self.grade(piece, extra=["--corrige"])
        self.assertIsNone(self.videos()[0]["render_seconds"])

    def test_several_pieces_are_one_video(self):
        es, en = self.piece("p/es", [(3600, True)]), self.piece("p/en")
        other = self.piece("p/other")
        self.day = "2026-12-24"
        self.passes("ronda", other, "o")
        self.passes("ronda", en, "antes")
        self.day = "2026-12-23"
        self.passes("ronda", es, "primero")
        out = self.grade(es, en)
        self.assertIn("Sin medir, no entran en el total: p/en.", out)
        self.assertEqual([v["pieces"] for v in self.videos()], [["p/other"], ["p/en", "p/es"]])
        merged = self.videos()[1]
        self.assertEqual([r["asked"] for r in merged["rounds"]], ["primero", "antes"])
        self.assertEqual(merged["render_seconds"], 3600)
        self.passes("ronda", en, "después")
        self.assertEqual(len(self.videos()), 2)
        self.assertEqual(len(self.videos()[1]["rounds"]), 3)

    def test_the_same_piece_twice_is_rejected(self):
        piece = self.piece()
        self.fails(1, "está dos veces", "nota", piece, piece + "/", *self.options())

    def test_a_graded_video_needs_corrige(self):
        one, two = self.piece("p/1"), self.piece("p/2")
        self.fails(1, "no hay nota que corregir", "nota", one, *self.options(), "--corrige")
        self.grade(one)
        self.fails(1, "ya tiene nota", "nota", one, *self.options())
        self.fails(1, "ya tiene nota", "nota", one, two, *self.options())
        self.grade(two)
        self.fails(1, "en otro vídeo", "nota", one, two, *self.options(), "--corrige")

    def test_corrige_replaces_grades_and_keeps_the_date(self):
        one, two = self.piece("p/1", [(60, True)]), self.piece("p/2", [(60, True)])
        self.grade(one, two)
        self.piece("p/2", [(60, True), (30, True)])
        self.grade(two, grades="1 2 3 4 5", classes="3d,trailer", extra=["--corrige"])
        video, = self.videos()
        self.assertEqual(video["pieces"], ["p/1", "p/2"])
        self.assertEqual(video["approved"], "2026-12-25T10:00:00.000000Z")
        self.assertEqual(video["classes"], ["3d", "trailer"])
        self.assertEqual(video["grades"]["imagen"], 1)
        self.assertEqual(video["render_seconds"], 150)

    def test_corrige_never_loses_render_time_already_stored(self):
        one, two, new = (self.piece(f"p/0{n}", renders=[(seconds, True)]) for n, seconds in ((1, 3600), (2, 7200), (3, 60)))
        self.grade(one, two)
        shutil.rmtree(two)
        self.assertIn("se queda el total que había", self.grade(one, extra=["--corrige"]))
        self.assertEqual(self.videos()[0]["render_seconds"], 10800)
        os.remove(Path(one, "video", "renders.jsonl"))
        self.assertIn("se queda el total que había", self.grade(one, new, extra=["--corrige"]))
        self.assertEqual(self.videos()[0]["render_seconds"], 10860)

    def test_corrige_adds_the_renders_made_since(self):
        one = self.piece(renders=[(3600, True)])
        self.grade(one)
        self.piece(renders=[(3600, True), (60, False)])
        self.assertNotIn("se queda", self.grade(one, extra=["--corrige"]))
        self.assertEqual(self.videos()[0]["render_seconds"], 3660)

    @unittest.skipUnless(marcador.fcntl, "sin fcntl no hay bloqueo")
    def test_rounds_at_the_same_time_are_all_kept(self):
        piece = self.piece()
        load = marcador.load

        def slow_load():
            data = load()
            time.sleep(0.02)  # sin bloqueo, las demás leen lo mismo mientras tanto
            return data

        with mock.patch.object(marcador, "load", slow_load), contextlib.redirect_stdout(io.StringIO()):
            threads = [threading.Thread(target=marcador.main, args=(["marcador.py", "ronda", piece, f"r{n}"],))
                       for n in range(8)]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join(30)
        self.assertEqual(sorted(one["asked"] for one in self.videos()[0]["rounds"]), [f"r{n}" for n in range(8)])

    def test_classes_and_grades_are_validated(self):
        piece = self.piece()
        for needle, classes in (("clase desconocida: «cine»", "esquemas,cine"), ("clase repetida: «3d»", "3d,3d"),
                                ("clase desconocida: «»", "")):
            with self.subTest(classes):
                self.fails(1, needle, "nota", piece, *self.options(classes=classes))
        for value in ("0", "6", "4.5", "-1", "cuatro", "-"):
            with self.subTest(value):
                self.fails(1, "--imagen es un entero del 1 al 5", "nota", piece,
                           *self.options(f"{value} 4 4 4 4"))
        self.fails(1, "--sonido es un entero del 1 al 5 o «-»", "nota", piece, *self.options("4 4 0 4 4"))

    def test_arguments_that_cannot_be_read(self):
        piece = self.piece()
        for needle, args in (("Sale en 0", []), ("Sale en 0", ["otra"]), ("Sale en 0", ["ronda", piece]),
                             ("Sale en 0", ["tabla", "x"]), ("faltan --claridad", ["nota", piece, *self.options()[:-2]]),
                             ("falta la pieza", ["nota", *self.options()]),
                             ("opción desconocida: --color", ["nota", piece, "--color", "1"]),
                             ("--imagen está dos veces", ["nota", piece, "--imagen", "1", "--imagen=2"]),
                             ("--imagen necesita un valor", ["nota", piece, "--imagen", "--ritmo", "1"])):
            with self.subTest(args=args):
                self.fails(2, needle, *args)


class Files(Case):
    def test_a_render_line_that_cannot_be_read_names_the_file_and_line(self):
        piece = self.piece(renders=[(1, True)])
        log = Path(piece) / "video" / "renders.jsonl"
        good = log.read_bytes()
        for bad in (b"nope", b"[]", b"{}", b'{"seconds": "3"}', b'{"seconds": NaN}', b'{"seconds": -1}', b"\xff"):
            with self.subTest(bad):
                log.write_bytes(good + bad + b"\n")
                self.fails(2, f"{log}, línea 2", "nota", piece, *self.options())
        self.assertFalse(self.records.exists())

    def test_a_malformed_record_is_never_overwritten(self):
        piece = self.piece()
        self.records.parent.mkdir(parents=True)
        graded = {"pieces": ["a"], "rounds": [], "approved": "z", "classes": [], "grades": {}, "render_seconds": None}
        for bad in ("{", "[]", '{"videos": [1]}', json.dumps({"videos": [graded]})):
            with self.subTest(bad):
                self.records.write_text(bad, encoding="utf-8")
                for args in (["ronda", piece, "x"], ["nota", piece, *self.options()], ["tabla"]):
                    self.fails(2, "no se puede leer", *args)


class Table(Case):
    def test_a_class_is_strong_with_its_last_two_videos_at_four(self):
        self.grade(self.piece("p/1"))
        self.assertIn("en pruebas", self.state("esquemas"))
        self.grade(self.piece("p/2"), grades="3 5 - 4 4")
        self.assertIn("fuerte", self.state("esquemas"))
        self.assertIn("en pruebas", self.state("trailer"))
        self.grade(self.piece("p/3"), grades="3 4 4 4 4")
        self.assertIn("en pruebas", self.state("esquemas"))
        self.grade(self.piece("p/4"))
        self.assertIn("en pruebas", self.state("esquemas"))
        self.grade(self.piece("p/5"))
        self.assertIn("fuerte", self.state("esquemas"))

    def test_the_last_two_go_by_approval_date_not_by_position(self):
        first = self.piece("p/1")
        self.passes("ronda", self.piece("p/2"), "x")
        self.grade(first, grades="1 1 1 1 1")
        self.grade(self.piece("p/2"))
        self.grade(self.piece("p/3"))
        self.assertIn("fuerte", self.state("esquemas"))

    def test_the_mean_is_truncated_not_rounded(self):
        self.assertEqual(marcador.mean(dict(enumerate([4] * 249 + [3]))), "3,99")
        self.assertFalse(marcador.good(dict(enumerate([4] * 249 + [3]))))
        self.grade(self.piece(), grades="4 4 - 3 3")
        self.assertIn("| 3,50 |", self.passes("tabla"))

    def test_a_video_without_grade_shows_rounds_and_renders(self):
        self.passes("ronda", self.piece("p/a|b", [(3900, True)]), "x")
        self.assertIn("| p/a\\|b | — | — | — | — | — | — | sin nota | 1 | 1 h 05 min |", self.passes("tabla"))

    def test_line_breaks_do_not_break_the_table(self):
        self.assertEqual(marcador.row(["a\nb", "c|d"]), "| a b | c\\|d |")

    def test_an_empty_table_lists_every_class(self):
        out = self.passes("tabla")
        for name in ("esquemas", "trailer", "3d", "tutorial", "personaje"):
            self.assertIn(f"| {name} | en pruebas |", out)
        self.assertFalse(self.records.exists())


if __name__ == "__main__":
    unittest.main()
