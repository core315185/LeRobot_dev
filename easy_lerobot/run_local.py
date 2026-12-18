"""Run the whole app on this PC, served to this PC only (no password).

From easy_lerobot/:
    uv run python run_local.py          # arms connected to this PC
    uv run python run_local.py --demo   # no arms: test mode (fake ports, motors and processes)

Then open http://localhost:8502.
"""

import os
import sys
from pathlib import Path

from streamlit.web import cli

if __name__ == "__main__":
    os.chdir(Path(__file__).resolve().parent)
    os.environ["EASY_LEROBOT_LOCAL"] = "1"
    os.environ["EASY_LEROBOT_LOCAL_DEMO"] = "1" if "--demo" in sys.argv[1:] else "0"
    sys.argv = [
        "streamlit", "run", "app.py",
        "--server.address", "127.0.0.1",
        "--server.port", "8502",
        "--server.headless", "true",
    ]
    sys.exit(cli.main())
