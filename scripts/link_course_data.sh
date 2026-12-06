#!/usr/bin/env bash
# Make the datasets that live in notebooks/notes/course visible next to the notes
# (notebooks/notes), so each notebook finds them when you open it in JupyterLab.
#
# It creates relative symbolic links (demo_12_dataset -> course/demo_12_dataset, ...). Nothing is
# copied, files and links that already exist are left alone, and it is safe to run twice.
# Run it on the host (make link-data); the links also work inside the container because the
# whole notebooks/ folder is bind-mounted.
#
# `make test-notes` does not need these links: run_notes.py searches notebooks/notes/course itself.
set -euo pipefail

NOTES_DIR="${1:-$(cd "$(dirname "$0")/.." && pwd)/notebooks/notes}"
COURSE_DIR="$NOTES_DIR/course"

if [ ! -d "$COURSE_DIR" ]; then
  echo "no $COURSE_DIR: nothing to link"
  exit 0
fi

created=0
link() {  # link <path relative to NOTES_DIR>
  local rel="$1"
  if [ -e "$NOTES_DIR/$rel" ] || [ -L "$NOTES_DIR/$rel" ]; then
    echo "  keep   $rel (already there)"
  else
    mkdir -p "$(dirname "$NOTES_DIR/$rel")"
    # Relative target: from NOTES_DIR/<dir of rel> back up to NOTES_DIR, then into course/.
    local depth_prefix=""
    local d
    d="$(dirname "$rel")"
    while [ "$d" != "." ]; do depth_prefix="../$depth_prefix"; d="$(dirname "$d")"; done
    ln -s "${depth_prefix}course/$rel" "$NOTES_DIR/$rel"
    echo "  link   $rel -> ${depth_prefix}course/$rel"
    created=$((created + 1))
  fi
}

for src in "$COURSE_DIR"/demo_*_dataset; do
  [ -d "$src" ] && link "$(basename "$src")"
done
[ -f "$COURSE_DIR/mlutils.py" ] && link "mlutils.py"
# images/ stays a real folder in notes/ (demo 6 writes pictures there); link only the files that
# come with the course.
if [ -d "$COURSE_DIR/images" ]; then
  for f in "$COURSE_DIR"/images/*; do
    [ -f "$f" ] && link "images/$(basename "$f")"
  done
fi

echo "$created link(s) created in $NOTES_DIR"
