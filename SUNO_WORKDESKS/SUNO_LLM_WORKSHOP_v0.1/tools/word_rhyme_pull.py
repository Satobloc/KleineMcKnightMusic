#!/usr/bin/env python3
"""Random cross-hopper rhyme sampler that drafts short, single-line stanzas using six distinct two-rhyme schemes.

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

EXCLUDED = {"NO-PULL_REF_HOPPER"}
WORD_RE = re.compile(r"[A-Za-z]+(?:['’-][A-Za-z]+)*")
VOWELS = {"AA", "AE", "AH", "AO", "AW", "AY", "EH", "ER", "EY",
          "IH", "IY", "OW", "OY", "UH", "UW"}
RHYME_SCHEMES = ("ABAB", "AABB", "ABBA", "BBAA", "BAAB", "BABA")
STANZAS_REQUIRED = 6
RHYME_CLASSES_REQUIRED = STANZAS_REQUIRED * 2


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


def weighted_hopper_pair(hopper_names, rng):
    """Choose two distinct hoppers, strongly favoring Lyrics_Hopper."""
    remaining = list(hopper_names)
    selected = []
    while remaining and len(selected) < 2:
        weights = [16.0 if name == "Lyrics_Hopper" else 1.0 for name in remaining]
        chosen = rng.choices(remaining, weights=weights, k=1)[0]
        selected.append(chosen)
        remaining.remove(chosen)
    return selected


def load_docs(corpus, json_mode="structured"):
    result = {}
    for hopper in sorted(p for p in corpus.iterdir()
                         if p.is_dir() and p.name not in EXCLUDED):
        docs = []
        for path in sorted(hopper.rglob("*")):
            if not path.is_file():
                continue
            try:
                suffix = path.suffix.lower()
                if suffix == ".pdf":
                    from pypdf import PdfReader
                    raw = "\n".join(page.extract_text() or "" for page in PdfReader(str(path)).pages)
                    segments = [{"field_path": None, "text": raw}] if raw.strip() else []
                elif suffix in {".json", ".jsonl"} and json_mode == "structured":
                    raw = path.read_text(encoding="utf-8-sig")
                    if suffix == ".json":
                        segments = json_string_segments(json.loads(raw))
                    else:
                        segments = []
                        for line_no, line in enumerate(raw.splitlines(), 1):
                            if line.strip():
                                segments.extend(json_string_segments(
                                    json.loads(line), f"$[line:{line_no}]"))
                    if not segments and raw.strip():
                        segments = [{"field_path": None, "text": raw}]
                else:
                    raw = path.read_text(encoding="utf-8-sig")
                    segments = [{"field_path": None, "text": raw}] if raw.strip() else []
            except (json.JSONDecodeError, RecursionError):
                segments = [{"field_path": None, "text": raw}] if raw.strip() else []
            except Exception:
                fallback = path.stem.replace("_", " ").replace("-", " ")
                segments = [{"field_path": None, "text": fallback}] if fallback.strip() else []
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
    parser.add_argument("--manifest-out", type=Path, default=None,
                        help="optional separate path for a provenance manifest")
    parser.add_argument("--seed", type=int, default=None, help="Optional reproducibility seed; omitted means fresh randomness")
    parser.add_argument("--stanza-count", type=int, default=6)
    parser.add_argument("--max-chars", type=int, default=5000)
    parser.add_argument("--json-mode", choices=("structured", "raw"), default="structured")
    args = parser.parse_args()
    if args.stanza_count != 6:
        parser.error("--stanza-count is fixed at 6")
    if not 1 <= args.max_chars <= 5000:
        parser.error("--max-chars must be between 1 and 5000")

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

    # Probe random cross-hopper document pairs; prefer twelve distinct shared rhyme classes.
    for attempt in range(1, 1001):
        selected_hoppers = weighted_hopper_pair(hopper_names, rng)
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
        if len(shared) >= RHYME_CLASSES_REQUIRED:
            best = {"hoppers": selected_hoppers, "docs": docs,
                    "occurrences": occurrences, "shared": shared, "attempt": attempt}
            break

    selected_hoppers = best["hoppers"]
    docs = best["docs"]
    occurrences = best["occurrences"]
    shared = best["shared"]
    rng.shuffle(shared)
    if len(shared) < RHYME_CLASSES_REQUIRED:
        raise SystemExit(
            f"Need {RHYME_CLASSES_REQUIRED} distinct shared rhyme classes "
            f"({STANZAS_REQUIRED} stanzas × two rhymes); found {len(shared)}. "
            "No rhyme-class reuse or unrelated fallback will be substituted."
        )
    selected_classes = rng.sample(shared, k=RHYME_CLASSES_REQUIRED)
    stanza_records = []
    scheme_order = list(RHYME_SCHEMES)
    rng.shuffle(scheme_order)

    for stanza_number in range(args.stanza_count):
        stanza_used = [set(), set()]
        if len(selected_classes) == RHYME_CLASSES_REQUIRED:
            picked = []
            stanza_classes = selected_classes[stanza_number * 2:stanza_number * 2 + 2]
            for key in stanza_classes:
                pair = choose_pair(occurrences[0][key], occurrences[1][key],
                                   rng, stanza_used[0], stanza_used[1])
                if pair:
                    picked.append((key, pair))
            if len(picked) != 2:
                raise SystemExit(
                    f"Could not build a complete ABAB stanza {stanza_number + 1}; "
                    "no partial or unrelated fallback will be substituted."
                )
            pattern_name, lengths = stanza_lengths(rng)
            # A and B are unique rhyme classes for this stanza; each pair
            # uses distinct source occurrences from the two selected documents.
            rhyme_pairs = {
                "A": (picked[0][0], picked[0][1]),
                "B": (picked[1][0], picked[1][1]),
            }
            scheme = scheme_order[stanza_number]
            pair_offsets = {"A": 0, "B": 0}
            line_specs = []
            for slot, target in zip(scheme, lengths):
                key, pair = rhyme_pairs[slot]
                item = pair[pair_offsets[slot]]
                pair_offsets[slot] += 1
                line_specs.append((key, item, target, slot))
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
                "stanza_number": stanza_number + 1,
                "pattern": pattern_name, "target_line_characters": lengths,
                "rhyme_scheme": scheme, "lines": lines, "line_trace": trace,
                "total_characters": sum(map(len, lines)),
            })

    # Derive section roles from the actual pulls, not their requested patterns.
    nonempty = [i for i, stanza in enumerate(stanza_records) if stanza["lines"]]
    if len(nonempty) != args.stanza_count:
        raise SystemExit("Exactly six complete four-line, two-rhyme stanzas are required.")
    chorus_index = min(nonempty, key=lambda i: (stanza_records[i]["total_characters"], i))
    bridge_index = max(
        (i for i in nonempty if i != chorus_index),
        key=lambda i: (stanza_records[i]["total_characters"], -i),
    )
    verse_indices = [i for i in nonempty if i not in {chorus_index, bridge_index}]

    # Each arrangement uses every pulled stanza once, with the chorus repeated.
    arrangements = [
        ["V0", "C", "V1", "C", "V2", "V3", "B", "C"],
        ["C", "V0", "C", "V1", "V2", "B", "C", "V3"],
        ["V0", "V1", "C", "V2", "B", "C", "V3", "C"],
        ["C", "V0", "V1", "C", "B", "V2", "V3", "C"],
        ["V0", "C", "B", "C", "V1", "V2", "V3", "C"],
        ["V0", "V1", "V2", "C", "V3", "B", "C"],
    ]
    # Trim templates to the number of verse stanzas while retaining section order.
    arrangement = rng.choice(arrangements)
    verse_count = len(verse_indices)
    section_order = [token for token in arrangement
                     if token in {"C", "B"} or int(token[1:]) < verse_count]
    verse_cursor = 0
    arranged_sections = []
    for token in section_order:
        if token == "C":
            stanza_index, role = chorus_index, "Chorus"
        elif token == "B":
            stanza_index, role = bridge_index, "Bridge"
        else:
            stanza_index, role = verse_indices[int(token[1:])], "Verse"
        arranged_sections.append({"role": role, "stanza_index": stanza_index})
    section_order_names = [item["role"] for item in arranged_sections]

    args.out.mkdir(parents=True, exist_ok=True)
    if not args.manifest_out:
        (args.out / "pull_manifest.json").unlink(missing_ok=True)
    rendered = []
    for section_number, section in enumerate(arranged_sections, 1):
        if section_number > 1:
            rendered.append("")
        stanza = stanza_records[section["stanza_index"]]
        rendered.append(f"[{section['role'].upper()}]")
        rendered.extend(stanza["lines"])
    song_text = "\n".join(rendered)
    if len(song_text) > args.max_chars:
        raise SystemExit(
            f"Song-shaped output is {len(song_text)} characters, above the "
            f"{args.max_chars}-character limit."
        )
    (args.out / "pulls.txt").write_text(song_text, encoding="utf-8")

    manifest = {
        "experiment": "cross_hopper_character_window_rhyme_stanza",
        "algorithm_version": "0.5.0",
        "stanza_rhyme_schemes": [stanza["rhyme_scheme"] for stanza in stanza_records],
        "requested_stanza_count": args.stanza_count,
        "max_characters": args.max_chars,
        "actual_characters": len(song_text),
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
            "four short song-length lines; six distinct two-rhyme schemes are used once each; each stanza has "
            "two rhyme classes unique to that stanza, with no rhyme-class reuse "
            "across the six stanzas; each rhyme pair is drawn across the two documents"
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
        "section_roles": {
            "chorus_stanza_number": chorus_index + 1,
            "bridge_stanza_number": bridge_index + 1,
            "verse_stanza_numbers": [i + 1 for i in verse_indices],
            "selection_metric": "total characters across all lines in each stanza",
        },
        "arrangement": {
            "section_order": section_order_names,
            "sections": [
                {"role": section["role"], "stanza_number": section["stanza_index"] + 1}
                for section in arranged_sections
            ],
            "available_templates": arrangements,
        },
        "hopper_weighting": {"Lyrics_Hopper": 16, "all_other_hoppers": 1},
        "fallback_notes": [],
        "limitations": [
            "Rhyme detection still requires recognizable words in cmudict; character-based extraction applies to the source window.",
            "Only the first CMU pronunciation variant is used.",
            "Six distinct schemes are used once each, with twelve distinct rhyme classes allocated two per stanza."
            "If fewer than two shared rhyme classes are found, output is a partial paired draft or empty, not unrelated random filler.",
        ],
    }
    if args.manifest_out:
        args.manifest_out.parent.mkdir(parents=True, exist_ok=True)
        args.manifest_out.write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    print(json.dumps({
        "selected_hoppers": selected_hoppers,
        "documents": [doc["path"] for doc in docs],
        "shared_rhyme_classes": len(shared),
        "stanzas": len(stanza_records),
        "arranged_sections": section_order_names,
        "output": str(args.out),
    }))


if __name__ == "__main__":
    main()
