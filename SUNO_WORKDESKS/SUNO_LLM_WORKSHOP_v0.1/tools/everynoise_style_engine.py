#!/usr/bin/env python3
"""Coordinate-aware, single-word Every Noise sampler for the Styles hopper.

The source CSV is expected to retain the original Every Noise fields:
genre, preview_url, preview_track, color, top, left, font_size, run_date.
Map positions are treated as a two-axis layout, not as a formal taxonomy.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Sequence


@dataclass(frozen=True)
class Genre:
    name: str
    x: float
    y: float
    color: str = ""
    font_size: str = ""
    preview_url: str = ""
    preview_track: str = ""
    run_date: str = ""


@dataclass(frozen=True)
class PoleWeights:
    atmospheric: float = 0.5
    bouncy: float = 0.5
    organic: float = 0.5
    mechanical: float = 0.5

    def validate(self) -> None:
        for key, value in asdict(self).items():
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"{key} must be between 0 and 1")


def _number(value: str) -> float:
    match = re.search(r"-?\d+(?:\.\d+)?", value or "")
    if not match:
        raise ValueError(f"Expected a numeric map coordinate, got {value!r}")
    return float(match.group())


def load_genres(path: Path) -> list[Genre]:
    """Load rows while preserving the original source fields in each record."""
    rows: list[dict[str, str]] = []
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows.extend(csv.DictReader(handle))
    if not rows:
        raise ValueError(f"No Every Noise rows found in {path}")
    raw_x = [_number(row["left"]) for row in rows]
    raw_y = [_number(row["top"]) for row in rows]
    min_x, max_x = min(raw_x), max(raw_x)
    min_y, max_y = min(raw_y), max(raw_y)

    def norm(value: float, low: float, high: float) -> float:
        return 0.5 if high == low else (value - low) / (high - low)

    result = []
    for row, x, y in zip(rows, raw_x, raw_y):
        name = (row.get("genre") or "").strip()
        if not name:
            continue
        result.append(Genre(
            name=name,
            x=norm(x, min_x, max_x),
            y=norm(y, min_y, max_y),
            color=row.get("color", ""),
            font_size=row.get("font_size", ""),
            preview_url=row.get("preview_url", ""),
            preview_track=row.get("preview_track", ""),
            run_date=row.get("run_date", ""),
        ))
    if not result:
        raise ValueError("Every Noise CSV contains no named genres")
    return result


def _affinity(value: float, pole: str) -> float:
    # CSV x increases from left to right; y increases from top to bottom.
    return {"atmospheric": 1 - value, "bouncy": value,
            "organic": 1 - value, "mechanical": value}[pole]


def _weights(genres: Sequence[Genre], poles: PoleWeights) -> list[float]:
    poles.validate()
    weights = []
    for genre in genres:
        # Additive pole influences stay independent: raising both opposing
        # poles increases the likelihood of both ends rather than favoring the center.
        score = 0.05
        score += poles.atmospheric * _affinity(genre.x, "atmospheric")
        score += poles.bouncy * _affinity(genre.x, "bouncy")
        score += poles.organic * _affinity(genre.y, "organic")
        score += poles.mechanical * _affinity(genre.y, "mechanical")
        weights.append(score)
    return weights


def _opposition(a: Genre, b: Genre) -> float:
    # 0 means nearby; 1 means maximally opposed across both map axes.
    return (abs(a.x - b.x) + abs(a.y - b.y)) / 2.0


def _choose_pairing(
    genres: Sequence[Genre], weights: Sequence[float], previous: Genre | None,
    proximity: float, rng: random.Random
) -> Genre:
    """proximity: 0=random, .5=nearby clustering, 1=oppositional pairing."""
    if previous is None or proximity == 0:
        return rng.choices(genres, weights=weights, k=1)[0]
    # 0 is neutral; 0.5 is strongest clustering; 1 is strongest opposition.
    target = max(0.0, (proximity - 0.5) * 2.0)
    strength = min(1.0, proximity * 2.0)
    adjusted = [
        weight * ((1 - strength) + strength * max(
            0.02, 1 - abs(_opposition(previous, item) - target)
        ))
        for item, weight in zip(genres, weights)
    ]
    return rng.choices(genres, weights=adjusted, k=1)[0]


def pull_words(
    genres: Sequence[Genre], count: int, poles: PoleWeights,
    proximity: float, rng: random.Random
) -> tuple[list[str], list[dict[str, object]]]:
    if count < 1:
        raise ValueError("count must be at least 1")
    if not 0 <= proximity <= 1:
        raise ValueError("proximity must be between 0 and 1")
    base_weights = _weights(genres, poles)
    words: list[str] = []
    trace: list[dict[str, object]] = []
    previous: Genre | None = None
    for _ in range(count):
        genre = _choose_pairing(genres, base_weights, previous, proximity, rng)
        # ENAO is a word-level source: multiword names become separate tokens.
        tokens = re.findall(r"[\w]+(?:['’\-][\w]+)*", genre.name, flags=re.UNICODE)
        if tokens:
            word = rng.choice(tokens)
            words.append(word)
            trace.append({"word": word, "genre": genre.name, "x": genre.x, "y": genre.y,
                          "color": genre.color, "font_size": genre.font_size,
                          "preview_url": genre.preview_url, "preview_track": genre.preview_track,
                          "run_date": genre.run_date})
            previous = genre
    return words, trace


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    DEFAULT_CSV_PATH = Path(__file__).resolve().parents[3] / "corpus/Genre_Hopper/EveryNoise/enao-genres-latest.csv"
    default_csv = DEFAULT_CSV_PATH
    parser.add_argument("--csv", type=Path, default=default_csv,
                        help="Every Noise genre CSV (defaults to the bundled Genre Hopper source)")
    parser.add_argument("--count", type=int, default=40, help="number of single-word pulls")
    parser.add_argument("--out", type=Path, default=Path("everynoise_styles"))
    parser.add_argument("--seed", type=int)
    parser.add_argument("--atmospheric", type=float, default=0.5)
    parser.add_argument("--bouncy", type=float, default=0.5)
    parser.add_argument("--organic", type=float, default=0.5)
    parser.add_argument("--mechanical", type=float, default=0.5)
    parser.add_argument("--proximity", type=float, default=0.5,
                        help="0=random, 0.5=nearby clustering, 1=oppositional adjacency")
    args = parser.parse_args()
    rng = random.Random(args.seed)
    genres = load_genres(args.csv)
    poles = PoleWeights(args.atmospheric, args.bouncy, args.organic, args.mechanical)
    words, trace = pull_words(genres, args.count, poles, args.proximity, rng)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "styles_everynoise.txt").write_text(" ".join(words), encoding="utf-8")
    manifest = {
        "source_csv": str(args.csv), "source_genres": len(genres), "word_count": len(words),
        "seed": args.seed, "pole_weights": asdict(poles), "proximity_pairing": args.proximity,
        "coordinate_interpretation": {
            "x": "left=atmospheric, right=bouncy",
            "y": "top=organic, bottom=mechanical",
            "caveat": "Map coordinates are used as layout relationships, not formal taxonomy.",
        },
        "pulls": trace,
    }
    (args.out / "styles_everynoise_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Every Noise words: {len(words)}")


if __name__ == "__main__":
    main()
