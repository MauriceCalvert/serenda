# Subject Architecture

This document is the normative design specification for the subject generator.
It defines what a baroque subject is, how every parameter governing generation
is derived, and what constraints apply at each stage. It is the authoritative
reference for all implementation work on the subject generator.

---

## 1. A baroque subject is a contrapuntal proposition

A subject does not exist as a melody. It exists to generate its own answer,
its own countersubject, its own episodes, and its own stretto. Every note is
there because of what it does in combination with other entries of itself. A
subject that scores well as an isolated melody but cannot be inverted,
answered, or set in stretto is not a baroque subject.

Contrapuntal viability — stretto, invertibility, answerability, episode
yield — is primary. Melodic quality is secondary. The generator treats this
ordering as a design constraint, not a scoring criterion applied after the
fact.

**Fugue subjects and invention subjects optimise for different goals.** A
fugue subject is overlap-stable: compact, harmonically strong, built to
survive simultaneous entries at stretto. An invention subject is
sequence-productive: its cell is designed to generate episodes, and stretto
is secondary. The generator applies different priority orderings and different
constraint sets to each genre. See section 18 for the per-genre scoring
priority table, and section 15 for span constraints that enforce this
distinction mechanically.

---

## 2. Structural zones

Every subject consists of up to four zones. Each zone has distinct generation
rules. A flat degree sequence with no zone markup is not a valid input to any
zone generator.

**Kopfmotiv.** The memorable opening gesture. It defines the episode cells
and must survive stretto overlap with itself. Its length and the stretto
offset are the same parameter — see section 15.

**Fortspinnung.** Spins out the head's energy. Wider motion, higher harmonic
rhythm, building toward the cadence. Its rhythmic character is determined by
affect — see section 5.

**Kadenz.** Returns to stability and closes the subject. Its final degree is
constrained by the answer type — see section 10.

**Codetta.** Optional. A bridge between the Kadenz and the answer entry,
generated when the subject's closing harmony requires reorientation before
the answer can enter. It is voice-leading material only; it introduces no new
motivic content. Its presence is determined by the generator at runtime — see
section 12.

---

## 3. The brief and the genre file

The only mandatory field in a brief is `genre`. Every other field has a
default, and that default lives in the genre file. Resolution is uniform: for
every parameter the system needs, take the brief value if present, otherwise
take the genre file value. No field requires special-casing.

The genre file schema and the brief schema are identical. The brief is a
sparse instance of the genre file schema. A one-field brief is sufficient to
run.

A brief with only `genre: invention` resolves to:

```
affect:              Freude              from invention.genre.yaml
mode:                major               derived from Freude
home_key:            C, G, or D          chosen randomly within affect's key set
key_journey:         generated           from permitted_destinations and destination_weights; scope: medium
metre:               [4, 4]              from invention.genre.yaml
voice_count:         2                   from invention.genre.yaml
subject_length_bars: [2, 4]              from invention.genre.yaml
archetype:           scalar              chosen randomly from archetype_bias list
inversion_distances: [7]                 from invention.genre.yaml
stretto:             expected            from invention.genre.yaml
opening_degree:      1                   from invention.genre.yaml
harmonic_rhythm:     bar                 from invention.genre.yaml
scope:               medium              from invention.genre.yaml
kopfmotiv_length:    1/2                 from invention.genre.yaml
instrument_profiles: [harpsichord,       from invention.genre.yaml
                       harpsichord]
seed:                42                  system default
```

---

## 4. Random choices and the seed

Wherever multiple values are equally valid — home key within an affect's key
set, archetype from the bias list, subject length within the allowed range —
the system chooses randomly. The seed governs all such choices. The default
seed is 42. A given brief always resolves to the same result. To vary the
result without changing the brief, change the seed. The seed is a brief-level
field and may be overridden.

---

## 5. Affect

The affect field selects the following properties. None of these are free
parameters; all follow from affect.

**Mode.** Major or minor.

**Key character.** Dark or bright, determining which keys are candidates for
the home key.

**Interval vocabulary.** Stepwise vs leaping, ascending vs descending bias,
chromaticism level.

**Contour.** Arch, descending, ascending, or mixed.

**Rhythm density.** Sparse (long note values, few events) to dense.

**Rhythmic archetype.** The characteristic rhythmic figure for the
Fortspinnung. Determined by affect; not a free choice. Four values:

- `running`: continuous equal note values (quavers or semiquavers). Freude,
  Stolz. Syncopation absent or rare.
- `dotted`: long-short patterns. Dance affects, fanfare subjects.
- `suspensive`: ties across the barline producing prepared dissonances
  (ligatures). Klage, Seufzer. The ligature is not an ornament — it is the
  affect's primary rhythmic vehicle. A Klage subject without syncopated
  suspensions in the Fortspinnung is not a Klage subject.
- `mixed`: alternates running and suspensive. Chromatic and compound
  archetypes that are not purely lament.

**Sequenceability weight.** A value in [0.0, 1.0] used by the scorer to
weight cell sequenceability relative to other criteria. High for major-mode
affects (Freude, Stolz); low for minor-mode chromatic affects (Klage,
Seufzer). See section 18.

All affect properties are defined in `data/rhetoric/affects.yaml`. The
relevant fields are: `mode`, `key_character`, `key_set`,
`interval_vocabulary`, `contour`, `rhythm_density`, `rhythmic_archetype`,
`sequenceability_weight`, `archetype_bias_refinement`. See section 19 for
the schema and representative entries.

