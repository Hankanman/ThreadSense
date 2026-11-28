#!/usr/bin/env python3
"""Fold ``changelog.d/`` fragments into ``CHANGELOG.md``.

Every change adds its own fragment file instead of editing ``CHANGELOG.md``,
so parallel pull requests never conflict over the changelog. The
``changelog`` GitHub Actions workflow runs this after each push to ``main``:
fragments are inserted at the top of ``## Unreleased`` (newest first, the
order the file already uses) and then deleted.

Fragment format: Markdown, usually one ``- `` bullet. Text that does not
start with a bullet is turned into one. Run locally with
``python3 tools/changelog_fragments.py`` (``--dry-run`` to preview).
Stdlib only.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
UNRELEASED = "## Unreleased"
SKIP = {"README.md", ".gitkeep"}


def fragment_paths(directory: Path) -> list[Path]:
    """Fragment files, oldest name first (names carry no meaning beyond uniqueness).

    Symlinks are skipped, so a fragment cannot pull another file's contents
    into the published changelog.
    """
    if not directory.is_dir():
        return []
    return sorted(p for p in directory.iterdir()
                  if p.is_file() and not p.is_symlink()
                  and p.suffix == ".md" and p.name not in SKIP)


def fragment_entry(text: str) -> str:
    """Normalise one fragment to Markdown bullet line(s)."""
    lines = [line.rstrip() for line in text.strip().splitlines()]
    if not lines:
        return ""
    if lines[0].startswith("- "):
        return "\n".join(lines)
    # Free text becomes one bullet; continuation lines are indented under it.
    return "\n".join(["- " + lines[0]] + [("  " + line) if line else "" for line in lines[1:]])


def insert_entries(changelog: str, entries: list[str]) -> str:
    """Insert entries at the top of ``## Unreleased`` (created if missing)."""
    block = "\n".join(entries)
    lines = changelog.splitlines()
    try:
        idx = next(i for i, line in enumerate(lines) if line.strip() == UNRELEASED)
    except StopIteration:
        # New section after the title (first line) or at the top.
        at = 1 if lines and lines[0].startswith("# ") else 0
        head, tail = lines[:at], lines[at:]
        while tail and not tail[0].strip():
            tail = tail[1:]
        new = head + ["", UNRELEASED, "", block] + ([""] + tail if tail else [])
        return "\n".join(new).lstrip("\n") + "\n"
    # Skip blank lines under the heading, then put the new block first.
    body = idx + 1
    while body < len(lines) and not lines[body].strip():
        body += 1
    new = lines[:idx + 1] + ["", block] + lines[body:]
    return "\n".join(new) + "\n"


def assemble(changelog_path: Path, fragment_dir: Path, *, dry_run: bool = False) -> list[Path]:
    """Fold fragments into the changelog; returns the fragments used."""
    paths = fragment_paths(fragment_dir)
    # Newest first, matching the existing changelog order.
    entries = [e for e in (fragment_entry(p.read_text(encoding="utf-8")) for p in reversed(paths)) if e]
    if not entries:
        return []
    updated = insert_entries(changelog_path.read_text(encoding="utf-8"), entries)
    if dry_run:
        sys.stdout.write(updated)
        return paths
    changelog_path.write_text(updated, encoding="utf-8")
    for path in paths:
        path.unlink()
    return paths


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--changelog", type=Path, default=ROOT / "CHANGELOG.md")
    parser.add_argument("--dir", type=Path, default=ROOT / "changelog.d")
    parser.add_argument("--dry-run", action="store_true", help="print the result, change nothing")
    args = parser.parse_args(argv)
    used = assemble(args.changelog, args.dir, dry_run=args.dry_run)
    print(f"{len(used)} fragment(s) folded into {args.changelog.name}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
