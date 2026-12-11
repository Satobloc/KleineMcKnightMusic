#!/usr/bin/env python3
"""Random cross-hopper rhyme sampler that drafts short, single-line ABAB stanzas.

Rhyme detection uses CMU pronunciation keys. Excerpt construction is deliberately
character-based: it ignores sentence/line boundaries, slices a randomized window
immediately before the rhyme-bearing word, and flattens whitespace to one line.
"""
from __future__ import annotations

import argparse
import json
import random
import re
from pathlib import Path

TEXT_EXTENSIONS = {
    ".txt", ".md", ".markdown", ".csv", ".tsv", ".json", ".jsonl",
    ".yaml", ".yml", ".toml", ".ini", ".cfg", ".xml", ".html", ".htm",
    ".rst", ".log",
}
EXCLUDED = {"NO-PULL_REF_HOPPER"}
SKIP = {".ds_store", "thumbs.db", "desktop.ini", "gitignore.txt"}
MAX_BYTES = 25 * 1024 * 1024
WORD_RE = re.compile(r"[A-Za-z]+(?:['’-][A-Za-z]+)*")
VOWELS = {"AA", "AE", "AH", "AO", "AW", "AY", "EH", "ER", "EY",
          "IH", "IY", "OW", "OY", "UH", "UW"}


def json_string_segments(value, path="$"):
    segments = []
    if isinstance(value, str):
        if value.strip():
            segments.append({"field_path": path, "text": value})
    elif isinstance(value, list):
        for i, item in enumerate(value):
            segments.extend(json_string_segments(item, f"{path}[{i}]"))
    elif isinstance(value, dict):
        for key, item in value.items():
            escaped = str(key).replace("~", "~0").replace("/", "~1")
            segments.extend(json_string_segments(item, f"{path}/{escaped}"))
    return segments


def load_docs(corpus, json_mode="structured"):
    result = {}
    for hopper in sorted(p for p in corpus.iterdir()
                         if p.is_dir() and p.name not in EXCLUDED):
        docs = []
        for path in sorted(hopper.rglob("*")):
            if not path.is_file() or path.name.lower() in SKIP:
                continue
            try:
                if path.stat().st_size > MAX_BYTES:
                    continue
                suffix = path.suffix.lower()
                if suffix in {".json", ".jsonl"} and json_mode == "structured":
                    raw = path.read_text(encoding="utf-8-sig")
                    if suffix == ".json":
                        segments = json_string_segments(json.loads(raw))
                    else:
                        segments = []
                        for line_no, line in enumerate(raw.splitlines(), 1):
                            if line.strip():
                                segments.extend(json_string_segments(
                                    json.loads(line), f"$[line:{line_no}]"))
                else:
                    raw = (path.read_text(encoding="utf-8-sig")
                           if suffix in TEXT_EXTENSIONS
                           else path.stem.replace("_", " ").replace("-", " "))
                    segments = [{"field_path": None, "text": raw}] if raw.strip() else []
            except (OSError, UnicodeError):
                continue
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON in {path.relative_to(corpus)}: {exc}") from exc
            if segments:
                docs.append({"path": path.relative_to(corpus).as_posix(),
                             "segments": segments})
        if docs:
            result[hopper.name] = docs
    return result


def rhyme_key(word, cmu):
    variants = cmu.get(word.lower().replace("’", "'"))
    if not variants:
        return None
    phones = variants[0]
    nuclei = [i for i, phone in enumerate(phones) if phone[:2] in VOWELS]
    if not nuclei:
        return None
    stressed = [i for i in nuclei if phones[i][-1:] in {"1", "2"}]
    start = stressed[-1] if stressed else nuclei[-1]
    return tuple(re.sub(r"[012]$", "", phone) for phone in phones[start:])


def flatten_line(text):
    # Newlines and other whitespace are not boundaries in this sampler.
    return re.sub(r"\s+", " ", text).strip()


def character_excerpt(text, word_start, word_end, target_chars):
    """Take a raw character window ending at the rhyme word; no token/sentence cuts."""
    before = max(0, target_chars - (word_end - word_start))
    start = max(0, word_start - before)
    return flatten_line(text[start:word_end])


