"""Show the state of the Raspberry Pi on three LEDs (spec: openspec/changes/add-status-leds).

    blue  (GPIO17)  booting: from start until the app screen first answers
    green (GPIO27)  booted: stays on until power off
    red   (GPIO22)  something is wrong on the Pi, until it clears

Run with the system Python (Raspberry Pi OS ships gpiozero for it), not the app venv:
    /usr/bin/python3 deploy/status_leds.py
It never opens a serial port; it only reads the screen's health URL, the state files of
core/procs.py and the under-voltage flag.
"""

import os
import signal
import subprocess
import sys
import time
import urllib.request
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core import procs  # noqa: E402  (standard library only, so the system Python can import it)

GREEN_PIN, BLUE_PIN, RED_PIN = 27, 17, 22
HEALTH_URL = "http://127.0.0.1:8501/_stcore/health"
POLL_S = 0.5
# Red if the screen has not answered this long after power on.
BOOT_LIMIT_S = 180
# Consecutive missed health checks before a screen that was up counts as down.
MISSES_ALLOWED = 3
# Survives a restart of this program but not a reboot (RuntimeDirectory in the unit).
BOOTED_FLAG = Path(os.environ.get("RUNTIME_DIRECTORY", "/run/status-leds")) / "booted"


@dataclass(frozen=True)
class Leds:
    blue: bool
    green: bool
    red: bool


class Monitor:
    """Turns the observations of each poll into LED states."""

    def __init__(self, booted: bool = False):
        self.booted = booted
        self.misses = 0

    def update(self, healthy: bool, uptime_s: float, op_failed: bool, under_voltage: bool) -> Leds:
        self.booted = self.booted or healthy
        self.misses = 0 if healthy else self.misses + 1
        if self.booted:
            screen_error = self.misses >= MISSES_ALLOWED
        else:
            screen_error = uptime_s >= BOOT_LIMIT_S
        return Leds(blue=not self.booted, green=self.booted, red=screen_error or op_failed or under_voltage)


def screen_healthy() -> bool:
    try:
        with urllib.request.urlopen(HEALTH_URL, timeout=2) as response:
            return response.status == 200
    except OSError:
        return False


def last_operation_failed() -> bool:
    """True when the most recent mirror or recording ended with an error.

    False while one is running, so the red LED goes out when the next operation starts.
    """
    if procs.running_name() is not None:
        return False
    started = [p for p in (procs.STATE_DIR / f"{n}.json" for n in procs.NAMES) if p.exists()]
    if not started:
        return False
    latest = max(started, key=lambda p: p.stat().st_mtime_ns)
    return procs.failed(latest.stem)


def under_voltage_now() -> bool:
    try:
        out = subprocess.run(
            ["vcgencmd", "get_throttled"], capture_output=True, text=True, timeout=2, check=True
        ).stdout
        return bool(int(out.strip().split("=")[1], 16) & 0x1)
    except (OSError, subprocess.SubprocessError, IndexError, ValueError):
        return False


def main() -> None:
    from gpiozero import LED  # only present on the Pi

    # systemd stops the service with SIGTERM; raise so the pins are released.
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    blue, green, red = LED(BLUE_PIN), LED(GREEN_PIN), LED(RED_PIN)
    monitor = Monitor(booted=BOOTED_FLAG.exists())
    shown = None
    while True:
        healthy, failed, low_power = screen_healthy(), last_operation_failed(), under_voltage_now()
        state = monitor.update(healthy, time.monotonic(), failed, low_power)
        # One line per change, so the journal says why an LED lit.
        if (state, healthy, failed, low_power) != shown:
            shown = (state, healthy, failed, low_power)
            print(
                f"blue={state.blue:d} green={state.green:d} red={state.red:d} "
                f"(screen_ok={healthy:d} operation_failed={failed:d} under_voltage={low_power:d})",
                flush=True,
            )
        if monitor.booted and BOOTED_FLAG.parent.is_dir():
            BOOTED_FLAG.touch()
        blue.value, green.value, red.value = state.blue, state.green, state.red
        time.sleep(POLL_S)


if __name__ == "__main__":
    main()
