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
python SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/random_hopper_compiler.py --include-no-pull
python SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/random_hopper_compiler.py --corpus ./corpus --out ./my_pull --lyrics-chars 5000 --styles-chars 1000
```

## Routing behavior

- Every immediate hopper directory is discovered automatically except `NO-PULL_REF_HOPPER`, whose own README says its contents are not ordinarily pulled for prompt construction. Use `--include-no-pull` to opt in explicitly. No other hopper allowlist is applied.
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

## Repository Workbench execution

The chat-driven repository route is `.github/workflows/workbench-command.yml`. It accepts a GitHub Issue opened by `Satobloc` whose title begins `[workbench]` and whose body is a validated JSON command.

Example issue body:

```json
{
  "command": "hopper-trial",
  "lyrics_chars": 5000,
  "styles_chars": 1000
}
```

Add an integer `seed` to reproduce a run against the same source revision; omit it for fresh randomness. The workflow checks out the exact repository revision associated with the issue event and runs the compiler from that revision. The current command path uses the compiler's default corpus discovery: every immediate subdirectory of `corpus/` is eligible except `NO-PULL_REF_HOPPER`, whose own README says it is not ordinarily pulled for prompt construction. It does not impose another hopper allowlist or enable `--style-triage`. Add `"include_no_pull": true` to the issue JSON to opt into that hopper.

Before compilation, the workflow checks Python syntax and the command-line interface, then runs the compiler's unit tests. It writes to a run-specific temporary directory, prints the complete Lyrics and Styles outputs in separate GitHub Actions log groups, and uploads those two files plus `pull_manifest.json` as a seven-day artifact. The manifest records the seed, hopper/fragment counts, per-field character totals, and source paths. Retrieve the job logs to display the fields directly; retrieve the artifact to inspect or preserve the complete files and manifest.

This is the default run/collect/display path for chat-assisted compiler work. The issue records the command, the workflow run records execution, and the artifact contains generated output. The compiler does not commit generated pulls or alter corpus sources. Do not treat a successful run as creative evaluation; inspect the output and provenance separately.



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


## Sentence-level hopper pull engine

`rhyme_association_pull.py` samples one sentence from one randomly selected
document in every immediate hopper directory by default:

```bash
python SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/rhyme_association_pull.py
```

The default document weighting is a 50/50 blend:

`P(document) = 0.5 / number_of_documents + 0.5 * document_sentence_count / total_sentences`

This gives every document a baseline chance while allowing longer documents
to contribute proportionally more often. It avoids both extremes: uniform
sampling across all sentences (which lets very large documents dominate) and
uniform sampling across documents (which can overrepresent tiny documents).
Additional pulls within a hopper prefer documents not yet used in that run.

Useful controls:

```bash
python SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/rhyme_association_pull.py --per-hopper 5
python SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/rhyme_association_pull.py --volume-mix 0.25
python SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/rhyme_association_pull.py --seed 20261207
python SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/rhyme_association_pull.py --no-enrichment
```

The first enrichment pass prints rough rhyme candidates and lexical-overlap
associations alongside each sampled sentence. Rhyme matching is currently
orthographic, not phonetic; association matching is shared-word overlap, not
semantic search. These are scaffolds to test and replace as actual pulls
reveal what is useful. Output and a provenance manifest are written under
`hopper_pulls/one_sentence_per_hopper/` by default; generated pulls should
remain private working material and should not be committed automatically.

### Rhyme and association behavior

The sampler also attaches two exploratory candidate lists to each pull:

- Semantic/topical association is always on. The current baseline is shared-content-word overlap, not a full semantic model; inspect it as a transparent first pass.
- Rhyme options are enabled by default for 65% of pulls, with up to six candidates. The first rhyme key is spelling-based and is not a pronunciation-aware rhyme dictionary.

Controls:

```bash
python SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/rhyme_association_pull.py --rhyme-rate 0.35
python SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/rhyme_association_pull.py --no-rhyme
```

Turning rhyme off does not turn off semantic/topical association. The rate applies independently to each pull, not to the number of individual rhyme candidates.


## Request-driven GitHub Actions execution

The sentence sampler now has a bounded repository-native execution route.

- Workflow: `.github/workflows/hopper-pull.yml`
- Request/config: `SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/requests/hopper_pull_request.json`
- Request validator/runner: `tools/run_hopper_pull_request.py`
- Sampler: `tools/rhyme_association_pull.py`

You can also execute the same request locally from the repository root:

```bash
python SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/run_hopper_pull_request.py \
  SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/requests/hopper_pull_request.json \
  --out ./hopper_pulls/request_run
```

Edit and commit the request JSON to trigger a run. Supported fields:

```json
{
  "schema_version": 1,
  "operation": "sentence_pull",
  "per_hopper": 1,
  "volume_mix": 0.5,
  "seed": 20261207,
  "rhyme_rate": 0.65,
  "no_rhyme": false
}
```

The runner rejects unknown keys and invalid/out-of-range values. `per_hopper` is limited to 1–500. The workflow checks out the exact triggering commit, runs Python 3.12, and uploads `pulls.txt` plus `pull_manifest.json` as a 30-day Actions artifact. Download the artifact from the corresponding workflow run. The workflow has read-only repository permissions and does not commit generated pulls or alter corpus sources.

To run another sample, change the request (a new seed is useful) and commit it again. Changes to scripts or corpus files alone do not launch a pull; an explicit request-file change is required.

This execution layer borrows only generic archive-operational practices: request-file triggering, bounded validated inputs, exact source revision capture, isolated generated outputs, artifact delivery, and provenance manifests. It does not import SAT/H(s)H scientific premises, theory-development methods, symbols, or theory authority.
