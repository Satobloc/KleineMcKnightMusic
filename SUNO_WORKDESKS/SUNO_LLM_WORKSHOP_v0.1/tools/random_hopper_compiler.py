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
import json
import random
import re
import sys
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterator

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
            return pieces if pieces else split_text(text, ".txt")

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
            if not path.is_file():
                continue
            rel = path.relative_to(corpus).as_posix()
            try:
                if path.suffix.lower() == ".pdf":
                    from pypdf import PdfReader
                    raw = "\n".join(page.extract_text() or "" for page in PdfReader(str(path)).pages)
                else:
                    raw = path.read_text(encoding="utf-8-sig")
            except UnicodeDecodeError:
                label = re.sub(r"[_-]+", " ", path.stem).strip()
                if label:
                    if style_triage:
                        triage["binary_files_not_scanned"].append(rel)
                    found.append(Fragment(label, name, rel, not style_triage))
                continue
            except Exception:
                label = re.sub(r"[_-]+", " ", path.stem).strip()
                if label:
                    if style_triage:
                        triage["binary_files_not_scanned"].append(rel)
                    found.append(Fragment(label, name, rel, not style_triage))
                continue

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


def fragment_source_weight(
    fragment: Fragment, lyrics_open: bool, styles_open: bool
) -> float:
    """Keep every source eligible while strongly favoring the requested fields."""
    weight = 1.0
    hopper = fragment.hopper.casefold()
    parts = Path(fragment.source).parts
    if lyrics_open and hopper == "lyrics_hopper":
        weight *= 16.0
    if styles_open:
        if any("everynoise" in part.casefold() or "every noise" in part.casefold()
               for part in parts):
            weight *= 16.0
        elif hopper == "genre_hopper":
            weight *= 8.0
    return weight


def compile_both(
    hoppers: dict[str, list[Fragment]],
    lyrics_chars: int,
    styles_chars: int,
    rng: random.Random,
    style_triage: bool = False,
) -> tuple[str, list[dict[str, str]], str, list[dict[str, str]]]:
    """Select at most one pull per source document across both destinations."""
    pools = {name: list(items) for name, items in hoppers.items()}
    outputs = {"lyrics": "", "styles": ""}
    manifests: dict[str, list[dict[str, str]]] = {"lyrics": [], "styles": []}
    limits = {"lyrics": lyrics_chars, "styles": styles_chars}
    used_sources: set[str] = set()

    while any(len(outputs[k]) < limits[k] for k in outputs):
        lyrics_open = len(outputs["lyrics"]) < limits["lyrics"]
        styles_open = len(outputs["styles"]) < limits["styles"]
        # One candidate per document prevents files with many split fragments
        # from receiving extra chances in the random selection.
        documents: dict[str, list[tuple[str, Fragment]]] = defaultdict(list)
        for hopper, items in pools.items():
            for fragment in items:
                if fragment.source in used_sources:
                    continue
                if style_triage and not fragment.style_eligible and not lyrics_open:
                    continue
                documents[fragment.source].append((hopper, fragment))
        if not documents:
            break

        source_names = list(documents)
        source_weights = [
            max(fragment_source_weight(fragment, lyrics_open, styles_open)
                for _, fragment in documents[source])
            for source in source_names
        ]
        source = rng.choices(source_names, weights=source_weights, k=1)[0]
        hopper, fragment = rng.choice(documents[source])
        used_sources.add(source)
        pools[hopper].remove(fragment)

        if style_triage and not fragment.style_eligible:
            destination = "lyrics"
        else:
            destination = "styles" if rng.random() < style_probability(hopper) else "lyrics"
        other = "lyrics" if destination == "styles" else "styles"
        if len(outputs[destination]) >= limits[destination]:
            destination = other
        if len(outputs[destination]) >= limits[destination]:
            continue

        current = outputs[destination]
        divider = ".\\n" if current else ""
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
    for stale in ("lyrics_pull.txt", "styles_pull.txt", "pull_manifest.json"):
        (args.out / stale).unlink(missing_ok=True)
    combined = f"[STYLES]\n{styles}\n\n[LYRICS]\n{lyrics}\n"
    output_path = args.out / "PROMPTS.txt"
    output_path.write_text(combined, encoding="utf-8")

    print(f"Loaded {len(hoppers)} hoppers and {sum(len(items) for items in hoppers.values())} fragments.")
    print(f"Lyrics: {len(lyrics)}/{args.lyrics_chars} characters from {len(lyrics_manifest)} pulls")
    print(f"Styles: {len(styles)}/{args.styles_chars} characters from {len(styles_manifest)} pulls")
    print(f"Output: {output_path.resolve()}")
    if len(lyrics) < args.lyrics_chars or len(styles) < args.styles_chars:
        print("WARNING: available material did not fill one or both targets.", file=sys.stderr)


if __name__ == "__main__":
    main()
