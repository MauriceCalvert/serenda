# Definitions and Vocabulary

This is the reference for numbers, encodings and accepted values. Use it for durations, pitch spelling, MIDI, metre and keywords on disk or across the composition boundary. Vocabulary supplies the meanings of the terms used here.

**Terms are governed by `vocabulary.md` (Tier 1), not this file.** What each
word *means* — the composition hierarchy, the classifying/decorating axes,
consort & instrumentation, compass/ambitus/tessitura/register, and
material/figure/transform — is defined there, and on any terminology
disagreement `vocabulary.md` wins and this file must be fixed. This split is
deliberate: `vocabulary.md` owns **meanings**, this file owns **encodings and
permitted values**. Where the two overlap (the hierarchy of §17 and the
`Instrumentation & Consort` section), this file **defers** to `vocabulary.md` for the term and
retains only the encoding convention and the value list the code currently
accepts. The pitch-span terms (**compass / ambitus / tessitura / register**)
are defined **only** in `vocabulary.md` §6 and are not duplicated here; where
this file uses "register" in prose it means the qualitative locator of §6.

No document, spec, YAML file, or comment may define or imply an encoding
convention or a permitted value that is not stated here. If something is
missing, add it here first, then reference it everywhere else.

---

# Part I — Encoding Conventions

## 1. Duration System

### 1.1 The unit

The whole note has duration **1** (`Fraction(1)`). All other durations
are fractions of a whole note.

| Name | Fraction | Float |
|---|---|---|
| Whole note (semibreve) | `Fraction(1)` | 1.0 |
| Dotted minim | `Fraction(3, 4)` | 0.75 |
| Minim (half note) | `Fraction(1, 2)` | 0.5 |
| Dotted crotchet | `Fraction(3, 8)` | 0.375 |
| Crotchet (quarter note) | `Fraction(1, 4)` | 0.25 |
| Dotted quaver | `Fraction(3, 16)` | 0.1875 |
| Quaver (eighth note) | `Fraction(1, 8)` | 0.125 |
| Dotted semiquaver | `Fraction(3, 32)` | 0.09375 |
| Semiquaver (sixteenth note) | `Fraction(1, 16)` | 0.0625 |
| Demisemiquaver (thirty-second) | `Fraction(1, 32)` | 0.03125 |

Any duration not in this table is illegal (L006, `VALID_DURATIONS`).
Triplet durations and the breve are out of scope.

**The integer carrier.** A whole-note-unit time value (a duration, an onset, an offset) may be
held by `common.ticks.Ticks` instead of `Fraction`: one int, the value's count on a grid of
**3840 ticks per whole note** (960 per crotchet, `common.constants_ticks`). The unit is unchanged
-- `Ticks(1, 4)` is the crotchet and `Ticks(1)` the whole note -- and a `Ticks` is **bit-identical**
to the equal `Fraction`: the same `==`, `hash`, `str`, `float` and the same answer from every
operator, in either direction when the two meet, so the two types mix in a set, a dict key or an
expression without a seam (`tests/ticks_identity_test.py` pins each identity against `Fraction`
itself). Two things differ by design. CONSTRUCTING a time value the grid cannot carry (1/7, 1/9,
0.1 as a float) is **refused**, never rounded, since every legal duration, every triplet and
quintuplet subdivision of one, the cadence retrieval grid (1/192) and the subject lattice (1/16)
sit on the grid and a note whose time is off it is a bug at its source; ARITHMETIC never refuses:
a result off the grid (a seventh of a span, a quarter times a seventh) is the exact `Fraction`,
and a result back on the grid is a `Ticks` again. Division follows the unit rule (L028): time over
an int COUNT is time (`duration / 2` is a `Ticks`; a count that does not divide it gives the exact
`Fraction`), time over a `Ticks`, a `Fraction` or any other Rational is a dimensionless ratio and
always a `Fraction`, since a Fraction divisor cannot say whether it is a bar length or a share.
The grid is the engine's
arithmetic grid, not the MIDI writer's PPQ (480) and not the corpus lattice (`GRID_FINE`,
23040), which are IO resolutions. A `Note`'s `onset` and `duration` ARE `Ticks` (2026-10-08);
a hot loop over notes reads the raw `.ticks` int. Design: `docs/Tier3_Design/ticks_duration.md`.

### 1.2 What is not the unit

A crotchet is **not** 1. A beat is **not** 1. These conventions appear
in some software (e.g. MIDI ticks-per-quarter) but are not used here.

---

## 2. Bar Length

Bar length is the total duration of one bar in whole-note units,
derived from the time signature:

```
bar_length = Fraction(numerator, denominator)
```

| Time signature | Bar length |
|---|---|
| 4/4 | `Fraction(1)` |
| 3/4 | `Fraction(3, 4)` |
| 6/8 | `Fraction(3, 4)` |
| 2/2 | `Fraction(1)` |
| 3/2 | `Fraction(3, 2)` |

4/4 and 2/2 have the same bar length but different beat structure.
The full metre field is needed for beat-position logic.

---

## 3. Metre Representation

Stored as `[numerator, denominator]` integers. `bar_length` is
**derived**, never stored independently. YAML: `metre: [4, 4]`.

Python conversion:

```python
bar_length = Fraction(metre[0], metre[1])
```

This is exactly what `theory.metre.bar_length(metre=...)` returns; call it rather than
re-deriving. **Corrected 2026-08-05** (operator ruling): both this formula and §2's
carried a spurious `* 4`, a leftover of a crotchet-is-1 convention §1.2 disowns. The
factor contradicted §2's own table — 4/4 is `Fraction(1)`, not `Fraction(4)` — and the
code was always right. Nothing else in the tree copied the wrong form.

---

## 4. Onset and Beat Position

### 4.1 Piece onset

All onsets are measured from the start of the piece in whole-note
units. Bar 1, beat 1 = `Fraction(0)`. Onsets are always non-negative.

```
onset = (bar - 1) * bar_length + beat_offset_within_bar
```

### 4.2 Bar numbering

Bars are **1-based**. Bar 1 is the first bar. Bar 0 does not exist.

```python
bar_number = int(onset // bar_length) + 1
```

### 4.3 Beat offset within a bar

Beat offsets are in whole-note units from the bar start.

For 4/4: beat 1 = `Fraction(0)`, beat 2 = `Fraction(1,4)`,
beat 3 = `Fraction(1,2)`, beat 4 = `Fraction(3,4)`.

Strong beats in 4/4: beats 1 and 3. In 3/4: beat 1 only.

### 4.4 Skeleton beat offsets

A skeleton entry's `beat_offset` (as in a `(beat_offset, vertical_interval)`
pair) is measured from the start of its material's first bar in whole-note
units.

---

## 5. Fraction Formatting in YAML

All `Fraction` values in YAML are `"N/D"` strings parsed by
`Fraction(string)`. Examples: `"1/4"`, `"1/2"`, `"3/4"`, `"1/1"`,
`"3/2"`. Preferred form for whole numbers is `"1/1"` not `"1"`.

`"4/1"` is never correct — `Fraction(4)` is not a note value.

---

## 6. Diatonic Degree Convention

Degrees are **1-based**: tonic = 1, supertonic = 2, …, leading
tone = 7. Zero is never a valid degree.

```
1=tonic  2=supertonic  3=mediant  4=subdominant
5=dominant  6=submediant  7=leading tone
```

---

## 7. Octave Convention

MIDI standard (Yamaha): middle C (MIDI 60) = C4.

```
midi_pitch = (octave + 1) * 12 + pitch_class
```

Valid range: octave -1 through 9 (the octaves MIDI 0..127 spans).

Octave must always be **explicit**. No function may infer an octave
from proximity or register bounds (L025).

---

## 8. MIDI Pitch Convention

All pitches are **concert-pitch MIDI integers** (0–127). Transposing
instruments are handled at output time only. Valid range:
`MIDI_DATA_MIN = 0` through `MIDI_DATA_MAX = 127` (`common/constants_piece.py`, the bounds of a 7-bit MIDI data byte; `FULL_MIDI_RANGE` is the pair).

---

## 9. Key String and Accidental Convention

```
Major: uppercase root + optional accidental  →  "C", "G", "F#", "Bb"
Minor: lowercase root + accidental + "m"     →  "Am", "Em", "F#m", "Bbm"
```

Sharps: `#`. Flats: `b`. No double accidentals. No spaces.

### Sharp / flat spelling (operator ruling 2026-07-08)

Three tiers, kept distinct to avoid confusion:

