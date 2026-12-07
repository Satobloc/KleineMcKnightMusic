#!/usr/bin/env python3
"""Offer musical readings of arbitrary prompt residue.

This is an exploratory repertoire demonstrator, not a canonical decoder.
It preserves the input and emits several candidate interpretations. Selection
and musical quality assessment are deliberately left to later workshop stages.
"""
from __future__ import annotations

import argparse
import re
from dataclasses import dataclass


@dataclass
class Reading:
    family: str
    instruction: str


def numeric_digits(value: str) -> list[int]:
    return [int(ch) for ch in value if ch.isdigit()]


def ratio_readings(value: str) -> list[Reading]:
    match = re.fullmatch(r"\s*(\d+)\s*[:/]\s*(\d+)\s*", value)
    if not match:
        return []
    a, b = map(int, match.groups())
    readings = [
        Reading("numeric-melodic", f"Use a chromatic gesture: rise {a} semitones, then fall {b} semitones."),
        Reading("rhythmic-grouping", f"Create a {a}-against-{b} grouping or alternating {a}+{b} phrase cycle."),
        Reading("structural", f"Cross-reference arrangement item {a}, variation {b}."),
    ]
    if a and b and (a, b) == (3, 2):
        readings.insert(0, Reading("meter", "Use 3/2 meter."))
        readings.insert(1, Reading("interval-ratio", "Use the 3:2 frequency ratio as a just-intonation perfect fifth."))
        readings.append(Reading("echo", "Repeat the last three words or syllables twice; alternate reading: repeat the last two-word phrase three times."))
    elif a > 0 and b > 0 and a <= 16 and b in {2, 4, 8, 16}:
        readings.append(Reading("meter", f"Try {a}/{b} meter, subject to the chosen beat-unit convention."))
    return readings


def interpret_token(token: str) -> list[Reading]:
    readings: list[Reading] = []
    lower = token.lower()

    if lower == "--ar":
        readings.extend([
            Reading("phonetic", 'Render “ar” as an “arr” vocalization, growl, shout, or percussive vocal gesture.'),
            Reading("arrangement", "Treat the token as an arrangement cue or arrangement-section selector."),
            Reading("musical-term", "Treat “ar” as a cue for arpeggiation."),
        ])

    elif lower == "--q":
        readings.extend([
            Reading("literal-parameter", "Treat q as a quality parameter: alter tone quality, articulation, or production texture."),
            Reading("phonetic", 'Read q as “cue” and introduce a cue or transition.'),
            Reading("structural", "Use the following value as a variation or cue number."),
        ])

    elif lower in {"--stylize", "--chaos", "--seed"}:
        readings.append(Reading("parameter-to-performance", {
            "--stylize": "Translate the value into ornamentation, embellishment, or stylistic density.",
            "--chaos": "Translate the value into improvisational freedom, displacement, or controlled variation.",
            "--seed": "Use the value as a motif, pitch/rhythm seed, or deterministic selector.",
        }[lower]))

    digits = numeric_digits(token)
    if digits:
        pcs = [n % 12 for n in digits]
        readings.extend([
            Reading("digit-to-pitch-class", "Map digits in order to pitch classes modulo 12: " + ", ".join(map(str, pcs)) + "."),
            Reading("digit-to-rhythm", "Use the digit sequence as relative duration/count material: " + "–".join(map(str, digits)) + "."),
            Reading("digit-to-scale-degree", "Read digits as scale-degree selectors, resolving 0 according to a chosen convention."),
        ])

    if not readings:
        codepoints = [ord(ch) for ch in token]
        pcs = [n % 12 for n in codepoints]
        readings.extend([
            Reading("character-code", "Map Unicode codepoints modulo 12 to pitch classes: " + ", ".join(map(str, pcs)) + "."),
            Reading("phonetic", "Speak or sing the token; use syllable count, stress, vowels, and consonants to shape rhythm and vocal delivery."),
            Reading("structural", f"Use {len(token)} characters as a phrase-length, note-count, or rhythmic-density parameter."),
        ])
    return readings


def interpret(text: str) -> list[Reading]:
    readings: list[Reading] = []
    # Preserve the entire string as a candidate vocal/textural source.
    readings.append(Reading("whole-string", "Preserve and speak/sing the complete source string; do not discard punctuation or awkward wording."))

    # Find image-style parameter/value pairs, while retaining all unmatched text.
    pairs = list(re.finditer(r"(?<!\S)(--[A-Za-z][\w-]*)\s+([^\s]+)", text))
    for match in pairs:
        flag, value = match.group(1), match.group(2)
        readings.extend(interpret_token(flag))
        readings.extend(ratio_readings(value))
        readings.extend(interpret_token(value))

    # Always provide a generic whole-input fallback, even when no known flag exists.
    if not pairs:
        readings.extend(interpret_token(text.strip() or " "))
    else:
        unmatched = re.sub(r"(--[A-Za-z][\w-]*)\s+([^\s]+)", " ", text).strip()
        if unmatched:
            readings.extend(interpret_token(unmatched))

    # Remove exact duplicate readings while preserving order.
    unique: list[Reading] = []
    seen: set[tuple[str, str]] = set()
    for reading in readings:
        key = (reading.family, reading.instruction)
        if key not in seen:
            seen.add(key)
            unique.append(reading)
    return unique


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text", nargs="?", help="Prompt-box residue to interpret; reads stdin if omitted.")
    args = parser.parse_args()
    source = args.text if args.text is not None else __import__("sys").stdin.read()
    print("SOURCE (preserved):")
    print(source)
    print("\nCANDIDATE MUSICAL READINGS:")
    for i, reading in enumerate(interpret(source), 1):
        print(f"{i}. [{reading.family}] {reading.instruction}")


if __name__ == "__main__":
    main()