---

## 6. Archetypes

The archetype determines the melodic character of the Kopfmotiv and the
Fortspinnung. It is chosen from the genre's `archetype_bias` list at step 4
of the dependency chain. The following archetypes are defined. Each entry
gives the algorithmic characterisation used by the degree generator.

**`scalar`.** Conjunct motion predominates. At least 70% of melodic intervals
are a diatonic second. Leaps no larger than a third. Span of Kopfmotiv
≤ perfect fourth (≤ 5 semitones). Motion direction changes at least once.
Typical Fortspinnung: running quavers ascending or descending through the
scale.

**`triadic`.** Outlines a tonic, dominant, or subdominant triad. Intervals
of a third or fourth predominate. Span of Kopfmotiv ≤ perfect fifth
(≤ 7 semitones). Stepwise motion fills gaps between triad tones. Typical
pattern: arpeggiation followed by stepwise descent.

**`chromatic`.** Contains at least one chromatic semitone — a raised or
lowered degree outside the diatonic collection for the current zone. The
chromatic note resolves by step. Stepwise motion predominates; the chromatic
note is embedded within conjunct motion, not isolated as a leap target. Span
of Kopfmotiv ≤ fourth. Typically associated with Klage or Seufzer affect.

**`compound`.** Alternates stepwise and leaping motion without either
predominating. Direction changes at least twice in the head. No single
interval type accounts for more than 50% of moves. Span of Kopfmotiv
≤ fifth.

**`sequence`.** The Kopfmotiv contains an internal melodic sequence: a
fragment of at least two notes repeated at a different pitch level within
the head. The transposition interval is a second, third, or fourth. Span
of Kopfmotiv ≤ sixth (≤ 9 semitones). Primarily an invention archetype;
the sequential structure seeds the episode directly.

Archetypes not listed here are not valid values for `archetype_bias`.

---

## 7. Genre

The genre file carries structural defaults for every field not supplied by
the brief. The schema is normative; both `invention.genre.yaml` and
`fugue_3.genre.yaml` must conform to it exactly. See section 19 for concrete
examples.

| Field | Type | Constraint |
|---|---|---|
| `name` | string | Unique identifier; matches filename stem before `.genre` |
| `composition_model` | enum | Always `imitative` for this system |
| `default_affect` | string | Must be a key in `affects.yaml` |
| `metre` | [int, int] | Numerator ≥ 1; denominator ∈ {2, 4, 8} |
| `voice_count` | int | 2 or 3 |
| `subject_length_bars` | [int, int] | min ≥ 1; max ≥ min |
| `inversion_distances` | [int, ...] | Each value ∈ {7, 9, 11}; length = voice_count − 1 |
| `stretto` | enum | `none` \| `optional` \| `expected` \| `required` |
| `opening_degree` | int | 1 or 5 (baroque practice allows 3; excluded here — see section 10) |
| `harmonic_rhythm` | enum | `bar` \| `half_bar` \| `beat` |
| `scope` | enum | `short` \| `medium` \| `extended` |
| `permitted_destinations` | object | Keys `major` and `minor`; each a list of Roman numerals available for the journey |
| `destination_weights` | object | Keys `major` and `minor`; each a map of Roman numeral → relative weight |
| `archetype_bias` | [string, ...] | Ordered; first entry most preferred |
| `kopfmotiv_length` | string | Whole-note fraction, e.g. `"1/2"`; see definitions.md §1 |
| `instrument_profiles` | [string, ...] | One instrument name per voice; length = `voice_count`; names reference `instruments.yaml` |

The `scope` field controls how many interior stops the journey generator
targets (excluding the mandatory start and end on I):

| Scope | Interior stops |
|---|---|
| `short` | 1–2 |
| `medium` | 2–3 |
| `extended` | 3–5 |

An explicit `key_journey` field in the brief overrides journey generation
entirely.

---

## 8. The key journey generator

The generator constructs a valid tonal journey for a specific run. It is not
a lookup — there is no canonical fixed sequence. Valid journeys include
I→V→I, I→vi→V→I, I→V→vi→ii→V→I, and many others.

```
inputs:  home_key (string), mode (major|minor),
         permitted_destinations (list), destination_weights (map),
         scope (short|medium|extended), seed
output:  list of key strings
```

**Hard constraints (all must hold):**

1. First stop is I (home key).
2. Last stop is I (home key).
3. Each successive key must be closely related to the current one:
   ≤ 1 accidental difference (i.e. adjacent on the circle of fifths).
4. V (major) or v (minor) must appear at least once.

**Soft constraints (probabilistic):**

- V / vi are weighted heavily; they are the most likely interior stops.
- IV is weighted low and is only sampled after at least one other interior
  stop has been chosen.
- The same key may be revisited; revisits are downweighted but not forbidden.

**Generation procedure:**

1. Set current key = home key.
2. Sample the next stop from permitted_destinations filtered to those
   ≤ 1 accidental from current key, weighted by destination_weights.
3. Repeat until the target number of interior stops for the scope is reached.
4. Append home key as final stop.
5. Verify hard constraints. If any fail, resample from step 1 (bounded
   retries; fail with diagnostic if exhausted).

The output is a concrete key string list, e.g.:

```
home_key = "C",  generated journey  →  ["C", "G", "Am", "G", "C"]
home_key = "Am", generated journey  →  ["Am", "C", "Em", "Am"]
```

