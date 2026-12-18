#!/usr/bin/env python3
"""Fail when a CLAUDE.md, or a file one imports, is over Claude Code's limit.

Claude Code reads only the first 150,000 characters of a subdirectory CLAUDE.md
and of each file it imports with @, so a rule past that point goes unseen.
Counts characters, as `wc -m` does. ROOT checks another tree, for testing.
"""

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(os.environ.get("ROOT", Path(__file__).resolve().parent.parent))
MAX_CHARACTER_COUNT = 150_000
IMPORT_PATTERN = re.compile(r"^@(\S+)", re.MULTILINE)


def get_checked_paths() -> list[Path]:
    listed = subprocess.run(
        ["git", "ls-files", "*CLAUDE.md"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split()
    paths = []
    for name in listed:
        path = ROOT / name
        paths.append(path)
        for imported in IMPORT_PATTERN.findall(path.read_text(encoding="utf-8")):
            paths.append(path.parent / imported)
    return paths


def main() -> int:
    paths = get_checked_paths()
    if not paths:
        print("No CLAUDE.md found, so nothing was checked", file=sys.stderr)
        return 1
    over_limit = []
    for path in paths:
        character_count = len(path.read_text(encoding="utf-8"))
        print(f"{character_count:>9,} {path.relative_to(ROOT)}")
        if character_count > MAX_CHARACTER_COUNT:
            over_limit.append(path)
    for path in over_limit:
        print(
            f"{path.relative_to(ROOT)} is over {MAX_CHARACTER_COUNT:,} characters,"
            " so Claude Code cuts its end. Move reference text to a file read on demand.",
            file=sys.stderr,
        )
    return 1 if over_limit else 0


if __name__ == "__main__":
    sys.exit(main())
