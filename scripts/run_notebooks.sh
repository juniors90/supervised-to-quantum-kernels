#!/usr/bin/env bash
# Execute notebooks headless. Usage: scripts/run_notebooks.sh notebooks/01_*.ipynb ...
# Executed copies go to $OUT_DIR (default /tmp/executed); sources are never modified.
set -euo pipefail

OUT_DIR="${OUT_DIR:-/tmp/executed}"
mkdir -p "$OUT_DIR"

if [ "$#" -eq 0 ]; then
  echo "usage: $0 <notebook.ipynb> [...]" >&2
  exit 2
fi

for nb in "$@"; do
  echo ">>> Executing $nb"
  jupyter nbconvert --to notebook --execute \
    --ExecutePreprocessor.timeout=900 \
    --output-dir "$OUT_DIR" "$nb"
done
echo "All notebooks executed successfully."