Key string convention (definitions.md §9): uppercase root for major;
lowercase root plus `m` for minor: `"C"`, `"G"`, `"Am"`, `"F#m"`,
`"Bb"`, `"Eb"`.

When modulation to V is detected at Layer 1 (see section 13), the generator
is called a second time with the journey reversed to produce `answer_key_path`.

---

## 9. Dependency chain

Every parameter is computed exactly once. No parameter depends on a later
parameter. The chain is acyclic and fully determined before the first note is
generated.

```
1.  Genre file read; brief values overlay field by field.
        → All genre-level fields available: metre, voice_count,
          subject_length_bars, inversion_distances, stretto, opening_degree,
          harmonic_rhythm, scope, permitted_destinations, destination_weights,
          archetype_bias, kopfmotiv_length, instrument_profiles, default_affect.

2.  Affect resolved  (brief value if present, else default_affect).
        → mode, key_character, interval_vocabulary, contour, rhythm_density
        → rhythmic_archetype         (Fortspinnung generator reads this)
        → sequenceability_weight     (scorer reads this)

3.  home_key chosen  (randomly within affect's key set; seed).
        → mode selects major or minor permitted_destinations and weights
        → journey generated: (home_key, permitted_destinations,
          destination_weights, scope)  →  subject_key_path

4.  archetype chosen  (randomly from bias list; seed).

5.  opening_degree  →  answer type: tonal or real.
        → if tonal: mutation point located; stretto check runs twice (§15)

6.  Harmonic skeleton generated at Layer 1 (§21).
        → if Kadenz implies V as new tonic (detected, not declared):
          journey reversed  →  answer_key_path
          CS1 harmonic skeleton derived from answer_key_path (§11)

7.  kopfmotiv_length  →  stretto_offset  (same value).

8.  metre  →  strong beat positions.
        (Metre is known from step 1. Strong beat positions are computed here
        and used by the triple counterpoint check — §11.)

All parameters now fixed. Generation begins.
```

---

## 10. Opening and closing degrees

**Opening degree.** The opening degree is genre-level, not a free choice.
Baroque practice permits subjects opening on degree 1, 3, or 5; this system
restricts to 1 or 5 to keep answer-type derivation unambiguous. A degree 3
opening produces non-standard answer relationships that would require
additional case logic in the answer generator. The restriction is a
pragmatic design decision, not a musicological absolute.

Its downstream consequences are immediate:

- Degree 1 opening: tonal answer opens on degree 5. Standard for inventions
  and most fugues.
- Degree 5 opening: tonal answer opens on degree 1. May yield a real answer.
  Common for dominant-entry fugue subjects.

**Answer type.** Determined by whether the subject's degree sequence crosses
the tonic-dominant boundary (degrees 4–5):

- Crosses once, cleanly (a scalar step lands on degree 4 or 5): tonal answer,
  one mutation point.
- Never crosses (narrow range, tonic region): real answer.
- Crosses mid-leap (a leap skips over both degrees 4 and 5 without landing on
  either): the subject is flawed; reject and regenerate.

**Mutation point detection.** Iterate the degree sequence forward from the
opening degree. The mutation zone is the initial segment ending at the first
note that lands on the boundary degree (degree 4 or 5, depending on opening).
A leap crossing is detected by checking whether consecutive degrees straddle
the boundary without touching it: degree at position k is strictly below the
boundary, and degree at position k+1 is strictly above it (or vice versa).
Such leaps cause rejection; they cannot be mutated without destroying the
Kopfmotiv's identity.

**Tonic recurrence constraint.** In the non-cadential body of the subject
(all zones except the Kadenz), the home tonic degree (degree 1) may appear
at most twice. If it appears twice, the second occurrence must fall after
the midpoint of the subject's non-cadential span. The Kadenz is excluded
from this count.

Rationale: repeated tonic notes create multiple mutation candidates and
weaken harmonic direction. A subject of the form 1–2–3–1–2–3–1 is tonally
inert and produces an ambiguous tonal answer. Confining the tonic to the
opening region ensures the mutation zone corresponds to the opening segment
only, and the remainder of the subject behaves normally under transposition.

**Closing degree of the Kadenz.** The subject's final note must prepare the
answer's entry. The Kadenz ends on degree 2 (leading to the answer's opening
on degree 5) or degree 5 (answer opens on degree 1). This is a hard
generation constraint on the Kadenz, not a preference. When the Kadenz
implies V as a new tonic (modulating subject — see section 13), the closing
degree constraint changes accordingly.

---

## 11. The countersubject

The countersubject is not composed after the subject. Its harmonic skeleton is
implicit in the subject's harmonic skeleton. The CS rhythm interlocks with the
subject rhythm — it is not parallel to it. The vertical intervals at strong
beats are determined by the inversion distances fixed before generation begins.

**Inversion distances.** The `inversion_distances` list holds one value per
countersubject slot. The list length equals `voice_count − 1`.

| Context | Distances | Intervals |
|---|---|---|
| 2-voice invention or fugue | [7] | octave |
| 3-voice fugue, one CS | [9] | tenth |
| 3-voice fugue, two CS | [9, 11] | tenth and twelfth |
| Organ fugue | [11] | twelfth |

