#!/usr/bin/env python3
"""Check that MuJoCo can render offscreen (the Lab 2a GIF fallback)."""
from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("MPLBACKEND", "Agg")


def main():
    root = Path(__file__).resolve().parent.parent
    labs = root / "course" / "labs"
    try:
        sys.path.insert(0, str(labs))
        from duckbert_common import gait_controller, load_gait, record_gif

        path = record_gif(
            gait_controller(load_gait()),
            seconds=0.6,
            save="_render_test.gif",
            fps=3,
            replay_slow=0,
        )
        if not path or not Path(path).is_file():
            print("No offscreen renderer on this machine.")
            return 2
        Path(path).unlink(missing_ok=True)
        print("RENDER_OK")
        return 0
    except Exception as exc:
        print(f"Render test failed: {type(exc).__name__}: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
