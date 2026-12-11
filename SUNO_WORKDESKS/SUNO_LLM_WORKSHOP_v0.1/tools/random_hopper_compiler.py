#!/usr/bin/env python3
"""Randomly compile Suno lyrics/style prompts from the corpus hoppers.

The compiler discovers immediate subdirectories under corpus/, except the
explicit NO-PULL_REF_HOPPER reference area unless --include-no-pull is set.
It extracts text-bearing fragments and routes each random pull to Lyrics or
Styles with hopper-specific (but deliberately non-exclusive) biases. Binary
media are not embedded; text sidecars and descriptive metadata are eligible.
Outputs are local working artifacts, not repository additions.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import re
import sys
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterator

TEXT_EXTENSIONS = {
    ".txt", ".md", ".markdown", ".csv", ".tsv", ".json", ".jsonl",
    ".yaml", ".yml", ".toml", ".ini", ".cfg", ".xml", ".html", ".htm",
    ".rst", ".log",
}
SKIP_NAMES = {
    ".ds_store", "thumbs.db", "desktop.ini",
}
MAX_FILE_BYTES = 25 * 1024 * 1024
NO_PULL_HOPPERS = {"NO-PULL_REF_HOPPER"}

# Probability that a pull from a hopper goes to Styles. The complement goes
# to Lyrics. No hopper is exclusive to either destination.
STYLE_BIAS = {
    "genre_hopper": 0.84,
    "structure_hopper": 0.84,
    "prompt_hopper": 0.34,
    "prompt_examples_hopper": 0.38,
    "lyrics_hopper": 0.12,
    "writing_voice": 0.16,
    "others_writing": 0.18,
    "grab_bag": 0.35,
    "product_hopper": 0.28,
    "community_hopper": 0.42,
    "research_hopper": 0.50,
    "source_hopper": 0.50,
    "audio_case_hopper": 0.55,
    "sample_hopper": 0.58,
    "sonic_pi": 0.65,
    "tooling_hopper": 0.55,
}


@dataclass(frozen=True)
class Fragment:
    text: str
    hopper: str
    source: str
    style_eligible: bool = True


STYLE_TRIAGE_RE = re.compile(r"\b(?:genres|styles)\b", re.IGNORECASE)


def contains_style_terms(raw: str, suffix: str) -> bool:
    """Match whole-word 'genres' or 'styles' in document text, not filenames.

    For JSON, inspect string values only; structural property names are not
    treated as document prose. Other supported text formats are scanned as
    their readable body text.
    """
    if suffix == ".json":
        try:
            parsed = json.loads(raw)
        except (json.JSONDecodeError, RecursionError):
            pass
        else:
            return any(STYLE_TRIAGE_RE.search(value) for value in json_strings(parsed))
    return bool(STYLE_TRIAGE_RE.search(raw))


def clean_fragment(value: str) -> str:
    """Remove outer whitespace while preserving meaningful internal layout."""
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    value = re.sub(r"[ \t]+\n", "\n", value)
    return value.strip()


def json_strings(value: object) -> Iterator[str]:
    """Yield string leaves from JSON without serializing structural keys."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from json_strings(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from json_strings(item)


