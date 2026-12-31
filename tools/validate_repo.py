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
_ALLOWED_TEXT_SUFFIXES = {".md", ".json", ".py", ".txt"}
_ALLOWED_EXTENSIONLESS_NAMES = {"LICENSE", "COPYING", "NOTICE", ".gitignore"}
_ABSOLUTE_CLAIMS = (
    re.compile(r"\bRAM Guard nikdy nečte (?:uložená )?hesla\b", re.IGNORECASE),
    re.compile(r"\bKick se (?:určitě|vždy) (?:ne)?aktivuje\b", re.IGNORECASE),
    re.compile(r"\bRAM Guard vypíná (?:Windows )?Defender\b(?![“”\"'])", re.IGNORECASE),
    re.compile(r"\bOdinstalace (?:kompletně )?(?:vše|všechno) odstraní\b", re.IGNORECASE),
    re.compile(r"\bKilo AI \(opt-in", re.IGNORECASE),
)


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
                except OSError as error:
                    errors.append(f"{relative.as_posix()}: read error -> {target}: {error}")
                    continue
            else:
                linked_slugs = slugs
            if fragment not in linked_slugs:
                errors.append(f"{relative.as_posix()}: broken heading fragment -> {target}")


def validate_repository(root: Path) -> list[str]:
    """Return human-readable validation errors for a public repository."""

    root = Path(root).resolve()
    if not root.exists():
        return [f"{root.as_posix()}: repository does not exist"]
    if not root.is_dir():
        return [f"{root.as_posix()}: repository is not a directory"]

    errors: list[str] = []
    try:
        for path, relative in _iter_files(root):
            display_path = relative.as_posix()
            suffix = path.suffix.lower()
            is_allowed_text = suffix in _ALLOWED_TEXT_SUFFIXES or path.name in _ALLOWED_EXTENSIONLESS_NAMES
            if ".tools" in relative.parts or suffix in _FORBIDDEN_SUFFIXES:
                errors.append(f"{display_path}: forbidden upstream artifact")
                continue
            if not is_allowed_text:
                errors.append(f"{display_path}: unapproved public file type (review required)")
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                errors.append(f"{display_path}: expected UTF-8 text")
                continue
            except OSError as error:
                errors.append(f"{display_path}: read error: {error}")
                continue
            if _WINDOWS_PATH.search(text):
                errors.append(f"{display_path}: local path is not allowed")
            if suffix == ".md":
                for pattern in _ABSOLUTE_CLAIMS:
                    if pattern.search(text):
                        errors.append(f"{display_path}: unsupported absolute claim: {pattern.pattern}")
                _validate_links(path, relative, text, root, errors)
            elif suffix == ".json":
                try:
                    json.loads(text)
                except json.JSONDecodeError as error:
                    errors.append(f"{display_path}: invalid JSON at {error.lineno}:{error.colno}")
    except OSError as error:
        errors.append(f"{root.as_posix()}: read error: {error}")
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
