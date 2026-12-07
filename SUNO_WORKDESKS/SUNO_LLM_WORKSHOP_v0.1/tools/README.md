# Random Hopper Compiler

A deliberately rough first-pass prompt-mashup tool for the Suno workdesk.

## Run

From the repository root:

```bash
python SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/random_hopper_compiler.py
```

By default it reads every immediate subdirectory under `corpus/` as a hopper and writes:

- `hopper_pulls/lyrics_pull.txt` (up to 5,000 characters)
- `hopper_pulls/styles_pull.txt` (up to 1,000 characters)
- `hopper_pulls/pull_manifest.json` (source paths, hopper counts, lengths, and truncation)

Optional controls:

```bash
python SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/random_hopper_compiler.py --seed 20261114
python SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/random_hopper_compiler.py --corpus ./corpus --out ./my_pull --lyrics-chars 5000 --styles-chars 1000
```

## Routing behavior

- Every hopper directory is eligible. New hopper directories are discovered automatically.
- Genre and Structure pulls are strongly biased toward Styles (84%), but can land in Lyrics.
- Lyrics and writing/content-oriented hoppers are strongly biased toward Lyrics. Other hoppers use mixed routing.
- No hopper is exclusive to either field. If a preferred destination is already full, a pull can fill the other field.
- Fragments are selected randomly without replacement within a run. A shared fragment is not inserted twice.
- Fragments are concatenated with the literal divider `.` followed by a newline.
- The character limits are ceilings. If the available material is insufficient, the script reports the shortfall rather than inventing text.

Text-bearing files are split into paragraphs/rows/string values. Binary assets are not embedded; their filenames become short text fragments, while text sidecars and metadata remain eligible. Unsupported file types are ignored.

## Trial-run cautions

This is a mashup generator, not a semantic editor. It does not try to repair grammar, preserve narrative continuity, remove contradictions, or make the result conventionally coherent. That is intentional for the first trial.

Outputs are written locally and should be treated as private working material. Do not commit generated pulls or redistribute excerpts without checking source rights and privacy. Use the manifest to trace surprising or useful fragments back to their source files.

The random seed makes a run reproducible against an unchanged corpus and script version.


## Prompt-residue interpretation prototype

Run from the repository root:

```bash
python SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/interpret_prompt_residue.py 'cinematic battle-scene diorama --ar 3:2'
```

The script preserves the supplied string and emits candidate readings for common image-prompt parameters, ratios, digit sequences, Unicode codepoints, phonetic material, and structural features. It deliberately offers alternatives rather than choosing a canonical interpretation. The current `--ar 3:2` examples include 3/2 meter, a just-intonation fifth ratio, chromatic movement up three and down two semitones, 3-against-2 grouping, structural cross-reference, and echo conventions.

## Prompt-fodder statistics

Run against one or more text files or directories:

```bash
python SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/prompt_fodder_stats.py path/to/compiled_fodder.txt
python SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/prompt_fodder_stats.py corpus/Prompt_Hopper corpus/Grab_Bag
```

With no paths, the script reads standard input. It reports basic character, word, line, paragraph, and word-frequency counts. The tokenizer is intentionally simple; counts are descriptive, not linguistically definitive.

## Balanced sentence-level hopper sampler

Run from the repository root:

```bash
python SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/rhyme_association_pull.py
```

The default trial draws one sentence from every immediate hopper directory and writes a pull plus a provenance manifest under `hopper_pulls/one_sentence_per_hopper/`. It selects a document with a 50/50 blend of uniform-document probability and probability proportional to the number of extractable sentences in that document, then selects one sentence from that document.

```bash
python SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/rhyme_association_pull.py --per-hopper 20 --volume-mix 0.5 --seed 20261207
```

- `--volume-mix 0`: uniform over documents.
- `--volume-mix 1`: proportional to extractable sentence count (equivalent to uniform sampling over sentence candidates).
- Intermediate values blend the two. The default is 0.5.
- Multiple pulls within a hopper prefer distinct documents until each eligible document has been used.
- Binary assets contribute filename stems only. Generated pulls are private working material and are not committed by default.

Sentence splitting is heuristic. The manifest records document and sentence counts and source paths so the first multi-pull runs can reveal where extraction needs improvement.
