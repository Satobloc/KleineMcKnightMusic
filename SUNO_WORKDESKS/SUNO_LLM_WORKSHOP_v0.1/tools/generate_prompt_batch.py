#!/usr/bin/env python3
"""Generate complete, flat prompt files in PROMPT_GENERATIONS.

Each output is one UTF-8 text file containing labeled STYLES and LYRICS
fields. Filenames use [DDMONYY_HH.MM] First_Three_Words.txt.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[3]
TOOLS = ROOT / "SUNO_WORKDESKS" / "SUNO_LLM_WORKSHOP_v0.1" / "tools"
OUTPUT = ROOT / "PROMPT_GENERATIONS"
TZ = ZoneInfo("America/New_York")


def first_three_words(lyrics: str) -> str:
    body = re.sub(r"\[[^\]]*\]", " ", lyrics)
    words = re.findall(r"[A-Za-z0-9]+(?:['’][A-Za-z0-9]+)*", body)
    if not words:
        raise RuntimeError("Lyrics output contains no usable title words.")
    chosen = words[:3]
    cleaned = []
    for word in chosen:
        parts = re.split(r"([-'])", word)
        cleaned.append("".join(p if p in {"-", "'"} else p[:1].upper() + p[1:].lower()
                               for p in parts))
    return "_".join(cleaned)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, default=ROOT / "corpus")
    parser.add_argument("--runs", type=int, default=1)
    parser.add_argument("--max-lyrics-chars", type=int, default=5000)
    parser.add_argument("--max-styles-chars", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    if not 1 <= args.runs <= 10:
        parser.error("--runs must be between 1 and 10")

    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=True)
    for index in range(args.runs):
        work = args.output / f".generation-{index + 1:02d}"
        work.mkdir(parents=True, exist_ok=True)
        common = ["--corpus", str(args.corpus), "--out", str(work)]
        if args.seed is not None:
            seed = args.seed + index
            seed_args = ["--seed", str(seed)]
        else:
            seed_args = []

        subprocess.run([
            sys.executable, str(TOOLS / "word_rhyme_pull.py"),
            *common, "--stanza-count", "6", "--max-chars",
            str(args.max_lyrics_chars), *seed_args
        ], cwd=ROOT, check=True, capture_output=True, text=True)
        subprocess.run([
            sys.executable, str(TOOLS / "random_style_word_puller.py"),
            *common, "--max-chars", str(args.max_styles_chars), *seed_args
        ], cwd=ROOT, check=True, capture_output=True, text=True)

        styles = (work / "styles.txt").read_text(encoding="utf-8").strip()
        lyrics = (work / "pulls.txt").read_text(encoding="utf-8").strip()
        title = first_three_words(lyrics)
        stamp = datetime.now(TZ) + timedelta(minutes=index)
        filename = f"[{stamp.strftime('%d%b%y_%H.%M').upper()}] {title}.txt"
        destination = args.output / filename
        while destination.exists():
            stamp += timedelta(minutes=1)
            filename = f"[{stamp.strftime('%d%b%y_%H.%M').upper()}]-{title}.txt"
            destination = args.output / filename

        combined = f"STYLES\n{styles}\n\nLYRICS\n{lyrics}\n"
        destination.write_text(combined, encoding="utf-8")
        print(destination.relative_to(ROOT) if destination.is_relative_to(ROOT) else destination)

        for path in work.iterdir():
            path.unlink()
        work.rmdir()


if __name__ == "__main__":
    main()
