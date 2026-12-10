#!/usr/bin/env python3
"""Explore random one- and two-word samples from style-related corpus documents.

A document qualifies when its readable body contains the whole word 'genres'
or 'styles' (case-insensitive). Sampling is deliberately not restricted to the
matching sentence: words are drawn from anywhere in each qualifying document.
Generated pulls and statistics are local working artifacts.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import re
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

TEXT_EXTENSIONS = {
    ".txt", ".md", ".markdown", ".csv", ".tsv", ".json", ".jsonl",
    ".yaml", ".yml", ".toml", ".ini", ".cfg", ".xml", ".html", ".htm",
    ".rst", ".log",
}
SKIP_NAMES = {".ds_store", "thumbs.db", "desktop.ini"}
MAX_FILE_BYTES = 25 * 1024 * 1024
TERM_RE = re.compile(r"\b(?:genres|styles)\b", re.IGNORECASE)
WORD_RE = re.compile(r"\b[\w]+(?:['’\-][\w]+)*\b", re.UNICODE)


@dataclass(frozen=True)
class Document:
    path: str
    text: str
    words: tuple[re.Match[str], ...]
    term_counts: dict[str, int]


def json_strings(value: object) -> Iterator[str]:
    """Yield JSON string leaves, excluding structural property names."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from json_strings(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from json_strings(item)


def readable_text(raw: str, suffix: str) -> str:
    """Flatten JSON string values while retaining ordinary text verbatim."""
    if suffix == ".json":
        try:
            parsed = json.loads(raw)
        except (json.JSONDecodeError, RecursionError):
            pass
        else:
            return "\n".join(json_strings(parsed))
    return raw


def load_documents(corpus: Path) -> tuple[list[Document], dict[str, list[str]]]:
    if not corpus.is_dir():
        raise SystemExit(f"Corpus directory not found: {corpus}")
    documents: list[Document] = []
    skipped: dict[str, list[str]] = {"oversized": [], "unreadable": [], "unsupported": []}
    for path in sorted(p for p in corpus.rglob("*") if p.is_file()):
        if path.name.lower() in SKIP_NAMES:
            continue
        suffix = path.suffix.lower()
        rel = path.relative_to(corpus).as_posix()
        if suffix not in TEXT_EXTENSIONS:
            skipped["unsupported"].append(rel)
            continue
        try:
            if path.stat().st_size > MAX_FILE_BYTES:
                skipped["oversized"].append(rel)
                continue
            raw = path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as exc:
            print(f"SKIP unreadable {rel}: {exc}", file=sys.stderr)
            skipped["unreadable"].append(rel)
            continue

        text = readable_text(raw, suffix)
        if not TERM_RE.search(text):
            continue
        spans = tuple(WORD_RE.finditer(text))
        if not spans:
            continue
        counts = {
            term: len(re.findall(rf"\b{term}\b", text, re.IGNORECASE))
            for term in ("genre", "genres", "style", "styles")
        }
        documents.append(Document(rel, text, spans, counts))
    return documents, skipped


def allocate_samples(document_count: int, total: int, rng: random.Random) -> list[int]:
    """Balance pulls evenly; randomly distribute the remainder."""
    if document_count == 0:
        return []
    base, remainder = divmod(total, document_count)
    quotas = [base] * document_count
    for index in rng.sample(range(document_count), remainder):
        quotas[index] += 1
    return quotas


def sample_document(document: Document, count: int, rng: random.Random) -> list[str]:
    """Draw contiguous one- or two-word spans across the entire document."""
    spans = document.words
    if not spans or count <= 0:
        return []
    samples: list[str] = []
    for _ in range(count):
        width = rng.choice((1, 2)) if len(spans) > 1 else 1
        start = rng.randrange(0, len(spans) - width + 1)
        samples.append(document.text[spans[start].start():spans[start + width - 1].end()])
    return samples


def build_report(documents: list[Document], count: int, rng: random.Random) -> tuple[str, dict[str, object]]:
    quotas = allocate_samples(len(documents), count, rng)
    sections: list[str] = []
    rows: list[dict[str, object]] = []
    for document, quota in zip(documents, quotas):
        pulls = sample_document(document, quota, rng)
        if not pulls:
            continue
        sections.append(f"## {document.path}\n" + ", ".join(pulls))
        total_words = len(document.words)
        term_total = sum(document.term_counts.values())
        rows.append({
            "document": document.path,
            "sample_count": len(pulls),
            "word_count": total_words,
            "term_counts": document.term_counts,
            "genre_style_term_occurrences": term_total,
            "occurrences_per_1000_words": round(term_total * 1000 / total_words, 3),
        })
    stats = {
        "requested_samples": count,
        "actual_samples": sum(int(row["sample_count"]) for row in rows),
        "qualifying_documents": len(documents),
        "documents": rows,
        "corpus_totals": {
            "word_count": sum(len(doc.words) for doc in documents),
            "genre_style_term_occurrences": sum(sum(doc.term_counts.values()) for doc in documents),
        },
        "sampling_note": (
            "Samples are random contiguous one- or two-word spans drawn from anywhere "
            "in each qualifying document; qualification uses whole-word 'genres' or "
            "'styles' matches and does not constrain sample locations. Sampling is "
            "with replacement."
        ),
    }
    return "\n\n".join(sections) + ("\n" if sections else ""), stats


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Randomly sample one- and two-word sequences from documents mentioning genres/styles."
    )
    parser.add_argument("--corpus", type=Path, default=Path("corpus"))
    parser.add_argument("--out", type=Path, default=Path("style_word_pulls"))
    parser.add_argument("--count", type=int, choices=(200, 500), default=200,
                        help="Total number of word/phrase samples (default: 200)")
    parser.add_argument("--seed", type=int, default=None,
                        help="Optional seed for reproducible sampling")
    args = parser.parse_args()
    if args.count < 1:
        raise SystemExit("--count must be positive")

    rng = random.Random(args.seed)
    documents, skipped = load_documents(args.corpus)
    if not documents:
        raise SystemExit("No readable documents containing whole-word 'genres' or 'styles' found.")
    pulls, stats = build_report(documents, args.count, rng)
    stats.update({"seed": args.seed, "corpus": str(args.corpus), "skipped_files": skipped})
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "random_style_word_samples.txt").write_text(pulls, encoding="utf-8")
    (args.out / "genre_style_density.json").write_text(
        json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Qualifying documents: {len(documents)}")
    print(f"Samples written: {stats['actual_samples']}/{args.count}")
    print(f"Outputs: {args.out.resolve()}")


if __name__ == "__main__":
    main()
