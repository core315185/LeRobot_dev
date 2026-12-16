import json
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "deploy"))

import status_leds  # noqa: E402
from status_leds import BOOT_LIMIT_S, MISSES_ALLOWED, Leds, Monitor  # noqa: E402

BOOTING = Leds(blue=True, green=False, red=False)
READY = Leds(blue=False, green=True, red=False)
READY_WITH_ERROR = Leds(blue=False, green=True, red=True)


def poll(monitor, healthy=True, uptime_s=30.0, op_failed=False, under_voltage=False):
    return monitor.update(healthy, uptime_s, op_failed, under_voltage)


def test_blue_until_the_screen_answers_then_green():
    monitor = Monitor()
    assert poll(monitor, healthy=False) == BOOTING
    assert poll(monitor) == READY


def test_red_when_boot_takes_too_long():
    state = poll(Monitor(), healthy=False, uptime_s=BOOT_LIMIT_S)
    assert state == Leds(blue=True, green=False, red=True)


def test_screen_going_down_keeps_green_and_lights_red_until_it_is_back():
    monitor = Monitor()
    poll(monitor)
    for _ in range(MISSES_ALLOWED - 1):
        assert poll(monitor, healthy=False) == READY
    assert poll(monitor, healthy=False) == READY_WITH_ERROR
    assert poll(monitor) == READY


@pytest.mark.parametrize("error", [{"op_failed": True}, {"under_voltage": True}])
def test_other_errors_light_red(error):
    assert poll(Monitor(), **error) == READY_WITH_ERROR


def test_restarted_program_does_not_show_booting_again():
    assert poll(Monitor(booted=True), healthy=False, uptime_s=1000) == READY


@pytest.fixture
def state_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(status_leds.procs, "STATE_DIR", tmp_path)
    return tmp_path


def finished_run(state_dir, name, exit_code, stop_requested=False, mtime=1000):
    state = state_dir / f"{name}.json"
    # A pid that is not running any more.
    state.write_text(json.dumps({"pid": 0, "created": None, "stop_requested": stop_requested}))
    (state_dir / f"{name}.exit.json").write_text(json.dumps({"exit_code": exit_code}))
    os.utime(state, (mtime, mtime))


def test_nothing_run_yet_is_not_an_error(state_dir):
    assert not status_leds.last_operation_failed()


def test_failed_run_is_an_error_and_a_stopped_one_is_not(state_dir):
    finished_run(state_dir, "mirror", exit_code=1)
    assert status_leds.last_operation_failed()
    finished_run(state_dir, "mirror", exit_code=1, stop_requested=True)
    assert not status_leds.last_operation_failed()


def test_only_the_latest_operation_counts(state_dir):
    finished_run(state_dir, "mirror", exit_code=1, mtime=1000)
    finished_run(state_dir, "record", exit_code=0, mtime=2000)
    assert not status_leds.last_operation_failed()


def test_no_error_while_the_next_operation_runs(state_dir, monkeypatch):
    finished_run(state_dir, "mirror", exit_code=1)
    monkeypatch.setattr(status_leds.procs, "running_name", lambda: "record")
    assert not status_leds.last_operation_failed()
