#!/usr/bin/env python3
"""Basic descriptive statistics for compiled prompt fodder.

Accepts files and/or directories. Directories are scanned recursively for common
text formats. With no paths, reads UTF-8 text from standard input. This is a
lightweight descriptive report, not linguistic tokenization or semantic analysis.
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

TEXT_SUFFIXES = {
    ".txt", ".md", ".markdown", ".csv", ".tsv", ".json", ".jsonl",
    ".yaml", ".yml", ".toml", ".ini", ".cfg", ".xml", ".html", ".htm",
    ".rst", ".log",
}


def collect(paths: list[Path]) -> tuple[str, list[str]]:
    chunks: list[str] = []
    sources: list[str] = []
    for path in paths:
        candidates = (
            sorted(p for p in path.rglob("*") if p.is_file() and p.suffix.lower() in TEXT_SUFFIXES)
            if path.is_dir()
            else [path]
        )
        for candidate in candidates:
            if candidate.suffix.lower() not in TEXT_SUFFIXES and candidate != path:
                continue
            try:
                chunks.append(candidate.read_text(encoding="utf-8-sig"))
                sources.append(str(candidate))
            except (OSError, UnicodeError) as exc:
                print(f"SKIP {candidate}: {exc}", file=sys.stderr)
    return "\n\n".join(chunks), sources


def report(text: str, sources: list[str], top: int = 20) -> str:
    words = re.findall(r"\b[\w]+(?:['’][\w]+)*\b", text, flags=re.UNICODE)
    lines = text.splitlines()
    nonempty_lines = [line for line in lines if line.strip()]
    paragraphs = [p for p in re.split(r"\n\s*\n+", text) if p.strip()]
    chars_no_ws = sum(not ch.isspace() for ch in text)
    letters = sum(ch.isalpha() for ch in text)
    digits = sum(ch.isdigit() for ch in text)
    whitespace = sum(ch.isspace() for ch in text)
    punctuation = sum(not ch.isalnum() and not ch.isspace() for ch in text)
    word_lengths = [len(w) for w in words]
    frequencies = Counter(w.casefold() for w in words)

    out = [
        "PROMPT FODDER — BASIC STATISTICS",
        f"Sources read: {len(sources)}",
        f"Characters (including whitespace): {len(text)}",
        f"Characters (excluding whitespace): {chars_no_ws}",
        f"Letters: {letters}",
        f"Digits: {digits}",
        f"Punctuation / symbols: {punctuation}",
        f"Whitespace characters: {whitespace}",
        f"Words (simple regex count): {len(words)}",
        f"Unique words (case-insensitive): {len(frequencies)}",
        f"Lines: {len(lines)}",
        f"Non-empty lines: {len(nonempty_lines)}",
        f"Paragraph-like blocks: {len(paragraphs)}",
        f"Average word length: {(sum(word_lengths) / len(word_lengths)) if word_lengths else 0:.2f}",
        f"Average words per non-empty line: {(len(words) / len(nonempty_lines)) if nonempty_lines else 0:.2f}",
        "",
        f"TOP {top} WORDS (case-insensitive; no stop-word filtering):",
    ]
    out.extend(f"{word}\t{count}" for word, count in frequencies.most_common(top))
    out.extend(["", "SOURCES:"])
    out.extend(sources or ["(standard input)"])
    return "\n".join(out)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="*", type=Path, help="Text files and/or directories to scan.")
    parser.add_argument("--top", type=int, default=20, help="Number of frequent words to report.")
    args = parser.parse_args()
    if args.top < 0:
        parser.error("--top must be non-negative")
    if args.paths:
        text, sources = collect(args.paths)
    else:
        text, sources = sys.stdin.read(), []
    print(report(text, sources, args.top))


if __name__ == "__main__":
    main()
