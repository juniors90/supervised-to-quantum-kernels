#!/usr/bin/env python
"""Execute the notebooks in notebooks/notes headless and print a PASS / FAIL / SKIP summary.

Why a separate script (and not scripts/run_notebooks.sh)?
  * The notes need data folders (demo_7_dataset/, demo_12_dataset/, ...). They are looked up in
    notebooks/notes and in notebooks/notes/course (where the course material lives). A notebook whose
    data or libraries are missing is SKIPPED, not failed. Use --strict to turn skips into failures
    once everything is in place.
  * Some notebooks write files next to themselves (demo 6 saves pictures in images/). They are run in a
    temporary copy, so your working tree stays clean and the sources are never modified. Executed
    copies are saved in --out-dir (default /tmp/executed/notes).
  * The original course notebooks in notebooks/notes/course are not executed; only the notes are.

What each notebook needs is declared in notebooks/notes/notes_manifest.json:
  top level
    "exclude_dirs":      folders that are never scanned for notebooks (default ["course"])
    "data_search_path":  folders (relative to notebooks/notes) searched for data and helper files,
                         first match wins (default [".", "course"])
  per notebook, under "notebooks"
    "requires":        files or folders that must exist in the search path
    "modules":         Python modules that must be importable
    "programs":        executables that must be on PATH (for example Graphviz's `dot`)
    "timeout":         seconds allowed for the whole notebook (default: --timeout)
    "network":         true if the notebook downloads data when it runs (skipped with --offline)
    "expected_errors": errors that are known and accepted, as a list of
                       {"cell_contains": "text in the cell's code", "ename": "FileNotFoundError"}
    "note":            free text shown by --list

Usage examples:
  python scripts/run_notes.py                      # run everything that can run
  python scripts/run_notes.py --list               # show what is ready and what is missing
  python scripts/run_notes.py --only demo_12       # name filter (can be repeated)
  python scripts/run_notes.py --strict             # missing data / libraries count as failures
  python scripts/run_notes.py --offline            # skip notebooks that download data

Exit status: 0 = no failures, 1 = at least one FAIL (or SKIP with --strict), 2 = usage error.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import shutil
import sys
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DEFAULT_NOTES = REPO / "notebooks" / "notes"
MANIFEST_NAME = "notes_manifest.json"
IGNORED_DIRS = {".ipynb_checkpoints", "__pycache__", ".git"}
DEFAULT_SETTINGS = {"exclude_dirs": ["course"], "data_search_path": [".", "course"]}


def natural_key(name: str):
    """demo_2_x sorts before demo_10_x."""
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", name)]


def load_manifest(notes_dir: Path) -> tuple[dict, dict]:
    """Return (settings, per-notebook entries). Exits with status 2 if the file is malformed."""
    settings = {k: list(v) for k, v in DEFAULT_SETTINGS.items()}
    path = notes_dir / MANIFEST_NAME
    if not path.exists():
        return settings, {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        entries = data.get("notebooks", {})
        if not isinstance(entries, dict):
            raise ValueError('"notebooks" must be an object')
        for key in settings:
            if key in data:
                value = data[key]
                if not (isinstance(value, list) and all(isinstance(x, str) for x in value)):
                    raise ValueError(f'"{key}" must be a list of strings')
                settings[key] = value
        return settings, entries
    except (ValueError, OSError) as exc:
        print(f"error: cannot read {path}: {exc}", file=sys.stderr)
        sys.exit(2)


def find_notebooks(notes_dir: Path, filters: list[str], exclude_dirs: list[str]) -> list[Path]:
    skip = IGNORED_DIRS | set(exclude_dirs)
    found = [
        p for p in notes_dir.rglob("*.ipynb")
        if not (set(p.relative_to(notes_dir).parts[:-1]) & skip)
    ]
    found.sort(key=lambda p: natural_key(str(p.relative_to(notes_dir))))
    if filters:
        found = [p for p in found if any(f.lower() in p.name.lower() for f in filters)]
    return found


def locate(rel: str, notes_dir: Path, search_path: list[str]) -> Path | None:
    """First existing notes_dir/<base>/<rel> for base in the search path."""
    for base in search_path:
        candidate = notes_dir / base / rel
        if candidate.exists():  # follows symlinks; a broken link counts as missing
            return candidate
    return None


def missing_prerequisites(entry: dict, notes_dir: Path, search_path: list[str], offline: bool) -> list[str]:
    """Human-readable list of what is missing for this notebook (empty list = ready to run)."""
    problems = []
    for rel in entry.get("requires", []):
        if locate(rel, notes_dir, search_path) is None:
            problems.append(f"file {rel}")
    for mod in entry.get("modules", []):
        try:
            found = importlib.util.find_spec(mod) is not None
        except (ImportError, ValueError):
            found = False
        if not found:
            problems.append(f"module {mod}")
    for prog in entry.get("programs", []):
        if shutil.which(prog) is None:
            problems.append(f"program {prog}")
    if offline and entry.get("network"):
        problems.append("network (--offline)")
    return problems


def copy_workdir(notes_dir: Path, work_dir: Path, search_path: list[str], exclude_dirs: list[str]) -> None:
    """Copy data and helper files (not the notebooks) from the search path to the scratch directory.

    Folders are copied in reverse order so that the first folder of the search path wins.
    Symbolic links are followed, so links created by scripts/link_course_data.sh work too.
    """
    for base in reversed(search_path):
        src = (notes_dir / base).resolve()
        if not src.is_dir():
            continue

        def ignore(directory, names, _src=src):
            drop = [n for n in names if n in IGNORED_DIRS or n.endswith(".ipynb")]
            if Path(directory).resolve() == notes_dir.resolve():
                drop += [n for n in names if n in exclude_dirs]
            return drop

        shutil.copytree(src, work_dir, ignore=ignore, dirs_exist_ok=True, ignore_dangling_symlinks=True)
    (work_dir / "images").mkdir(exist_ok=True)  # some notebooks save pictures there


def format_error(nb, cell: int | None, ename: str, evalue: str) -> str:
    first_line = ""
    if cell is not None:
        src = nb.cells[cell].source.strip().splitlines()
        first_line = f" | {src[0][:70]}" if src else ""
    return f"cell {cell}{first_line}\n      {ename}: {str(evalue)[:300]}"


def execute(nb_path: Path, work_dir: Path, out_dir: Path, timeout: int, expected: list[dict]) -> tuple[bool, str, str]:
    """Run one notebook. Returns (ok, detail, extra); detail is the output path or the failure."""
    import nbformat
    from nbclient import NotebookClient
    from nbclient.exceptions import CellExecutionError, CellTimeoutError

    nb = nbformat.read(nb_path, as_version=4)
    # kernel_name is forced: some notebooks carry a kernelspec name that only exists on the
    # machine where they were written. "python3" is the kernel installed with this environment.
    client = NotebookClient(
        nb,
        timeout=timeout,
        kernel_name="python3",
        resources={"metadata": {"path": str(work_dir)}},
        allow_errors=bool(expected),  # with expected errors, check them by hand after the run
    )
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / nb_path.name
    try:
        client.execute()
        tolerated, unexpected = [], []
        for i, cell in enumerate(nb.cells):
            if cell.cell_type != "code":
                continue
            for out in cell.get("outputs", []):
                if out.get("output_type") != "error":
                    continue
                accepted = any(
                    rule.get("cell_contains", "") in cell.source and rule.get("ename", out.ename) == out.ename
                    for rule in expected
                )
                (tolerated if accepted else unexpected).append((i, out))
        if not unexpected:
            nbformat.write(nb, target)
            cells = {i for i, _ in tolerated}  # one failing cell can print its error more than once
            extra = f" [expected error in {len(cells)} cell(s)]" if cells else ""
            return True, str(target), extra
        i, out = unexpected[0]
        detail = format_error(nb, i, out.ename, out.evalue)
    except CellTimeoutError:
        detail = f"timeout after {timeout}s"
    except CellExecutionError as exc:
        cell = next(
            (i for i, c in enumerate(nb.cells) if c.cell_type == "code"
             and any(o.get("output_type") == "error" for o in c.get("outputs", []))),
            None,
        )
        detail = format_error(nb, cell, exc.ename, exc.evalue)
    except Exception as exc:  # noqa: BLE001  (kernel died, import problems in nbclient, ...)
        detail = f"{type(exc).__name__}: {str(exc)[:300]}"
    nbformat.write(nb, out_dir / (nb_path.stem + ".failed.ipynb"))
    return False, detail, ""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--notes-dir", type=Path, default=DEFAULT_NOTES, help="default: notebooks/notes")
    ap.add_argument("--out-dir", type=Path, default=Path(os.environ.get("OUT_DIR", "/tmp/executed")) / "notes",
                    help="where executed copies are saved (default: $OUT_DIR or /tmp/executed, plus /notes)")
    ap.add_argument("--only", action="append", default=[], metavar="TEXT",
                    help="run only notebooks whose file name contains TEXT (repeatable)")
    ap.add_argument("--list", action="store_true", help="show status of each notebook and exit")
    ap.add_argument("--strict", action="store_true", help="count SKIP as failure")
    ap.add_argument("--offline", action="store_true", help="skip notebooks that download data")
    ap.add_argument("--timeout", type=int, default=3600, help="seconds per notebook (default 3600)")
    ap.add_argument("--keep-work", action="store_true", help="do not delete the temporary working copy")
    args = ap.parse_args()

    notes_dir = args.notes_dir.resolve()
    if not notes_dir.is_dir():
        print(f"error: {notes_dir} is not a directory", file=sys.stderr)
        return 2
    settings, manifest = load_manifest(notes_dir)
    exclude_dirs, search_path = settings["exclude_dirs"], settings["data_search_path"]
    every_notebook = find_notebooks(notes_dir, [], exclude_dirs)
    notebooks = find_notebooks(notes_dir, args.only, exclude_dirs)
    if not notebooks:
        what = f" matching {args.only}" if args.only else ""
        print(f"No notebooks{what} found in {notes_dir}")
        return 2 if args.only else 0

    unknown = sorted(set(manifest) - {p.name for p in every_notebook})
    if unknown and not args.only:
        print(f"note: {MANIFEST_NAME} lists notebooks that are not in the folder: {', '.join(unknown)}")

    if args.list:
        for nb in notebooks:
            entry = manifest.get(nb.name, {})
            missing = missing_prerequisites(entry, notes_dir, search_path, args.offline)
            status = "ready" if not missing else "missing: " + ", ".join(missing)
            extra = f"  -- {entry['note']}" if entry.get("note") else ""
            print(f"{nb.name:<40} {status}{extra}")
        return 0

    work_dir = Path(tempfile.mkdtemp(prefix="notes_run_"))
    copy_workdir(notes_dir, work_dir, search_path, exclude_dirs)
    # Quieter TensorFlow logs in the executed copies; results do not depend on it.
    os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
    results: list[tuple[str, str, str, float, str]] = []
    t_all = time.time()
    try:
        for nb in notebooks:
            entry = manifest.get(nb.name, {})
            missing = missing_prerequisites(entry, notes_dir, search_path, args.offline)
            if missing:
                detail = "missing " + ", ".join(missing)
                print(f">>> SKIP {nb.name}: {detail}", flush=True)
                results.append((nb.name, "SKIP", detail, 0.0, ""))
                continue
            print(f">>> Executing {nb.name}", flush=True)
            t0 = time.time()
            ok, detail, extra = execute(nb, work_dir, args.out_dir, int(entry.get("timeout", args.timeout)),
                                        entry.get("expected_errors", []))
            dt = time.time() - t0
            print(f"    {'PASS' if ok else 'FAIL'} in {dt:.0f}s{extra}" + ("" if ok else f": {detail}"), flush=True)
            results.append((nb.name, "PASS" if ok else "FAIL", "" if ok else detail, dt, extra))
    finally:
        if args.keep_work:
            print(f"working copy kept in {work_dir}")
        else:
            shutil.rmtree(work_dir, ignore_errors=True)

    counts = {k: sum(1 for r in results if r[1] == k) for k in ("PASS", "FAIL", "SKIP")}
    print("\n== Summary " + "=" * 60)
    for name, status, detail, dt, extra in results:
        tail = f"  ({dt:.0f}s){extra}" if status == "PASS" else ("  " + detail.splitlines()[-1].strip() if detail else "")
        print(f"  {status:<5} {name}{tail}")
    print(f"\n{counts['PASS']} passed, {counts['FAIL']} failed, {counts['SKIP']} skipped "
          f"in {time.time() - t_all:.0f}s. Executed copies: {args.out_dir}")
    if counts["SKIP"] and not args.strict:
        print("Skipped notebooks need the files / libraries listed above (see notebooks/notes/README.md); "
              "run with --strict to count them as failures.")
    failed = counts["FAIL"] > 0 or (args.strict and counts["SKIP"] > 0)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