At every metrically strong beat, the subject's implied degree must produce a
consonant interval under inversion at every distance in the list
simultaneously. A degree consonant at the tenth but dissonant at the twelfth
is rejected. The generator checks all distances before accepting any degree
choice; it does not optimise for one and repair the others.

**Consonant intervals by inversion distance.** The safe intervals at strong
beats for each stored distance value are derived from standard species
counterpoint (consonant = unison, 3rd, 5th, 6th, octave and compounds). An
interval is safe at distance d if it maps to a consonant interval when the
lower voice is raised by d diatonic steps. All intervals are diatonic.

| Interval | Distance 7 (octave) | Distance 9 (tenth) | Distance 11 (twelfth) |
|----------|--------------------|--------------------|----------------------|
| Unison   | yes                | yes                | yes                  |
| 2nd      | no                 | no                 | no                   |
| 3rd      | yes                | yes                | yes                  |
| 4th      | no                 | no                 | no                   |
| 5th      | no (→ 4th)         | yes                | yes                  |
| 6th      | yes                | yes                | no (→ 7th)           |
| 7th      | no                 | no                 | no                   |
| Octave   | yes                | yes                | yes                  |

Combined safe set for [7] only: {unison, 3rd, 6th, octave}. The 5th is
excluded: under octave inversion it becomes a 4th, which is dissonant.

Combined safe set for [9, 11] simultaneously: {unison, 3rd, 5th, octave}.
The 6th is excluded because it inverts to a 7th at the twelfth.

At metrically weak beats, a degree may be dissonant at any distance provided
it resolves by step to a strong-beat degree that satisfies all checks. This
exemption covers passing tones and neighbour tones only. Strong beat positions
are derived from the metre at step 8 of the dependency chain.

**Scope of the consonance check.** The CS consonance check at strong beats is
performed against the original subject and against the tonal answer only. It
is not the subject generator's responsibility to verify CS consonance under
thematic transforms (inversion, retrograde, augmentation, diminution) or
against transformed subject entries in the development sections. Those
contexts re-check consonance using the same invertibility tables; that
responsibility belongs to the development generator.

**Two-CS generation order.** When `inversion_distances` has two entries
(d1, d2), CS1 is generated first against the subject, with both distances
checked. CS2 is then generated against the subject and CS1 simultaneously,
with all three distances checked (d1, d2, and the implicit third distance
d2 − d1). Sequential generation reduces the search to two successive
two-voice problems rather than a single three-voice search, which is
combinatorially intractable. CS2 must satisfy all three invertibility pairs
or it is rejected.

**Triple counterpoint.** When `inversion_distances` has two entries d1 and
d2, a third invertibility pair is implicit: CS1 against CS2 at distance
(d2 − d1). For the standard 3-voice fugue (d1 = 9, d2 = 11), this third
distance is 2 semitones — a ninth. The ninth is the most restrictive of the
three: fewer scale degrees are consonant at the ninth than at the tenth or
twelfth. The generator derives this third check automatically from the two
stored values and applies all three simultaneously at strong beats. No
additional field is required.

**Modulating subject.** When the harmonic skeleton implies modulation to V
(see section 13), CS1 accompanies the answer on its V→I path. CS1's harmonic
skeleton is derived from `answer_key_path` for the duration of the answer
entry. This is a hard derivation dependency, not a heuristic. A CS generator
that reads the subject's home-key skeleton while the answer modulates V→I
will produce harmonies that contradict the answer at every chord change.

---

## 12. The codetta

The codetta bridges the Kadenz and the answer entry. The generator always
evaluates whether one is needed: if the Kadenz's closing harmony would
produce a dissonance or registral collision at the answer's entry point, a
codetta is generated; otherwise the Kadenz connects directly to the answer.
This evaluation is performed at runtime from the harmonic skeleton; it is not
a genre-level declaration.

Default codetta length when generated: 1–2 bars. The brief may override with
an explicit length.

The brief may also force or suppress the codetta:
- `codetta: forced` — always generate one regardless of the harmonic check.
- `codetta: suppress` — never generate one; the Kadenz must connect directly.

**Voice allocation in multi-voice textures.** During the codetta, the subject
voice has completed its Kadenz. Any countersubject already in progress
continues through the codetta unchanged. Voices not yet entered are silent.
The codetta is generated against the active accompanying voices and must
produce no parallel fifths or octaves with any of them.

---

## 13. Modulating subjects

A modulating subject travels from the home key to the dominant within its own
span, ending on degree 1 of the dominant (= degree 5 of the home key). This
is not declared in the genre file or the brief; it is detected from the
harmonic skeleton produced at Layer 1 (section 21). Detection criterion: the
Kadenz zone implies V as a new tonic rather than merely as a dominant chord
within the home key.

When modulation is detected, the following consequences all apply:

- The journey generator is called a second time with the journey reversed
  (V→I) to produce `answer_key_path`. The answer begins in the dominant and
  modulates back to the tonic.
- The Kadenz closing degree constraint changes: the subject ends on degree 1
  of the dominant, not degree 2 or 5 of the home key.
- The codetta, if generated, operates in the dominant key.
- CS1's harmonic skeleton is derived from `answer_key_path`, not from
  `subject_key_path`. See section 11.
- Cross-key overlap checking during the exposition must account for subject
  and answer being in different keys simultaneously.

The brief may force this construction with `subject_modulates: true`, which
constrains the Layer 1 harmonic skeleton to target V as a new tonic in the
Kadenz zone.

---

## 14. Degrees 6 and 7 in minor

