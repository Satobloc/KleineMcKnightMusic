# Workshop Scratchpad

**Status:** Working collection; provisional, non-canonical  
**Created:** 2026-12-07  
**Purpose:** Preserve material encountered, extracted, compiled, structured, or generated during workshop work when it may be useful as an example, test case, source of constraints, repair opportunity, or creative seed. This includes malformed, irrelevant, noisy, contradictory, awkward, or apparently unusable material. Inclusion does not imply endorsement, successful use, or adoption as a rule.

## Working principles

- Capture before cleaning. Do not silently edit, normalize, correct, or discard source material.
- Preserve provenance and distinguish source text, faithful transcription, assistant analysis, proposed transformations, and later outcomes.
- A prompt found in a hopper or archive is not thereby known to have been submitted to Suno, generated successfully, or preferred.
- Keep oddities and failures available as material. A malformed string may be a productive constraint or a repair-mechanism test.
- Treat transformations as experiments unless explicitly adopted. Record the transformation rule, not just its output.
- Preserve multiple readings when useful; do not prematurely force consistency across a song or across the workshop.
- This is one central scratchpad for now. It may later be split into session-specific or thematic scratchpads without losing provenance or links.
- Scratchpad entries are not canonical specifications. Promote ideas into trackers, ledgers, project maps, or operating rules only when that separate step is warranted.

## Entry 001 — Clinamen / deterministic reinterpretation of image-prompt residue

**Date recorded:** 2026-12-07  
**Source:** User's workshop discussion in ChatGPT, 2026-12-07  
**Source status:** User-originated conceptual proposal and illustrative examples. The example string is illustrative; its actual provenance or submission status has not been established here.  
**Working status:** Exploratory. No transformation rule adopted as mandatory.

### Source string

```text
cinematic battle-scene diorama product photography --ar 3:2
```

### Core proposal

Rather than treating irrelevant or malformed material pulled from image prompts as junk to remove, retain it as working, prompt-defining material. Treat its reinterpretation as a form of **clinamen**: indicators and tokens can be redefined through deterministic, character-sensitive rules, producing a deliberate swerve from their presumed original function.

The aim is not merely to replace awkward material with something more sensible. The aim is to preserve and exploit the information actually present in the characters and structure of the source string, including cases where the result is strange, impossible, contradictory, or musically awkward. Such results may interact with other constraints in the prompt by synergizing, activating, swerving, undermining, or producing creative tension.

The interpretation need not remain consistent within a song. Different occurrences may receive different but deterministic readings. A weighted, tiered set of interpretations may be selected stochastically, while preserving diversity and a reliable compilation fallback.

A key distinction: backend/workshop compilation should perform the transformations where possible, rather than relying on Suno to infer or execute elaborate instructions. Suno's response remains uncertain, but the workshop can know what it has actually put into the prompt.

### Illustrative direct readings

**1. Preserve the token as a vocal exclamation**

```text
cinematic battle-scene diorama product photography —arrrgh.!
```

Read `--ar` as a literal or phonetic “arrgh” cue, with punctuation contributing emphasis. This is especially attractive because it is a literal, character-driven reading rather than an arbitrary replacement. It could become a recurring signature when it appears in multiple songs.

**2. Interpret the ratio as a time signature**

```text
cinematic battle-scene diorama product photography [time signature changes to 3/2]
```

The ratio `3:2` becomes a musical time-signature instruction. It may create character variation, interact with other meters or rhythmic structures, or force an unnatural vocal cadence that becomes interesting.

**3. Apply both readings simultaneously**

```text
cinematic battle-scene diorama product photography —arrgh.! [time signature changes to 3/2]
```

This preserves the phonetic/token-level swerve and uses the numeric information musically. It also suggests a possible recurring performance signature: announcing time or key changes with “arrrgh!”

### Other possible readings of `3:2`

These are alternatives, not mutually exclusive requirements:

- **Key change:** `[Key change III — II]`
- **Arpeggiation:** `[arpeggiated 3+2]`
- **Cross-reference:** `[see prompt header, instr arrangement #3, chord progression #2]`
- **Chromatic contour:** a three-note chromatic walk upward followed by a two-note walk downward, leaving the phrase one step higher. This is currently one of the user's preferred default readings because it treats the ratio as a concrete musical operation and may become especially interesting when repeated.
- **Echo / repetition:** repeat the preceding three words or syllables twice each; alternatively, echo the last two-word phrase as a whole three times.
- **Word-level echo examples:**

```text
cinematic battle-scene diorama (diorama diorama) product (product product) photography (photography photography)

cinematic battle-scene diorama product photography (product, photography, product, photography, product photography)
```

