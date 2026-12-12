# Prompt generation batch — Issue #44, run 38

- Date: 2026-12-12
- Repository revision: `41b34481fa2462069f83ed80aea02245bf410ee7`
- Workflow: [run 48944600692](https://github.com/Satobloc/KleineMcKnightMusic/actions/runs/48944600692)
- Request: [Issue #44](https://github.com/Satobloc/KleineMcKnightMusic/issues/44)
- Original bundle: `prompt-generations-44-38.zip` (Actions artifact 16604108266)

## Contents

- `lyrics.txt` — six-stanza Lyrics pull
- `styles-random.txt` — random Styles pull
- `styles-modular.txt` — modular Styles comparison

## Run result and quality note

The workflow completed successfully and uploaded its artifact. The index contains 1,078 tracked files.

This is a diagnostic batch, not production-ready prompt material:

- Lyrics contains repository operating instructions and reference prose. Its manifest shows that the two selected source documents were `Tooling_Hopper/README.md` and `Source_Hopper/USER_REFERENCE_DROP_2026-11-10.md`; all six stanzas use ABAB.
- Random Styles sampled 102 fragments from 209 qualifying documents, including assistant/reference, community, product, research, and other material. The result is a mixed metadata/prose string rather than a coherent Styles field.
- Modular Styles ran `everynoise_substitution` followed by `passage_replacement`. The latter replaced the material with a 717-character passage from `Genre_Hopper/MEZEK.txt`.

The source-selection behavior needs review against the workshop's source-boundary agreements before these pullers are used as ordinary creative requests. Full manifests and the fresh index remain in the original Actions artifact; the committed archive keeps the generated text fields and this summary.
