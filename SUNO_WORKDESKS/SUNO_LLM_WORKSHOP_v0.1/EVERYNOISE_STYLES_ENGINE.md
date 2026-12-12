# Every Noise coordinate-aware Styles engine

The coordinate sampler is in
\`tools/everynoise_style_engine.py\`. The composable prompt pipeline is in
\`tools/modular_styles_pipeline.py\`.

## Bundled source

The original source CSV is bundled at
\`corpus/Genre_Hopper/EveryNoise/enao-genres-latest.csv\`; the adjacent README
records provenance. Its original columns are retained:

\`genre, preview_url, preview_track, color, top, left, font_size, run_date\`

Coordinates are normalized to 0–1. The map is treated as a two-axis layout:
left-to-right atmospheric-to-bouncy and top-to-bottom organic-to-mechanical.
These are map relationships, not a formal taxonomy or scientific measurement.

## Five coordinate controls

The four pole weights are independent values from 0 to 1:

- \`--atmospheric\`
- \`--bouncy\`
- \`--organic\`
- \`--mechanical\`

Raising either or both opposing poles increases the corresponding pole influence;
there is no automatic compensation between them.

\`--proximity\` independently controls sequential pairing:

- 0: random, no coordinate preference
- 0.5: strongest nearby clustering
- 1: strongest distant/oppositional pairing
- intermediate values blend the preferences probabilistically

Every Noise source words are selected one word at a time. Multiword genre names
are split into individual word candidates. The manifest traces each word to its
genre and original source metadata.

## Modular pipeline

Run from the repository root:

\`\`\`bash
python SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/modular_styles_pipeline.py \\
  --seed 42 \\
  --atmospheric 0.7 --bouncy 0.4 --organic 0.6 --mechanical 0.8 \\
  --proximity 0.85 \\
  --substitution-min 0.10 --substitution-max 0.50 \\
  --out ./hopper_pulls/modular
\`\`\`

The pipeline first builds the ordinary random Styles passage using the existing
Styles corpus puller, then independently rolls each module's activation chance.
Default activation chances are deliberately independent and configurable:

| Module | Default activation chance |
|---|---:|
| \`passage_replacement\` | 0.20 |
| \`everynoise_only\` | 0.08 |
| \`everynoise_substitution\` | 0.30 |
| \`affix_mutation\` | 0.18 |
| \`compound_black_hole\` | 0.20 |

Set a chance explicitly with repeated \`--chance MODULE=VALUE\` arguments. A
module explicitly named with \`--modules\` is guaranteed to run for that pull;
other modules remain independently eligible by chance. Use \`--order\` to
specify the order of named modules; eligible modules not named there are
appended in shuffled order. \`--repeats N\` repeats the full eligible sequence.
Modules execute sequentially and receive the prior module's output.

### Module behavior

- `passage_replacement`: selects a source-passage fragment, replaces every word
  in that fragment with a single-word Every Noise term, then appends the mutated
  fragment to the current Styles prompt. Existing prompt text is never replaced.
- `everynoise_only`: strongly dresses the existing prompt by replacing 65–85%
  of its words with single-word Every Noise pulls; original words and prompt
  structure remain in place.
- `everynoise_substitution`: replaces a random percentage of prompt words
  (default range 10–50%) with single-word Every Noise pulls.
- `affix_mutation`: learns frequent short prefixes and suffixes from corpus
  text and randomly attaches them to selected words.
- `compound_black_hole`: randomly fuses adjacent words, hollows a central vowel cluster, and draws
  boundary characters from neighboring words into the compound.

Every module transforms the current Styles prompt; none swaps in a raw source
passage or discards the existing prompt. The coordinate controls affect Every
Noise word selection, not whether a module activates.

## Character policy and output

The ordinary target is 1,000 characters. Transformations may overflow by up to
500 characters; the final output is hard-truncated at 1,500 characters. Every
Noise substitutions operate on individual words; the final pipeline ceiling
applies to the assembled output.

The pipeline writes only `styles.txt`, containing the generated Styles prompt.
Execution and transformation details remain available to callers for tests but
are not written into the generation folder.

## Scope boundary

The standalone coordinate sampler remains available for direct word pulls.
The modular pipeline composes it with the existing random Styles corpus puller;
it does not replace the separate general hopper compiler workflow.
