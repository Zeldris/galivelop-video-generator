"""La segunda copia (GVV-46, docs/copia.md): repo y tarjeta de mentira, en una carpeta temporal."""

import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import copia  # noqa: E402


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "repo"
        self.card = Path(tmp.name).resolve() / "tarjeta"
        self.root.mkdir()
        self.card.mkdir()
        self.mounted = True
        for patch in (mock.patch.object(copia, "ROOT", str(self.root)),
                      mock.patch.dict(os.environ, {"GVV_SD": str(self.card)}),
                      mock.patch.object(copia.os.path, "ismount", lambda path: self.mounted)):
            patch.start()
            self.addCleanup(patch.stop)
        self.git("init", "-q")
        self.write("content/pieza/plan.json", "{}")
        self.write(".gitignore", "video.mp4\n")
        self.git("add", ".")
        self.write("content/pieza/media/video.mp4", "toma buena")
        self.write("encargos/año.md", "nota")
        self.base = self.card / copia.PLACE
        self.copy = self.base / "actual"

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True)

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def run_copia(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = copia.main(["copia.py", *args])
        return code, out.getvalue(), err.getvalue()

    def files(self, folder):
        return sorted(str(p.relative_to(folder)) for p in folder.rglob("*") if p.is_file())

    def test_copies_only_what_git_does_not_have(self):
        code, out, err = self.run_copia()
        self.assertEqual((code, err), (0, ""))
        self.assertIn("2 copiados y comprobados", out)
        self.assertEqual(self.files(self.copy), ["content/pieza/media/video.mp4", "encargos/año.md"])
        self.assertEqual((self.copy / "content/pieza/media/video.mp4").read_text(), "toma buena")

    def test_second_run_copies_nothing(self):
        self.run_copia()
        with mock.patch.object(copia, "write", side_effect=AssertionError("no debía copiar")):
            code, out, _ = self.run_copia()
        self.assertEqual(code, 0)
        self.assertIn("2 ya estaban iguales, 0 copiados", out)

    def test_a_changed_file_keeps_its_older_version(self):
        self.run_copia()
        self.write("content/pieza/media/video.mp4", "toma nueva")
        code, out, _ = self.run_copia()
        self.assertEqual(code, 0)
        self.assertIn("1 habían cambiado", out)
        self.assertEqual((self.copy / "content/pieza/media/video.mp4").read_text(), "toma nueva")
        kept = list((self.base / "anteriores").rglob("video.mp4"))
        self.assertEqual([path.read_text() for path in kept], ["toma buena"])

    def test_what_is_deleted_here_stays_in_the_copy(self):
        self.run_copia()
        (self.root / "content/pieza/media/video.mp4").unlink()
        self.assertEqual(self.run_copia()[0], 0)
        self.assertTrue((self.copy / "content/pieza/media/video.mp4").is_file())

    def test_without_the_card_nothing_is_written(self):
        self.mounted = False
        code, _, err = self.run_copia()
        self.assertEqual(code, 2)
        self.assertIn("no está montada", err)
        self.assertEqual(list(self.card.iterdir()), [])

    def test_without_room_nothing_is_written(self):
        with mock.patch.object(copia.shutil, "disk_usage", return_value=mock.Mock(free=copia.MARGIN)):
            code, _, err = self.run_copia()
        self.assertEqual(code, 2)
        self.assertIn("no cabe", err)
        self.assertEqual(list(self.card.iterdir()), [])

    def test_a_bad_write_does_not_replace_the_good_copy(self):
        self.run_copia()
        self.write("content/pieza/media/video.mp4", "toma nueva")
        real = copia.digest_from_card
        with mock.patch.object(copia, "digest_from_card",
                               lambda path: "otra" if path.endswith(".gvv-tmp") else real(path)):
            code, _, err = self.run_copia()
        self.assertEqual(code, 1)
        self.assertIn("video.mp4: lo escrito en la tarjeta no coincide", err)
        self.assertEqual((self.copy / "content/pieza/media/video.mp4").read_text(), "toma buena")
        self.assertEqual([name for name in self.files(self.base) if name.endswith(".gvv-tmp")], [])

    def test_check_tells_missing_and_damaged_without_writing(self):
        self.run_copia()
        (self.copy / "content/pieza/media/video.mp4").write_text("rota", encoding="utf-8")
        self.write("content/pieza/media/otro/video.mp4", "sin copiar")
        before = self.files(self.base)
        code, _, err = self.run_copia("--comprueba")
        self.assertEqual(code, 1)
        self.assertIn("content/pieza/media/video.mp4: la copia es distinta", err)
        self.assertIn("content/pieza/media/otro/video.mp4: falta en la copia", err)
        self.assertEqual(self.files(self.base), before)

    def test_a_link_is_reported_and_the_rest_is_copied(self):
        (self.root / "content/pieza/enlace").symlink_to(self.root / ".gitignore")
        code, out, err = self.run_copia()
        self.assertEqual(code, 1)
        self.assertIn("content/pieza/enlace: es un enlace", err)
        self.assertIn("2 copiados", out)

    def test_an_unknown_option_writes_nothing(self):
        code, _, err = self.run_copia("--borra")
        self.assertEqual(code, 2)
        self.assertIn("--comprueba", err)
        self.assertEqual(list(self.card.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