1. **Internal (engine default).** When a spelling is chosen with no musical
   context forcing it, the engine uses the **sharp** side — `D#`, never `Eb`.
   One canonical default keeps internal reasoning unambiguous. Pitches
   themselves are spelling-agnostic MIDI integers (§8); this governs the *names*
   the engine picks (raised degrees, neutral targets), not a named flat key,
   which keeps its own spelling (`Eb` major is `Eb`, not `D#`).
2. **Engraved output.** Spelling is **enharmonic — decided by musical context**:
   `D♯` when the pitch is a *raised* scale degree, `E♭` when it is a *lowered*
   one; a flat key signature spells its accidentals with flats. This is what
   `output/spelling.py` already does — the letter comes from the note's degree in
   the local key, the alter is the folded offset, and a rising chromatic takes
   the sharp side (notation_output.md S4.1).
3. **Glyphs.** In **output and documents**, show accidentals as the Unicode
   musical signs **♯** (U+266F), **♭** (U+266D), **♮** (U+266E) — not ASCII
   `#`/`b`. In **code**, ASCII only (laws.md L019): write key strings with
   `#`/`b`, and produce a rendered glyph from its code point (U+266F / U+266D /
   U+266E) via a unicode escape, never the literal glyph in source. Machine-parsed
   text formats (the `.note` header/columns, MusicXML / LilyPond source) keep
   their native ASCII encodings.

---

## 10. Voice Index Convention

