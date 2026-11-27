"""python -m utmkit must work (pip's Scripts folder is often not on PATH on Windows)."""

import os
import subprocess
import sys
from pathlib import Path

SRC = str(Path(__file__).resolve().parents[1] / "src")


def test_python_dash_m_prints_help():
    env = {**os.environ, "PYTHONPATH": SRC + os.pathsep + os.environ.get("PYTHONPATH", "")}
    r = subprocess.run(
        [sys.executable, "-m", "utmkit", "--help"], capture_output=True, text=True, env=env
    )
    assert r.returncode == 0
    assert "utmkit" in r.stdout.lower()
