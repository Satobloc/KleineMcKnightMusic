# 15 — Initial Musical Correspondence Inventory

**Status:** First-pass working inventory; expandable and non-exclusive.  
**Purpose:** Record the basic musical objects and relationships already available as correspondence targets for arbitrary prompt-box material. This is an inventory of possible destinations, not a single theory of music or a mandatory mapping scheme.

The practical objective is coverage: when material of almost any kind enters a prompt box, the workshop should be able to find at least one defensible way to interpret it as a musical object, relationship, or instruction. A mapping may be conventional, mathematical, contextual, phonetic, visual, arbitrary-but-declared, or locally invented. Preserve the source and name the convention used.

## A. Basic musical objects

| Family | Objects / values | Useful coordinates or descriptors |
|---|---|---|
| Pitch | Note, pitch class, register, octave, tuning reference | Hz, MIDI-style number, note name, cents, pitch class modulo 12 |
| Interval | Melodic and harmonic intervals | Semitones, cents, frequency ratio, interval name, direction |
| Melody | Note sequence, motif, contour, phrase | Ordered pitches, interval sequence, duration sequence, contour |
| Scale / mode | Scale, mode, collection, tonic | Pitch-class set, step pattern, degree, tonic, rotation |
| Harmony | Chord, voicing, progression, harmonic function | Pitch set, root, quality, inversion, function, progression order |
| Rhythm | Onset, duration, rest, accent, subdivision | Rational duration, beat position, pulse ratio, accent pattern |
| Meter | Time signature, grouping, cycle | Numerator/denominator, additive grouping, bar/cycle length |
| Tempo | Pulse rate and changes | BPM, beat unit, tempo curve, relative speed |
| Form | Section, phrase, repetition, transition | Order, length, recurrence, contrast, nesting |
| Timbre | Tone colour, spectrum, noise, resonance | Harmonic partials, spectral centroid, bandwidth, envelope |
| Dynamics | Loudness and intensity shape | Relative level, dynamic marking, envelope, crescendo/decrescendo |
| Articulation | Attack, sustain, release, connection | Staccato/legato, attack time, decay, gate, accent |
| Instrumentation | Instrument, family, ensemble, role | Source family, register, technique, orchestration role |
| Voice | Vocal register, delivery, phonation, diction | Range, vowel/consonant features, breath, rasp, vibrato, phrasing |
| Production | Space, placement, effects, texture | Reverb, delay, distortion, stereo position, layering, density |
| Performance | Gesture, technique, ornament, improvisation | Bend, slide, trill, tremolo, vibrato, grace note, variation |
| Notation | Symbols, directions, labels, rehearsal marks | Conventional symbol, text instruction, position, duration |

## B. Basic musical relationships already available

These are established musical or mathematical relationships that can serve as initial correlation material.

### Pitch and interval
- In 12-tone equal temperament, pitch classes can be represented by integers modulo 12: C=0 through B=11.
- Transposition is addition modulo 12; interval displacement is subtraction modulo 12.
- Octave equivalence is a pitch-class relation; it does not mean two notes have the same frequency.
- Equal-tempered semitone ratio is (2^{1/12}); an octave is 2:1.
- Common simple frequency ratios include unison 1:1, octave 2:1, fifth 3:2, fourth 4:3, major third 5:4, and minor third 6:5.
- A numerical sequence can be read as absolute pitches, pitch classes, interval steps, scale degrees, cents, or frequency ratios. These are different conventions and should remain distinguishable.

### Scales, modes, and harmony
- A scale can be represented as an ordered interval pattern or a set of pitch classes.
- Rotating a scale's step pattern provides a route to modal interpretations; transposition moves the resulting collection to another tonic.
- A major triad can be represented as [0,4,7], a minor triad as [0,3,7], relative to a root in semitones.
- Chords can be represented as pitch sets, ordered voicings, or functional roles. These representations preserve different information.
- Progressions can be treated as ordered chord sequences, root movements, voice-leading paths, or transformations.
- Neo-Riemannian P, L, and R transformations provide established operations between major/minor triads; they are one possible family, not a universal harmonic grammar.

