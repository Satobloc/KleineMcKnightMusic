# Pulling System Design — First Pass

## Three complementary lanes

1. **Total-random pull** — the baseline. Select source material without trying to make it relevant, harmonious, coherent, or aesthetically useful.
2. **Rhyme puller** — an optional augmentation lane. When enabled, a configurable proportion of prompts should receive several rhyme candidates. The default should be nonzero; it must also be possible to switch it off. The first implementation can offer exact rhyme, slant rhyme, multisyllabic rhyme, assonance, consonance, and phrase-level sound echoes as distinguishable candidate types. Do not silently rewrite the source line.
3. **Semantic/topical association puller** — an always-available association lane. It finds related ideas, topics, objects, actions, settings, terminology, and conceptual neighbors before or alongside material selection. It is not designed as a user-facing on/off or intensity control at this stage. Association is an aid to discovery, not a relevance gate: unexpected and weak associations remain eligible.

The lanes can contribute independently to the same prompt. A rhyme candidate or semantic association must not replace the random source pull.

## Document-balanced random selection

The first sampling engine draws from each immediate hopper directory. For a selected hopper:

- Choose a document using a mixture of two distributions:
  - uniform over eligible documents;
  - proportional to each document's number of extractable sentence candidates.
- Default mixture is 50/50:
  `P(document) = 0.5 / N_documents + 0.5 * (document_sentence_count / total_sentence_count)`.
- Then choose one sentence uniformly from that document.
- When drawing multiple items from one hopper, prefer distinct documents without replacement until all eligible documents have been used; only then may a document recur.

This is an explicit compromise between equal treatment of documents and probability proportional to corpus volume. A one-sentence document is not guaranteed a place in every pull, and a very large document does not monopolize the hopper. The `--volume-mix` setting exposes the blend for experiments; 0 means uniform documents, 1 means uniform sentences across the hopper.

For the first exercise, default to one sentence per hopper. Later runs can request many pulls per hopper and compare the observed distributions.

## Sentence and source handling

- Preserve source wording; do not normalize spelling, punctuation, grammar, or odd formatting in the stored pull.
- Keep source path and extraction metadata beside every pull.
- Sentence splitting is heuristic. Raw conversation exports, code, tables, metadata records, and unusual punctuation will expose edge cases; mark these rather than pretending sentence boundaries are certain.
- Binary assets contribute a filename stem as a text seed, not invented descriptive content.
- The corpus directory is a curated working subset and must not be assumed to represent every private source archive.
- Do not commit generated raw pulls by default. Keep them as private working material unless the user explicitly asks to preserve a reviewed sample.

## Preliminary indexing watchlist (not an index)

During sampling, note source types that may deserve closer inspection and later extraction into the creative idea scratch:

- high-level ideation and prompt-construction conversations;
- musical reference books, music theory, instrumentation, orchestration, and historical practice;
- prompt examples, genre terminology, and style descriptions;
- original lyrics, fiction, and other writing;
- musical code, arrangement experiments, and executable composition sketches;
- audio examples and their associated metadata;
- research papers, official product documentation, and community observations;
- tool repositories and prompt-analysis utilities.

These are provisional source families observed in the current corpus layout, not a final taxonomy. Sampling should be allowed to reveal additional categories and crossovers.

## Optional style-document triage

The shared random lyrics/styles compiler supports an opt-in pre-pull document filter:
`python tools/random_hopper_compiler.py --style-triage`

When enabled, a readable text document is eligible to contribute to Styles only if its body contains either `genres` or `styles` as a case-insensitive whole word. JSON documents are inspected through string-valued leaves; JSON property names alone do not qualify. Binary assets are not scanned and their filename seeds remain Lyrics-only in triage mode. Nonmatching text documents remain eligible for Lyrics. The filter is off by default, preserving the original all-corpus behavior.

The output manifest records matched, unmatched, and unscanned binary paths. This is a lexical first-pass gate, not a semantic classifier: a passing document may mention genres/styles without containing a useful style description, and relevant documents using other terminology may be excluded. Review the manifest and use the default unfiltered mode when broad discovery is preferred.

## Exploratory random style-word sampler

The separate `tools/random_style_word_puller.py` is designed to inspect what the heterogeneous corpus actually contains, not to extract a curated list of genre names.

Run from the workshop directory:

```bash
python tools/random_style_word_puller.py --count 200
python tools/random_style_word_puller.py --count 500 --seed 1234
```

- A readable document qualifies when its body contains the case-insensitive whole word `genres` or `styles`. For JSON, string values qualify; property names do not.
- The matching terms are only a document gate. Samples are drawn from anywhere in each qualifying document, including unrelated passages.
- Each sample is a random contiguous one- or two-word span. Sampling is with replacement.
- The requested total is distributed as evenly as possible across qualifying documents; remainder samples are assigned to randomly selected documents. If there are more qualifying documents than requested samples, a random subset receives one sample each.
- `style_word_pulls/random_style_word_samples.txt` contains comma-separated samples grouped under source-document headings.
- `style_word_pulls/genre_style_density.json` records per-document word counts, counts of `genre`, `genres`, `style`, and `styles`, occurrences per 1,000 words, and corpus totals.
- Outputs are local working artifacts and should not be committed by default.

The random sample is intentionally not a genre-name extractor. The density report is a separate measurement: random word sampling alone would not provide a reliable estimate of how much genre/style terminology occurs in the qualifying documents.

## Current prototype status

The current script implements all three lanes at a deliberately simple level:
- random sentence sampling with the document-weighting blend above;
- optional spelling-tail rhyme candidates, enabled for 65% of pulls by default and disabled with `--no-rhyme`;
- always-on lexical-overlap associations as a transparent first baseline.

The association prototype is not yet semantic understanding: shared words are a crude observable signal. A later pass can add synonym/related-concept resources or embedding-based retrieval while preserving the raw source and exposing why an association was suggested. Likewise, spelling-tail rhyme is only a rough candidate generator; pronunciation-aware rhyme needs a phonetic resource or a better pronunciation model.

The 65% default is a starting experimental setting, not a measured optimum. Adjust it after listening to actual prompt compilations.
