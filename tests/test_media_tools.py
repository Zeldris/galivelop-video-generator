"""Las pruebas de vídeo no se saltan en CI y encuentran Playwright desde un worktree."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parent


class Tools(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.env = {k: v for k, v in os.environ.items() if k not in ("CI", "GW_PLAYWRIGHT_DIR") and not k.startswith("GIT_")}

    def test_a_missing_tool_skips_outside_ci_and_fails_in_it(self):
        empty = self.tmp / "bin"
        empty.mkdir()
        for name in ("test_cartela.py", "test_video_skill.py", "test_sound.py"):
            for ci, code, needle in (("", 0, "skipped="), ("true", 1, "CI: no hay node")):
                with self.subTest(name, ci=ci):
                    done = subprocess.run([sys.executable, "-B", str(TESTS / name)], capture_output=True, text=True,
                                          timeout=120, env={**self.env, "PATH": str(empty), "CI": ci})
                    self.assertIn(needle, done.stderr)
                    self.assertEqual(done.returncode, code, done.stderr)

    def test_playwright_is_next_to_the_main_checkout_from_a_worktree(self):
        repo, tree = self.tmp / "projects" / "repo", self.tmp / "elsewhere" / "tree"
        shutil.copytree(TESTS, repo / "tests", ignore=shutil.ignore_patterns("__pycache__"))

        def git(*args):
            subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.com",
                            "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false", *args],
                           check=True, capture_output=True, timeout=60, env=self.env)

        git("init", "-q")
        git("add", "tests")
        git("commit", "-qm", "t")
        git("worktree", "add", "-q", "--detach", str(tree))
        for module in ("test_cartela", "test_video_skill"):
            with self.subTest(module):
                done = subprocess.run([sys.executable, "-B", "-c", f"import {module} as m; print(m.PLAYWRIGHT)"],
                                      capture_output=True, text=True, timeout=120, env=self.env, cwd=tree / "tests")
                self.assertEqual(done.stdout.strip(), str(repo.parent / "galivelop"), done.stderr)


if __name__ == "__main__":
    unittest.main()
