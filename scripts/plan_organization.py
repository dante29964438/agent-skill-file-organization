#!/usr/bin/env python3
"""Build a reversible file-organization plan. This tool never moves files.

It scans a directory, classifies each file by extension, proposes a clean
destination under a category folder, flags exact duplicates (optionally, by
SHA-256), and writes a JSON plan a human or agent can review before applying.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

CATEGORIES = {
    "documents": {".pdf", ".doc", ".docx", ".odt", ".rtf", ".txt", ".md"},
    "spreadsheets": {".csv", ".tsv", ".xls", ".xlsx", ".ods"},
    "presentations": {".ppt", ".pptx", ".odp", ".key"},
    "images": {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".heic", ".tiff"},
    "audio": {".mp3", ".wav", ".m4a", ".flac", ".ogg"},
    "video": {".mp4", ".mov", ".mkv", ".webm", ".avi"},
    "archives": {".zip", ".tar", ".gz", ".bz2", ".xz", ".7z", ".rar"},
    "code": {".py", ".js", ".ts", ".html", ".css", ".json", ".yaml", ".yml", ".sh"},
}
EXT_TO_CATEGORY = {ext: cat for cat, exts in CATEGORIES.items() for ext in exts}


def category_for(path: Path) -> str:
    return EXT_TO_CATEGORY.get(path.suffix.lower(), "other")


def clean_name(path: Path) -> str:
    stem = path.stem.lower()
    stem = re.sub(r"[^a-z0-9]+", "-", stem).strip("-")
    if not stem:
        stem = "unnamed"
    return f"{stem}{path.suffix.lower()}"


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_plan(root: Path, recursive: bool = False,
               hash_duplicates: bool = False,
               include_hidden: bool = False) -> dict:
    root = root.resolve()
    if not root.is_dir():
        raise NotADirectoryError(f"not a directory: {root}")
    candidates = root.rglob("*") if recursive else root.iterdir()
    files = []
    for path in candidates:
        if not path.is_file() or path.is_symlink():
            continue
        rel = path.relative_to(root)
        if not include_hidden and any(part.startswith(".") for part in rel.parts):
            continue
        files.append(path)
    files.sort(key=lambda p: str(p.relative_to(root)).lower())

    # Exact-duplicate detection: same size first, then same hash.
    duplicate_of: dict[Path, Path] = {}
    if hash_duplicates:
        by_size: dict[int, list[Path]] = {}
        for path in files:
            by_size.setdefault(path.stat().st_size, []).append(path)
        for group in by_size.values():
            if len(group) < 2:
                continue
            seen: dict[str, Path] = {}
            for path in group:
                digest = sha256_of(path)
                if digest in seen:
                    duplicate_of[path] = seen[digest]
                else:
                    seen[digest] = path

    actions = []
    used: set[str] = set()
    counts: dict[str, int] = {}
    for path in files:
        rel = path.relative_to(root)
        category = category_for(path)
        counts[category] = counts.get(category, 0) + 1
        name = clean_name(path)
        destination = f"{category}/{name}"
        if destination in used:  # deterministic collision handling
            stem, suffix = Path(name).stem, Path(name).suffix
            n = 2
            while f"{category}/{stem}-{n}{suffix}" in used:
                n += 1
            destination = f"{category}/{stem}-{n}{suffix}"
        used.add(destination)
        action = {
            "source": str(rel),
            "destination": destination,
            "category": category,
            "reason": f"extension '{path.suffix.lower() or '(none)'}' maps to {category}",
            "already_organized": str(rel) == destination,
        }
        if path in duplicate_of:
            action["duplicate_of"] = str(duplicate_of[path].relative_to(root))
        actions.append(action)

    return {
        "version": 1,
        "root": str(root),
        "recursive": recursive,
        "hash_duplicates": hash_duplicates,
        "summary": {
            "total_files": len(actions),
            "by_category": dict(sorted(counts.items())),
            "duplicates": len(duplicate_of),
            "already_organized": sum(1 for a in actions if a["already_organized"]),
        },
        "actions": actions,
        "note": "Plan only: no files were moved. Review, then apply with a manifest so every move can be undone.",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", help="directory to scan")
    parser.add_argument("--recursive", action="store_true",
                        help="scan subdirectories too (default: top level only)")
    parser.add_argument("--hash-duplicates", action="store_true",
                        help="flag exact duplicates by SHA-256 (slower on large files)")
    parser.add_argument("--include-hidden", action="store_true",
                        help="include dotfiles and files under dot-directories")
    parser.add_argument("--output", "-o", help="write JSON plan here instead of stdout")
    args = parser.parse_args(argv)
    try:
        plan = build_plan(Path(args.root), recursive=args.recursive,
                          hash_duplicates=args.hash_duplicates,
                          include_hidden=args.include_hidden)
    except (NotADirectoryError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    text = json.dumps(plan, indent=2) + "\n"
    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
        print(f"wrote plan for {plan['summary']['total_files']} file(s) to {args.output}")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
