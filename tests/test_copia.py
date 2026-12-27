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
        self.internal = [self.root]  # lo que está en el disco interno; lo demás, en la tarjeta
        for patch in (mock.patch.object(copia, "ROOT", str(self.root)),
                      mock.patch.dict(os.environ, {"GVV_SD": str(self.card)}),
                      mock.patch.object(copia.os.path, "ismount", lambda path: self.mounted),
                      mock.patch.object(copia, "device", self.device)):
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

    def device(self, path):
        return "interno" if any(Path(path).is_relative_to(folder) for folder in self.internal) else "tarjeta"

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

    def leftovers(self):
        return [name for name in self.files(self.base) if name.endswith(".tmp")]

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
        self.assertIn("1 habían cambiado o no se leían", out)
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
                               lambda path: "otra" if path.endswith(".tmp") else real(path)):
            code, _, err = self.run_copia()
        self.assertEqual(code, 1)
        self.assertIn("video.mp4: lo escrito en la tarjeta no coincide", err)
        self.assertEqual((self.copy / "content/pieza/media/video.mp4").read_text(), "toma buena")
        self.assertEqual(self.leftovers(), [])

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

    def test_a_folder_git_cannot_open_is_reported(self):
        closed = self.write("content/cerrada/unico.wav", "x").parent
        closed.chmod(0)
        self.addCleanup(closed.chmod, 0o700)
        code, out, err = self.run_copia()
        self.assertEqual(code, 1)
        self.assertIn("git no ha podido mirarlo todo", err)
        self.assertIn("content/cerrada", err)
        self.assertIn("2 copiados", out)

    def test_a_git_failure_stops(self):
        with mock.patch.object(copia, "FOLDERS", ("../fuera",)):
            code, _, err = self.run_copia()
        self.assertEqual(code, 2)
        self.assertIn("git no puede listar", err)

    def test_nothing_to_copy_is_not_a_good_copy(self):
        with mock.patch.object(copia, "FOLDERS", ("docs",)):
            code, _, err = self.run_copia()
        self.assertEqual(code, 2)
        self.assertIn("no hay nada que copiar", err)

    def test_a_folder_with_its_own_git_is_reported(self):
        self.write("content/otro/a.txt", "x")
        subprocess.run(["git", "init", "-q"], cwd=self.root / "content/otro", check=True)
        code, _, err = self.run_copia()
        self.assertEqual(code, 1)
        self.assertIn("content/otro/: es un enlace o una carpeta con su propio git", err)

    def test_another_mount_of_the_internal_disk_is_refused(self):
        self.internal.append(self.card)
        code, _, err = self.run_copia()
        self.assertEqual(code, 2)
        self.assertIn("en el disco interno", err)
        self.assertEqual(list(self.card.iterdir()), [])

    def test_a_link_from_the_card_to_the_internal_disk_is_refused(self):
        inside = self.root / "dentro"
        inside.mkdir()
        (self.card / "galivelop").symlink_to(inside)
        code, _, err = self.run_copia()
        self.assertEqual(code, 2)
        self.assertIn("en el disco interno", err)
        self.assertEqual(list(inside.iterdir()), [])

    def test_two_copies_at_once_are_refused(self):
        with copia.alone(str(self.card)):
            code, _, err = self.run_copia()
        self.assertEqual(code, 2)
        self.assertIn("ya hay otra copia en marcha", err)
        self.assertEqual(self.run_copia()[0], 0)

    def test_an_unreadable_copy_is_made_again(self):
        self.run_copia()
        (self.copy / "content/pieza/media/video.mp4").unlink()
        (self.copy / "content/pieza/media/video.mp4").mkdir()  # abrirla da error, como un sector malo
        code, _, err = self.run_copia("--comprueba")
        self.assertEqual(code, 1)
        self.assertIn("video.mp4: la copia no se puede leer", err)
        self.assertEqual(self.run_copia()[0], 0)
        self.assertEqual((self.copy / "content/pieza/media/video.mp4").read_text(), "toma buena")

    def test_a_file_that_vanishes_does_not_stop_the_rest(self):
        real = copia.state

        def vanish(source, target):
            found = real(source, target)
            if source.endswith("video.mp4"):
                os.remove(source)
            return found

        with mock.patch.object(copia, "state", vanish):
            code, out, err = self.run_copia()
        self.assertEqual(code, 1)
        self.assertIn("video.mp4: [Errno 2]", err)
        self.assertIn("1 copiados", out)

    def test_an_original_that_changes_meanwhile_is_not_copied(self):
        video = self.root / "content/pieza/media/video.mp4"

        def change(path):
            if Path(path).parent.name == "media":
                video.write_text("otra cosa", encoding="utf-8")
            return copia.digest(path)

        with mock.patch.object(copia, "digest_from_card", change):
            code, _, err = self.run_copia()
        self.assertEqual(code, 1)
        self.assertIn("video.mp4: el original ha cambiado mientras se copiaba", err)
        self.assertEqual(self.leftovers(), [])

    def test_if_it_cannot_be_put_in_place_the_good_copy_returns(self):
        self.run_copia()
        self.write("content/pieza/media/video.mp4", "toma nueva")
        with mock.patch.object(copia.os, "replace", side_effect=OSError("tarjeta caída")):
            code, _, err = self.run_copia()
        self.assertEqual(code, 1)
        self.assertIn("video.mp4: tarjeta caída", err)
        self.assertEqual((self.copy / "content/pieza/media/video.mp4").read_text(), "toma buena")
        self.assertEqual(self.leftovers(), [])

    def test_it_reads_back_from_the_card_and_flushes(self):
        with mock.patch.object(copia.os, "fsync", wraps=os.fsync) as flushed, \
             mock.patch.object(copia.os, "posix_fadvise", wraps=os.posix_fadvise) as dropped, \
             mock.patch.object(copia.os, "sync") as synced:
            self.run_copia()
        self.assertEqual((flushed.call_count, dropped.call_count, synced.call_count), (2, 2, 1))
        self.assertEqual(dropped.call_args.args[3], os.POSIX_FADV_DONTNEED)


if __name__ == "__main__":
    unittest.main()