def collect(text, cmu, field_path=None):
    found = {}
    for match in WORD_RE.finditer(text):
        word = match.group()
        key = rhyme_key(word, cmu)
        if key is None:
            continue
        found.setdefault(key, []).append({
            "word": word,
            "normalized_word": word.lower().replace("’", "'"),
            "char_span": [match.start(), match.end()],
            "source_field": field_path,
            "text": text,
        })
    return found


def collect_document(doc, cmu):
    result = {}
    for segment in doc["segments"]:
        for key, items in collect(segment["text"], cmu, segment["field_path"]).items():
            result.setdefault(key, []).extend(items)
    return result


def occurrence_id(item):
    return (item.get("source_field") or "$", item["char_span"][0],
            item["normalized_word"])


def choose_pair(left, right, rng, used_left, used_right):
    candidates = [
        (a, b) for a in left for b in right
        if a["normalized_word"] != b["normalized_word"]
        and occurrence_id(a) not in used_left
        and occurrence_id(b) not in used_right
    ]
    if not candidates:
        candidates = [(a, b) for a in left for b in right
                      if a["normalized_word"] != b["normalized_word"]]
    if not candidates:
        return None
    a, b = rng.choice(candidates)
    used_left.add(occurrence_id(a))
    used_right.add(occurrence_id(b))
    return a, b


