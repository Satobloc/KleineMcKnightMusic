# DON'T RUN CODE IN THE CONVERSATION UNLESS IT'S NECESSARY FOR BUILDING NEW ARCHIVE INFRASTRUCTURE. LET THE CODE RUN IN THE ARCHIVE; IF YOU DON'T KNOW HOW TO DO THAT, READ THE READMES.

# Song-Shaped Lyrics and Random Styles Pullers

The unified Workbench can run the Lyrics and Styles pullers as one task package alongside retrieval, analysis, tests, index maintenance, and architecture edits. The hosted route returns one compiled pickup artifact.

## Lyrics

`word_rhyme_pull.py` produces six raw four-line stanzas from randomly selected cross-hopper documents. Each stanza receives a different two-rhyme scheme; the six schemes ABAB, AABB, ABBA, BBAA, BAAB, and BABA are each used once per run. `Lyrics_Hopper` receives sixteen times the hopper-selection weight of each other eligible hopper.

- Rhyme classes are identified with the CMU Pronouncing Dictionary.
- Each line is a randomized raw character window ending at a rhyme-bearing word. Source sentence, punctuation, and line boundaries do not stop the window.
- All whitespace inside a line is collapsed to single spaces. No other wording cleanup is performed.
- The four line lengths use a randomly selected roughly equal or patterned short/long distribution.
- The shortest of the six stanzas is assigned Chorus; the longest is assigned Bridge.
- A randomly selected song arrangement places the four remaining stanzas as verses and repeats the Chorus in the arrangement.
- The single concatenated song-shaped field is limited to 5,000 characters.

Run from the repository root:

```bash
python SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/word_rhyme_pull.py \
  --corpus corpus --out ./hopper_pulls --stanza-count 6 --max-chars 5000
```

Optional `--seed INTEGER` makes a run reproducible. Omit it for fresh randomness. The output folder contains only `pulls.txt`. An optional `--manifest-out PATH` writes provenance separately when explicitly requested.

## Styles

`random_style_word_puller.py` draws from every file in every corpus hopper except `NO-PULL_REF_HOPPER`; there are no content-keyword or extension filters. Text/PDF content is read directly, and unreadable binary files contribute filename fragments. `Genre_Hopper` receives eight times the weight of other hoppers, and EveryNoise content receives sixteen times the weight. The no-pull reference hopper remains excluded.

- Samples are random contiguous spans of one or two words drawn from anywhere in the eligible documents.
- All source whitespace, including line breaks, is collapsed to single spaces; the resulting Styles field is one continuous line up to 1,000 characters.
- No genre classification, semantic interpretation, or other prose cleanup is applied.

Run:

```bash
python SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/random_style_word_puller.py \
  --corpus corpus --out ./hopper_pulls --max-chars 1000
```

Optional `--seed INTEGER` makes the selection reproducible. The output folder contains only `styles.txt`. All readable files are eligible regardless of extension; PDF text extraction uses `pypdf`.

## Repository Workbench execution

The chat-facing route is the unified repository Workbench documented in [tools/WORKBENCH.md](../../../../tools/WORKBENCH.md). Open one GitHub Issue titled `[workbench] <purpose>` and put the complete plain-text task package in its body. Legacy worker addresses remain available; for example:

```text
@lyrics lyrics --max-chars 5000
@styles styles --max-chars 1000

!RUN
```

The hosted workflow delegates to `tools/workbench.py`, which validates the full task graph, runs independent jobs concurrently, respects `NEEDS:` dependencies, and returns one compiled pickup artifact. The same batch can combine generation, analysis, document retrieval, tests, index maintenance, and bounded architecture edits. Use `@patch` for existing files and `@create` for new files. Arbitrary shell commands are not accepted. The issue body is the drop; retrieve the single `PICKUP.md` artifact for results. See the Workbench specification for complete syntax and safety boundaries.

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


## Every Noise coordinate-aware Styles sampler

The structured Every Noise sampler is documented in
`../EVERYNOISE_STYLES_ENGINE.md`. It preserves map coordinates and source
metadata, provides independent atmospheric, bouncy, organic, and mechanical
weights, and uses a fifth proximity control to favor nearby clustering or
oppositional adjacency. Its output folder contains only the generated word field.

Run it with a supplied Every Noise CSV:

```bash
python SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/everynoise_style_engine.py \
  --csv path/to/enao-genres-latest.csv --count 40 \
  --atmospheric 0.5 --bouncy 0.5 --organic 0.5 --mechanical 0.5 \
  --proximity 0.5 --out ./hopper_pulls/everynoise
```

The source CSV is not bundled by this change; see the dedicated documentation
for its expected fields and current implementation boundaries.


## Modular Every Noise Styles transformation pipeline

`modular_styles_pipeline.py` composes the ordinary Styles pull with independently
activated transformations. The base word pull and passage-source selection both
weight `Genre_Hopper` 8:1 and EveryNoise content 16:1 while retaining all other
readable sources. Every Noise coordinate selection, the four pole weights, and
proximity pairing remain independent of module activation.

```bash
python SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/modular_styles_pipeline.py \
  --seed 42 \
  --atmospheric 0.7 --bouncy 0.4 --organic 0.6 --mechanical 0.8 \
  --proximity 0.85 \
  --substitution-min 0.10 --substitution-max 0.50 \
  --out ./hopper_pulls/modular
```

Modules can be selected explicitly, sequenced, repeated, and assigned
independent activation probabilities:

```bash
python SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/modular_styles_pipeline.py \
  --modules everynoise_substitution affix_mutation compound_black_hole \
  --order everynoise_substitution compound_black_hole affix_mutation \
  --repeats 2 --chance passage_replacement=0.15
```

Available modules: `passage_replacement`, `everynoise_only`,
`everynoise_substitution`, `affix_mutation`, and `compound_black_hole`.
The standard Styles target is 1,000 characters. After each module pass, the
pipeline accepts output in the 500–1,500 character range. If it falls outside
that range, it runs the eligible modules again in a newly shuffled order, up to
five cycles by default. The best candidate is retained if no cycle reaches the
range; it is not silently truncated. Set `--max-cycles N` to change the bound
(1–20 in the Workbench), and `--target-min` / `--target-max` to change the
range. Execution and transformation details are returned to callers for tests. The output directory contains only `styles.txt`.
See `EVERYNOISE_STYLES_ENGINE.md` for full behavior and controls.

Run the focused test profile in any Workbench task package with `@test music-pullers`. Parser regression tests use `@test workbench`.