- **Syllable-level echo example:**

```text
cinematic battle-scene diorama product(duct duct duct) photography(phy phy phy)
```

- **Algorithmic substitution:** swap the third and second words in the line, or use the numbers to select material across multiple lines or stanzas.
- **Cross-stanza relationship:** replace the third word in this line with the third word in the second stanza; apply the key signature of stanza 3 and chord progression of stanza 2; or establish other deterministic relationships between sections.
- **Structural convention:** use the numbers to select a familiar chord progression, melodic contour, hook structure, call-and-response pattern, chorus relationship, or variation scheme.
- **External lookup/code:** use the numeric pattern as a code that imports a reusable musical or performance instruction from an external database.

### Other tokens: `--q 2`

The token `--q 2` may retain its former image-prompt meaning of “quality = 2,” if useful, but could be reinterpreted musically.

Possible readings include:

- Define a set of prompt-level “qualities” that Suno is asked to apply systematically through interlinear notes. Qualities might concern tonal value, timbre, vocal delivery, or other dimensions.
- Read `q` as “cue,” making the number an internally defined arrangement, structure, performance, or production cue.
- Treat the token as an algorithmic substitution variable or instruction for the workshop's own prompt-expansion process.

### Ratios and malformed or extreme values

Do not assume ratios will be limited to familiar values such as `3:2`. Image-prompt residue may include values such as:

```text
--ar 185:100
--ar 0
--ar 1600:900
```

Possible approaches include:

- Reduce ratios mathematically where appropriate.
- Preserve unreduced values when their literal scale or absurdity is productive.
- Treat large or implausible ratios as deliberately extreme musical instructions, for example `[time sig 1600/900]`.
- Allow surrounding prompt material to influence the interpretation.
- Let one token modify, qualify, or combine with another token. For example, if `--ar` receives a particular interpretation, does `--q 0` become an additional specification, modify the previous instruction, or take on another role?

The specific ratio `185:100` is expected to recur. It is a common cinema aspect ratio and may occur frequently in the user's image-prompt material. The user also reports having configured an iOS text substitution that replaces “flat” with `--ar 185:100`; consequently, the string may appear in material where it was not intentionally entered or where the substitution was not noticed or corrected. This is a user-reported provenance lead, not yet a verified inventory finding.

### Literal, impossible, and intentionally awkward musical instructions

Examples of deliberately strange outputs include:

```text
[time sig 1600/900]
[Key change: XVI – VI]
[bend note from 11 cents flat to 17 cents sharp]
[chromatic walk down from the perfect third to the two]
```

The point is not to make every instruction musically conventional or theoretically well-formed. Impossible or nonsensical instructions may create useful friction, and the actual musical result may differ from the literal instruction.

### Multi-line and cross-sectional transformations

Because the source strings may be image-prompt fragments, they can repeatedly contain photographic, cinematic, artistic, and compositional descriptors. Echoing or rearranging those strings could create an unusual aesthetic in its own right. But the broader project should avoid collapsing all source material into a generic “fusion” sound.

Numeric tokens may therefore control relationships among lines, stanzas, or sections rather than operating only locally. Examples:

- Replace the third word in the current line with the third word in stanza 2.
- Apply stanza 3's key signature and stanza 2's chord progression to the current section.
- Use a numeric reference to select a particular arrangement, instrument, phrase, or progression from a prompt header or external store.
- Use selected patterns to reinforce or deliberately break an existing rule set.
- Create callbacks, variation, chorus relationships, and unexpected semantic or musical connections.

### Weighted interpretation and selection framework

A promising overall approach is a **weighted set of interpretations**, applied through a stochastic but tiered hierarchy, with a guaranteed compilation-level fallback.

Possible selection behaviors include:

1. **Least-recently-used rotation:** whenever an interpretation is applied, record it; the next occurrence selects the eligible interpretation least recently used.
2. **Patterned recurrence:** some generations interpret recurring tokens consistently.
3. **Mixed interpretation:** different occurrences within one track may receive different readings.
4. **Alternation:** interpretations alternate according to a selected pattern.
5. **Weighted stochastic selection:** use probabilities or tiers while retaining diversity and avoiding repetitive default behavior.
6. **Context-sensitive selection:** surrounding prompt material, other codes, or structural position can affect which interpretation is selected.

The system should preserve diversity of approach. It should not force a single global meaning for `--ar`, `3:2`, or any other token.

### Cascading transformations and interaction

The most interesting behavior may emerge when multiple interpreted tokens control other material and interact, changing the “DNA” of a song through cascades of re-interpretation.

