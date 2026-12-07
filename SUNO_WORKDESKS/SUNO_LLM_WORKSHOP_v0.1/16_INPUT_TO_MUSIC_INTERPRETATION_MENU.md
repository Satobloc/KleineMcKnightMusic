# 16 — Input-to-Music Interpretation Menu

**Status:** Initial working menu; optional conventions, not a universal decoder.  
**Purpose:** Collect the first repertoire of ways to turn arbitrary prompt-box residue into musically interpretable material. The same input may have several readings. A selector may be fixed, randomized, context-sensitive, or manually chosen.

## A. The `--ar 3:2` family

Source example: `--ar 3:2`. It is an image-aspect-ratio parameter, but it can be retained and reinterpreted as musical material.

| Reading | Musical interpretation | Notes |
|---|---|---|
| Literal phonetic | Read `--ar` as “arr” / “arrrgh”; render as a vocal exclamation, growl, shout, or percussive vocal gesture | Keeps the visible token audible |
| Time signature | `3:2` becomes a 3/2 meter instruction | Direct numeric-to-meter convention |
| Additive grouping | Three beats grouped against two, or a 3+2 / 2+3 phrase grouping | Can create a five-unit cycle |
| Chromatic movement | Move up three semitones, then down two | A compact melodic gesture; preserve direction and starting pitch as context variables |
| Scale-degree movement | Move from degree III to degree II, or use 3→2 as a local degree path | Requires a selected scale/tonic |
| Interval / ratio | Treat 3:2 as the just-intonation perfect-fifth ratio | Ratio is not identical to a 3/2 time signature |
| Arpeggiation | Three-note figure followed by a two-note response, or a 3+2 note grouping | Can be applied to chord tones |
| Structural reference | Arrangement item 3, variation 2; progression 3, inversion/variant 2 | Requires a local index |
| Echo | Repeat the last three words or syllables twice; alternatively repeat the last two-word phrase three times | Distinct echo conventions; do not silently conflate |
| Permutation | Use 3 and 2 as counts for word, line, or motif rearrangement | Can operate on lyric or arrangement material |
| Contextual selector | Choose among the above according to current meter, harmony, melodic activity, or section | Deterministic if context and selection rule are fixed |

## B. Other image-prompt residue

| Token / feature | Candidate readings |
|---|---|
| `--ar` | “arr” vocalization; arrangement; arpeggio; aspect-ratio numbers routed to meter/interval/structure |
| `--q 2` | Quality instruction; cue 2; second variation; two-part texture; two repetitions; quality as an intentionally open musical parameter |
| `--stylize 750` | Degree of ornamentation; 750 as a numeric sequence; style-density control; 7-5-0 pitch/rhythm selector |
| `--chaos 40` | Improvisational freedom; rhythmic displacement; 4/0 grouping; controlled variation amount |
| `--seed 1234` | Motif seed; pitch/rhythm sequence 1-2-3-4; deterministic selector if the seed is retained |
| `16:9`, `185:100`, `1600x900` | Meter/grouping, interval ratios, phrase lengths, paired rhythmic values, or raw digit sequences |
| `0`, extreme or malformed values | Silence/rest, open/empty instruction, zero-length event, impossible direction, or preserve-as-written |
| Hyphens, underscores, brackets, punctuation | Articulation, rests, section boundaries, grouping, repetitions, breath marks, or phonetic material |

## C. General interpretation families

1. **Literal preservation:** keep the token as text, spoken syllables, sampled speech, or a vocal gesture.
2. **Phonetic reading:** pronounce characters, abbreviations, or fragments; map syllables, stress, vowels, and consonants to musical qualities.
3. **Numeric reading:** use digits as pitches, pitch classes, scale degrees, intervals, note counts, durations, accents, or selectors.
4. **Ratio reading:** interpret paired values as frequency ratios, interval ratios, rhythmic proportions, or additive groupings.
5. **Character-code reading:** map Unicode codepoints, UTF-8 bytes, hexadecimal pairs, or binary values to musical sequences.
6. **Structural reading:** use length, order, nesting, punctuation, repetition, and delimiters to create phrases, sections, cycles, or arrangements.
7. **Echo / recurrence:** repeat words, syllables, lines, notes, or phrases according to numeric or positional cues.
8. **Permutation / substitution:** reorder, rotate, reverse, replace, or cross-reference text and musical material.
9. **Bitmap / geometry:** map pixel count, position, density, symmetry, connected components, or bit transitions to notes, contour, rhythm, and voices.
10. **External-codebook reading:** use a declared conventional mapping such as phone keypad, MIDI, Unicode, catalogue numbering, or a musical notation symbol.
11. **Song-local reading:** use current lyrics, melody, harmony, meter, section, or instrument roles to interpret a token.
12. **Deliberate swerve:** retain the source's literal features while assigning an unexpected musical function; contradictions and impossible instructions may remain as creative tension.

## D. Selection approaches

- Fixed convention: one chosen reading is always applied.
- Rotation: cycle through a list of readings.
- Least-recently-used: favor readings not used recently.
- Random selection: choose among declared candidate readings.
- Weighted selection: bias toward a preferred family without eliminating alternatives.
- Context-sensitive selection: choose based on the song environment.
- Deterministic contextual selection: same input, context, and rule produce the same choice.
- Hybrid: combine fixed, contextual, and randomized steps.

Determinism does not require a one-to-one mapping. Different strings may converge on the same musical output; one string may produce different outputs in different song contexts.

## E. Small executable prototype

The companion `tools/interpret_prompt_residue.py` script preserves the original input and prints multiple candidate readings for common image-prompt parameters and arbitrary fallback text. It is deliberately a repertoire demonstrator, not a finished compiler. Run it with a quoted string, for example:

`python tools/interpret_prompt_residue.py 'cinematic battle-scene diorama --ar 3:2'`

The script reports alternatives rather than pretending that one is inherently correct. Extend the candidate functions as new useful conventions appear.
