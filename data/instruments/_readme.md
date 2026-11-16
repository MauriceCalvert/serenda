# instruments

One **physical instrument definition** per file: `<instrument>.yaml` is the PLAYABILITY
model of a real instrument -- its sounding compass, how many notes each actuator can hold,
how it stops strings or breathes. This is the COMPOSE-side data: it
constrains what the planner may write and clamps every voice into a player it can actually
sound. It is not the render sound (that is `data/humanisation/mix/`) and not the performance
feel (that is `data/humanisation/instruments/` -- same stems, different folder).

Two consumers read this folder, and each reads a different subset:

- `src/playability/playability_schema_loader.py` (`load_instrument_reach` +
  `validate_instrument_data`, playability.md S9) builds the falsifiable `InstrumentReach`
  the harmonic veto and the body reach (`playability_body_reach.body_can_hold`) read. It reads and
  VALIDATES `name`, `label`, `gm_program`, `actuators`, and every actuator field below.
- `src/driver_capability.py` (`part_instrument`, the one builder of a part's `Instrument`, called by
  `driver_scoring.scoring_from_formation` once per part of a formation binding) reads `gm_program`
  and the actuator a consort row seats the part on -- its `range` / `tessitura_high` /
  `tessitura_low` -- to build the `Instrument` compass the subject generator's clamp and the scoring
  pass see. The breath fields flow through `_capability_fields` there. `src/mix/consort_actuators.py`
  reads the actuator names to refuse a consort row binding an actuator the file does not declare.
- `src/annotation/formation_line.py` (`formation_line_of_binding`) reads `label` for Bob's FORMATION line,
  which the driver writes beside every composed `.note` as `<stem>.formation` and
  `tools/print_formation_line.py` prints for a `.brief`.

Every reader -- the reach loader, `driver_capability`, the consort actuator check,
`brief_resolver_instrument`'s keyboard test, `exordium_octave`'s register ceiling and the FORMATION line -- reads the file
through `playability_schema_loader.load_instrument_data`, which validates it first.

A keyboard names two actuators (`right_hand` + `left_hand`) and its parts are ONE body, each
seated on a hand by its consort row (`actuator:`, `data/consorts/_readme.md`); a single-line
instrument (recorder, flute, string) names exactly one actuator and is one part's player. The library was authored unchecked (playability.md S10); the schema validator is
what makes each file answer for itself, so an unknown value fails at load with a message naming
the fix, not eleven phases later.

**The key set is closed at every level (#0380).** An undeclared key -- a misspelling, or a field
nothing reads -- is refused at load, naming the file, the key and the keys that level may carry: the
top level, each actuator, and each `reach` block, whose legal keys depend on its `method`
(`playability_schema_fields`: `TOP_LEVEL_KEYS`, `ACTUATOR_KEYS`, `REACH_KEYS`).

## Top-level keys

- `name` -- **required.** The file stem (`load_instrument_data` refuses any other); a non-empty
  string. (`InstrumentReach.name`.)
- `label` -- **required.** The instrument in words, as Bob's FORMATION line prints it (`flute` for
  `flute_concert`, `bass recorder` for `recorder_bass`; docs/Tier3_Design/nvoice_parts.md S8.3). A
  fallback to the stem is forbidden (L021).
