#!/usr/bin/env python3
"""Sentence-level hopper sampler with balanced document weighting.

Default run: one sentence from each immediate hopper directory.
Document selection mixes uniform-document and corpus-volume probabilities:
  P(document) = (1-mix)/N_documents + mix*(document_sentence_count/total_sentences)
Thus large documents matter, but cannot simply dominate; tiny documents do not
receive a guaranteed appearance. Additional draws from a hopper prefer distinct
documents until every eligible document has been used.
"""
from __future__ import annotations

import argparse
import json
import random
import re
from collections import Counter
from pathlib import Path

TEXT_EXTENSIONS = {
    ".txt", ".md", ".markdown", ".csv", ".tsv", ".json", ".jsonl",
    ".yaml", ".yml", ".toml", ".ini", ".cfg", ".xml", ".html", ".htm",
    ".rst", ".log",
}
SKIP_NAMES = {".ds_store", "thumbs.db", "desktop.ini", "gitignore.txt"}
MAX_FILE_BYTES = 25 * 1024 * 1024
SENTENCE_SPLIT = re.compile(r"(?<=[.!?])(?:[\"”’)]*)\\s+(?=[A-Z0-9“‘\"'])")

def text_leaves(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from text_leaves(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from text_leaves(item)

def sentence_like(value: str) -> bool:
    value = value.strip().lstrip("-*• ").strip()
    if len(value) < 12 or len(value.split()) > 60:
        return False
    if re.match(r'^(https?://|www\\.)', value, re.I):
        return False
    if re.search(r'"?[_a-zA-Z][\\w-]*"?\\s*:\\s*[^ ]+[,}]?
        try:
            parsed = json.loads(text)
            leaves = list(text_leaves(parsed))
            if leaves:
                return [s.strip() for leaf in leaves for s in split_source(leaf, ".txt") if s.strip()]
        except (json.JSONDecodeError, RecursionError):
            pass
    if suffix in {".csv", ".tsv"}:
        import csv
        import io
        try:
            rows = csv.reader(io.StringIO(text), delimiter="\\t" if suffix == ".tsv" else ",")
            return ["; ".join(c.strip() for c in row if c.strip()) for row in rows
                    if any(c.strip() for c in row)]
        except csv.Error:
            pass
    # Keep paragraph boundaries as sentence candidates; never silently rewrite.
    paragraphs = re.split(r"\\n\\s*\\n+", text.replace("\\r\\n", "\\n").replace("\\r", "\\n"))
    out = []
    for paragraph in paragraphs:
        paragraph = paragraph.strip()
        if not paragraph:
            continue
        # One sentence per candidate; preserve punctuation and wording.
        parts = SENTENCE_SPLIT.split(paragraph)
        out.extend(part.strip() for part in parts if sentence_like(part))
    return out

def load_documents(corpus: Path):
    if not corpus.is_dir():
        raise SystemExit(f"Corpus directory not found: {corpus}")
    hoppers = {}
    for hopper_dir in sorted(p for p in corpus.iterdir() if p.is_dir()):
        docs = []
        for path in sorted(hopper_dir.rglob("*")):
            if not path.is_file() or path.name.lower() in SKIP_NAMES:
                continue
            if path.suffix.lower() not in TEXT_EXTENSIONS:
                # Binary file names are useful seeds, but remain clearly labelled.
                candidate = re.sub(r"[_-]+", " ", path.stem).strip()
                if candidate:
                    docs.append({"path": path.relative_to(corpus).as_posix(),
                                 "sentences": [candidate], "kind": "filename"})
                continue
            try:
                if path.stat().st_size > MAX_FILE_BYTES:
                    continue
                raw = path.read_text(encoding="utf-8-sig")
            except (OSError, UnicodeError):
                continue
            sentences = split_source(raw, path.suffix.lower())
            sentences = [s for s in sentences if sentence_like(s)]
            if sentences:
                docs.append({"path": path.relative_to(corpus).as_posix(),
                             "sentences": sentences, "kind": "text"})
        if docs:
            hoppers[hopper_dir.name] = docs
    return hoppers

def choose_document(docs, rng, volume_mix):
    n = len(docs)
    counts = [len(d["sentences"]) for d in docs]
    total = sum(counts)
    weights = [(1-volume_mix)/n + volume_mix*(count/total) for count in counts]
    return rng.choices(range(n), weights=weights, k=1)[0]

def draw_hopper(docs, count, rng, volume_mix):
    remaining = list(docs)
    pulls = []
    for _ in range(min(count, sum(len(d["sentences"]) for d in remaining))):
        if not remaining:
            remaining = list(docs)
        idx = choose_document(remaining, rng, volume_mix)
        doc = remaining.pop(idx)  # distinct documents first within this hopper
        sentence = rng.choice(doc["sentences"])
        pulls.append({"source": doc["path"], "kind": doc["kind"], "sentence": sentence,
                      "sentence_count_in_source": len(doc["sentences"])})
    return pulls

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--corpus", type=Path, default=Path("corpus"))
    ap.add_argument("--out", type=Path, default=Path("hopper_pulls/one_sentence_per_hopper"))
    ap.add_argument("--per-hopper", type=int, default=1)
    ap.add_argument("--volume-mix", type=float, default=0.5,
                    help="0=uniform documents; 1=uniform sentences across documents; default=balanced 50/50")
    ap.add_argument("--seed", type=int, default=None)
    args = ap.parse_args()
    if args.per_hopper < 1 or not 0 <= args.volume_mix <= 1:
        ap.error("--per-hopper must be >=1 and --volume-mix must be between 0 and 1")
    rng = random.Random(args.seed)
    hoppers = load_documents(args.corpus)
    if not hoppers:
        raise SystemExit("No eligible hopper documents found.")
    results = {}
    for name, docs in hoppers.items():
        results[name] = draw_hopper(docs, args.per_hopper, rng, args.volume_mix)
    args.out.mkdir(parents=True, exist_ok=True)
    lines = []
    for hopper, pulls in results.items():
        lines.append(f"## {hopper}")
        for pull in pulls:
            lines.append(f"[{pull['source']}] {pull['sentence']}")
        lines.append("")
    (args.out / "pulls.txt").write_text("\\n".join(lines), encoding="utf-8")
    manifest = {
        "sampler": "rhyme_association_pull.py",
        "seed": args.seed,
        "per_hopper": args.per_hopper,
        "document_volume_mix": args.volume_mix,
        "weighting": "P(document)=(1-mix)/N_documents + mix*(document_sentence_count/total_sentences)",
        "distinct_document_preference": "without replacement within each hopper until all eligible documents have been used",
        "hopper_document_counts": {h: len(d) for h, d in hoppers.items()},
        "hopper_sentence_counts": {h: sum(len(x["sentences"]) for x in d) for h, d in hoppers.items()},
        "pulls": results,
        "limitations": [
            "Sentence splitting is heuristic and preserves source text; abbreviations and unusual punctuation can be mis-split.",
            "JSON string leaves are sampled; binary files contribute filename stems only.",
            "Immediate files directly under corpus/ are not hoppers; only immediate subdirectories are sampled.",
            "The corpus directory may be a curated subset, not the complete private archive."
        ]
    }
    (args.out / "pull_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Sampled {sum(len(v) for v in results.values())} sentences from {len(results)} hoppers.")
    print(f"Output: {args.out}")

if __name__ == "__main__":
    main()
, value) and len(value.split()) < 12:
        return False
    if re.search(r'\\b(?:[0-9a-f]{20,}|SNC-[A-Z0-9]+)\\b', value, re.I):
        return False
    if value.count("_") > 1 or value.count("{") or value.count("}"):
        return False
    if re.fullmatch(r'[A-Z0-9_. -]+', value) and len(value.split()) < 4:
        return False
    return True

def split_source(text: str, suffix: str) -> list[str]:
    # Some exports are JSON stored under .txt/.md names; detect their structure.
    if suffix == ".json" or text.lstrip().startswith(("{", "[")):
        try:
            parsed = json.loads(text)
            leaves = list(text_leaves(parsed))
            if leaves:
                return [s.strip() for leaf in leaves for s in split_source(leaf, ".txt") if s.strip()]
        except (json.JSONDecodeError, RecursionError):
            pass
    if suffix in {".csv", ".tsv"}:
        import csv
        import io
        try:
            rows = csv.reader(io.StringIO(text), delimiter="\\t" if suffix == ".tsv" else ",")
            return ["; ".join(c.strip() for c in row if c.strip()) for row in rows
                    if any(c.strip() for c in row)]
        except csv.Error:
            pass
    # Keep paragraph boundaries as sentence candidates; never silently rewrite.
    paragraphs = re.split(r"\\n\\s*\\n+", text.replace("\\r\\n", "\\n").replace("\\r", "\\n"))
    out = []
    for paragraph in paragraphs:
        paragraph = paragraph.strip()
        if not paragraph:
            continue
        # One sentence per candidate; preserve punctuation and wording.
        parts = SENTENCE_SPLIT.split(paragraph)
        out.extend(part.strip() for part in parts if part.strip())
    return out

def load_documents(corpus: Path):
    if not corpus.is_dir():
        raise SystemExit(f"Corpus directory not found: {corpus}")
    hoppers = {}
    for hopper_dir in sorted(p for p in corpus.iterdir() if p.is_dir()):
        docs = []
        for path in sorted(hopper_dir.rglob("*")):
            if not path.is_file() or path.name.lower() in SKIP_NAMES:
                continue
            if path.suffix.lower() not in TEXT_EXTENSIONS:
                # Binary file names are useful seeds, but remain clearly labelled.
                candidate = re.sub(r"[_-]+", " ", path.stem).strip()
                if candidate:
                    docs.append({"path": path.relative_to(corpus).as_posix(),
                                 "sentences": [candidate], "kind": "filename"})
                continue
            try:
                if path.stat().st_size > MAX_FILE_BYTES:
                    continue
                raw = path.read_text(encoding="utf-8-sig")
            except (OSError, UnicodeError):
                continue
            sentences = split_source(raw, path.suffix.lower())
            sentences = [s for s in sentences if s]
            if sentences:
                docs.append({"path": path.relative_to(corpus).as_posix(),
                             "sentences": sentences, "kind": "text"})
        if docs:
            hoppers[hopper_dir.name] = docs
    return hoppers

def choose_document(docs, rng, volume_mix):
    n = len(docs)
    counts = [len(d["sentences"]) for d in docs]
    total = sum(counts)
    weights = [(1-volume_mix)/n + volume_mix*(count/total) for count in counts]
    return rng.choices(range(n), weights=weights, k=1)[0]

def draw_hopper(docs, count, rng, volume_mix):
    remaining = list(docs)
    pulls = []
    for _ in range(min(count, sum(len(d["sentences"]) for d in remaining))):
        if not remaining:
            remaining = list(docs)
        idx = choose_document(remaining, rng, volume_mix)
        doc = remaining.pop(idx)  # distinct documents first within this hopper
        sentence = rng.choice(doc["sentences"])
        pulls.append({"source": doc["path"], "kind": doc["kind"], "sentence": sentence,
                      "sentence_count_in_source": len(doc["sentences"])})
    return pulls

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--corpus", type=Path, default=Path("corpus"))
    ap.add_argument("--out", type=Path, default=Path("hopper_pulls/one_sentence_per_hopper"))
    ap.add_argument("--per-hopper", type=int, default=1)
    ap.add_argument("--volume-mix", type=float, default=0.5,
                    help="0=uniform documents; 1=uniform sentences across documents; default=balanced 50/50")
    ap.add_argument("--seed", type=int, default=None)
    args = ap.parse_args()
    if args.per_hopper < 1 or not 0 <= args.volume_mix <= 1:
        ap.error("--per-hopper must be >=1 and --volume-mix must be between 0 and 1")
    rng = random.Random(args.seed)
    hoppers = load_documents(args.corpus)
    if not hoppers:
        raise SystemExit("No eligible hopper documents found.")
    results = {}
    for name, docs in hoppers.items():
        results[name] = draw_hopper(docs, args.per_hopper, rng, args.volume_mix)
    args.out.mkdir(parents=True, exist_ok=True)
    lines = []
    for hopper, pulls in results.items():
        lines.append(f"## {hopper}")
        for pull in pulls:
            lines.append(f"[{pull['source']}] {pull['sentence']}")
        lines.append("")
    (args.out / "pulls.txt").write_text("\\n".join(lines), encoding="utf-8")
    manifest = {
        "sampler": "rhyme_association_pull.py",
        "seed": args.seed,
        "per_hopper": args.per_hopper,
        "document_volume_mix": args.volume_mix,
        "weighting": "P(document)=(1-mix)/N_documents + mix*(document_sentence_count/total_sentences)",
        "distinct_document_preference": "without replacement within each hopper until all eligible documents have been used",
        "hopper_document_counts": {h: len(d) for h, d in hoppers.items()},
        "hopper_sentence_counts": {h: sum(len(x["sentences"]) for x in d) for h, d in hoppers.items()},
        "pulls": results,
        "limitations": [
            "Sentence splitting is heuristic and preserves source text; abbreviations and unusual punctuation can be mis-split.",
            "JSON string leaves are sampled; binary files contribute filename stems only.",
            "Immediate files directly under corpus/ are not hoppers; only immediate subdirectories are sampled.",
            "The corpus directory may be a curated subset, not the complete private archive."
        ]
    }
    (args.out / "pull_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Sampled {sum(len(v) for v in results.values())} sentences from {len(results)} hoppers.")
    print(f"Output: {args.out}")

if __name__ == "__main__":
    main()
