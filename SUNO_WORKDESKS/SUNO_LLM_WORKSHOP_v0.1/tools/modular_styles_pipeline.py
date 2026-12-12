#!/usr/bin/env python3
"""Composable Styles prompt transformations with Every Noise coordinate-aware pulls."""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from collections import Counter
from dataclasses import asdict
from pathlib import Path
from typing import Callable

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from everynoise_style_engine import PoleWeights, load_genres, pull_words
from random_style_word_puller import load_documents, build_report

TARGET_CHARS = 1000
HARD_MAX_CHARS = 1500
DEFAULT_CSV_PATH = Path(__file__).resolve().parents[3] / "corpus/Genre_Hopper/EveryNoise/enao-genres-latest.csv"
MODULES = ("passage_replacement", "everynoise_only", "everynoise_substitution",
           "affix_mutation", "compound_black_hole")
DEFAULT_CHANCES = {
    "passage_replacement": 0.20,
    "everynoise_only": 0.08,
    "everynoise_substitution": 0.30,
    "affix_mutation": 0.18,
    "compound_black_hole": 0.20,
}
WORD_RE = re.compile(r"\b[\w]+(?:['’\-][\w]+)*\b", re.UNICODE)


def _tokens(text: str) -> list[str]:
    return WORD_RE.findall(text)


def _paragraphs(corpus: Path) -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    for p in sorted(corpus.rglob("*")):
        if not p.is_file():
            continue
        relative = p.relative_to(corpus)
        if relative.parts and relative.parts[0] == "NO-PULL_REF_HOPPER":
            continue
        try:
            if p.suffix.lower() == ".pdf":
                from pypdf import PdfReader
                raw = "\n".join(page.extract_text() or "" for page in PdfReader(str(p)).pages)
            else:
                raw = p.read_text(encoding="utf-8-sig")
        except Exception:
            raw = p.stem.replace("_", " ").replace("-", " ")
        for para in re.split(r"\n\s*\n", raw):
            para = re.sub(r"\s+", " ", para).strip()
            if para:
                found.append((p.relative_to(corpus).as_posix(), para))
    return found


