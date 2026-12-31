"""Validate the public documentation repository without third-party packages."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Sequence
from urllib.parse import unquote

_MARKDOWN_LINK = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
_WINDOWS_PATH = re.compile(r"(?<![\w+.-])[A-Za-z]:[\\/](?!/)")
_SKIPPED_PARTS = {".git", ".superpowers", "__pycache__"}
_FORBIDDEN_SUFFIXES = {".exe", ".dll", ".rsrc", ".js", ".css", ".html"}
_TEXT_SUFFIXES = {".md", ".json", ".py", ".txt"}


def _iter_files(root: Path):
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(root)
        if any(part in _SKIPPED_PARTS for part in relative.parts):
            continue
        if "superpowers" in relative.parts and "docs" in relative.parts:
            continue
        yield path, relative


def _github_slug(text: str) -> str:
    text = text.strip().lower()
    result = []
    for character in text:
        if character.isspace():
            result.append("-")
        elif character.isalnum() or character in "-_":
            result.append(character)
    return "".join(result)


def _heading_slugs(markdown: str) -> set[str]:
    slugs: dict[str, int] = {}
    for line in markdown.splitlines():
        match = re.match(r"^#{1,6}\s+(.+?)\s*#*\s*$", line)
        if not match:
            continue
        base = _github_slug(match.group(1))
        occurrence = slugs.get(base, 0)
        slugs[base] = occurrence + 1
    # The documentation currently has no duplicate headings. Counting the
    # values above catches accidental duplicates instead of accepting ambiguity.
    if any(count > 1 for count in slugs.values()):
        return set()
    return set(slugs)


def _validate_links(path: Path, relative: Path, text: str, root: Path, errors: list[str]) -> None:
    slugs = None
    for match in _MARKDOWN_LINK.finditer(text):
        target = match.group(1).strip()
        if target.startswith("<") and target.endswith(">"):
            target = target[1:-1]
        target = target.split(maxsplit=1)[0]
        if not target or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target):
            continue
        target_path, _, fragment = unquote(target).partition("#")
        linked = path if not target_path else (path.parent / target_path)
        try:
            resolved = linked.resolve()
            resolved.relative_to(root)
        except (OSError, ValueError):
            errors.append(f"{relative.as_posix()}: broken link outside repository -> {target}")
            continue
        if not resolved.is_file():
            errors.append(f"{relative.as_posix()}: broken link -> {target}")
            continue
        if fragment:
            if slugs is None:
                slugs = _heading_slugs(path.read_text(encoding="utf-8"))
            if target_path:
                try:
                    linked_slugs = _heading_slugs(resolved.read_text(encoding="utf-8"))
                except UnicodeDecodeError:
                    errors.append(f"{relative.as_posix()}: fragment target is not text -> {target}")
                    continue
            else:
                linked_slugs = slugs
            if fragment not in linked_slugs:
                errors.append(f"{relative.as_posix()}: broken heading fragment -> {target}")


def validate_repository(root: Path) -> list[str]:
    """Return human-readable validation errors for a public repository."""

    root = Path(root).resolve()
    errors: list[str] = []
    for path, relative in _iter_files(root):
        display_path = relative.as_posix()
        if ".tools" in relative.parts or path.suffix.lower() in _FORBIDDEN_SUFFIXES:
            errors.append(f"{display_path}: forbidden upstream artifact")
        if path.suffix.lower() not in _TEXT_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            errors.append(f"{display_path}: expected UTF-8 text")
            continue
        if _WINDOWS_PATH.search(text):
            errors.append(f"{display_path}: local path is not allowed")
        if path.suffix.lower() == ".md":
            _validate_links(path, relative, text, root, errors)
        elif path.suffix.lower() == ".json":
            try:
                json.loads(text)
            except json.JSONDecodeError as error:
                errors.append(f"{display_path}: invalid JSON at {error.lineno}:{error.colno}")
    return errors


def main(argv: Sequence[str] | None = None) -> int:
    arguments = list(sys.argv[1:] if argv is None else argv)
    if len(arguments) > 1:
        print("usage: validate_repo.py [repository]", file=sys.stderr)
        return 2
    root = Path(arguments[0]) if arguments else Path.cwd()
    errors = validate_repository(root)
    for error in errors:
        print(error, file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