For example, two or three echo-generation modifiers may overlap and recursively produce repetitions within repetitions, with different lengths and sequences. These may interact with the underlying material and with other modifiers such as key changes, cent bends, or rhythmic changes.

Potential outcomes range from:
- intricate, overlapping, song-in-the-round structures;
- unusual melodic wandering or fractal-like meandering;
- elaborate interactions among echoes, meter, key, tuning, and instrumentation;
- to an unsingable mess, runaway repetition, an overlong prompt, or a transformation that overwhelms the source.

These failure modes are not reasons to discard the idea. They are outcomes to observe, constrain, or selectively exploit.

### Fine-tuning for selected emergent behaviors

Two outcomes are singled out for possible fine-tuning:

- **Runaway / layered echoes:** when random interpretation selects overlapping echo mechanisms, consider a non-randomizing fine-tuning function that can sometimes encourage or shape the resulting recursive repetition.
- **Note wandering / chromatic meander:** when the selected transformations happen to produce this behavior, consider a non-randomizing fine-tuning function that can guide or intensify it.

The user suggests a small “thumb on the scale,” or specific instrumentation aimed at producing these outcomes. This should happen sometimes, not all the time; sometimes more completely or with greater numerical precision than others. The aim is selective enhancement, not making every generation converge on the same effect.

### Design cautions and open questions

- Preserve the source string and the transformed result side by side.
- Record which interpretation was selected and why, including whether selection was random, weighted, rotated, patterned, or context-sensitive.
- Keep the transformation deterministic once its rule and inputs are fixed, even if the rule-selection stage is stochastic.
- Define what counts as a reliable fallback at compilation time without assuming the resulting Suno performance will be reliable.
- Consider prompt-length growth, recursion depth, echo multiplication, and runaway transformations as measurable behaviors.
- Keep local transformations, cross-line transformations, cross-section transformations, and external database lookups distinguishable.
- Avoid forcing a uniform interpretation across a track unless that is the selected experiment.
- Avoid turning every oddity into a musical instruction; sometimes preserving the original token, leaving it ambiguous, or allowing Suno to interpret it may be the most informative path.
- Do not erase the possibility that an unchanged token may be sung, misread, ignored, or unexpectedly realized by Suno.

### Initial experiment families suggested by this entry

These are provisional groupings for later test design, not a finalized taxonomy:

1. Literal phonetic reinterpretation (`--ar` → “arrgh”).
2. Numeric-to-musical mapping (meter, key, interval, notes, cents, contour).
3. Numeric-to-structural mapping (arrangement slot, cue, stanza/section reference).
4. Repetition and echo mapping (word, phrase, syllable, recursive echo).
5. Algorithmic text substitution and permutation.
6. Context-sensitive or cross-token interaction.
7. External codebook / database lookup.
8. Weighted, stochastic, rotating, or alternating interpretation selection.
9. Cascading transformations and controlled recursion.
10. Selective fine-tuning of emergent echo or note-wandering behaviors.
11. Preserve-as-is / allow-Suno-to-interpret control conditions.
12. Deliberately absurd or impossible instruction conditions.

### Follow-up work

- Capture additional real examples of image-prompt residue from hoppers and archives, retaining source locations and provenance.
- Determine which occurrences of `--ar 185:100` may have arisen from the reported iOS text substitution; do not assume all such occurrences share that origin.
- Build a small transformation test set around repeated tokens and ratios, including `3:2`, `185:100`, `0`, and extreme ratios.
- Compare unchanged strings, literal readings, numeric musical readings, and compound readings.
- Track transformation history and selection state if a least-recently-used or weighted rotation mechanism is tested.
- Test prompt-length growth and recursive echo behavior before allowing unbounded cascades.
- Keep any resulting rules provisional until tested against actual prompt compilation and generation outcomes.


## Entry 002 — Initial musical coverage kit and hopper sampling sequence

**Date recorded:** 2026-12-07  
**Source:** User's workshop discussion in ChatGPT, 2026-12-07  
**Status:** Initial working sequence; artifacts created, hopper sampling is the next stage.

### User's intended sequence

1. Make a rough-and-ready list of the main things that will be correlated.
2. List basic musical structures and relationships that already exist.
3. Establish an initial menu of possible interpretations, including the `--ar 3:2` family.
4. Write a code snippet that turns such residue into several musical interpretations.
5. Write a snippet that counts words and characters and gives a basic statistical breakdown of compiled prompt fodder.
6. Once these are ready, pull random strings from different hoppers and build additional machinery when the material creates an opportunity.

### Repository artifacts created