def _black_hole_compact(value: str, rng: random.Random) -> str:
    """Fuse two neighboring tokens, hollow a middle vowel cluster, and absorb edge chars."""
    tokens = list(re.finditer(r"\S+", value))
    if len(tokens) < 2:
        return value
    index = rng.randrange(len(tokens) - 1)
    left, right = tokens[index], tokens[index + 1]
    compound = left.group() + right.group()
    vowels = list(re.finditer(r"[aeiouyAEIOUY]+", compound))
    if vowels:
        hollow = vowels[len(vowels) // 2]
        compound = compound[:hollow.start()] + compound[hollow.end():]
    prefix, suffix = value[:left.start()], value[right.end():]
    previous, following = list(re.finditer(r"\S+", prefix)), list(re.finditer(r"\S+", suffix))
    if previous:
        prior = previous[-1]
        if prior.end() == len(prefix.rstrip()) and prior.group():
            char = prior.group()[-1]
            prefix = prefix[:prior.end() - 1] + prefix[prior.end():]
            compound = char + compound
    if following:
        nxt = following[0]
        if nxt.start() == len(suffix) - len(suffix.lstrip()) and nxt.group():
            char = nxt.group()[0]
            suffix = suffix[:nxt.start()] + suffix[nxt.start() + 1:]
            compound += char
    return prefix + compound + suffix


def _trim_passage(text: str, rng: random.Random) -> tuple[str, list[str]]:
    """Reduce an overlong paragraph to the normal target without fixed-order bias."""
    actions: list[str] = []
    value = text
    while len(value) > TARGET_CHARS:
        sentences = re.split(r"(?<=[.!?])\s+", value)
        if len(sentences) > 1 and rng.random() < 0.55:
            del sentences[rng.randrange(len(sentences))]
            value = " ".join(sentences)
            actions.append("random_sentence_removed")
            continue
        words = list(re.finditer(r"\S+", value))
        if not words:
            break
        if len(words) > 2 and rng.random() < 0.30:
            compacted = _black_hole_compact(value, rng)
            if compacted != value:
                value = compacted
                actions.append("black_hole_compound_absorbed_adjacent_characters")
                continue
        # Prefer removable whitespace/punctuation and shorter words, but randomize ties.
        ranked = sorted(range(len(words)), key=lambda i: (
            len(re.sub(r"\w", "", words[i].group())) == 0,
            len(words[i].group()),
            rng.random(),
        ))
        victim = words[ranked[0]]
        value = (value[:victim.start()] + value[victim.end():]).strip()
        actions.append("word_or_punctuation_removed")
    return re.sub(r"\s+", " ", value).strip(), actions


def passage_replacement(current: str, context: dict, rng: random.Random) -> str:
    """Infuse a source passage after replacing its words with EveryNoise terms.

    The existing Styles prompt is retained intact; only a transformed passage
    fragment is appended.
    """
    paragraphs = context["paragraphs"]
    eligible_passages = [(source, passage) for source, passage in paragraphs
                         if WORD_RE.search(passage)]
    if not eligible_passages:
        context["events"].append({
            "module": "passage_replacement", "skipped": "no_word_tokens_in_source_passages"
        })
        return current
    def passage_weight(item: tuple[str, str]) -> float:
        source_path = Path(item[0]).parts
        if any("everynoise" in part.casefold() or "every noise" in part.casefold()
               for part in source_path):
            return 16.0
        if source_path and source_path[0] == "Genre_Hopper":
            return 8.0
        return 1.0

    source, paragraph = rng.choices(
        eligible_passages, weights=[passage_weight(item) for item in eligible_passages], k=1
    )[0]
    max_fragment = min(220, max(40, TARGET_CHARS // 4))
    if len(paragraph) > max_fragment:
        start = rng.randrange(max(1, len(paragraph) - max_fragment + 1))
        paragraph = paragraph[start:start + max_fragment]
    passage_context = dict(context)
    passage_context["substitution_percent"] = (1.0, 1.0)
    passage_context["events"] = []
    mutated = everynoise_substitution(paragraph, passage_context, rng)
    context["events"].append({
        "module": "passage_replacement", "source": source,
        "source_weight": passage_weight((source, paragraph)),
        "source_weighting": {"Genre_Hopper": 8, "EveryNoise_content": 16, "all_other_hoppers": 1},
        "selection": "passage_fragment_appended_after_full_everynoise_word_substitution",
        "source_fragment_characters": len(paragraph),
        "mutated_fragment_characters": len(mutated),
        "noise_mutation": passage_context["events"],
    })
    return current.rstrip() + " " + mutated


def _noise_words(count: int, context: dict, rng: random.Random) -> tuple[list[str], list[dict]]:
    words, trace = pull_words(
        context["genres"], max(1, count), context["poles"],
        context["proximity"], rng,
    )
    return words[:count], trace[:count]


def everynoise_only(current: str, context: dict, rng: random.Random) -> str:
    """Strongly EveryNoise-dress the existing prompt while retaining original words."""
    transform_context = dict(context)
    transform_context["substitution_percent"] = (0.65, 0.85)
    transform_context["events"] = []
    result = everynoise_substitution(current, transform_context, rng)
    context["events"].append({
        "module": "everynoise_only",
        "behavior": "strong_word_level_everynoise_dressing; original_prompt_structure_retained",
        "noise_mutation": transform_context["events"],
    })
    return result


def everynoise_substitution(current: str, context: dict, rng: random.Random) -> str:
    matches = list(WORD_RE.finditer(current))
    if not matches:
        return current
    low, high = context["substitution_percent"]
    percent = rng.uniform(low, high)
    count = min(len(matches), round(len(matches) * percent))
    if percent > 0 and count == 0:
        count = 1
    chosen = set(rng.sample(range(len(matches)), count))
    words, trace = _noise_words(count, context, rng)
    # Reconstruct in source order; replacement words map to selected token positions.
    ordered_positions = sorted(chosen)
    replacements_by_index = dict(zip(ordered_positions, words))
    substitution_trace = [
        {"token_index": index, "original_word": matches[index].group(),
         "replacement_word": word, "source": trace[position]}
        for position, (index, word) in enumerate(zip(ordered_positions, words))
    ]
    chunks, cursor = [], 0
    for i, match in enumerate(matches):
        chunks.append(current[cursor:match.start()])
        chunks.append(replacements_by_index.get(i, match.group()))
        cursor = match.end()
    chunks.append(current[cursor:])
    context["events"].append({"module": "everynoise_substitution",
                              "percentage": round(percent, 4),
                              "replaced_words": count, "pulls": trace,
                              "substitutions": substitution_trace})
    return "".join(chunks)


def _affixes(corpus: Path) -> tuple[list[str], list[str]]:
    prefix_counts: Counter[str] = Counter()
    suffix_counts: Counter[str] = Counter()
    for p in corpus.rglob("*"):
        relative = p.relative_to(corpus)
        if relative.parts and relative.parts[0] == "NO-PULL_REF_HOPPER":
            continue
        if p.is_file():
            try:
                if p.suffix.lower() == ".pdf":
                    from pypdf import PdfReader
                    text = "\n".join(page.extract_text() or "" for page in PdfReader(str(p)).pages)
                else:
                    text = p.read_text(encoding="utf-8-sig", errors="ignore")
            except Exception:
                text = p.stem.replace("_", " ").replace("-", " ")
            for word in _tokens(text.lower()):
                if len(word) >= 6:
                    prefix_counts.update((word[:2], word[:3]))
                    suffix_counts.update((word[-2:], word[-3:]))
    prefixes = [a for a, n in prefix_counts.items() if n >= 3]
    suffixes = [a for a, n in suffix_counts.items() if n >= 3]
    return prefixes or ["neo", "hyper", "post"], suffixes or ["core", "wave", "punk"]


def affix_mutation(current: str, context: dict, rng: random.Random) -> str:
    matches = list(WORD_RE.finditer(current))
    if not matches:
        return current
    prefixes, suffixes = context["affixes"]
    count = max(1, round(len(matches) * rng.uniform(0.03, 0.15)))
    chosen = set(rng.sample(range(len(matches)), min(count, len(matches))))
    output, cursor, changed = [], 0, []
    for i, match in enumerate(matches):
        output.append(current[cursor:match.start()])
        word = match.group()
        if i in chosen:
            use_prefix = rng.random() < 0.5
            affix = rng.choice(prefixes if use_prefix else suffixes)
            word = affix + word if use_prefix else word + affix
            changed.append({"from": match.group(), "to": word, "affix": affix,
                            "position": "prefix" if use_prefix else "suffix"})
        output.append(word)
        cursor = match.end()
    output.append(current[cursor:])
    context["events"].append({"module": "affix_mutation", "mutations": changed})
    return "".join(output)


def compound_black_hole(current: str, context: dict, rng: random.Random) -> str:
    """Fuse adjacent words, hollow a central syllable, and draw in boundary characters."""
    matches = list(WORD_RE.finditer(current))
    if len(matches) < 2:
        return current
    pair_count = min(len(matches) // 2, max(1, round(len(matches) * rng.uniform(0.02, 0.08))))
    starts = sorted(rng.sample(range(len(matches) - 1), min(pair_count, len(matches) - 1)), reverse=True)
    value = current
    events = []
    for index in starts:
        # Re-scan because prior edits may have shifted offsets.
        now = list(WORD_RE.finditer(value))
        if index + 1 >= len(now):
            continue
        left, right = now[index], now[index + 1]
        between = value[left.end():right.start()]
        if len(between) > 3 or "\n" in between:
            continue
        compound = left.group() + right.group()
        vowels = list(re.finditer(r"[aeiouyAEIOUY]+", compound))
        hollowed = ""
        if vowels:
            hollow = vowels[len(vowels) // 2]
            hollowed = hollow.group()
            compound = compound[:hollow.start()] + compound[hollow.end():]
        # The hollow compound draws one boundary character from each neighbor.
        # Characters are moved into the compound; they are not duplicated.
        absorbed = []
        prefix = value[:left.start()]
        suffix = value[right.end():]
        previous = list(WORD_RE.finditer(prefix))
        following = list(WORD_RE.finditer(suffix))
        if previous and previous[-1].end() == len(prefix.rstrip()):
            prev = previous[-1]
            char = prev.group()[-1:]
            if char:
                prefix = prefix[:prev.end() - 1] + prefix[prev.end():]
                compound = char + compound
                absorbed.append({"side": "left", "character": char})
        if following and following[0].start() == len(suffix) - len(suffix.lstrip()):
            nxt = following[0]
            char = nxt.group()[:1]
            if char:
                suffix = suffix[:nxt.start()] + suffix[nxt.start() + 1:]
                compound += char
                absorbed.append({"side": "right", "character": char})
        value = prefix + compound + suffix
        events.append({"source_words": [left.group(), right.group()],
                       "result": compound, "hollowed_cluster": hollowed,
                       "absorbed_characters": absorbed,
                       "operation": "compound_black_hole"})
    context["events"].append({"module": "compound_black_hole", "transformations": events})
    return value


TRANSFORMS: dict[str, Callable] = {
    "passage_replacement": passage_replacement,
    "everynoise_only": everynoise_only,
    "everynoise_substitution": everynoise_substitution,
    "affix_mutation": affix_mutation,
    "compound_black_hole": compound_black_hole,
}


def enforce_final_ceiling(value: str) -> tuple[str, bool]:
    """Apply the absolute 1,500-character ceiling after all transformations."""
    truncated = len(value) > HARD_MAX_CHARS
    return (value[:HARD_MAX_CHARS] if truncated else value), truncated


def run_pipeline(
    corpus: Path, genres_path: Path, seed: int | None = None,
    poles: PoleWeights | None = None, proximity: float = 0.5,
    module_chances: dict[str, float] | None = None,
    selected_modules: list[str] | None = None, order: list[str] | None = None,
    repeats: int = 1, substitution_percent: tuple[float, float] = (0.10, 0.50),
    max_cycles: int = 5, target_min: int = 500, target_max: int = HARD_MAX_CHARS,
) -> tuple[str, dict]:
    rng = random.Random(seed)
    poles = poles or PoleWeights()
    poles.validate()
    if not 0 <= proximity <= 1:
        raise ValueError("proximity must be between 0 and 1")
    if not (0 <= substitution_percent[0] <= substitution_percent[1] <= 1):
        raise ValueError("substitution percentages must satisfy 0 <= min <= max <= 1")
    if repeats < 1:
        raise ValueError("repeats must be at least 1")
    if max_cycles < 1:
        raise ValueError("max_cycles must be at least 1")
    if not 0 <= target_min < target_max:
        raise ValueError("target range must satisfy 0 <= min < max")
    chances = dict(DEFAULT_CHANCES)
    if module_chances:
        unknown = set(module_chances) - set(MODULES)
        if unknown:
            raise ValueError(f"Unknown modules: {sorted(unknown)}")
        chances.update(module_chances)
    if any(not 0 <= v <= 1 for v in chances.values()):
        raise ValueError("module activation chances must be between 0 and 1")
    selected = selected_modules or []
    if any(m not in MODULES for m in selected):
        raise ValueError("Unknown explicitly selected module")
    if order and (set(order) - set(MODULES) or len(order) != len(set(order))):
        raise ValueError("Module order must contain unique known module names")
    docs, skipped = load_documents(corpus)
    base, base_manifest = build_report(docs, TARGET_CHARS, rng)
    paragraphs = _paragraphs(corpus)
    genres = load_genres(genres_path)
    context = {
        "corpus": corpus, "paragraphs": paragraphs, "genres": genres,
        "poles": poles, "proximity": proximity, "events": [],
        "substitution_percent": substitution_percent,
        "affixes": _affixes(corpus),
    }
    eligible = [m for m in MODULES if m in selected or rng.random() < chances[m]]
    if order:
        execution_order = [m for m in order if m in eligible]
        execution_order += [m for m in eligible if m not in execution_order]
    else:
        execution_order = eligible[:]
        rng.shuffle(execution_order)
    output = base
    executed = []
    cycle_records = []
    best_output = None
    best_score = None
    previous_order = execution_order[:]
    cycles_run = 0
    for cycle in range(1, max_cycles + 1):
        cycles_run = cycle
        if cycle > 1 and execution_order:
            next_order = execution_order[:]
            rng.shuffle(next_order)
            if len(next_order) > 1 and next_order == previous_order:
                next_order = next_order[1:] + next_order[:1]
            execution_order = next_order
        cycle_start = len(output)
        cycle_trace_start = len(executed)
        for _ in range(repeats):
            for module in execution_order:
                before = len(output)
                output = TRANSFORMS[module](output, context, rng)
                executed.append({"module": module, "cycle": cycle,
                                 "pass": len(executed) + 1,
                                 "input_characters": before, "output_characters": len(output)})
        cycle_length = len(output)
        in_range = target_min <= cycle_length <= target_max
        score = (0 if in_range else 1, abs(cycle_length - TARGET_CHARS))
        if best_score is None or score < best_score:
            best_score, best_output = score, output
        cycle_records.append({
            "cycle": cycle, "input_characters": cycle_start,
            "output_characters": cycle_length, "within_target_range": in_range,
            "execution_order": execution_order[:],
            "modules_executed": len(executed) - cycle_trace_start,
        })
        previous_order = execution_order[:]
        if in_range or not execution_order:
            break
    output = best_output if best_output is not None else output
    pre_cap_length = len(output)
    was_truncated = False
    manifest = {
        "seed": seed, "initial_material": base, "final_material": output,
        "base_pull_manifest": base_manifest, "module_chances": chances,
        "explicit_modules": selected, "eligible_modules": eligible,
        "execution_order": execution_order, "execution_trace": executed,
        "module_events": context["events"], "repeats": repeats,
        "retry_policy": {"target_min": target_min, "target_max": target_max,
                         "max_cycles": max_cycles, "cycles_run": cycles_run,
                         "target_met": target_min <= len(output) <= target_max,
                         "cycle_history": cycle_records,
                         "selected_candidate_characters": len(output)},
        "coordinate_controls": {"pole_weights": asdict(poles), "proximity": proximity},
        "substitution_percent_range": list(substitution_percent),
        "character_policy": {"normal_target": TARGET_CHARS, "overflow_allowance": 500,
                             "hard_ceiling": HARD_MAX_CHARS,
                             "pre_cap_characters": pre_cap_length,
                             "truncated": was_truncated},
        "source": {"corpus": str(corpus), "every_noise_csv": str(genres_path),
                   "genre_records": len(genres), "skipped_files": skipped},
    }
    return output, manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, default=Path("corpus"))
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV_PATH)
    parser.add_argument("--out", type=Path, default=Path("modular_styles"))
    parser.add_argument("--seed", type=int)
    parser.add_argument("--modules", nargs="*", choices=MODULES, default=[])
    parser.add_argument("--order", nargs="*", choices=MODULES)
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--max-cycles", type=int, default=5)
    parser.add_argument("--target-min", type=int, default=500)
    parser.add_argument("--target-max", type=int, default=1500)
    parser.add_argument("--substitution-min", type=float, default=0.10)
    parser.add_argument("--substitution-max", type=float, default=0.50)
    parser.add_argument("--chance", action="append", default=[], metavar="MODULE=0.25")
    parser.add_argument("--atmospheric", type=float, default=0.5)
    parser.add_argument("--bouncy", type=float, default=0.5)
    parser.add_argument("--organic", type=float, default=0.5)
    parser.add_argument("--mechanical", type=float, default=0.5)
    parser.add_argument("--proximity", type=float, default=0.5)
    args = parser.parse_args()
    chances = {}
    for item in args.chance:
        try:
            name, value = item.split("=", 1)
            chances[name] = float(value)
        except ValueError:
            parser.error(f"Invalid --chance {item!r}; use MODULE=0.25")
    output, manifest = run_pipeline(
        args.corpus, args.csv, args.seed,
        PoleWeights(args.atmospheric, args.bouncy, args.organic, args.mechanical),
        args.proximity, chances, args.modules, args.order, args.repeats,
        (args.substitution_min, args.substitution_max),
        args.max_cycles, args.target_min, args.target_max,
    )
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "styles_manifest.json").unlink(missing_ok=True)
    (args.out / "styles.txt").write_text(output, encoding="utf-8")
    retry = manifest["retry_policy"]
    print(f"Styles: {len(output)} characters; cycles={retry['cycles_run']}/{retry['max_cycles']}; "
          f"target_met={retry['target_met']}")


if __name__ == "__main__":
    main()
