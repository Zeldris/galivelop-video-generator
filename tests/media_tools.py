"""Lo que comparten las pruebas que abren páginas: dónde está Playwright y qué pasa si falta una herramienta."""

import os
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def playwright_dir() -> str:
    """`GW_PLAYWRIGHT_DIR` o, sin ella, el `galivelop` hermano de la copia principal (también desde un worktree)."""
    if os.environ.get("GW_PLAYWRIGHT_DIR"):
        return os.environ["GW_PLAYWRIGHT_DIR"]
    # Dentro de un gancho, las variables GIT_* apuntan a otro sitio que la carpeta de `-C`.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    try:
        done = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--git-common-dir"], capture_output=True, text=True,
                              timeout=60, env=env, check=True)
        main = (ROOT / done.stdout.strip()).resolve().parent
    except (OSError, subprocess.CalledProcessError):
        main = ROOT
    return str(main.parent / "galivelop")


def requires(missing: str):
    """Sin `missing`, nada. Con ello, la prueba se salta; en CI (`CI`) falla, para que no salga verde sin correr."""
    if not missing:
        return lambda item: item
    if not os.environ.get("CI"):
        return unittest.skip(missing)

    def fail(case, *args):
        case.fail(f"CI: {missing}")

    def decorate(item):
        if not isinstance(item, type):
            return fail
        item.setUp = fail
        return item

    return decorate
