#!/usr/bin/env python3
"""Installer smoke test: imports, assets and the 12 s walking baseline."""
from __future__ import annotations

import json
import os
import platform
import sys
import traceback
from pathlib import Path

os.environ.setdefault("MPLBACKEND", "Agg")


def main():
    root = Path(__file__).resolve().parent.parent
    labs = root / "course" / "labs"

    try:
        import mujoco
        import matplotlib
        import jupyterlab
        import serial
        import curses
        import PIL

        sys.path.insert(0, str(labs))
        from duckbert_common import gait_controller, load_gait, run

        # Also prove the upstream Lab 1 bridge imports on Windows (curses +
        # pyserial + the control module), without opening a serial port.
        sys.path.insert(0, str(root / "duckbert" / "control"))
        import duckbert_console  # noqa: F401

        result = run(gait_controller(load_gait()), seconds=12.0)
        payload = {
            "survived": not result["fell"],
            "fell": bool(result["fell"]),
            "fell_at": result["fell_at"],
            "distance": round(float(result["distance"]), 3),
            "mujoco": mujoco.__version__,
            "matplotlib": matplotlib.__version__,
            "jupyterlab": getattr(jupyterlab, "__version__", "?"),
            "pyserial": serial.__version__,
            "pillow": PIL.__version__,
            "python": platform.python_version(),
            "curses": True,
            "control": True,
        }
        print("RESULT:" + json.dumps(payload))
        if result["fell"] or float(result["distance"]) < 0.8:
            print("Baseline failed: expected SURVIVED at about 0.95 m.", file=sys.stderr)
            return 2
        return 0
    except Exception:
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
