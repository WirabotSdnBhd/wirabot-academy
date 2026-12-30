#!/usr/bin/env bash
# One-time setup for the Duckbert labs. Run once, from this folder:
#   ./setup.sh
set -euo pipefail
cd "$(dirname "$0")"

command -v python3 >/dev/null 2>&1 || { echo "ERROR: python3 not found."; exit 1; }

if [ ! -f "../../duckbert/dist/assets/robot.xml" ]; then
    echo "WARNING: ../../duckbert/dist/assets/robot.xml was not found."
    echo "         The labs expect the Duckbert repo as a sibling folder:"
    echo "           parent/course    (this repo)"
    echo "           parent/duckbert  (robot model and control code)"
    echo "         Clone duckbert next to this course folder before running Lab 1."
    echo
fi

python3 -m venv .venv
./.venv/bin/pip install --upgrade pip
./.venv/bin/pip install -r requirements.txt

./.venv/bin/python -c "import mujoco, matplotlib; print('Setup OK — MuJoCo', mujoco.__version__)"

echo
echo "Setup done. Launch the labs with:"
echo "  ./.venv/bin/jupyter lab"