Natural minor throughout; raised 6 and 7 are available in the Kadenz only
(law L007). This is a generation constraint applied per zone before any
degree is selected, not a validation applied to the finished subject.

- **Kopfmotiv** and **Fortspinnung**: degrees 6 and 7 must be in natural form.
- **Kadenz only**: raised 6 and 7 are available for leading-tone and
  augmented-sixth approaches.

---

## 15. Kopfmotiv design and stretto

**Length and offset are the same parameter.** If the Kopfmotiv is 2 beats
long, the stretto offset is 2 beats — the second voice enters as the first
voice leaves the head and enters the Fortspinnung. Checking consonance at any
other offset is checking the wrong stretto. The genre file stores one value,
`kopfmotiv_length`; `stretto_offset` is derived from it. Storing both
separately would specify one thing twice and guarantee eventual contradiction.

**Span constraint by genre.** The Kopfmotiv's melodic span (highest minus
lowest pitch, in semitones) is constrained by genre type:

- Fugue genres (`stretto: required` or `expected`): span ≤ 5 semitones
  (perfect fourth). A head confined to a fourth produces thirds and sixths
  under stretto overlap, and survives tonal mutation without identity
  collapse.
- Invention genres (`stretto: optional` or `none`): span ≤ 9 semitones
  (major sixth). The wider span supports sequence-productive cells.

These are hard generation constraints, not preferences. A Kopfmotiv candidate
that exceeds the span limit is rejected before any stretto check is applied.

**Stretto-first generation.** When stretto is `required`, the generator does
not produce notes freely and test them: it selects from pre-verified interval
templates, then instantiates the template in pitch space. Naive note-by-note
search against the combined stretto, tonal-answer, and inversion constraints
has a per-note survival probability of roughly 4%, making exhaustive search
non-terminating for heads of six or more notes. Templates eliminate this
problem by encoding interval structures that are pre-verified as
stretto-compatible, collapsing the Layer 5 failure rate (see section 21) to
near zero.

Safe melodic interval classes for fugue Kopfmotiv generation when
`inversion_distances` includes 9 or 11: steps of ±1 and ±2 diatonic degrees,
leaps of ±3 (third) and ±4 (fourth). Leaps of a fifth or larger are deferred
to the Fortspinnung; they are likely to produce dissonant vertical intervals
under simultaneous stretto and inversion checks in the overlap region.

**Tonal answer stretto.** When a tonal answer is produced, the stretto check
runs twice: subject against subject, then subject against tonal answer. The
mutation interval alters the vertical relationship at every overlap position
where it falls within the stretto window. A Kopfmotiv that passes stretto
with itself may fail stretto with its tonal answer. Both checks are mandatory
before any Kopfmotiv candidate is accepted.

**Relaxation protocol.** When no candidate passes both stretto checks, the
generator applies the following steps in order, stopping at the first step
that yields a valid candidate:

1. Coarsen `harmonic_rhythm` by one step (beat → half_bar → bar). A slower
   harmonic rhythm widens the consonant degree set at each position. If a
   candidate is found, the coarsened rate applies to the entire subject, not
   only the Kopfmotiv.
2. Widen `subject_length_bars` by 1 bar. The extra bar is added to the
   Fortspinnung. A longer Fortspinnung provides more degree positions to
   satisfy both checks without changing the overlap zone.
3. Increase `stretto_offset` by one metrical unit (one beat). At most two
   such increments are attempted. If a candidate is found, `stretto_offset`
   is updated; all other parameters are unchanged.

The offset is relaxed last because it changes which beat the second voice
enters on — the most structurally significant property of the stretto.
Steps 1 and 2 preserve the stretto's rhythmic identity; step 3 does not.

If all three relaxations are exhausted without a valid candidate, the run
fails with a diagnostic naming the unsatisfied constraint. The user must
change the brief — typically by selecting a different archetype or reducing
stretto from `required` to `expected`.

**Kopfmotiv identity through mutation.** The tonal mutation falls on one
interval in the Kopfmotiv, typically the first interval that crosses the
tonic-dominant boundary. The Kopfmotiv must carry at least one identity
element that is not that interval, and that element must survive unchanged
in the tonal answer. Elements that survive unchanged: rhythm, direction of
motion after the mutated interval, subsequent scale degrees. A Kopfmotiv
whose entire identity rests on the mutated interval will produce an answer
that sounds like a different theme. Identity verification: generate the tonal
answer from the candidate; if at least two non-mutated elements match rhythm
and direction, the candidate is accepted.

---

## 16. Harmonic rhythm

Every note implies a harmony. The rate of harmonic change determines how the
subject behaves under inversion and in stretto. A subject implying a chord
change on every beat is far harder to set in invertible counterpoint at the
tenth than one that sustains a single harmony for a bar. The harmonic rhythm
must be fixed before generation begins, not inferred afterwards.

`harmonic_rhythm` is a hard generation constraint during degree selection.
See section 20 for the harmonic vocabulary that makes consonance checking
computable. At chord-change positions, the selected degree must be a member
of the implied chord (as defined in section 20). Within a chord span, the
degree must be a chord tone or a passing/neighbour tone resolving to a chord
tone by step.

---

## 17. Tessitura and instrument profiles

**Per-voice instrument profiles.** Each voice has its own instrument profile,
looked up by name from `data/instruments.yaml`. The genre file carries
`instrument_profiles` as a list of name strings, one per voice, in score
order (highest to lowest). Voice count and list length must match.