Voices are **0-based** — the sole exception to the 1-based convention
(see §17). This is retained to avoid confusion with DAW track
numbering, where a 1-based voice index would collide with the
tempo track displayed as track 1. **Voice `v` is the formation's part
`v`** (its index in the consort / instrumentation, `vocabulary.md` §5) —
a PART, never a pitch rank (operator ruling 2026-09-28, the parts ruling).
Within one body the parts are listed upper hand first, so a keyboard's
voice 0 is its right hand; between separate players the index names the
part and says nothing about which sounds higher at any moment (two flutes
cross). Voice 0 does not mean "the subject voice"; the lead voice is
identified by `EntrySpec.lead_voice`. At a stretto, the parts that
sounded the subject are `EntrySpec.sounding_parts` (its lead, then the
part that answered it, woven or block; read only by the mix), and
`lead_voice` stays the PLANNED lead; a woven stretto the weave deployed
may sound on other parts, and making it honour its plan is T1's
(item 140, unbuilt) (the parts core's WS, 2026-09-30, `nvoice_parts.md`
S10.6 items 150-151; the block path's at WS2, items 163-164).

**Until the parts core lands the engine still reads index as rank** — voice 0
the highest, N-1 the lowest — at the sites `nvoice_parts.md` lists; each is
converted inside that build, never left for later. At N = 2 on a keyboard the
two readings coincide.

### Track numbering

| Voice | `.note` track | MIDI track | DAW display (1-based) |
|---|---|---|---|
| `v` (the formation's part `v`) | `v` | `v + 1` | `v + 2` |
| — (tempo) | — | 0 | 1 |

The mapping is arithmetic and arity-general: voice `v` occupies `.note` track `v`,
MIDI track `v + 1` (the tempo track is MIDI track 0), and DAW display `v + 2`. On a
two-hand keyboard voice 0 is the right hand and voice 1 the left, so the left hand
appears as DAW track 3 — not a bug.

---

## 11. Bar Length: Code vs YAML

| Location | Stored as | Example (4/4) |
|---|---|---|
| YAML subject files | `metre: [N, D]` | `metre: [4, 4]` |
| `FormalPlan.bar_length` | `Fraction` whole-note | `Fraction(1)` |
| Note durations | `Fraction` whole-note | `Fraction(1, 4)` |
| Note onsets | `Fraction` whole-note | `Fraction(0)` |
| YAML durations | `"N/D"` strings | `"1/4"` |

`bar_length` is never `Fraction(4)`.

---

## 12. Note-writer and MusicXML Time Header

The time header is derived from `metre`, not from `bar_length`.
`FormalPlan` carries `metre: tuple[int, int]` alongside `bar_length`
because bar length alone cannot distinguish 4/4 from 2/2, or 3/4
from 6/8.

---

## 13. Template Duration Convention (Cadences)

Durations in `data/cadences/templates.yaml` are **fraction-of-bar**
strings. At render time, multiply by `bar_length` to get whole-note
durations:

```python
duration_beats = Fraction(template_string) * bar_length
```

Using the raw fraction as a beat duration is a bug (coincidentally
correct in 4/4 only).

---

## 14. Imitation Offset Convention

`EntrySpec.delay`, `EntrySpec.start_offset` and `EpisodeSpec.start_offset` are in
**whole-note units**. One bar in 4/4 = `Fraction(1)`.

---

## 15. MIDI Tick Convention

`TICKS_PER_QUARTER = 480`. Conversion from whole-note durations:

```
ticks = whole_note_duration * 4 * TICKS_PER_QUARTER
```

| Note | Whole-note value | Ticks |
|---|---|---|
| Whole note | `Fraction(1)` | 1920 |
| Minim | `Fraction(1, 2)` | 960 |
| Crotchet | `Fraction(1, 4)` | 480 |
| Quaver | `Fraction(1, 8)` | 240 |
| Semiquaver | `Fraction(1, 16)` | 120 |

MIDI tempo event: microseconds per crotchet. At 120 BPM: 500000 µs.
The parameter `ticks_per_quarter` avoids the ambiguous word "beat".

---

## 16. Piece Start and End

```
Start:  Fraction(0)          (bar 1, beat 1)
End:    total_bars * bar_length  (exclusive upper bound)
```

A note at `onset >= total_bars * bar_length` is outside the piece and
must be dropped (R016).

---

## 17. Piece Decomposition

> **The canonical containment hierarchy of TERMS is `vocabulary.md` §1**
> (Piece → Section → Phase → Device → Bar → Note, with Voice and Beat as
> non-containers). On any disagreement about what a level is *called* or what it
> *means*, `vocabulary.md` wins and this section must be fixed. This section is
> **not** an alternative hierarchy; it records only the **encoding** (every
> container level is 1-based) and the **current code's planning structure**.

Every level of the hierarchy is **1-based** (the sole exception is voice index;
see §10): bar 1 is the first bar, never bar 0.

**Current code planning structure.** The planner tiles a piece with an atomic
unit called a **span** — one contiguous bar range with a single type (`entry`,
`episode`, `cadence`), a single key, and (entries only) a single treatment,
tiling the piece with no gaps or overlaps — grouped under a "region". "Span" is
the ratified name (operator, 2026-07-22): it resolves the former
collision where the code called this tile "section" while `vocabulary.md` §1
reserves **Section** for the *rhetorical division*. The code now uses
`build_spans` / `span_boundary` (R016) / `PieceSpan` / `PlanSpans` throughout;
"section" no longer names the atomic tile anywhere.

Containment is strict and gap-free at every level: each container holds one or
more of the level below; a beat position may carry one or more notes (across
voices).

The motivic-continuity rule (at a code "region"/`vocabulary.md`-Phase boundary,
at least one motif normally persists into the next; a total palette change with
no overlap is a rhetorical rupture reserved for the climax or a structural
cadence) is a **design** constraint, not an encoding — it is stated here only
for reference and is not owned by this file.

---
---

# Part II — Permitted Values (Vocabulary)

Every keyword value used in YAML files, domain types, and planning
must appear below. Values marked **[live]** have backing code or data
files. Values marked **[planned]** are defined for future use.

## Affects

Emotional character (German Affektenlehre). Each has a YAML file in
`data/rhetoric/affects/`.

| Value | Description | Status |
|---|---|---|
| `Freude` | Joy, brightness, energy | [live] |
| `Klage` | Grief, lament, heavy sorrow | [live] |
| `Majestaet` | Majesty, grandeur, ceremonial nobility | [live] |
| `Sehnsucht` | Yearning, unresolved longing | [live] |
| `Seufzer` | Sighing, plaintive tenderness | [live] |
| `Stolz` | Pride, confident bearing | [live] |
| `Zaertlichkeit` | Tenderness, intimate affection | [live] |
| `Zorn` | Anger, fury, violent agitation | [live] |

Every affect is rhetorical: each carries a mode, a tempo character (Italian
term), and an interval/contour vocabulary. There is no character-free baseline
affect -- a piece with no explicit `affect` takes its genre's `default_affect`,
which is always one of the eight above.

## Genre (shorthand for a triple)

A **genre** is not a primitive axis. In the current code it is shorthand for an
**Occasion × Form × Idiom** triple (genre_taxonomy.md §2): a bare genre name
(e.g. `invention`, `prelude`) resolves to a triple through the legality matrix
`data/taxonomy/legality.yaml`, which supplies the occasion's default Form and —
where pinned — its default Idiom; the genre preset `data/genres/<name>.yaml`
supplies its performance defaults (tempo, metre, voices, affect, humanisation).
The **target** genre parameterisation is `axes.md` (≈20 axes over 5 dimensions),
where **occasion and form are presets over axes, not axes** (`axes.md` §5/§8) —
only idiom is an axis; `axes.md` is authoritative on any overlap. The value
tables below record what the code accepts today.

## Occasion

The piece's title / rhetorical function. In the target genre model this is a
**preset** (a title + constraint-bundle over the axes), not an axis — see
`axes.md` §5. The value list the code accepts today follows. Each occasion
belongs to a **group**, has a default Form, a set of legal Forms, and a genre
preset. The matrix is `data/taxonomy/legality.yaml`; the group set is
`VALID_OCCASION_GROUPS` (`src/common/constants_taxonomy.py`): `free`,
`imitative`, `dance`, `ground`, `song`, `assembly`.

A value is **[live]** when its preset `data/genres/<preset>.yaml` exists (the preset
defaults to the occasion's name; `sonata_movement` names `sonata_grave`). An assembly is
**[live]** when every movement its `data/taxonomy/suites.yaml` row names is a live preset, and
**[parked]** otherwise (`assembly.assembly_presets` refuses it). Reachability of a given
Occasion × Form *cell* is tracked in genre_taxonomy.md §5.3, not duplicated here.

| Value | Group | Default Form (other legal Forms) | Status |
|---|---|---|---|
| `prelude` | free | device_schedule (prelude_arch, solo_line) | [live] |
| `toccata` | free | manual_pedal | [live] (the organ toccata, `docs/Tier3_Design/toccata.md`) |
| `capriccio` | free | sectional | [live] (the harpsichord's free opening, slow section and fugue; named `toccata` 2026-10-07 to 2026-10-09) |
| `chromatic_fantasia` | free | sectional_itinerary | [live] |
| `intrada` | free | phrase_exchange | [live] |
| `voluntary` | free | phrase_exchange | [live] |
| `sonata_movement` | free | phrase_exchange | [live] (preset `sonata_grave`; also the presets `sonata_adagio`, `sonata_vivace`) |
| `essercizio` | free | periodic | [live] (the keyboard sonata in two halves, `scarlatti_genre.md`; `scarlatti` until 2026-10-11) |
| `invention` | imitative | imitative (device_schedule) | [live] (also the occasion of the presets `fugue`, `fugue_a_due`, `sinfonia`, `trio`, `trio_sonata`) |
| `duetto` | imitative | imitative | [live] |
| `canon` | imitative | canon (imitative, canon_engine) | [live] |
| `partite` | imitative | cantus_variation | [live] |
| `sinfonia` | imitative | imitative | [live] (`charter_blocked` in the matrix) |
| `sarabande` | dance | periodic | [live] |
| `minuet` | dance | periodic | [live] |
| `bourree` | dance | periodic | [live] |
| `hornpipe` | dance | periodic | [live] |
| `passacaglia` | ground | ground_variation | [live] |
| `chaconne` | ground | solo_line | [live] (the solo string chaconne) |
| `suite` | assembly | assembly | [parked] |
| `partita` | assembly | assembly | [parked] |
| `florence` | assembly | assembly | [parked] |
| `sonata_da_chiesa` | assembly | assembly | [live] |

Retaken from `legality.yaml` `occasions:` (findings-drain 2026-08-25; retaken 2026-09-15 and
2026-12-07).
**Retired 2026-09-15 (operator ruling, #0375):** the fifteen occasions whose preset the M010
roster cull deleted — `allemande`, `aria`, `canzona`, `capriccio`, `courante`, `fantaisie`,
`fughetta`, `fugue`, `gavotte`, `gigue`, `loure`, `passepied`, `ricercar`, `rigaudon`,
`sicilienne` — left the matrix; the `legality.yaml` header records their rows and how to
restore one (its preset first). With `aria` gone the **`song` group is empty**. Two of the
names have since returned in new roles: `capriccio` as the free-group occasion above
(2026-10-09), and `fugue` as a genre preset on the `invention` occasion.
`suite`, `partita` and `florence` are parked: their movement lists name culled presets.
The `ground` group regained `passacaglia` on the `ground_variation` Form in November 2026
and `chaconne` on the `solo_line` Form; the other former ground occasions remain retired.
`toccata` returned 2026-10-07 on the new `sectional` Form, which passed to `capriccio` on
2026-10-09 when `toccata` became the organ genre on `manual_pedal`.
Every occasion's Default Form is one the resolver accepts: `prelude` defaults to
`device_schedule`, `canon` to its own `canon` Form (#0136).

## Form

The spine-grammar of a piece. In the target genre model **form is dissolved**:
it is the bundle opening-gambit + development-strategy + cadence-architecture +
length — a preset, not a first-class axis (`axes.md` §5/§8). The value list the
code accepts today follows. The closed set is the
`composition_model` registry (`src/composition_model/__init__.py`); each value
equals a model's `name`. Form legality per occasion and each Form's legal-idiom
set are data (`data/taxonomy/legality.yaml`).

| Value | Description | Status |
|---|---|---|
| `imitative` | Subject / answer imitative grammar (inventions, fugues, the freely-composed duetto) | [live] |
| `canon` | Strict imitation at a fixed distance / interval — the comes is *derived* from the dux, never composed (#0136) | [live] |
| `periodic` | Antecedent / consequent periodic grammar (the dances; the `essercizio` sonata, whose preset's `plan_models:` names a measured binary key plan, `planner/binary_plan.py`, and whose `surface:` block renders a head-derived keyboard texture, `surface/surface_figure.py`) | [live] |
| `device_schedule` | Mined per-type device Markov schedule walked over the VM; owns its surface, so it admits no idiom (preludes, inventions) | [live] |
| `prelude_arch` | The WTC 846 phase-bank arch — HEAD → SPIN → GATHER → PEDAL → terminal cadence, over the VM | [live] |
| `canon_engine` | The general canon engine: one generator composed by a cell search, its images minted (`canon_engine.md`) | [live] |
| `cantus_variation` | A given tune stated whole once per variation, the setting changed each time (the partite, `partite_genre.md`) | [live] |
| `solo_line` | One sounding voice carrying its own harmony, planned by a line engine (the violin and cello preludes) | [live] |
| `sectional` | One plan owning a chain of contrasting sections, each rendered by its own span realizer (the capriccio: a free line landing into a running line over a struck support, then its body, `toccata.md` S6d); its idiom names the body's process | [live] |
| `manual_pedal` | The organ toccata: manual passagework, a pedal entry and chordal answers for one organist, on the sectional machinery (`composition_model/manual_pedal.py`); its idiom names the opening gesture | [live] |
| `phrase_exchange` | Strains of a call answered and short figures traded between the parts, each strain closed by a held cadence (the intrada, the voluntary, the sonata movements; `docs/Tier3_Design/intrada/_readme.md`) | [live] |
| `sectional_itinerary` | Contrasting sections with a seeded order, key itinerary and chromatic pivots | [live] |
| `ground_variation` | Successive manual textures over an exact planned bass cycle, followed by one terminal cadence | [live] |
| `assembly` | Container over movements; carries no idiom of its own — each movement resolves its own triple (Phase 5) | [live] |

The values above `assembly` resolve through the `composition_model` registry
(`src/composition_model/__init__.py`) verbatim; each equals a model's `name`, so
each resolves. `assembly` is the container Form: `tools/compose.py` hands an assembly
occasion to the suite composer (`compose_run._run_assembly`, `assembly.suite_composer`),
which composes each movement of its `data/taxonomy/suites.yaml` row as an ordinary piece,
so it has no model class of its own.

The Forms **excised** since the 2026-07 tally and no longer accepted by the
resolver: `figuration` (dissolved at T10, its budget figure engine removed —
`axes.md` §5), the OLD `sectional` (a seed-drawn running/chordal layout, removed with the
fantasia occasions; the name was reused 2026-10-07 for the Form the capriccio now runs, above) and
`variation` (removed with the ground occasions), and `rondo_perpetuo` (excised
with the `violin_rondo_perpetuo` genre, master `5fc1bbd9`). `fortspinnung` is **not** a
Form either — it is an *Idiom* (surface vocabulary, below). It once named the
`figuration` Form's characteristic surface; that Form is gone, so both
`form: figuration` and `form: fortspinnung` name a retired migration and throw at
`vector_resolver.legal_forms`.

## Idiom

The surface manner — the Idiom axis. Closed vocabulary `VALID_IDIOMS`
(`src/common/constants_taxonomy.py`), ratified as a stable API surface
(genre_taxonomy.md §9.2). Which idioms a Form legally admits is data
(`data/taxonomy/legality.yaml`, `forms:`).

**A Form may admit no idiom at all, and then a piece on it has none.** Its
`legal_idioms` list is empty, the resolver leaves `brief.idiom` unset, and the
header states `-`. Six Forms are in that state (`legality.yaml` `forms:`): `assembly`
is a container, so the idiom belongs to each movement it holds; `device_schedule` and
`prelude_arch` own the surface *below* the axis — the device ISA stamps a figure family
on every span — so no single manner describes the piece (#0306); and `ground_variation`,
`phrase_exchange` and `sectional_itinerary` plan their own textures section by section.
Requesting an idiom on such a Form is an error, not a coercion; an occasion's
`default_idiom` is inherited and Form-blind, so it drops there instead of
throwing. An idiom that **no** live Form admits is not kept as vocabulary: it is
retired (below).

| Value | Description | Status |
|---|---|---|
| `dialogue` | Carrier-swap / answer | [live] |
| `chordal` | Homophonic block harmony | [live] |
| `broken_chord` | Arpeggiated chord tones (brisé) | [live] |
| `walking_bass` | Stepwise running lead line | [live] |
| `batterie` | Broken-octave hammering | [live] |
| `call` | The organ toccata opens with a spaced manual call and echo | [live] |
| `sweep` | The organ toccata opens with a continuous manual run from the subject head | [live] |
| `pedal_entrance` | The organ toccata gives the pedal a solo before a chordal manual reply | [live] |
| `chord_flourish` | The organ toccata alternates manual chords with running figures | [live] |
| `running_imitation` | The organ toccata begins with staggered, running manual answers | [live] |
| `prepared_suspension` | The organ toccata carries a prepared upper note into the dominant | [live] |
| `pedal_ostinato` | The organ toccata repeats a pedal figure under changing manual harmony | [live] |
| `contrary_expansion` | Two organ manual lines widen against each other before the pedal reply | [live] |
| `echo_dialogue` | The organ toccata passes a non-overlapping subject head between manuals | [live] |
| `manual_sequence` | The organ toccata transposes a subject-derived running figure before a pedal-supported reply | [live] |
| `pedal_solo` | The organ toccata begins with a subject-derived pedal sweep before the manuals enter | [live] |
| `tonic_pedal` | The organ toccata opens with accelerating manual arpeggiation above a sustained tonic pedal | [live] |
| `rhetorical_pause` | A full opening chord and a silence precede the organ toccata's subject-derived manual sweep | [live] |
| `repeated_note` | The organ toccata reiterates the subject's first pitch before releasing into a manual sweep | [live] |
| `trill_opening` | The organ toccata alternates the subject's first pitch and its upper neighbour before a manual sweep | [live] |
| `register_opposition` | The organ toccata answers a high manual call in a low register before returning to the middle | [live] |
| `antiphonal_chords` | The organ manuals exchange chordal attacks before the pedal enters | [live] |
| `chordal_proclamation` | The organ toccata sustains a four-part tonic and releases directly into a manual sweep | [live] |
| `parallel_flourish` | The organ manuals run in diatonic thirds before the pedal joins them | [live] |
| `fragmented_gestures` | Alternating organ manuals answer subject heads with seeded fragments before a solo pedal entrance | [live] |
| `cadential_feint` | The organ toccata diverts a dominant reply to degree six before the tonic pedal run | [live] |
| `scale_chord_alternation` | Subject-derived solo runs frame a full dominant chordal reply in the organ toccata | [live] |
| `chromatic_descent` | An exposed organ line falls by semitone from the tonic octave to its fifth before the subject sweep | [live] |
| `recitative_declamation` | Subject utterances and spaced chord punctuation alternate in the organ opening | [live] |
| `abrupt_contrapuntal_entry` | Closely staggered organ manual entries start from the subject's first interval with a moving pedal counterline | [live] |
| `harmonic_crescendo` | The organ toccata moves from a held tonic to successive harmonic changes and a full reply with a mid-bar change | [live] |
| `arpeggiated_opening` | Subject-shaped broken chords expand across the organ manual register before the pedal enters | [live] |
| `dissonant_attack` | The organ toccata opens with an accented fourth that resolves to the tonic third before the manual sweep | [live] |
| `imitation` | The sectional Form's body as the suite's next movement, an imitative slow section; its own body the tonic before the approach (toccata/toccata_implement.md S4e) | [live] |
| `arioso` | The sectional Form's body as ONE sigh through the chordal plan (toccata/toccata_implement.md S4f) | [live] |
| `fast_arioso` | The sectional Form's body in Bach's order: a short fast section, then the arioso (toccata.md S6s) | [live] |

**What makes an idiom live is a Form that admits it**, and the `forms:` rosters in
`legality.yaml` are the only authority on that — `IDIOM_FIGURE_FAMILY`, which this
paragraph used to name, was excised with the figuration Form at T10. Every value above
is on a roster: `dialogue` on imitative / canon / canon_engine / cantus_variation;
`chordal` / `broken_chord` / `walking_bass` / `batterie` on periodic; `broken_chord` on
solo_line; `chordal` / `imitation` / `arioso` / `fast_arioso` on sectional; and the
twenty-eight organ openings, from `call` to `dissonant_attack`, on manual_pedal. On
the periodic, imitative and solo-line Forms an admitted idiom sets the `continuous_flow`
default and prints in the header; on sectional it names the body's process, and on
manual_pedal the opening gesture. **Retired 2026-09-15 (operator ruling, #0375):** `fortspinnung`, `chromatic`,
`scalar`, `pedal`, `suspension_chain` and `bariolage`, which no live Form
admitted, left `VALID_IDIOMS`. A brief, genre file or `--idiom` naming one is refused with
the reason (`vector_resolver._RETIRED_IDIOMS`), never silently resolved. To restore one,
give a live Form a consumer for it first (#0306), then add it back to `VALID_IDIOMS` and
that Form's `legal_idioms`. `arioso`, retired with them, was restored so on 2026-10-08: the
sectional Form's body as one sigh (`toccata/toccata_implement.md` S4f); the periodic Form's
old arioso engine stays deleted.

## Instrumentation & Consort

> **Term meanings live in `vocabulary.md` §5** (**instrumentation** = the mix-free
> voice→instrument assignment the planner sees; **consort** = the named, reusable
> performer group carrying the render mix). This section records only the **value
> encoding** the code accepts. The former `forces` / `ensemble` terms are retired
> (`vocabulary.md` §8). The forces→instrumentation rename landed (A1/A2); since the parts core's K12 the code
> carries only `consort`, and *instrumentation* survives as a term (`vocabulary.md` §5).

**Instrumentation** — the former genre/brief key `instrumentation:`, a list of
instrument-file stems, one per voice. **Retired** at the N-voice parts core's K1 (refused
when set) and **deleted** at its K12 with `ResolvedBrief.instrumentation`
(`nvoice_parts.md` §10.6 item 158): it is now a **retired knob**, refused by key presence,
`null` included (`brief_resolver_genre._RETIRED_KNOBS`), naming the fix. A `.brief` written
before K12 by a consort-less compose carries `instrumentation: null` and is refused as
input: delete that line (`workflow/runbook.md` §1). Who plays is a `consort:`; a genre that
names none composes on the default binding (`data/formations/_defaults.yaml`).

**Consort** — genre/brief key `consort:`, a **single stem** naming a
`data/consorts/<stem>.yaml`. It replaced the `instrumentation:` list (operator ruling
2026-06-26; its planner-facing binding drove the Scoring exactly as `instrumentation` had,
byte-identical `.note`, M2). Its formation binding scores the piece
(`driver_scoring.scoring_from_formation`), while its mix half drives the post-engraving
render. A solo two-hand keyboard is a consort.

| Key | Value shape | Status |
|---|---|---|
| `instrumentation:` | (was: list of `data/instruments/` stems, one per voice) | [retired: K1 refused, K12 deleted] |
| `consort:` | one `data/consorts/` stem | [live] |

## Keys

Pitch class of tonic. Sharps: `#`. Flats: `b`.

Major: `C D E F G A B C# F# Bb Eb Ab`
Minor: `Cm Dm Em Fm Gm Am Bm C#m F#m Bbm Ebm Abm`

## Modes

| Value | Description |
|---|---|
| `major` | Ionian |
| `minor` | Aeolian with melodic/harmonic alterations |

## Tempi

| Value | Description |
|---|---|
| `largo` | Very slow, broad |
| `adagio` | Slow, leisurely |
| `andante` | Walking pace |
| `moderato` | Moderate |
| `allegro` | Fast, lively |
| `vivace` | Lively, brisk |
| `presto` | Very fast |

## Degrees

Scale degree within current key. 1-based (see §6).

| Value | Name | C major | A minor |
|---|---|---|---|
| `0` | Rest (no pitch) | — | — |
| `1` | Tonic | C | A |
| `2` | Supertonic | D | B |
| `3` | Mediant | E | C |
| `4` | Subdominant | F | D |
| `5` | Dominant | G | E |
| `6` | Submediant | A | F |
| `7` | Leading tone | B | G# |

Signed degrees in motif/schema sequences: `+N` = ascend to degree N,
`-N` = descend to degree N, unsigned = nearest octave. First degree
is always unsigned.

## Intervals

Intervals are measured in semitones. Abbreviation prefixes: P = perfect
(unison, 4th, 5th, octave), M = major, m = minor, A = augmented,
d = diminished. Any interval can also be augmented (one semitone wider
than major/perfect) or diminished (one semitone narrower than
minor/perfect), but those are enharmonic respellings of intervals
already listed — same sound, different theoretical name depending on
context.

### Simple intervals (within one octave)

| Semitones | Abbreviation | Name |
|---|---|---|
| 0 | `P1` | Perfect unison |
| 1 | `m2` | Minor second |
| 2 | `M2` | Major second |
| 3 | `m3` | Minor third |
| 4 | `M3` | Major third |
| 5 | `P4` | Perfect fourth |
| 6 | `TT` | Tritone (augmented 4th / diminished 5th) |
| 7 | `P5` | Perfect fifth |
| 8 | `m6` | Minor sixth |
| 9 | `M6` | Major sixth |
| 10 | `m7` | Minor seventh |
| 11 | `M7` | Major seventh |
| 12 | `P8` | Perfect octave |

### Compound intervals (simple + octave)

| Semitones | Abbreviation | Name | Equivalent |
|---|---|---|---|
| 13 | `m9` | Minor ninth | Compound m2 |
| 14 | `M9` | Major ninth | Compound M2 |
| 15 | `m10` | Minor tenth | Compound m3 |
| 16 | `M10` | Major tenth | Compound M3 |
| 17 | `P11` | Perfect eleventh | Compound P4 |
| 18 | `A11` | Augmented eleventh | Compound TT |
| 19 | `P12` | Perfect twelfth | Compound P5 |
| 20 | `m13` | Minor thirteenth | Compound m6 |
| 21 | `M13` | Major thirteenth | Compound M6 |
| 22 | `m14` | Minor fourteenth | Compound m7 |
| 23 | `M14` | Major fourteenth | Compound M7 |
| 24 | `P15` | Perfect fifteenth | Double octave |

## Roman Numerals

Harmonic target. Uppercase = major quality, lowercase = minor.

`I II III IV V VI VII` — major quality
`i ii iii iv v vi vii` — minor quality

### Flat-side prefix and applied (slash) numerals

Admitted by operator ruling **2026-08-07** (the second numeral ruling; the first, the same
day, retired *"never use roman numerals"* and made them a first-class encoding).

| form | grammar | means | example |
|---|---|---|---|
| **flat prefix** | `b` + numeral | the degree lowered one semitone — a **borrowed** root | `bVI` `bVII` `bIII` `bII` |
| **applied** | numeral `/` numeral | the first, read in the key of the second | `V/V` `V/vi` `vii/V` |

Both combine with the case rule above: `bVI` is a major triad on the lowered sixth, `bii`
a minor one on the lowered second.

**Why the flat side, and only the flat side.** `bVI`/`bVII`/`bIII`/`bII` are the standard
notation for **modal mixture**, which is **75.9% of Bach's major-mode chromatic content**
in the measured prelude slice (`harmonic_grammar_campaign.md`; the design needing this
encoding is `planner_authority.md` §10). **A sharp prefix is deliberately NOT admitted**:
a raised root is tonicisation, and tonicisation is written with the slash form, which says
what a raised root actually means. One musical fact, one encoding (A007).

**Why the slash form is listed here at all.** It was already in use and undefined — the
`HarmonicSlot.numeral` field documents `"V/V" = secondary dominant` and
`device_schedule_texture.py` tests for that exact string — while this section admitted only
the seven plain numerals. The ruling closes an existing drift rather than opening new
ground: Tier 1 may not disagree with the code it governs.

**Spelling — the prefix is ASCII in code, a glyph only when engraved.** Write `bVI` in
source and in YAML; engrave it with the flat glyph built from its code point at the output
edge, never as a literal character in a Python file (**L026**, and §9 above: the internal
default is sharp, engraved output is enharmonic and context-decided, and a *lowered*
borrowing therefore engraves flat). A numeral is a **target**, not a spelling instruction:
the accidental a note finally carries is decided against its `local_key`.

## Cadences

| Value | Description |
|---|---|
| `authentic` / `PAC` | Dominant to tonic; complete |
| `half` / `HC` | Ends on dominant; incomplete |
| `deceptive` / `DC` | Dominant to submediant; surprise |
| `plagal` | Subdominant to tonic |
| `phrygian` | Stepwise descent to dominant (minor) |
| `IAC` | Imperfect authentic cadence |

`CadenceSpec.cadence_type` uses the abbreviated forms: `PAC`, `HC`,
`IAC`, `DC`.

## Answer Intervals

The diatonic interval at which the answer enters relative to the
subject. Determines the key relationship within the exposition.

| Value | Description |
|---|---|
| `5` | Answer at the 5th (dominant). Standard fugal answer. Tonal/real distinction applies. Exposition visits two keys (I, V). |
| `8` | Answer at the octave. Same key throughout the exposition. No tonal mutation. |

Other intervals (4th, unison) are historically attested but not
currently supported. The field is an int, not an enum, to allow
future extension without schema changes.

## Answer Types

How the answer's degree sequence relates to the subject's.

| Value | Description |
|---|---|
| `tonal` | Subject transposed to the dominant, the head's structural dominants answered at the FOURTH and every other note at the fifth. |
| `real` | Subject transposed to the dominant at the fifth throughout, with no mutation. |
| `octave` | The answer line IS the subject's own line. Not derivable; see below. |

`answer_type` is DERIVED from the subject's own notes, by
`counterpoint.answer.derive_answer_type` and nowhere else:
`tonal` when the subject's HEAD holds a **structural dominant** — a
degree 5 that opens the subject or is reached by a leap, never one
merely passed through — and `real` otherwise. It is a property of the
notes, so it is never a caller's choice and never read from a brief or
a genre. `octave` is not derivable and the deriver never returns it: it
is set by construction on the two paths whose answer line is the
subject's own, the SOLO/canon rung and the invertibility probe.

**`answer_type` and `answer_interval` are two different decisions and
neither determines the other.** `answer_interval` is a GENRE
declaration, made before any subject exists, and its one effect is how
many key AREAS the exposition occupies (`[tonic, tonic]` at 8,
`[tonic, dominant]` at 5). `answer_type` is a property of one
subject's notes. They are two grains, and the precedence between them
is ruled in `planner.harmonic_planner`: an entry is a tonally-stable
object, keyed by its own `local_key` for its whole span, and the
journey's modulation waits for the following span boundary. So a genre
declaring `answer_interval: 8` — `invention` and `sinfonia` both do —
still draws subjects whose `answer_type` is `real` or `tonal`, and its
answer entry is still keyed to the dominant for its own two bars.
That is one exposition described at two grains, not a contradiction.

> **Corrected 2026-09-22.** This section previously stated "When
> `answer_interval` is 8, `answer_type` is always `octave`" and named a
> function `detect_answer_type` as the deriver. Neither was ever true:
> no such function exists anywhere in `src/`, and `derive_answer_type`
> cannot return `octave`, so every invention and sinfonia composed
> since the genres declared `answer_interval: 8` violated the stated
> invariant. The invariant was the error, not the code.

## Exordium Recipes

Named YAML files in `data/exordia/`. The genre YAML references
one by name; the brief can override.

| Value | Description | Status |
|---|---|---|
| `standard_exposition` | Subject solo → answer + CS | [live] |
| `stretto_exposition` | Subject solo → answer enters at stretto_offset + CS | [live] |
| `inverted_answer` | Subject solo → inverted subject + CS | [live] |
| `three_part_exposition` | Subject (v0) → answer (v1) + CS → subject (v2) under CS + CS2; the sinfonia's, 3 voices | [live] |
| `four_part_exposition` | Subject (v0) → answer (v1) + CS → subject (v2) + CS, CS2 → answer (v3) + CS, CS2, the free part filled by the weave; 4 voices | [live] |
| `double_subject` | Subject + CS simultaneously → answer + CS | [planned] |
| `canon_opening` | Subject → exact copy at short delay | [planned] |

## Exordium Materials

Material assigned to a voice event in an exordium recipe.

| Value | Source in GeneratedSubjectPair |
|---|---|
| `subject` | subject_degrees, subject_durations, subject_pitch_levels |
| `answer` | answer_degrees, answer_durations (pitch_levels computed) |
| `counter_subject` | cs1_degrees, cs1_durations, cs1_pitch_levels |
| `subject_inverted` | subject_degrees inverted, subject_durations |
| `silent` | no events emitted |
| `free` | deferred: free counterpoint for 3+ voice seams |

## Exordium Symbolic Onsets

Onset timing for a voice event in an exordium recipe.

| Value | Resolves to |
|---|---|
| `"0"` | `Fraction(0)` |
| `subject_end` | sum of subject_durations |
| `answer_end` | subject_end + sum of answer_durations |
| `stretto_offset` | `pair.stretto_offset` (assert not None) |
| `half_subject` | subject_end / 2 |
| A fraction string e.g. `"1/2"` | `Fraction(string)` |

## Textures

| Value | Description |
|---|---|
| `polyphonic` | Independent melodic voices |
| `homophonic` | Voices moving together rhythmically |

## Texture Presets

**Not the §Textures above**, which names a texture TYPE. A texture preset is a FILE,
`data/grammars/device_schedule/textures/<name>.yaml` (grammar.md §
*data/grammars/device_schedule/textures/\*.yaml*), named by a
spun-path genre's `texture:` key (`prelude_voices.md` S4.3). The closed sets below are
`src/common/constants_texture.py`; `common.domain_texture_preset.TextureClock` / `TexturePreset` refuse
any other value.

| Value | Form | `contract` | `clock.law` | `voice_count` | Genre | Status |
|---|---|---|---|---|---|---|
| `runner_companions_2v` | device_schedule | `swap_dialogue` | `period_pair` | 2 | `prelude` | [live] |
| `leaping_bass_2v` | device_schedule | `fixed_leaping_bass` | `period_pair` | 2 | `praeludium` | [deleted] with the praeludium, 2026-11-25 |
| `arch_2v` | prelude_arch | `swap_dialogue` | `even_split` | 2 | `prelude_arch` | [live] |

A preset's `contract` is a BUILT two-voice contract (`CONTRACTS_BUILT`,
`common/constants_two_voice_contract.py`): `swap_dialogue`, the only one.
`interlocked_bass_engine` is in the alphabet and refused (built and retired by ear 2026-09-16).
`fixed_leaping_bass` was built and deleted with the praeludium (2026-11-25); the corpus classifier
(`analysis/form/break_contract.py`) keeps the name as a label for Bach pieces.
What a contract decides (`device_schedule/device_schedule_contract.py`, its one home): the spin texture
(`spin_family`), the carrier swap (`swap_period`), and whether the break plan's migration run may hand the
figure to another part (`admits_migration`). `swap_dialogue` swaps and admits the migration. A D.solo
drawn onto the foundation is not a migration: it still seats the figure there, alone.

A preset's optional `co_run_causes` (A3b) lists the owner causes whose turn runs TWO parts at once
(`CO_RUN_CAUSES`: `swell`): `runner_companions_2v` lists `[swell]` -- a realised swell panel holds its owner and its
principal becomes the co-runner (stage A3b, recorded in `workflow/completed/`) -- and `arch_2v` lists none, so its swells
keep the legacy placement, unrealised.

### Tenure Laws

`clock.law`: how the body's bars are dealt to OWNERS (the register carrying the running figure).
Each Form runs a SET of them (`CompositionModel.tenure_laws`); its preset's clock chooses one, which the Form
asserts it runs (`planner.texture_preset_load.assert_tenure_law`) and dispatches on (`planner.spun_owner_plan`).

| Value | Form | Rule | Status |
|---|---|---|---|
| `period_pair` | device_schedule | One per-piece swap period P, drawn by inverse CDF (`planner.device_schedule_owner.plan_owner_schedule`); each trade block alternates the preset rotation's two parts from its first, the second part's turn ranked by the coprime key, then the busy ratio, and P halves at `swap_halves_at` | [live] |
| `even_split` | prelude_arch | The SPIN cut into max(2, round(bars / turn)) near-equal turns, the later turns taking the remainder, cycling the preset rotation's parts from its first (`device_schedule_owner.even_split`). Draws nothing | [live] |
| `rotation` | -- | KB3.2's rotation of a spun keyboard trio's lead (`planner.spun_rotation_owner`), deleted 2026-10-07 with KB3's dark code (KB3 WONTFIX 2026-10-06; survey_2026-10-07_constraints S4). The imitative Forms' `rotation` LEAD STRATEGY (`planner.rotation_law`) is a different, live table | [deleted] |
| `drawn_tenure` | -- | Superseded by `rotation` (KB3.2): the parts core rotates the lead by the formation's tenure, never over register ranks | [superseded] |

### Population References

`clock.population.reference`: the HOME a law reads its population from. At N=2 every value already
has one, so the preset names it and restates no number (RQ2, ruled 2026-09-23; L017). Each law reads
exactly one (`LAW_POPULATION_REFERENCE`); any other pairing is refused. S2's N=3 presets state measured
`rows:` instead, held to `HULL_MIN_POPULATION` (16) unless a `floor_exception` ruling is stamped.

| Value | Read by | Home | Status |
|---|---|---|---|
| `device_vocabulary` | `period_pair` | `base_recipes.yaml` D.trade `swap_period_bars` (P, a one-point population) and `swap_halves_at`, with the busy ratio and coprime key of `common/constants_two_voice_texture.py` | [live] |
| `phase_bank` | `even_split` | `common/constants_phase_bank_arch.py` `SPIN_SWAP_BARS` (the turn length, operator ear 2026-08-19) | [live] |

### Device-Table References

`devices`: where one principal figure family per device lives (`DEVICE_TABLE_REFERENCES`).

| Value | Home | Status |
|---|---|---|
| `base_recipes` | Each recipe's own `figure_family` (`base_recipes.yaml`), under the contract (`device_schedule_contract.spin_family`) | [live] |
| `phase_bank` | The phase bank's authored families: `spun_dialogue` on HEAD and SPIN, `pedal` on GATHER and PEDAL (`composition_model/prelude_arch.py`) | [live] |

### Holder References

`holders`: where the pedal holder's per-bar weights live (`HOLDER_REFERENCES`).

| Value | Home | Status |
|---|---|---|
| `realize_companion_draw` | The drone / walk pick of `realizer/realize_companion_draw.py` | [live] |

### Owner Selectors

`owners`: WHO leads, by selector over the formation's data, never a part name (`OWNER_SELECTORS`,
`nvoice_parts.md` §4.1; resolved by `planner.owner_clock.owner_parts`).

| Value | The part it names | Status |
|---|---|---|
| `first_in_order` | The first part of the formation's part order (`upper` at a keyboard) | [live] |
| `foundation` | The formation's one foundation part: its LAST part, and the last of its body's order (the loader refuses otherwise, K6) | [live] |

`owners.rotation` is the ordered list a tenure law alternates (distinct, two or more); `pedal`,
`develop`, `spin` and `migration` name the part each of those devices seats.

### Pre-Cadence Gather

`pre_cadence_gather`: whether the texture closes on the held-foundation gather (`PRE_CADENCE_GATHERS`,
read by `composition_model.device_schedule_gather`).

| Value | Meaning | Status |
|---|---|---|
| `held_foundation` | A D.pedal gather before the close, drawn per piece at its rate | [live] |
| `none` | No pre-cadence gather | [live] |

### Figure Entry

The preset key `figure_entry` (values `rotation`, `voice_led`) was deleted with the praeludium (2026-11-25)
and a preset that states it is refused. Every window's row is now its rotation's one member (the third for an
upper figure, the root on the foundation); the carry (`figure_carry`, below) chooses each window's member and
each bar's shift, recorded on the window's `RunnerPlan` (`docs/Tier3_Design/figure_memory.md` S3.0, S3.5, S6).

### Figure Carry

`figure_carry`: how fill 1 carries the runner's statements from bar to bar (`FIGURE_CARRIES`, stage M1c,
`docs/Tier3_Design/figure_memory.md` S3.0-S3.3). Required, no default (L031); read by `planner.spun_runner_carry`,
which chooses every statement of the piece before any window is built.

| Value | Meaning | Named by | Status |
|---|---|---|---|
| `line` | LINE: the cell literal; each window's opening member, each bar's octave and each later statement's rung chosen over every statement seam of the part (`planner.spun_runner_line_nodes.plan_line`) | `runner_companions_2v` | [live] (M1c, 2026-10-02) |
| `rotation` | No carry: every window keeps today's rotation at the trajectory's octave | `arch_2v` | [live] |

### Handoffs

`handoffs`: the hand-off MARKS a spun preset's plan may stamp on an owner turn, and their policy PER MARK
(`figure_memory.md` S5; `nvoice_parts.md` §4.3; the parts core's M1; KB3.3). Required, no default (L031); parsed by
`planner.texture_preset_handoffs`; the echo stamp runs after fill 1 (`planner.echo_stamp.stamp_echo`, called by
each spun Form). (KB3.3's yield seating, `planner.texture_yield`, was deleted 2026-10-07 with KB3's dark code.)

```yaml
handoffs:
  palette: [echo]        # distinct marks of HANDOFF_MARKS
  marks:
    modes: {echo: report}  # one per palette mark: `report` (no mark is realisable as `hard` since KB3's deletion)
    formations: [...]    # the pre-core formations the policy covers
    provenance: "..."    # why
```

The realisability table (the marks a spun plan can honour, and under which policy):

| Mark | Admitted under | Why |
|---|---|---|
| `echo` | `report` only | Stamped by CELL IDENTITY (the incoming turn's first full statement is the same drawn cell and durations as the outgoing turn's last), never forced; a `hard` policy cannot guarantee it |
| `entry` | refused | No spun producer plans the rest before an entry until T1's `PresenceRest` |
| `yield` | refused | The texture that seated it (KB3.3, `planner.texture_yield`) was deleted 2026-10-07 with KB3's dark code (KB3 WONTFIX 2026-10-06; survey_2026-10-07_constraints S4): no spun preset can honour it |

Both spun presets name `palette: [echo]`, `modes: {echo: report}`. The turn lines print the marks after the cause
(`texture_plan.turn_line`).

### Seat Targets

`seat_targets`: the Form's root-anchor SEAT-target file, `data/seat_targets/<name>.yaml` (grammar.md §
*data/seat_targets/\*.yaml*; `nvoice_parts.md` §3.3, the parts core's K4). A seat target is the concert MIDI a
part's chord root is seated nearest when the planner and the render choose its octave -- a different space from
the sounding-centre homes (register authority §4.1). The file keys each target by owner selector (§ *Owner
Selectors* above) and states the principal lift: the semitones a principal sits above its target when it is the
upper line over a runner below. `register.span_frame.seat_target` reads it part by part: for the figure register
trajectory (the runner's target, its home) and for `planner.texture_plan`, which stamps each seat's target on the
planned texture (`SeatRole.target`) that the register DP's walk home (the principal's) and the pedal render (both)
read; and for the periodic gait's part resolver, `gait.gait_parts`, which seats the melody (the formation's first
part) and the bass (its foundation) at theirs (K11). A part no selector names (an inner part) is refused until the
home windows derive its target (T1).

| Value | Targets | `principal_lift` | Named by | Status |
|---|---|---|---|---|
| `ear_approved_2v` | `first_in_order` 64, `foundation` 52 | 12 | both presets above; the chromatic probe's authored plan (`realizer.realize_authored`) | [live] (ear-approved; D018 debt at N=2) |
| `gait_2v` | `first_in_order` 67, `foundation` 52 | 0 | `gait.gait_parts.SEAT_TARGETS`, a module constant of the gait's part resolver, its one reader (the periodic Form has no texture preset) | [live] (ear-approved dance values; D018 debt at N=2) |

`gait_2v` is the dances' 67 / 52, moved at the parts core's K11 from the constants `GAIT_MELODY_TARGET_MIDI` /
`FIGURATION_LOWER_TARGET_MIDI` (deleted), every value unchanged. Its lift is 0 because the gait seats no principal
above a runner; keyed by selector, it resolves on any formation a dance is given. The constants' only other reader,
`register.melody_skeleton.build_frame`'s per-bar default, was replaced at K11 by an assert: a span carries a register
and a bass target for every bar.

Read today: `clock.law` (the resolver and each Form check it), `devices` (the resolver checks it against the
Form's device table, `brief_resolver_texture`), `owners` (the owner planner; the arch
reads `rotation` and `pedal` only), `pre_cadence_gather` (the device walk's gather; the arch never
reaches it), `handoffs` (the echo stamp's palette, both spun Forms) and `seat_targets` (both spun Forms' figure register trajectory and texture plan, K4). `clock.population`, `holders`, and the arch's unread owner and gather keys, are
validated and read by nothing yet: the N=2 laws read their homes directly (`two_voice_clock` the device
vocabulary, prelude_arch `SPIN_SWAP_BARS`), and the span texture plan (S1.0 C5) reads the device table.
The `.brief` records only the preset's name.

### Owner Causes

WHY a body bar has its owner: `OwnerTurn.cause` in the planned `OwnerSchedule`
(`common.domain_owner_schedule`), one cause per bar; a turn is a maximal run of one (owner, cause).
Closed set `OWNER_CAUSES` (`common/constants_texture.py`).

| Value | Cause | Status |
|---|---|---|
| `swap_turn` | A carrier-swap turn (`period_pair`) | [live] |
| `migration` | The break plan's migration run sinks the figure to the preset's `migration` part (the foundation), on a contract that admits one (`swap_dialogue`) | [live] |
| `solo` | A D.solo block, on the per-piece solo part (#0359) | [live] |
| `develop` | A develop rosalia, on the preset's `develop` part | [live] |
| `spin` | A plain state spin, one carrier for the whole device | [live] |
| `pedal` | A pedal device: the figure arpeggiates above the held degree | [live] |
| `phase` | A `prelude_arch` phase (`even_split`) | [live] |
| `entry` | The imitative and woven Forms' turn of the part stating the subject or answer at the latest entry (`planner.entry_rotation_turns`) | [live] |
| `episode` | An episode's sequence leader (`EpisodeSpec.lead_voice`), on the same Forms | [live] |
| `swell` | A realised swell panel: the owner held, its principal the co-runner (A3b; the one `CO_RUN_CAUSES` member) | [live] |

`gather` and `opening` are **not** causes: the arch's GATHER and HEAD are phases, and the device walk
has no opening device. A planner that needs a new cause adds it to `OWNER_CAUSES` with its producer.

## Section Labels

Single uppercase letter: `A` through `Z`. Invention uses A, B only.

---

## Voice Generation Concepts

> **Term deferral.** Per `axes.md` §5 (resolving finding 0188), `treatment` does
> **not** rename to `transform` — it **decomposes**: the material-altering part
> becomes the `follower-transform` axis (using the §7 `transform` primitive) and
> the voice-configuration part the other four counterpoint axes, so the named
> treatments below become **presets over the five counterpoint axes**. The
> `treatment` name, `TREATMENT_VOCABULARY`, and `data/treatments/treatments.yaml`
> are **retained as-is only because the A002 one-engine unification has not landed
> yet**; this block documents the values the code accepts *today*. See `axes.md`
> §5/§9. Note also that "Section Labels" (below) label `vocabulary.md`-Sections
> (rhetorical divisions, §1), not the code's atomic planning tile (see §17).

Three distinct concepts, previously conflated under "treatment":

### Passage Function

The compositional role of a passage within the form. Describes WHAT,
not HOW.

| Value | Description |
|---|---|
| `subject` | Initial statement of thematic material |
| `answer` | Imitative response (typically at 4th/5th) |
| `episode` | Free passage connecting entries |
| `development` | Material in new keys |
| `cadential` | Driving toward cadence |
| `return` | Subject returns in tonic |
| `coda` | Final closing passage |

These are the musical roles a passage plays; they are a term set, carried by no data
key. The imitative Form records a planned entry's role as `EntrySpec.cause`, from the
closed set `ENTRY_CAUSES` (`common/domain_development.py`: `exposition`, `arrival`,
`trade`, `pile`, `panel_start`, `panel_end`, `peroration`, `pair`, ...).

### Voice Expansion (Treatment)

Technical configuration for how each voice's notes are derived.
Defined in `data/treatments/treatments.yaml`.

**Arity scope [2-voice].** The `treatments.yaml` rows and their `soprano_*`/`bass_*`
grammar (`grammar.md` § *treatment_def*) are the **two-voice** pair-preset library;
at N voices the entry planner seats the treatment's lead and companion parts itself.
The N-voice treatment vocabulary is **R5.3 material** (gated on Gate R1b, after
R3.5's inner-voice measurement), and a voice's role stays carried by its behaviour,
never by a per-voice function-role label (a refuted mechanism, #0113).

The entry treatments are the closed set `TREATMENT_VOCABULARY`
(`common/domain_plan.py`); the entry planner
assigns one to each entry from the development plan and the exhibition ledger
(`planner/entry_planner_*`, `planner/exhibition_ledger.py`). The two pedal rows of
`treatments.yaml` configure the episode renderer's pedal, never an entry.

| Value | Description | Read by | Status |
|---|---|---|---|
| `statement` | Subject direct, CS in a supporting voice | entry planner and renderers | [live] |
| `stretto` | Compressed imitation: the follower enters before the lead finishes | entry planner and renderers | [live] |
| `inversion` | Subject melodically inverted, CS beneath | entry planner and renderers | [live] |
| `fragmentation` | Subject head sequenced (the one row whose `treatments.yaml` values are read) | entry planner and renderers | [live] |
| `mirror_stretto` | The lead states the subject, the follower its melodic inversion at a certified delay (`duetto_genre.md` Device C); no `treatments.yaml` row | entry planner, under a declared device schedule | [live] |
| `pedal_tonic` | Tonic pedal in the bass | episode renderer | [live] |
| `pedal_dominant` | Dominant pedal in the bass | episode renderer | [live] |

**Pruned 2026-09-15 (operator ruling):** the POC-era rows no code read -- `imitation`,
`augmentation`, `diminution`, `dialogue_invert`, `dialogue`, `head_sequence`,
`tail_development`, `schema`, `repose`, `hold`, `voice_exchange`, `imitation_cs`, the
`bass_*` rows, `melody_accompaniment`, `retrograde` and `sequence` -- left
`treatments.yaml` (its header records them); `parallel_sixths` and `parallel_tenths`
were planned and never built. To restore one, give it a consumer first.

### Function Map

The mapping from passage function to treatment is the entry planner's: an entry's
cause (`ENTRY_CAUSES`) and the exhibition ledger decide its treatment. The genre key
set is closed (`brief/brief_keys.py`), and the former `function_map:` and
`passage_sequence:` genre keys are outside it.

### Expansion Parameters

| Parameter | Values |
|---|---|
| `{voice}_source` | `subject`, `counter_subject`, `sustained`, `pedal`, `schema`, `accompaniment` |
| `{voice}_transform` | `none`, `invert`, `retrograde`, `augment`, `diminish`, `head`, `tail` |
| `{voice}_derivation` | `null`, `imitation` |
| `{voice}_delay` | Fraction (`0`, `1/4`, `1/2`, `1`) |
| `{voice}_direct` | `true`, `false` |
| `pedal_type` | `tonic`, `dominant` |
| `swap_at` | Fraction |
| `interdictions` | list of disabled features |

These are the value sets of the counterpoint axes (`axes.md` §3). The live
`treatments.yaml` rows use a subset: sources `subject`, `counter_subject`, `pedal`;
transforms `none`, `invert`, `head`; and `pedal_type`, `interdictions`, `{voice}_delay`.

### Lead Voice

Which PART carries the lead. Voice indices follow §10: an index names a part of the
formation, never a pitch position (the parts ruling, 2026-09-28).

| Value | Meaning |
|---|---|
| `v` (`0 <= v < N`) | Part `v` leads — whichever part it is, wherever it sounds |
| `null` | No single lead — all parts equal |

The concrete field `EntrySpec.lead_voice` is a voice index in `0..N-1` (never
`null`, validated by `plan_invariants_checks`: `0 <= lead_voice < voice_count`);
`null` is the abstract `lead`-axis "equal" value (`axes.md` §6), used at the
axis / treatment level, not a field value. On a two-hand keyboard this reads
{`0` = the right hand leads, `1` = the left hand leads, `null` = both equal}.

---

## Surprises

Planned deviations from expectation: the departure families of law D022, named for
the planner and the trace. They are **[planned]** values: the D022 planner that draws
them is still to be built.

| Value | Description |
|---|---|
| `deceptive_cadence` | V resolves to vi instead of I (the `DC` cadence of §Cadences, heard as a surprise) |
| `evaded_cadence` | Cadence interrupted, phrase continues |
| `hemiola` | Metric grouping shift |
| `registral_displacement` | A leap or octave transfer to an unexpected register (pitch axis) |
| `sequence_break` | Sequential pattern breaks after 2 units |
| `subito_forte` | Sudden loud dynamic (intensity axis) — a performance-layer surprise |
| `subito_piano` | Sudden soft dynamic (intensity axis) — a performance-layer surprise |

`subito_forte` / `subito_piano` are **dynamic** surprises (suddenly loud / soft),
realised at the performance / humanisation layer — not register events. An
earlier revision misdescribed them as register, which collided with
`registral_displacement`; they now sit on different axes (intensity vs pitch), so
the overlap is gone. `deceptive_cadence` is the same event as the `DC` cadence
(§Cadences): an annotation labels it on the cadence channel as `DC` or on the
surprise channel as `deceptive_cadence`, never both.

## Key Characters

| Value | Keys | Description |
|---|---|---|
| `dark` | D, F, Bb | Serious, weighty |
| `bright` | C, G, A | Clear, direct |

No data file carries these values any more. The affect files' `key_character` field, which nothing
read, was removed 2026-09-16 when the affect key set was closed (#0397), and a file still setting it is
refused. The vocabulary stays as the Mattheson key-colour terms.

## Subject Archetypes

Used in `archetype_bias` in genre YAML. (The affect files' `archetype_bias_refinement`
list, which nothing read, was removed 2026-09-15, #0375.) `scalar` and `chromatic` here
are subject archetypes, unrelated to the retired idioms of the same name.

| Value | Description |
|---|---|
| `scalar` | Stepwise motion |
| `triadic` | Arpeggio-based |
| `chromatic` | Chromatic passing motion |
| `compound` | Mixed leaps and steps |
| `sequence` | Sequential patterns |

## Rhythmic Archetypes

| Value | Description |
|---|---|
| `running` | Continuous eighth notes |
| `dotted` | Long-short pairs |
| `suspensive` | Sustained, tied notes |
| `mixed` | No dominant pattern |

## Contours

| Value | Description |
|---|---|
| `arch` | Rise then fall |
| `ascending` | Generally upward |
| `descending` | Generally downward |
| `mixed` | No dominant direction |

## Chromaticism Levels

| Value | Description |
|---|---|
| `none` | Strictly diatonic |
| `chromatic_passing` | Chromatic passing tones |
| `augmented_sixth` | Augmented sixth chords |

The contour and chromaticism values are term sets for the contour axis and for
analysis. The affect keys that once carried them (`contour`,
`interval_vocabulary.chromaticism`) were removed 2026-09-21 (#0440), since no generator
read them; an affect file stating either is refused (grammar.md § *affects*).

## Stretto Expectations

The closed set is `VALID_STRETTO` (`common/constants_figuration.py`).

| Value | Description |
|---|---|
| `none` | Stretto not used |
| `optional` | Stretto permitted |
| `required` | Stretto mandatory |

## Scope

| Value | Description |
|---|---|
| `short` | Brief piece |
| `medium` | Standard length |
| `extended` | Longer piece |

## Codetta

**Retired 2026-09-15 (operator ruling, #0375).** The `codetta` genre knob (`none` /
`optional` / `required`) was validated by the imitative Form and read by nothing after
128812bf; a genre file or brief that sets it is refused at load
(`brief_resolver_genre._RETIRED_KNOBS`). A subject's own codetta zone is
`SubjectZones.codetta_end`, which is unaffected.

## Harmonic Rhythm

| Value | Description |
|---|---|
| `bar` | One chord per bar |
| `half_bar` | Two chords per bar: the device-schedule body splits a plain bar at its half onto a drawn second chord, a bar falling a fifth into the next holds one; the second chord never repeats the previous bar's, and at a key seam it is a pivot (a triad of both keys) or the bar holds (prelude break plan B3 and its refit). Narrowed to `bar` on a metre whose bar has no half beat (3/4, 3/8, 9/8) |
| `beat` | One chord per beat |

---

## Numeric Types

| Type | Values | Description |
|---|---|---|
| `POS_INT` | 1, 2, 3, … | Positive integer |
| `NAT` | 0, 1, 2, … | Non-negative integer |
| `FLOAT` | 0.0–1.0 | Proportions |
| `FRACTION` | positive rational | Note values |
| `BOOL` | true, false | |
| `INT` | any integer | Signed |

---

*This document is normative. All implementation must trace to these
definitions.*