def split_text(text: str, suffix: str) -> list[str]:
    """Extract plausible independent pulls from a text-bearing file."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    if suffix == ".json":
        try:
            parsed = json.loads(text)
        except (json.JSONDecodeError, RecursionError):
            pass
        else:
            pieces = []
            for item in json_strings(parsed):
                pieces.extend(split_text(item, ".txt"))
            return pieces

    if suffix in {".csv", ".tsv"}:
        delimiter = "\t" if suffix == ".tsv" else ","
        try:
            rows = csv.reader(text.splitlines(), delimiter=delimiter)
            pieces = [" | ".join(cell.strip() for cell in row if cell.strip())
                      for row in rows]
            return [p for p in pieces if p]
        except csv.Error:
            pass

    # Blank-line-separated blocks retain internal lineation, useful for lyrics.
    blocks = re.split(r"\n\s*\n+", text)
    pieces: list[str] = []
    for block in blocks:
        block = clean_fragment(block)
        if not block:
            continue
        # Avoid one huge document swallowing an entire prompt. Prefer line
        # boundaries; only hard-split when a single line is itself enormous.
        if len(block) > 2400:
            lines = [clean_fragment(line) for line in block.split("\n")]
            lines = [line for line in lines if line]
            current = ""
            for line in lines:
                if len(line) > 2400:
                    if current:
                        pieces.append(current)
                        current = ""
                    pieces.extend(line[i:i + 1800] for i in range(0, len(line), 1800))
                elif current and len(current) + len(line) + 1 > 1800:
                    pieces.append(current)
                    current = line
                else:
                    current = f"{current}\n{line}" if current else line
            if current:
                pieces.append(current)
        else:
            pieces.append(block)
    return pieces


def load_hoppers(
    corpus: Path, style_triage: bool = False, include_no_pull: bool = False
) -> tuple[dict[str, list[Fragment]], dict[str, object]]:
    if not corpus.is_dir():
        raise SystemExit(f"Corpus directory not found: {corpus}")

    hoppers: dict[str, list[Fragment]] = {}
    excluded_hoppers = sorted(NO_PULL_HOPPERS) if not include_no_pull else []
    triage = {"enabled": style_triage, "matched_files": [], "unmatched_files": [],
              "binary_files_not_scanned": [], "excluded_hoppers": excluded_hoppers}
    hopper_dirs = sorted(
        p for p in corpus.iterdir()
        if p.is_dir() and (include_no_pull or p.name not in NO_PULL_HOPPERS)
    )
    if not hopper_dirs:
        raise SystemExit(f"No hopper directories found under: {corpus}")

    for hopper_dir in hopper_dirs:
        name = hopper_dir.name
        found: list[Fragment] = []
        for path in sorted(hopper_dir.rglob("*")):
            if not path.is_file() or path.name.lower() in SKIP_NAMES:
                continue
            if path.suffix.lower() not in TEXT_EXTENSIONS:
                # Binary assets contribute filename seeds to Lyrics only when
                # strict style triage is enabled; filenames are not document text.
                rel = path.relative_to(corpus).as_posix()
                if style_triage:
                    triage["binary_files_not_scanned"].append(rel)
                label = re.sub(r"[_-]+", " ", path.stem).strip()
                if label:
                    found.append(Fragment(label, name, rel, not style_triage))
                continue
            try:
                if path.stat().st_size > MAX_FILE_BYTES:
                    print(f"SKIP oversized: {path}", file=sys.stderr)
                    continue
                raw = path.read_text(encoding="utf-8-sig")
            except (OSError, UnicodeError) as exc:
                print(f"SKIP unreadable {path}: {exc}", file=sys.stderr)
                continue

            rel = path.relative_to(corpus).as_posix()
            style_eligible = not style_triage or contains_style_terms(raw, path.suffix.lower())
            if style_triage:
                triage["matched_files" if style_eligible else "unmatched_files"].append(rel)
            for piece in split_text(raw, path.suffix.lower()):
                piece = clean_fragment(piece)
                if piece:
                    found.append(Fragment(piece, name, rel, style_eligible))
        if found:
            hoppers[name] = found
    return hoppers, triage


def style_probability(hopper: str) -> float:
    return STYLE_BIAS.get(hopper.lower(), 0.50)


def compile_both(
    hoppers: dict[str, list[Fragment]],
    lyrics_chars: int,
    styles_chars: int,
    rng: random.Random,
    style_triage: bool = False,
) -> tuple[str, list[dict[str, str]], str, list[dict[str, str]]]:
    """One shared draw stream, so each source fragment can enter only once."""
    pools = {name: list(items) for name, items in hoppers.items()}
    for items in pools.values():
        rng.shuffle(items)

    outputs = {"lyrics": "", "styles": ""}
    manifests: dict[str, list[dict[str, str]]] = {"lyrics": [], "styles": []}
    limits = {"lyrics": lyrics_chars, "styles": styles_chars}
    seen: set[str] = set()

    # Route each fragment according to its hopper bias; when that field is
    # full, spill into the other field if it still has room.
    while any(len(outputs[k]) < limits[k] for k in outputs):
        available = [name for name, items in pools.items() if items]
        if not available:
            break
        hopper = rng.choice(available)
        fragment = pools[hopper].pop()
        fingerprint = hashlib.sha256(fragment.text.encode("utf-8")).hexdigest()
        if fingerprint in seen:
            continue
        seen.add(fingerprint)

        p_styles = style_probability(hopper)
        destination = "styles" if rng.random() < p_styles else "lyrics"
        if style_triage and not fragment.style_eligible:
            # Strict triage: an unmatched file can never spill into Styles,
            # even when the Lyrics character budget is already full.
            destination = "lyrics"
            if len(outputs["lyrics"]) >= limits["lyrics"]:
                continue
        else:
            other = "lyrics" if destination == "styles" else "styles"
            if len(outputs[destination]) >= limits[destination]:
                destination = other
            if len(outputs[destination]) >= limits[destination]:
                # Both output routes are full. Leave this fragment unused.
                continue

        current = outputs[destination]
        divider = ".\n" if current else ""
        remaining = limits[destination] - len(current) - len(divider)
        if remaining <= 0:
            continue
        used = fragment.text[:remaining].rstrip()
        if not used:
            continue
        outputs[destination] = current + divider + used
        manifests[destination].append({
            "hopper": fragment.hopper,
            "source": fragment.source,
            "characters_used": str(len(used)),
            "truncated": str(len(used) < len(fragment.text)).lower(),
        })
    return (
        outputs["lyrics"], manifests["lyrics"],
        outputs["styles"], manifests["styles"],
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Randomly compile lyrics and styles prompts from all corpus hoppers."
    )
    parser.add_argument("--corpus", type=Path, default=Path("corpus"),
                        help="Corpus root containing hopper subdirectories (default: ./corpus)")
    parser.add_argument("--out", type=Path, default=Path("hopper_pulls"),
                        help="Local output directory (default: ./hopper_pulls)")
    parser.add_argument("--lyrics-chars", type=int, default=5000)
    parser.add_argument("--styles-chars", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=None,
                        help="Optional integer seed for reproducible pulls")
    parser.add_argument(
        "--include-no-pull", action="store_true",
        help="Explicitly include NO-PULL_REF_HOPPER, whose README says it is not ordinarily pulled."
    )
    parser.add_argument(
        "--style-triage", action="store_true",
        help="Before fragment selection, allow Styles pulls only from text documents "
             "containing the whole word 'genres' or 'styles' (case-insensitive). "
             "Lyrics remain eligible from all sources."
    )
    args = parser.parse_args()

    if args.lyrics_chars < 1 or args.styles_chars < 1:
        raise SystemExit("Character limits must be positive integers.")

    rng = random.Random(args.seed)
    hoppers, triage = load_hoppers(
        args.corpus,
        style_triage=args.style_triage,
        include_no_pull=args.include_no_pull,
    )
    if not hoppers:
        raise SystemExit("No eligible text fragments found in any hopper.")

    lyrics, lyrics_manifest, styles, styles_manifest = compile_both(
        hoppers, args.lyrics_chars, args.styles_chars, rng,
        style_triage=args.style_triage
    )
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "lyrics_pull.txt").write_text(lyrics, encoding="utf-8")
    (args.out / "styles_pull.txt").write_text(styles, encoding="utf-8")

    manifest = {
        "compiler": "random_hopper_compiler.py",
        "seed": args.seed,
        "corpus": str(args.corpus),
        "hopper_count": len(hoppers),
        "fragment_count": sum(len(items) for items in hoppers.values()),
        "hoppers_loaded": {name: len(items) for name, items in sorted(hoppers.items())},
        "excluded_hoppers": triage["excluded_hoppers"],
        "include_no_pull": args.include_no_pull,
        "style_triage": {
            **triage,
            "matching_rule": "case-insensitive whole-word match for 'genres' or 'styles' "
                             "in readable document text; JSON string values only",
            "effect": "when enabled, nonmatching text files and binary filename seeds "
                      "remain eligible for Lyrics but cannot enter Styles",
        },
        "lyrics": {
            "target_characters": args.lyrics_chars,
            "actual_characters": len(lyrics),
            "pull_count": len(lyrics_manifest),
            "pulls": lyrics_manifest,
        },
        "styles": {
            "target_characters": args.styles_chars,
            "actual_characters": len(styles),
            "pull_count": len(styles_manifest),
            "pulls": styles_manifest,
        },
        "routing_note": (
            "Genre and Structure hoppers are strongly Styles-biased; "
            "Lyrics and writing/content hoppers are strongly Lyrics-biased. "
            "All hoppers remain eligible for either field."
        ),
        "divider": ".\\n",
        "text_only_note": (
            "Binary audio/image/video files are not embedded. Their filenames "
            "become short text fragments; text sidecars, captions, and metadata "
            "are also eligible."
        ),
    }
    (args.out / "pull_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print(f"Loaded {len(hoppers)} hoppers and {manifest['fragment_count']} fragments.")
    print(f"Lyrics: {len(lyrics)}/{args.lyrics_chars} characters "
          f"from {len(lyrics_manifest)} pulls")
    print(f"Styles: {len(styles)}/{args.styles_chars} characters "
          f"from {len(styles_manifest)} pulls")
    print(f"Outputs: {args.out.resolve()}")
    if len(lyrics) < args.lyrics_chars or len(styles) < args.styles_chars:
        print("WARNING: available material did not fill one or both targets.", file=sys.stderr)


if __name__ == "__main__":
    main()
