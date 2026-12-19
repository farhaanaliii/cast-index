#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Propose recipe version bumps by comparing pinned tags with upstream.

Reads index/*.toml, lists upstream tags with git ls-remote, and prints
packages where a newer same-prefix version tag exists. Never edits files.
Exit 1 when a bump is proposed, 0 when everything is current.
"""

import re
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION = re.compile(r"(\d+(?:\.\d+)+)")


def version_key(tag: str) -> tuple[int, ...] | None:
    match = VERSION.search(tag)
    if not match:
        return None
    return tuple(int(part) for part in match.group(1).split("."))


def tag_prefix(tag: str) -> str:
    match = VERSION.search(tag)
    return tag[: match.start()] if match else tag


def upstream_tags(git: str) -> list[str]:
    out = subprocess.run(
        ["git", "ls-remote", "--tags", "--refs", git],
        capture_output=True, text=True, check=True,
    ).stdout
    return [line.split("refs/tags/", 1)[1] for line in out.splitlines() if "refs/tags/" in line]


def main() -> int:
    proposed = 0
    for recipe_path in sorted((ROOT / "index").glob("*.toml")):
        recipe = tomllib.loads(recipe_path.read_text())
        latest = max(recipe["versions"], key=lambda v: version_key(v["version"]) or ())
        if "tag" not in latest:
            print(f"{recipe['name']}: {latest['version']} rev-only, skipped")
            continue
        current = version_key(latest["version"])
        prefix = tag_prefix(latest["tag"])
        candidates = [
            tag for tag in upstream_tags(recipe["git"])
            if tag_prefix(tag) == prefix and version_key(tag) and version_key(tag) > current
            and "-" not in tag[VERSION.search(tag).end():]
        ]
        if candidates:
            newest = max(candidates, key=version_key)
            print(f"{recipe['name']}: {latest['version']} -> {newest} proposed")
            proposed += 1
        else:
            print(f"{recipe['name']}: {latest['version']} up to date")
    return 1 if proposed else 0


if __name__ == "__main__":
    sys.exit(main())
