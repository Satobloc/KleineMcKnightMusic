#!/usr/bin/env python3
"""Build a 1,000-character field from random one/two-word pulls.

A document qualifies when its filename or readable body contains 'style(s)'
or 'genre(s)'. The Every Noise at Once / Everynoise documents are included
explicitly. Samples are drawn from anywhere in each qualifying document.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

TEXT_EXTENSIONS = {
    ".txt", ".md", ".markdown", ".csv", ".tsv", ".json", ".jsonl",
    ".yaml", ".yml", ".toml", ".ini", ".cfg", ".xml", ".html", ".htm",
    ".rst", ".log",
}
PDF_EXTENSION = ".pdf"
SKIP_NAMES = {".ds_store", "thumbs.db", "desktop.ini"}
EXCLUDED_HOPPERS = {"NO-PULL_REF_HOPPER"}
MAX_FILE_BYTES = 25 * 1024 * 1024
WORD_RE = re.compile(r"\b[\w]+(?:['’\-][\w]+)*\b", re.UNICODE)
EVERYNOISE_NAMES = {"every noise at once.pdf", "everynoiseintro.pdf"}
NO_PULL_HOPPER = "NO-PULL_REF_HOPPER"


@dataclass(frozen=True)
class Document:
    path: str
    text: str
    words: tuple[re.Match[str], ...]


def json_strings(value: object) -> Iterator[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from json_strings(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from json_strings(item)


def read_document(path: Path, suffix: str) -> str:
    if suffix == PDF_EXTENSION:
        from pypdf import PdfReader
        reader = PdfReader(str(path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    raw = path.read_text(encoding="utf-8-sig")
    if suffix == ".json":
        try:
            return "\n".join(json_strings(json.loads(raw)))
        except (json.JSONDecodeError, RecursionError):
            pass
    return raw


def load_documents(corpus: Path) -> tuple[list[Document], dict[str, list[str]]]:
    if not corpus.is_dir():
        raise SystemExit(f"Corpus directory not found: {corpus}")
    documents: list[Document] = []
    skipped: dict[str, list[str]] = {"oversized": [], "unreadable": [], "unsupported": []}
    for path in sorted(p for p in corpus.rglob("*") if p.is_file()):
        if path.name.lower() in SKIP_NAMES:
            continue
        relative = path.relative_to(corpus)
        rel = relative.as_posix()
        if relative.parts and relative.parts[0] in EXCLUDED_HOPPERS:
            continue
        suffix = path.suffix.lower()
        if suffix not in TEXT_EXTENSIONS and suffix != PDF_EXTENSION:
            skipped["unsupported"].append(rel)
            continue
        try:
            if path.stat().st_size > MAX_FILE_BYTES:
                skipped["oversized"].append(rel)
                continue
            text = read_document(path, suffix)
        except Exception as exc:
            print(f"SKIP unreadable {rel}: {exc}", file=sys.stderr)
            skipped["unreadable"].append(rel)
            continue

        if relative.parts and relative.parts[0] == NO_PULL_HOPPER:
            continue
        spans = tuple(WORD_RE.finditer(text))
        if not spans:
            continue
        documents.append(Document(rel, text, spans))
    return documents, skipped


def document_weight(document: Document) -> float:
    parts = Path(document.path).parts
    hopper = parts[0] if parts else ""
    if any("everynoise" in part.casefold() or "every noise" in part.casefold()
           for part in parts):
        return 16.0
    if hopper == "Genre_Hopper":
        return 8.0
    return 1.0


def weighted_document_choice(documents: list[Document], rng: random.Random) -> Document:
    return rng.choices(documents, weights=[document_weight(doc) for doc in documents], k=1)[0]


def sample_document(document: Document, rng: random.Random) -> str:
    spans = document.words
    width = rng.choice((1, 2)) if len(spans) > 1 else 1
    start = rng.randrange(0, len(spans) - width + 1)
    sample = document.text[spans[start].start():spans[start + width - 1].end()]
    # Styles is a single-line prompt field; normalize all source whitespace.
    return re.sub(r"\s+", " ", sample).strip()


def build_report(
    documents: list[Document], max_chars: int, rng: random.Random
) -> tuple[str, dict[str, object]]:
    if not documents:
        raise SystemExit("No qualifying style/genre documents found.")
    pieces: list[str] = []
    provenance: list[str] = []
    output = ""
    while len(output) < max_chars:
        document = weighted_document_choice(documents, rng)
        sample = sample_document(document, rng)
        separator = " " if output else ""
        remaining = max_chars - len(output) - len(separator)
        if len(sample) > remaining:
            one_word = rng.choice(document.words)
            sample = one_word.group()
        if len(sample) > remaining:
            eligible = [
                (doc, word) for doc in documents for word in doc.words
                if len(word.group()) <= remaining
            ]
            if not eligible:
                break
            document, word = rng.choices(
                eligible, weights=[document_weight(doc) for doc, _ in eligible], k=1
            )[0]
            sample = word.group()
        if not sample:
            break
        output += separator + sample
        pieces.append(sample)
        provenance.append(document.path)
    stats = {
        "target_characters": max_chars,
        "actual_characters": len(output),
        "sample_count": len(pieces),
        "qualifying_documents": len(documents),
        "everynoise_documents": [doc.path for doc in documents
                                 if "everynoise" in doc.path.casefold()
                                 or "every noise at once" in doc.path.casefold()],
        "samples": pieces,
        "sample_sources": provenance,
        "sampling_rule": "random contiguous spans of one or two words, drawn from every readable source-hopper document except NO-PULL_REF_HOPPER",
        "hopper_weighting": {"Genre_Hopper": 8, "EveryNoise_content": 16, "all_other_hoppers": 1},
    }
    return output, stats


def wrap_field(text: str, width: int = 105) -> str:
    """Insert hard line breaks at the visible-width limit without changing field content."""
    if width < 1:
        raise ValueError("width must be positive")
    return "\n".join(text[i:i + width] for i in range(0, len(text), width))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build a random one/two-word Styles field from all eligible source hoppers, weighted toward genres and EveryNoise."
    )
    parser.add_argument("--corpus", type=Path, default=Path("corpus"))
    parser.add_argument("--out", type=Path, default=Path("style_word_pulls"))
    parser.add_argument("--max-chars", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args()
    if not 1 <= args.max_chars <= 1000:
        parser.error("--max-chars must be between 1 and 1000")
    rng = random.Random(args.seed)
    documents, skipped = load_documents(args.corpus)
    output, stats = build_report(documents, args.max_chars, rng)
    stats.update({"seed": args.seed, "corpus": str(args.corpus), "skipped_files": skipped})
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "styles.txt").write_text(wrap_field(output, 105), encoding="utf-8")
    (args.out / "styles_manifest.json").write_text(
        json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Styles: {len(output)} characters")


if __name__ == "__main__":
    main()
