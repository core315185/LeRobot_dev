import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core import procs  # noqa: E402


@pytest.fixture
def start(tmp_path, monkeypatch):
    """Start a small program as the mirror, with its state kept out of the real app's files."""
    monkeypatch.setattr(procs, "STATE_DIR", tmp_path / "procs")

    def _start(code: str):
        script = tmp_path / "program.py"
        script.write_text(code, encoding="utf-8")
        procs.start("mirror", [str(script)], tmp_path, tmp_path / "mirror.log")

    yield _start
    procs.stop("mirror")


def wait_until(condition, timeout_s=10.0):
    deadline = time.monotonic() + timeout_s
    while not condition() and time.monotonic() < deadline:
        time.sleep(0.05)
    return condition()


def test_a_running_program_is_seen_and_can_be_stopped(start, tmp_path):
    start("import time\nprint('ready')\ntime.sleep(60)\n")
    assert procs.running("mirror")
    assert procs.running_name() == "mirror"
    assert wait_until(lambda: "ready" in (tmp_path / "mirror.log").read_text(encoding="utf-8"))

    procs.stop("mirror")
    assert not procs.running("mirror")
    assert not procs.failed("mirror")


def test_a_program_that_ends_with_an_error_has_failed(start):
    start("raise SystemExit(3)\n")
    assert wait_until(lambda: not procs.running("mirror"))
    assert procs.failed("mirror")
