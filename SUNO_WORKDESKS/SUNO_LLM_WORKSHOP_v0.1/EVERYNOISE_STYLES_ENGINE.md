# Every Noise coordinate-aware Styles sampler

The first Every Noise integration is implemented in
`SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/everynoise_style_engine.py`.
It consumes the source CSV as structured data rather than treating the genre names
as an undifferentiated text document.

## Source data

The source CSV is bundled at
`corpus/Genre_Hopper/EveryNoise/enao-genres-latest.csv`. The `--csv` option
can override this path. It retains these original columns:

`genre, preview_url, preview_track, color, top, left, font_size, run_date`

The loader preserves those fields in the pull manifest and normalizes the map
coordinates to 0–1. The current coordinate interpretation is left-to-right
atmospheric-to-bouncy and top-to-bottom organic-to-mechanical, following the
fork's map description. These are layout relationships, not formal taxonomy
or scientific measurements.

## Five independent controls

Each pole is an independent 0–1 weight. Raising a pole increases the selection
weight of genres toward that pole; lowering it decreases that influence. Opposing
poles do not automatically compensate for one another.

- `--atmospheric`
- `--bouncy`
- `--organic`
- `--mechanical`

`--proximity` is a separate 0–1 control for sequential pairing and placement:

- 0: random pairing, with no coordinate relationship preference.
- 0.5: strongest preference for nearby genres.
- 1: strongest preference for distant/opposed genres adjacent in the output.
- Values between those points smoothly vary the preference.

The selection remains probabilistic at every setting. The engine uses both axes
when calculating opposition, so a pair can contrast on one or both axes.

## Run

From the repository root, after placing the source CSV at the chosen path:

```bash
python SUNO_WORKDESKS/SUNO_LLM_WORKSHOP_v0.1/tools/everynoise_style_engine.py \
  --csv path/to/enao-genres-latest.csv \
  --count 40 \
  --atmospheric 0.7 --bouncy 0.4 \
  --organic 0.6 --mechanical 0.8 \
  --proximity 0.85 \
  --out ./hopper_pulls/everynoise
```

Omit `--seed` for fresh randomness; supply it for reproducible output.
The engine writes `styles_everynoise.txt` and
`styles_everynoise_manifest.json`. The text output is a sequence of individual
genre-derived words. The manifest records each selected word, its parent genre,
coordinates, and retained source metadata.

## Current scope

This is the coordinate-selection component, not yet the full modular transformation
pipeline. It does not yet perform passage replacement, affix mutation,
compound/black-hole transformations, Every Noise percentage substitution, or
module scheduling. The standard Styles puller's 1,000-character limit is not
changed by this standalone component. The source CSV must be supplied; it has
not been copied into the corpus by this change.
