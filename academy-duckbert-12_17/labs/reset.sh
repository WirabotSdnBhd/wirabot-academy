#!/usr/bin/env bash
# Restore every notebook and data file to pristine state and empty output/.
# Safe to run anytime:   ./reset.sh
set -euo pipefail
cd "$(dirname "$0")"

cp -f pristine/*.ipynb pristine/*.json pristine/*.xml pristine/*.csv .
rm -rf .ipynb_checkpoints
rm -f _clown_tmp.xml
rm -rf output
mkdir -p output
touch output/.gitkeep

echo "sandbox clean — if JupyterLab is open, reload the browser tab and click Kernel -> Restart Kernel so old variables do not linger."