The profile for each instrument defines:

| Field | Type | Semantics |
|---|---|---|
| `name` | string | Identifier, e.g. `harpsichord`, `flute`, `violin`, `soprano` |
| `range` | [int, int] | MIDI pitch range [min, max] for this instrument |
| `max_leap` | int | Maximum melodic interval in semitones. Hard ceiling: violation → candidate rejected, not penalised. Keyboard and strings: 12. Wind and vocal default: 7; hard ceiling: 9. |
| `requires_rest` | bool | If true, Fortspinnung must contain at least one breath point before the Kadenz. Keyboard: false. Wind and vocal: true. |
| `breath_unit` | string | Minimum duration of a breath point, as a whole-note fraction. Used only when `requires_rest` is true. |

**Register derivation.** The generator places each voice's opening note
within the upper portion of that voice's available range, leaving room below
for the countersubject at the specified inversion distance. For a 2-voice
harpsichord piece the subject opens near the top of the treble range; the CS
sits below it. The generator verifies that the CS fits within its assigned
instrument's range given the inversion distances. The brief may override with
an explicit `opening_octave` for the subject voice if the user wants to pin
the register.

**The breath_point tag.** When `requires_rest` is true, the Fortspinnung
generator inserts a rest or long note of duration ≥ `breath_unit` and marks
it in the subject's internal note representation with the boolean tag
`breath_point: true`. This tag distinguishes a structural breath from a rest
that belongs to the motivic content.

The episode cell extractor reads this tag. When cells are laid end to end in
a sequential passage, the extractor may elide the breath at a cell boundary:
the second cell begins one `breath_unit` early, and the gap is filled by
continuation of the first cell. The physical constraint is honoured in the
subject; it is not imposed literally on every cell occurrence in every episode.

---

## 18. Episode cells

The value of a subject to the finished piece is determined largely by the
episode material it yields. Two properties are assessed:

**Cell sequenceability.** A cell is sequenceable if it can be transposed by a
third or fifth and produce correct voice-leading against itself at that
interval. This depends on the cell's internal interval structure, not on its
melodic surface. A cell that sounds well in isolation may sequence badly.

**Cell independence.** The Kopfmotiv and the closing figure of the
Fortspinnung or Kadenz should have distinct interval and rhythm character. Two
genuinely different cells give the episode writer two independent tools. Cells
that are metrically and intervallically similar produce undifferentiated
episodes.

**Cell extraction.** Cells are identified structurally, not by pattern
matching.

Primary cell (cell A): the Kopfmotiv itself. Its span is determined by
`kopfmotiv_length`. This boundary is always known from the zone structure.

Secondary cell (cell B): extracted from the Fortspinnung as follows:
1. Locate the Kadenz start position (known from zone structure).
2. Working backwards from the Kadenz start, find the last rhythmic boundary:
   a position where a note begins on a metrical beat and is not tied from
   the preceding note.
3. Cell B runs from that boundary to the Kadenz start.
4. Minimum length: one beat. If the candidate is shorter than one beat,
   no secondary cell is defined for this subject.

Two cells are independent if their diatonic interval sequences differ at
≥ 50% of comparable positions, or their rhythmic profiles differ (e.g. one
is running and the other is suspensive or dotted).

**Fortspinnung internal boundary requirement.** The Fortspinnung must contain
at least one internal metrical boundary — a note onset on a beat that is not
tied from the preceding note — other than the boundary that defines cell B.
This guarantees a minimum two-fragment yield from the Fortspinnung for the
development generator. A Fortspinnung that consists entirely of tied notes
from its first beat to the cell B boundary provides only a single fragment
and limits episode variety. This is a generation constraint on the
Fortspinnung, not a post-hoc evaluation criterion.

**Scoring regime and per-genre priority.** Sequenceability is weighted by
the `sequenceability_weight` carried in the affect's entry in `affects.yaml`.
The full scoring priority order differs by genre type:

| Priority | Fugue genres (stretto: required or expected) | Invention genres (stretto: optional or none) |
|----------|----------------------------------------------|----------------------------------------------|
| 1 | Stretto viability | Cell sequenceability |
| 2 | Inversion distance consonance | Inversion distance consonance |
| 3 | Tonal answer compatibility | Harmonic clarity |
| 4 | Cell identity (independence) | Cell identity (independence) |
| 5 | Melodic quality | Melodic quality |
| 6 | Cell sequenceability | Stretto viability |

A fugue subject with high melodic quality but failed stretto is a failed
subject. An invention subject with perfect stretto but poor sequenceability
is a poor invention subject.

For major-mode affects with scalar or triadic archetypes (Freude, Stolz),
sequenceability weight is high. A cell that sequences badly is a design
failure — the subject should be rejected and regenerated.

For minor-mode affects with chromatic or compound archetypes (Klage, Seufzer),
sequenceability weight is low. The character of these subjects depends on the
very intervals that resist clean sequential transposition. Penalising
sequenceability at the same weight as for scalar subjects would eliminate
well-formed Klage subjects at the scoring stage, smoothing out the affect
through the back door. For these archetypes, cell independence and stretto
viability outweigh sequenceability. A cell that sequences imperfectly but
maintains its expressive identity scores higher than one softened to sequence
cleanly.

A high melodic score with low sequenceability weight, poor cell independence,
and marginal stretto viability is a poor subject.