def stanza_lengths(rng):
    short = rng.randint(27, 39)
    long = rng.randint(45, 64)
    equal = rng.randint(34, 50)
    patterns = [
        ("equal", [equal] * 4),
        ("alternating_short_long", [short, long, short, long]),
        ("alternating_long_short", [long, short, long, short]),
        ("short_long_long_short", [short, long, long, short]),
        ("long_short_short_long", [long, short, short, long]),
        ("short_short_long_long", [short, short, long, long]),
        ("long_long_short_short", [long, long, short, short]),
        ("short_to_long", [short, rng.randint(34, 44), rng.randint(42, 54), long]),
        ("long_to_short", [long, rng.randint(42, 54), rng.randint(34, 44), short]),
    ]
    return rng.choice(patterns)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--corpus", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--json-mode", choices=("structured", "raw"), default="structured")
    args = parser.parse_args()

    try:
        import cmudict
    except ImportError as exc:
        raise SystemExit("DEPENDENCY_MISSING: install cmudict") from exc

    rng = random.Random(args.seed)
    hoppers = load_docs(args.corpus.resolve(), args.json_mode)
    if len(hoppers) < 2:
        raise SystemExit("Need at least two eligible hoppers.")
    cmu = cmudict.dict()
    hopper_names = sorted(hoppers)
    best = None

    # Probe random cross-hopper document pairs; prefer at least two shared rhyme classes.
    for attempt in range(1, 1001):
        selected_hoppers = rng.sample(hopper_names, 2)
        docs = [rng.choice(hoppers[name]) for name in selected_hoppers]
        occurrences = [collect_document(doc, cmu) for doc in docs]
        shared = sorted(
            key for key in set(occurrences[0]) & set(occurrences[1])
            if any(a["normalized_word"] != b["normalized_word"]
                   for a in occurrences[0][key] for b in occurrences[1][key])
        )
        if best is None or len(shared) > len(best["shared"]):
            best = {"hoppers": selected_hoppers, "docs": docs,
                    "occurrences": occurrences, "shared": shared, "attempt": attempt}
        elif len(shared) == len(best["shared"]) and rng.random() < 0.25:
            best = {"hoppers": selected_hoppers, "docs": docs,
                    "occurrences": occurrences, "shared": shared, "attempt": attempt}
        if len(shared) >= 2:
            best = {"hoppers": selected_hoppers, "docs": docs,
                    "occurrences": occurrences, "shared": shared, "attempt": attempt}
            break

    selected_hoppers = best["hoppers"]
    docs = best["docs"]
    occurrences = best["occurrences"]
    shared = best["shared"]
    rng.shuffle(shared)
    selected_classes = shared[:2]
    used = [set(), set()]
    stanza_records = []
    fallback = []

    if len(selected_classes) == 2:
        picked = []
        for key in selected_classes:
            pair = choose_pair(occurrences[0][key], occurrences[1][key],
                               rng, used[0], used[1])
            if pair:
                picked.append((key, pair))
        if len(picked) == 2:
            pattern_name, lengths = stanza_lengths(rng)
            # ABAB: A and B are distinct rhyme classes, each repeated across docs.
            line_specs = [
                (picked[0][0], picked[0][1][0], lengths[0], "A"),
                (picked[1][0], picked[1][1][0], lengths[1], "B"),
                (picked[0][0], picked[0][1][1], lengths[2], "A"),
                (picked[1][0], picked[1][1][1], lengths[3], "B"),
            ]
            lines = []
            trace = []
            for index, (key, item, target, slot) in enumerate(line_specs, 1):
                start, end = item["char_span"]
                line = character_excerpt(item["text"], start, end, target)
                lines.append(line)
                trace.append({
                    "line_number": index, "rhyme_slot": slot,
                    "rhyme_word": item["word"], "rhyme_phonemes": list(key),
                    "target_characters": target, "actual_characters": len(line),
                    "source_field": item["source_field"],
                    "source_char_span": item["char_span"],
                })
            stanza_records.append({
                "pattern": pattern_name, "target_line_characters": lengths,
                "rhyme_scheme": "ABAB", "lines": lines, "line_trace": trace,
            })
    else:
        lines = []
        if len(selected_classes) < 2:
            fallback.append("Fewer than two shared cross-document rhyme classes were found.")
        else:
            fallback.append("Could not construct two distinct rhyme pairs.")
        # No unrelated random prose fallback: return a clear partial/empty draft instead.
        for key in selected_classes:
            pair = choose_pair(occurrences[0][key], occurrences[1][key],
                               rng, used[0], used[1])
            if pair:
                for item in pair:
                    start, end = item["char_span"]
                    lines.append(character_excerpt(item["text"], start, end,
                                                    rng.randint(32, 48)))
        if lines:
            stanza_records.append({
                "pattern": "partial_rhyme_pairs", "rhyme_scheme": "paired",
                "lines": lines, "line_trace": [],
            })

    args.out.mkdir(parents=True, exist_ok=True)
    rendered = []
    for stanza_index, stanza in enumerate(stanza_records):
        if stanza_index:
            rendered.append("")
        rendered.extend(stanza["lines"])
    (args.out / "pulls.txt").write_text("\n".join(rendered) + ("\n" if rendered else ""),
                                        encoding="utf-8")

    manifest = {
        "experiment": "cross_hopper_character_window_rhyme_stanza",
        "algorithm_version": "0.2.0",
        "seed": args.seed,
        "selected_hoppers": selected_hoppers,
        "selected_documents": [
            {"hopper": hopper, "path": doc["path"],
             "json_segments": [
                 {"field_path": segment["field_path"],
                  "character_count": len(segment["text"])}
                 for segment in doc["segments"]
             ]}
            for hopper, doc in zip(selected_hoppers, docs)
        ],
        "rhyme_detection": (
            "CMU Pronouncing Dictionary via cmudict; first pronunciation variant; "
            "last stressed vowel nucleus through word ending; stress digits removed"
        ),
        "excerpt_method": (
            "raw character slice ending at the rhyme-bearing word; randomized "
            "target character count; may begin mid-word; does not stop at sentence, "
            "line, punctuation, underscore, or other dividers; whitespace flattened"
        ),
        "stanza_method": (
            "four short song-length lines in ABAB order; A and B are separate rhyme "
            "classes, each paired across the two selected documents"
        ),
        "length_patterns": [
            "equal", "alternating_short_long", "alternating_long_short",
            "short_long_long_short", "long_short_short_long",
            "short_short_long_long", "long_long_short_short",
            "short_to_long", "long_to_short"
        ],
        "shared_rhyme_class_count": len(shared),
        "selected_rhyme_classes": [list(key) for key in selected_classes],
        "random_document_pair_search_attempts": best["attempt"],
        "stanzas": stanza_records,
        "fallback_notes": fallback,
        "limitations": [
            "Rhyme detection still requires recognizable words in cmudict; character-based extraction applies to the source window.",
            "Only the first CMU pronunciation variant is used.",
            "If fewer than two shared rhyme classes are found, output is a partial paired draft or empty, not unrelated random filler.",
        ],
    }
    (args.out / "pull_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "selected_hoppers": selected_hoppers,
        "documents": [doc["path"] for doc in docs],
        "shared_rhyme_classes": len(shared),
        "stanzas": len(stanza_records),
        "output": str(args.out),
    }))


if __name__ == "__main__":
    main()