- `gm_program` -- **required.** The General MIDI program number of a truthful rendered audition (the
  `.note` score is timbre-agnostic): recorder = 74, flute = 73. Read by `driver_capability`.
  Validated at load: an int (never a bool, string or float) in `[0, 127]`, the 0-based
  program_change value. There is no default: twelve files that had none were given `gm_program: 6`
  (the harpsichord's, the program they had always rendered with) verbatim when the fallback was
  deleted, each flagged there as DATA DEBT -- a true program is a separate, declared render change.
  `piano` has had its change (2026-11-16: program 0, Acoustic Grand Piano; it moves only the
  program_change byte of a piano `.mid`/`.human.mid`, never the REAPER FLAC, whose timbre is the
  consort's fx_source); eleven remain flagged.
- `actuators` -- **required.** A non-empty list; one entry per producer of sound (a keyboard
  hand, a wind player's breath, a bow). Duplicate actuator names throw.

## Per-actuator keys

Each entry in `actuators` is a mapping. Required unless marked optional.

### Identity and limits

- `name` -- **required.** Non-empty string, unique within the file. A keyboard names
  `right_hand` and `left_hand` (the names its consort rows seat parts on); a single-line instrument
  names one (e.g. `bow`, `breath`).
- `range` -- **required.** `[low, high]`, two ints, `low < high`: the sounding compass in
  concert MIDI. This is the HARD playability limit (`ActuatorReach.lo/.hi`) and the voice's
  compass frame in scoring.
- `max_simultaneous` -- **required.** Int `>= 1`: notes this one actuator can hold at once. `1`
  for a monophonic body (and the `monophonic` reach method requires exactly `1`); `2`-`3` for a
  bow / keyboard hand.

### Tessitura (optional planning band)

- `tessitura_high` -- optional int. A PLANNING ceiling below `range[1]`: lines VISIT keys above
  it but do not live there; planners budget register apexes against it (#0018). Read by
  `driver_scoring`; absent -> no upper tessitura (the compass is the whole range). Validated at
  load: `range[0] < tessitura_high <= range[1]`.
- `tessitura_low` -- optional int. The mirror PLANNING floor above `range[0]` (#v1_5): lines
  visit below it but the bass does not camp there. Absent -> no lower tessitura. Validated at load:
  `range[0] <= tessitura_low <` the planning ceiling (`tessitura_high`, else `range[1]`).

Both bounds are one rule, `common.domain_instrument.assert_tessitura_in_compass`: the validator
applies it when the file loads, and `Instrument` applies it again when a piece composes.

### Breath (a wind body only)

- `requires_rest` -- optional bool, default `false`. `true` marks a breathing body whose lungs
  cap the longest gapless span before a rest (`src/playability/breath.py`).
- `breath_unit` -- the longest continuous span before a breath, as a positive fraction STRING
  (`"2"`, `"3/2"`) in whole-note units. **Required iff `requires_rest` is true**, and
  **forbidden otherwise** (a `breath_unit` without `requires_rest`, or a breathing body without
  one, throws). Parsed as string arithmetic, never `Fraction()`, so a malformed value is rejected
  cleanly.

### Natural-brass pitch lock (optional)

- `harmonics_fundamental` -- optional positive int: the concert MIDI of the 1st partial of a
  VALVELESS natural brass. When present, the only playable pitches are that fundamental's
  harmonic-series partials within `range` (#0106, `harmonic_veto`); the validator asserts at
  least one partial falls in range. Absent for every chromatic instrument (the common case) ->
  no pitch lock.

### reach (**required** mapping -- how the actuator physically covers pitches)

- `reach.method` -- **required.** One of `span`, `monophonic`, `strings`. Selects which further
  fields are read.
- `span` method -- needs `reach.span`, a positive int (semitones): the widest interval the hand
  can stretch across held notes. Used by a keyboard hand.
- `monophonic` method -- no extra fields, but the actuator's `max_simultaneous` MUST be `1` (one
  note at a time). Used by winds.
- `strings` method -- the bowed-string stopping geometry (`StringGeometry`), all required:
  - `strings` -- non-empty map `{name: open-string MIDI pitch}` (e.g. `{G: 55, D: 62, A: 69, E: 76}`);
    every value an int. Ordered low->high internally.
  - `max_position` -- non-negative int: the semitone shift up a string (the highest position).
  - `finger_reach` -- non-empty list of non-negative int offsets that MUST include `0` (the
    open / base finger), e.g. `[0, 2, 3, 5]`.
  - `max_gap` -- int `>= 1`: the string-index gap two stopped notes may span.
  - `combinable` -- optional list of `[stringA, stringB]` pairs (default `[]`); each names two
    distinct strings present in `strings` -- the adjacent strings a multi-stop may bow together.