---

## 19. Genre file schema

One YAML file per imitative genre in `data/genres/`, named
`<n>.genre.yaml`. The schema in section 7 is normative. The brief schema
is identical; any field present in the brief overrides the genre file value.

`invention.genre.yaml`:

```yaml
name:                  invention
composition_model:     imitative
default_affect:        Freude
metre:                 [4, 4]
voice_count:           2
subject_length_bars:   [2, 4]
inversion_distances:   [7]
stretto:               expected
opening_degree:        1
harmonic_rhythm:       bar
scope:                 medium
permitted_destinations:
  major:               [V, vi, ii, IV]
  minor:               [III, VII, v, iv]
destination_weights:
  major:               {V: 0.40, vi: 0.25, ii: 0.20, IV: 0.15}
  minor:               {III: 0.30, VII: 0.20, v: 0.30, iv: 0.20}
archetype_bias:        [scalar, sequence, triadic, compound]
kopfmotiv_length:      "1/2"
instrument_profiles:   [harpsichord, harpsichord]
```

`fugue_3.genre.yaml`:

```yaml
name:                  fugue_3
composition_model:     imitative
default_affect:        Klage
metre:                 [4, 4]
voice_count:           3
subject_length_bars:   [3, 5]
inversion_distances:   [9, 11]
stretto:               required
opening_degree:        1
harmonic_rhythm:       half_bar
scope:                 extended
permitted_destinations:
  major:               [V, vi, ii, IV]
  minor:               [III, VII, v, iv]
destination_weights:
  major:               {V: 0.40, vi: 0.25, ii: 0.20, IV: 0.15}
  minor:               {III: 0.30, VII: 0.20, v: 0.30, iv: 0.20}
archetype_bias:        [triadic, chromatic, compound]
kopfmotiv_length:      "1/2"
instrument_profiles:   [harpsichord, harpsichord, harpsichord]
```

**`affects.yaml` schema.** One entry per affect name, keyed by affect
identifier. The following fields are normative:

| Field | Type | Semantics |
|---|---|---|
| `mode` | enum | `major` or `minor` |
| `key_character` | enum | `bright` or `dark` |
| `key_set` | [string, ...] | Candidate home keys within this affect |
| `interval_vocabulary.step_bias` | float [0,1] | Fraction of moves that should be stepwise |
| `interval_vocabulary.max_leap_semitones` | int | Hard ceiling on melodic leap in semitones |
| `interval_vocabulary.ascending_bias` | float [0,1] | Fraction of moves that ascend |
| `interval_vocabulary.chromaticism` | enum | `none`, `chromatic_passing`, `augmented_sixth` |
| `contour` | enum | `arch`, `descending`, `ascending`, `mixed` |
| `rhythm_density` | enum | `sparse`, `moderate`, `dense` |
| `rhythmic_archetype` | enum | `running`, `dotted`, `suspensive`, `mixed` |
| `sequenceability_weight` | float [0,1] | Scorer weight for cell sequenceability |
| `archetype_bias_refinement` | [string, ...] | Ordered preference within archetype_bias |

Representative entries:

```yaml
Freude:
  mode:                   major
  key_character:          bright
  key_set:                [C, G, D, A, F]
  interval_vocabulary:
    step_bias:            0.70
    max_leap_semitones:   7
    ascending_bias:       0.60
    chromaticism:         none
  contour:                arch
  rhythm_density:         dense
  rhythmic_archetype:     running
  sequenceability_weight: 0.90
  archetype_bias_refinement: [scalar, sequence, triadic]

Klage:
  mode:                   minor
  key_character:          dark
  key_set:                [Cm, Dm, Em, Am]
  interval_vocabulary:
    step_bias:            0.60
    max_leap_semitones:   9
    ascending_bias:       0.40
    chromaticism:         chromatic_passing
  contour:                descending
  rhythm_density:         moderate
  rhythmic_archetype:     suspensive
  sequenceability_weight: 0.20
  archetype_bias_refinement: [chromatic, compound]
```

The complete `affects.yaml` must define all affects referenced by any genre
file. Any affect identifier used in `default_affect` or a brief that does not
appear in `affects.yaml` is a fatal configuration error.

---

## 20. Harmonic vocabulary

Section 16 requires that at every chord-change position the selected degree
be consonant with the implied harmony, and that within a chord span the degree
be a chord tone or a passing/neighbour tone resolving to a chord tone by step.
This section defines the implied harmony for each scale degree, making those
checks computable.

**Implied chord at a chord-change position.** The table gives the default
chord for each degree when it falls at a chord-change position. The chord
tones column lists all degrees that are consonant at that position.

Major mode:

| Degree | Implied chord | Chord tones (degrees) |
|--------|--------------|----------------------|
| 1 | I | 1, 3, 5 |
| 2 | ii | 2, 4, 6 |
| 3 | I6 | 1, 3, 5 |
| 4 | IV | 4, 6, 1 |
| 5 | V | 5, 7, 2 |
| 6 | vi | 6, 1, 3 |
| 7 | V6 | 5, 7, 2 |

Minor mode (natural; raised degrees available in Kadenz only — section 14):

| Degree | Implied chord | Chord tones (degrees) |
|--------|--------------|----------------------|
| 1 | i | 1, 3, 5 |
| 2 | dim | 2, 4, 6 |
| 3 | III | 3, 5, 7 |
| 4 | iv | 4, 6, 1 |
| 5 | v | 5, 7, 2 |
| 6 | VI | 6, 1, 3 |
| 7 | VII | 7, 2, 4 |