- `SUNO_LLM_WORKSHOP_v0.1/15_MUSICAL_CORRESPONDENCE_INVENTORY.md`
- `SUNO_LLM_WORKSHOP_v0.1/16_INPUT_TO_MUSIC_INTERPRETATION_MENU.md`
- `SUNO_LLM_WORKSHOP_v0.1/tools/interpret_prompt_residue.py`
- `SUNO_LLM_WORKSHOP_v0.1/tools/prompt_fodder_stats.py`

The project map, tools README, and workshop index were updated to point to these artifacts.

### Design intent

The criterion is coverage: provide at least one defensible musical interpretation for practically any string that reaches a prompt box. The repertoire remains optional and plural. Interpretations can be conventional, mathematical, phonetic, structural, contextual, arbitrary-but-declared, or deliberately swerved. No single decoder is mandatory, and the current scripts are exploratory prototypes rather than a finished compiler.

The next move is to sample actual material from multiple hoppers. Do not prebuild every possible decoder. Let real strings expose gaps, useful correspondences, and opportunities for new machinery.

## Entry 003 — Pulling lanes and first hopper sample

**Date recorded:** 2026-12-07  
**Status:** First sampler prototype committed; initial cross-hopper pilot inspected; statistical behavior not yet validated by a full local corpus run.

### Pulling-system design

The user identified three complementary pulling lanes:

1. **Total random** remains the baseline.
2. **Rhyme puller** is optional but enabled by default at a nonzero proportion. When active, it should provide several rhyme options for at least some prompts; it must be possible to switch it off.
3. **Semantic/topical association puller** should be an always-available discovery process, not exposed as an on/off or intensity control at this stage. It should find associated concepts and topics without becoming a relevance gate.

Rhyme and association are additions to source material, not replacements for the random pull.

### Document selection rule

The proposed compromise is a mixture of:
- uniform selection across eligible documents; and
- selection proportional to the number of extractable sentence candidates in each document.

The prototype default is 50/50:
`P(document) = 0.5/N_documents + 0.5*(document_sentence_count/total_sentence_count)`.

After choosing a document, select a sentence uniformly within it. For multiple pulls from one hopper, prefer distinct documents without replacement until every eligible document has been used. This avoids both giant-document dominance and a guarantee that every tiny document appears in every pull.

### Artifacts added

- `SUNO_LLM_WORKSHOP_v0.1/17_PULLING_SYSTEM_DESIGN.md`
- `SUNO_LLM_WORKSHOP_v0.1/tools/rhyme_association_pull.py`
- Updated `SUNO_LLM_WORKSHOP_v0.1/tools/README.md`

The script defaults to one sentence per immediate hopper directory. It supports `--per-hopper`, `--volume-mix`, and `--seed`, writes source paths and counts to a manifest, and keeps generated pulls out of the repository by default. Sentence splitting is heuristic and needs testing against the actual mixed corpus.

### First pilot: preliminary observations, not statistical findings

A random document was selected from each of the 16 immediate hopper directories currently present under `corpus/`. For this API-assisted pilot, document-size weighting was approximated from file byte size, then one candidate sentence or filename seed was selected from each chosen document. This is not yet an execution of the committed sampler, whose weighting uses extractable sentence counts. Some outputs exposed obvious extraction noise (machine IDs, raw JSON fields, code comments, and filenames); the sentence filter was tightened afterward, but still requires execution testing.

The selected documents immediately suggest several source families worth closer inspection:
- orchestration and music-reference books (including a Project Gutenberg edition of *The Orchestra and Its Instruments*);
- large prompt-construction and ideation records;
- original fiction and lyric/writing material;
- prompt-pattern research and community observations;
- official Suno product documentation;
- research-paper summaries;
- Sonic Pi code and composition experiments;
- audio assets with filename/metadata seeds;
- source maps and user-reference conversations;
- prompt-analysis tools.

This is a **pre-index watchlist**, not a final taxonomy and not a claim that the sampled documents are representative. The current `corpus/` directory is a curated working subset, not necessarily the complete private hopper archive.

### Next work

1. Run the sampler against a local checkout and inspect the actual manifest and pulls.
2. Fix sentence extraction based on real false positives/false negatives, especially raw conversation exports, structured JSON stored under non-JSON extensions, code, tables, and short fragments.
3. Run multiple pulls per hopper, preferring distinct documents, then build descriptive statistics for each hopper.
4. Begin a rhyme candidate prototype and an always-on semantic/topical association prototype as separate lanes.
5. Add high-value source families and individual discovery leads to the creative idea scratch as they emerge; do not formalize the final index prematurely.