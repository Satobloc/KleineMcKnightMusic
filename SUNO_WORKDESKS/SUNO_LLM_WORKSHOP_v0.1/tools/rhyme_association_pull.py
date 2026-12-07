#!/usr/bin/env python3
"""Sentence-level sampler for the Suno prompt hoppers.

The first pass samples one sentence from one randomly selected document in
each immediate hopper directory. Document selection blends uniform-document
sampling with sentence-volume weighting. Extra draws prefer unused documents.

Rhyme and association helpers are deliberately conservative prototypes:
rhyme uses a spelling-based tail key (not a phonetic dictionary), while
association uses shared content words (not semantic embeddings). They are
candidate generators, not claims of true phonetic/semantic equivalence.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import string
from collections import Counter
from pathlib import Path

TEXT_EXTENSIONS = {
    ".txt", ".md", ".markdown", ".csv", ".tsv", ".json", ".jsonl",
    ".yaml", ".yml", ".toml", ".ini", ".cfg", ".xml", ".html", ".htm",
    ".rst", ".log",
}
SKIP_NAMES = {".ds_store", "thumbs.db", "desktop.ini", "gitignore.txt"}
MAX_FILE_BYTES = 25 * 1024 * 1024
SENTENCE_SPLIT = re.compile(r'(?<=[.!?])(?:["”’)]*)\s+(?=[A-Z0-9“‘"\'])')
WORD = re.compile(r"[A-Za-z][A-Za-z'’-]*")
STOP = set("""a an and are as at be been but by for from had has have he her hers
him his i if in into is it its me my of on or our ours she so than that the
their them they this to was we were what when where which who will with you
your""".split())


def json_leaves(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from json_leaves(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from json_leaves(item)


def sentence_like(text: str) -> bool:
    s = text.strip().lstrip("-*• ").strip()
    if len(s) < 12 or len(s.split()) > 60:
        return False
    if re.match(r"^(https?://|www\.)", s, re.I):
        return False
    if re.fullmatch(r"[A-Z0-9_. -]+", s) and len(s.split()) < 4:
        return False
    if s.count("{") or s.count("}") or s.count("_") > 1:
        return False
    return True


def split_source(raw: str, suffix: str) -> list[str]:
    if suffix == ".json" or raw.lstrip().startswith(("{", "[")):
        try:
            parsed = json.loads(raw)
            leaves = list(json_leaves(parsed))
            if leaves:
                return [s for leaf in leaves for s in split_source(leaf, ".txt")]
        except (json.JSONDecodeError, RecursionError):
            pass
    if suffix in {".csv", ".tsv"}:
        import csv
        import io
        try:
            rows = csv.reader(io.StringIO(raw), delimiter="\t" if suffix == ".tsv" else ",")
            return ["; ".join(c.strip() for c in row if c.strip())
                    for row in rows if any(c.strip() for c in row)]
        except csv.Error:
            pass
    out = []
    for paragraph in re.split(r"\n\s*\n+", raw.replace("\r\n", "\n").replace("\r", "\n")):
        paragraph = paragraph.strip()
        if paragraph:
            out.extend(x.strip() for x in SENTENCE_SPLIT.split(paragraph) if x.strip())
    return out


def load_hoppers(corpus: Path):
    if not corpus.is_dir():
        raise SystemExit(f"Corpus directory not found: {corpus}")
    hoppers = {}
    for hopper_dir in sorted(p for p in corpus.iterdir() if p.is_dir()):
        docs = []
        for path in sorted(hopper_dir.rglob("*")):
            if not path.is_file() or path.name.lower() in SKIP_NAMES:
                continue
            if path.suffix.lower() not in TEXT_EXTENSIONS:
                label = re.sub(r"[_-]+", " ", path.stem).strip()
                if label:
                    docs.append({"path": path.relative_to(corpus).as_posix(),
                                 "sentences": [label], "kind": "filename"})
                continue
            try:
                if path.stat().st_size > MAX_FILE_BYTES:
                    continue
                raw = path.read_text(encoding="utf-8-sig")
            except (OSError, UnicodeError):
                continue
            candidates = [s for s in split_source(raw, path.suffix.lower()) if sentence_like(s)]
            if candidates:
                docs.append({"path": path.relative_to(corpus).as_posix(),
                             "sentences": candidates, "kind": "text"})
        if docs:
            hoppers[hopper_dir.name] = docs
    return hoppers


def choose_document(docs, rng, volume_mix):
    n = len(docs)
    counts = [len(d["sentences"]) for d in docs]
    total = sum(counts)
    weights = [(1 - volume_mix) / n + volume_mix * (count / total)
               for count in counts]
    return rng.choices(range(n), weights=weights, k=1)[0]


def draw(docs, count, rng, volume_mix):
    remaining = list(docs)
    pulls = []
    for _ in range(count):
        if not remaining:
            remaining = list(docs)
        idx = choose_document(remaining, rng, volume_mix)
        doc = remaining.pop(idx)
        sentence = rng.choice(doc["sentences"])
        pulls.append({
            "source": doc["path"], "kind": doc["kind"],
            "sentence": sentence,
            "sentence_count_in_source": len(doc["sentences"]),
        })
    return pulls


def words(text):
    return [w.lower().replace("’", "'") for w in WORD.findall(text)]


def rhyme_key(word):
    """Crude orthographic tail key; intentionally not presented as phonetics."""
    w = re.sub(r"[^a-z']", "", word.lower())
    if len(w) <= 3:
        return w[-2:]
    # A small suffix heuristic gives useful rough candidates, not perfect rhyme.
    for suffix in ("tion", "sion", "ough", "ight", "ance", "ence", "ing", "ed", "er", "ly"):
        if w.endswith(suffix) and len(w) > len(suffix) + 2:
            return w[-(len(suffix) + 2):]
    return w[-3:]


def association_terms(text):
    return {w for w in words(text) if len(w) > 2 and w not in STOP}


def enrich(pulls, all_sentences, rhyme_limit=6, association_limit=6):
    for pull in pulls:
        tokens = words(pull["sentence"])
        ending = tokens[-1] if tokens else ""
        key = rhyme_key(ending)
        rhyme = []
        for candidate in all_sentences:
            cw = words(candidate)
            if not cw:
                continue
            last = cw[-1]
            if last != ending and rhyme_key(last) == key and candidate not in rhyme:
                rhyme.append(candidate)
            if len(rhyme) >= rhyme_limit:
                break
        terms = association_terms(pull["sentence"])
        scored = []
        for candidate in all_sentences:
            if candidate == pull["sentence"]:
                continue
            overlap = terms & association_terms(candidate)
            if overlap:
                scored.append((len(overlap), candidate, sorted(overlap)))
        scored.sort(key=lambda x: (-x[0], x[1]))
        pull["rhyme_options"] = rhyme
        pull["association_options"] = [
            {"sentence": sentence, "shared_terms": shared}
            for _, sentence, shared in scored[:association_limit]
        ]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--corpus", type=Path, default=Path("corpus"))
    ap.add_argument("--out", type=Path, default=Path("hopper_pulls/one_sentence_per_hopper"))
    ap.add_argument("--per-hopper", type=int, default=1)
    ap.add_argument("--volume-mix", type=float, default=0.5,
                    help="0=uniform documents; 1=sentence-volume weighting; default=balanced")
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--no-enrichment", action="store_true",
                    help="Omit prototype rhyme and word-overlap association candidates")
    args = ap.parse_args()
    if args.per_hopper < 1 or not 0 <= args.volume_mix <= 1:
        ap.error("--per-hopper must be >=1 and --volume-mix must be between 0 and 1")
    rng = random.Random(args.seed)
    hoppers = load_hoppers(args.corpus)
    if not hoppers:
        raise SystemExit("No eligible hopper documents found.")
    results = {name: draw(docs, args.per_hopper, rng, args.volume_mix)
               for name, docs in hoppers.items()}
    if not args.no_enrichment:
        all_sentences = [sentence for docs in hoppers.values() for doc in docs for sentence in doc["sentences"]]
        for pulls in results.values():
            enrich(pulls, all_sentences)
    args.out.mkdir(parents=True, exist_ok=True)
    lines = []
    for hopper, pulls in results.items():
        lines.append(f"## {hopper}")
        for pull in pulls:
            lines.append(f"[{pull['source']}] {pull['sentence']}")
            if pull.get("rhyme_options"):
                lines.append("  RHYME CANDIDATES (spelling heuristic):")
                lines.extend(f"    - {s}" for s in pull["rhyme_options"])
            if pull.get("association_options"):
                lines.append("  WORD-OVERLAP ASSOCIATIONS:")
                lines.extend(f"    - {x['sentence']} [shared: {', '.join(x['shared_terms'])}]"
                             for x in pull["association_options"])
        lines.append("")
    (args.out / "pulls.txt").write_text("\n".join(lines), encoding="utf-8")
    manifest = {
        "sampler": "rhyme_association_pull.py",
        "seed": args.seed,
        "per_hopper": args.per_hopper,
        "document_volume_mix": args.volume_mix,
        "document_probability": "(1-mix)/N_documents + mix*(document_sentence_count/total_sentences)",
        "document_reuse": "distinct documents first within each hopper; reuse only after exhausting eligible documents",
        "hopper_document_counts": {h: len(d) for h, d in hoppers.items()},
        "hopper_sentence_counts": {h: sum(len(x["sentences"]) for x in d) for h, d in hoppers.items()},
        "pulls": results,
        "limitations": [
            "Sentence boundaries are heuristic; source wording is not rewritten.",
            "Rhyme candidates use spelling-tail heuristics, not phonetic pronunciation.",
            "Association candidates use shared words, not semantic embeddings or topical knowledge.",
            "Binary assets contribute filename stems only; nested text files are included.",
            "Only immediate subdirectories of corpus/ are treated as hoppers.",
            "The checked-in corpus may be a curated subset, not the complete private archive."
        ]
    }
    (args.out / "pull_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Sampled {sum(map(len, results.values()))} sentences from {len(results)} hoppers.")
    print(f"Output: {args.out}")


if __name__ == "__main__":
    main()