In the Kadenz, raised degree 7 (leading tone) implies V with chord tones
{5, raised-7, 2}. Raised degree 6 implies the augmented-sixth preparation
resolving to V.

**Consonance within a chord span.** Between chord-change positions, a degree
is:

- A chord tone: consonant at any metrical position.
- A passing tone: permitted on a weak beat only; moves by step between two
  chord tones.
- A neighbour tone: permitted on a weak beat only; steps away from and
  returns to a chord tone.
- Any other degree on a strong beat: rejected.

The combination of this table and the inversion-distance consonance table
(section 11) makes all strong-beat consonance checks fully determined.

---

## 21. Generation layer model

The generator works in five layers. Each layer is fully resolved before the
next begins. Working in layers reduces the search space at each stage:
satisfying constraints layer by layer is orders of magnitude cheaper than
satisfying all constraints simultaneously.

```
Layer 1  Harmonic skeleton
         Assign an implied chord to each harmonic-rhythm slot (section 20).
         Constraints: tonal function consistent with key journey;
         no dissonant chord succession.
         Detect whether Kadenz implies V as new tonic (modulating subject).
         Output: chord sequence, one entry per harmonic unit;
                 modulation flag and answer_key_path if applicable.

Layer 2  Structural degrees
         At each strong beat, select a degree that is:
           (a) a member of the implied chord (Layer 1), and
           (b) consonant at all inversion distances simultaneously
               (section 11 table).
         Apply tonic recurrence constraint (section 10).
         Apply Kopfmotiv span constraint (section 15).
         Output: degree at every strong beat.

Layer 3  Rhythmic archetype
         Apply the affect's rhythmic archetype to fill the beat grid
         with note values.
           running:     fill with equal values.
           suspensive:  add ties across selected barlines.
           dotted:      apply long-short pairing.
           mixed:       alternate running and suspensive by zone.
         Output: rhythm grid for Kopfmotiv, Fortspinnung, Kadenz.

Layer 4  Melodic filling
         Fill weak-beat positions with passing and neighbour tones
         against the strong-beat degrees from Layer 2.
         Weak-beat degrees may be dissonant provided they resolve
         by step to the next strong beat.
         Output: complete degree sequence for all zones.

Layer 5  Stretto and inversion verification
         Run the stretto check against the complete degree sequence
         (section 15): subject vs subject, then subject vs tonal answer.
         Run the inversion check at all distances for all strong beats.
         If either fails, backtrack to Layer 2 and select alternate
         strong-beat degrees.
         Backtracking does not restart Layers 1 or 3.
```

Backtracking depth is bounded: Layer 2 has a finite set of chord-tone
choices at each strong beat. If the full Layer 2 search space is exhausted,
the generator escalates to the relaxation protocol (section 15).

---

## 22. What needs to be built

**Genre YAML files** (`data/genres/`): `invention.genre.yaml` and
`fugue_3.genre.yaml` as above. Additional genres follow the same schema.

**Affects YAML file** (`data/rhetoric/affects.yaml`): all affects referenced
by any genre file. Schema and representative entries in section 19.

**Instruments YAML file** (`data/instruments.yaml`): one entry per named
instrument profile, with fields `range`, `max_leap`, `requires_rest`, and
`breath_unit`. All names referenced in any genre file's `instrument_profiles`
list must appear here.

**Brief resolver**: reads the genre file, overlays the brief, runs the
dependency chain in section 9, and returns a fully-resolved parameter object.
Calls the key journey generator once (twice when modulating subject is
detected). This is the entry point for every run.

**Key journey generator**: constructs a valid tonal path from the permitted
destinations, weights, scope, and close-relation constraint. See section 8.

**Subject generator**: takes the resolved parameter object and generates a
SubjectAnswerPair via four zone generators (Kopfmotiv, Fortspinnung, Kadenz,
optional Codetta). Implements the five-layer generation model (section 21).
For genres where stretto is `required`, uses interval templates for the
Kopfmotiv (section 15). When the answer is tonal, runs the stretto check
against both the subject and tonal answer before accepting any candidate.
Applies the relaxation protocol (section 15) when no candidate passes both
checks. Evaluates the codetta condition at runtime from the harmonic skeleton.

**Subject scorer**: assesses a generated subject using the per-genre priority
table (section 18). Cell sequenceability is affect-weighted; melodic criteria
are secondary to all contrapuntal criteria.

**Cross-key overlap checker**: checks vertical intervals when the subject in
key A overlaps the answer in key B at a modulation point in the journey.
Generalises the stretto check to handle two different transpositions.

---

## 23. What does not need to be built

The following exist and need only minor wiring:

**Answer generator**: tonal mutation logic is correct. Needs three additions:
a real-answer path, opening_degree awareness, and support for modulating
subjects (the V→I key path and the corresponding change to the Kadenz closing
degree constraint).

**Thematic transform**: all five baroque transformations (identity, invert,
retrograde, diminish, augment) are correct and reusable as-is.

**Stretto analyser and stretto constraints**: reusable for the Kopfmotiv
stretto check component without modification.

The following must not be carried forward: any scoring logic based on zigzag
bias, rhythmic sameness requirements, or interval histogram matching. That
logic is actively hostile to the subjects baroque idiom requires.