### Rhythm, meter, and form
- Durations can be represented as rational values or relative proportions, independently of tempo.
- A time signature can be interpreted as a bar-level grouping convention; additive meters can expose groupings such as 2+3 or 3+2.
- Numeric strings can become duration sequences, subdivisions, accents, rests, or cycle lengths.
- Repetition, rotation, reversal, augmentation, diminution, and permutation can operate on rhythmic or melodic sequences.
- Form can be represented as an ordered sequence of sections, nested phrases, repeated blocks, or contrasting regions.

### Sound, timbre, and performance
- A pitched sound may be described by a fundamental frequency and partials; harmonic partials occur at integer multiples of the fundamental in the ideal harmonic model.
- Envelopes can be described through attack, decay, sustain, and release; these can become musical instructions or mappings.
- Instrument families, vocal techniques, articulations, dynamics, and production effects provide categorical as well as continuous targets.
- Phonetic properties can be associated with vocal or instrumental qualities: plosives with percussive attacks, fricatives with noise, sustained vowels with held tones, and so on. These are optional creative correspondences, not universal laws.

## C. Non-musical source structures that can be correlated

| Source structure | Available features | Possible musical destinations |
|---|---|---|
| Integers / decimals | Value, digits, parity, factors, primes, magnitude | Pitch, interval, duration, count, register, selector |
| Ratios | Numerator, denominator, reduction, proportion | Meter, subdivision, interval ratio, rhythmic grouping |
| Alphanumeric strings | Characters, positions, codepoints, bytes, patterns | Pitch sequence, rhythm, motif, timbre selector |
| Words / sentences | Word count, syllables, stress, punctuation, syntax | Phrase length, rhythm, vocal delivery, form |
| Dates / times | Components, ordering, cycles, differences | Meter, tempo, section order, duration, cyclic form |
| URLs / hexadecimal | Delimiters, byte values, path structure, hex pairs | Numeric sequences, rhythm, pitch classes, structural selectors |
| Unicode text | Codepoints, scripts, categories, normalization forms | Numeric mapping, phonetic mapping, symbol-triggered instructions |
| Phonetic transcription | Phonemes, features, syllables, stress | Register, articulation, timbre, rhythm, melodic contour |
| Bitmap glyphs | Pixel coordinates, rows/columns, bit strings, density, symmetry | Note count, pitch contour, rhythmic density, phrase symmetry |
| Tables / lists | Order, grouping, nesting, recurrence | Sections, voices, motifs, cycles, arrangement |
| Markup / prompt syntax | Tags, brackets, parameters, hierarchy | Section markers, articulation, meter, transformations |

## D. Representation cautions

- Keep physical quantities, numerical coordinates, conventional labels, and derived properties distinct. Frequency in Hz is a physical measurement; a MIDI number is a coordinate; parity or primality is a property of that coordinate.
- Unicode codepoints are stable character identifiers assigned by convention; numerical proximity does not generally imply visual or phonetic similarity.
- A bitmap is a spatial encoding of a particular glyph rendering in a particular font/grid. Preserve dimensions, bit order, row/column layout, padding, and font provenance when exact reconstruction matters.
- Octave labels vary among software and traditions. Frequency and explicit tuning references remove ambiguity.
- A mapping need not be symmetric, transitive, or meaning-preserving. Record the relationship type and its provenance rather than assuming equivalence.
- These structures are an initial menu. Add traditions, tunings, notations, instruments, and non-Western musical systems as opportunities arise.

## E. First-pass coverage test

For any input string, try at least one route from each applicable family:
1. Direct conventional reading, if one exists.
2. Numeric or character-code reading.
3. Phonetic / syllabic reading.
4. Structural reading (length, order, repetition, grouping).
5. Context-sensitive reading against the current song.
6. Generic fallback that produces a recognizable musical object or instruction.

A successful conversion need not be aesthetically successful. The first requirement is that the output is musically interpretable under its stated convention. Musical quality can be assessed separately by listening and iteration.
