#!/usr/bin/env python3
"""One-line excuse entry: validate, then write entry.txt.

Pure standard library, deterministic, no network access. A line that
fails validation stops the program before any output file is created.
"""
import os
import sys
from pathlib import Path

THE_LINE = "It works on my machine — yours is just missing the 47 undocumented env vars, the exact Node version from March, and the sticky note that says 'never restart this server on a Friday'."
CHAR_CAP = 200
# Validation runs first; the staging file only appears for a good line.


def line_problem(line):
    """Describe why line cannot ship, or return None if it can."""
    if line is None or line.strip() == "":
        return "nothing to write: line is empty"
    if "\n" in line or "\r" in line:
        return "expected exactly one line"
    if len(line) > CHAR_CAP:
        return f"{len(line)} chars exceeds the {CHAR_CAP} cap"
    return None


def save_line(line, target_dir):
    """Persist line to target_dir/entry.txt via a staging file."""
    target_dir = Path(target_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    destination = target_dir / "entry.txt"
    staging = target_dir / ".entry-staging"
    body = line + "\n"
    try:
        staging.write_text(body, encoding="utf-8", newline="\n")
        staging.chmod(0o644)
        staging.replace(destination)
    except OSError as err:
        print(f"could not save {destination}: {err}", file=sys.stderr)
        staging.unlink(missing_ok=True)
        return 1
    if destination.read_text(encoding="utf-8", newline="\n") != body:
        print(f"saved file {destination} does not match the line", file=sys.stderr)
        return 1
    print(f"saved entry.txt ({len(line)} chars)")
    return 0


def start():
    problem = line_problem(THE_LINE)
    if problem is not None:
        print(problem, file=sys.stderr)
        return 1
    where = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return save_line(THE_LINE, where)


if __name__ == "__main__":
    raise SystemExit(start())
