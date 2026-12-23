#!/usr/bin/env python3
"""Validate internal Markdown links, JSON configs, and forbidden placeholder text."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FENCE_RE = re.compile(r"^```|^~~~")
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
HEADING_RE = re.compile(r"^#{1,6}\s+(.+)$")
FORBIDDEN_PATTERNS = (
    re.compile(r"\bTODO\b"),
    re.compile(r"similar to above", re.IGNORECASE),
)


def github_slug(heading: str) -> str:
    text = heading.strip().lower()
    text = re.sub(r"[`*_~]", "", text)
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"\s+", "-", text.strip())
    return text


def collect_anchors(md_file: Path) -> set[str]:
    anchors: set[str] = set()
    in_fence = False
    for line in md_file.read_text(encoding="utf-8").splitlines():
        if FENCE_RE.match(line.strip()):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = HEADING_RE.match(line)
        if m:
            anchors.add(github_slug(m.group(1)))
    return anchors


def strip_fenced_blocks(text: str) -> list[tuple[int, str]]:
    out: list[tuple[int, str]] = []
    in_fence = False
    for idx, line in enumerate(text.splitlines(), start=1):
        if FENCE_RE.match(line.strip()):
            in_fence = not in_fence
            continue
        if not in_fence:
            out.append((idx, line))
    return out


def main() -> int:
    errors: list[str] = []
    md_files = sorted(
        p
        for p in ROOT.rglob("*")
        if p.is_file()
        and ".git" not in p.parts
        and p.suffix in (".md", ".mdc")
    )

    checked_links = 0
    for md in md_files:
        rel = md.relative_to(ROOT)
        raw = md.read_text(encoding="utf-8")
        for pat in FORBIDDEN_PATTERNS:
            for idx, line in enumerate(raw.splitlines(), start=1):
                if pat.search(line):
                    errors.append(f"{rel}:{idx} contains forbidden placeholder matching {pat.pattern!r}")

        for idx, line in strip_fenced_blocks(raw):
            # Replace inline code spans with placeholder token so `[`skill`](path)` still matches
            # while full inline-code examples like `` `[text](fake.md)` `` are ignored.
            scrubbed = re.sub(r"`[^`]*`", "CODE", line)
            for match in LINK_RE.finditer(scrubbed):
                target = match.group(1).strip()
                if not target or target.startswith(("http://", "https://", "mailto:", "file://")):
                    continue
                checked_links += 1
                path_part, sep, anchor = target.partition("#")
                target_path = md if not path_part else (md.parent / path_part).resolve()
                if not target_path.exists():
                    errors.append(f"{rel}:{idx} broken relative link -> {target!r}")
                    continue
                if sep and anchor and target_path.is_file() and target_path.suffix in (".md", ".mdc"):
                    anchors = collect_anchors(target_path)
                    if anchor.lower() not in anchors:
                        errors.append(
                            f"{rel}:{idx} broken heading anchor #{anchor} in {target_path.relative_to(ROOT)}"
                        )

    json_files = sorted(
        p for p in ROOT.rglob("*.json") if p.is_file() and ".git" not in p.parts
    )
    for jf in json_files:
        try:
            json.loads(jf.read_text(encoding="utf-8"))
        except ValueError as exc:
            errors.append(f"{jf.relative_to(ROOT)} invalid JSON: {exc}")

    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return 1

    print(
        f"OK: Verified {len(md_files)} Markdown files, {checked_links} internal links, "
        f"and {len(json_files)} JSON files with zero broken links or placeholders."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
