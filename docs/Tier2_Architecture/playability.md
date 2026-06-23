# Playability

*The instrument model: how a concrete instrument's physical limits are
declared as data and enforced against a composed piece. Genre-agnostic.
Last updated: 2026-06-23.*

*Schema source of truth for `data/instruments/*.yaml`. Every instrument
file's header comment points here.*

---

## 1. Purpose

A **voice** is abstract — a melodic line with a register target and a
textural role. An **instrument** is concrete — it has a playable range,
a polyphonic or monophonic capability, and physical reach limits set by
how a human body and a hand interact with the thing. The mapping from
voices to instruments is the **scoring** (design.md §9).

This document defines the data schema that declares those physical
limits, the reach model behind each instrument family, and — kept
deliberately honest — exactly which parts of the schema the current
code enforces versus which parts are declared intent awaiting a
consumer. Read §7 before assuming a field does anything.

The schema obeys **A003** (rules are data, not code): an instrument is
added by writing a YAML file, never by editing a generator. It obeys
**A006** (ports/adapters): the musical logic works in concert pitch and
asks the instrument model whether a pitch is reachable; it never hard-codes
an instrument assumption (design.md §9).

---

## 2. Where the schema lives

```
data/instruments/<name>.yaml      one file per instrument
src/common/domain.py              the Instrument / InstrumentProfile model
src/driver.py                     loads the scoring (currently harpsichord-only)
src/exordium/exordium_writer.py   reads the tessitura ceiling
src/checker/piece_checker.py      enforces the range fault
```

Current inventory:

| File | `name` | actuators | reach method | range (effortless compass) | poly |
|---|---|---|---|---|---|
| `harpsichord.yaml` | `harpsichord` | `right_hand`, `left_hand` | `span` | 53–89 / 29–65 | 3 |
| `piano.yaml` | `keyboard` ⚠ | `right_hand`, `left_hand` | `span` | 48–96 / 36–72 | 3 |
| `organ.yaml` | `organ` | `right_hand`, `left_hand` | `span` | 53–84 / 36–67 | 3 |
| `flute_concert.yaml` | `flute_concert` | `breath` | `monophonic` | 62–83 | 1 |
| `recorder_soprano.yaml` | `recorder_soprano` | `breath` | `monophonic` | 72–95 | 1 |
| `recorder_alto.yaml` | `recorder_alto` | `breath` | `monophonic` | 65–88 | 1 |
| `recorder_tenor.yaml` | `recorder_tenor` | `breath` | `monophonic` | 60–83 | 1 |
| `recorder_bass.yaml` | `recorder_bass` | `breath` | `monophonic` | 53–76 | 1 |
| `oboe.yaml` | `oboe` | `breath` | `monophonic` | 60–84 | 1 |
| `bassoon.yaml` | `bassoon` | `breath` | `monophonic` | 34–69 | 1 |
| `violin.yaml` | `violin` | `bow` | `strings` | 55–84 | 2 |
| `viol_bass.yaml` | `viol_bass` | `bow` | `strings` | 38–72 | 3 |
| `cello.yaml` | `cello` | `bow` | `strings` | 36–74 | 2 |

⚠ `piano.yaml` declares `name: keyboard`, not `piano` — a known
inconsistency (§9). All pitches are concert-pitch MIDI integers
(middle C = C4 = 60).

---

## 3. The three-level model

```
instrument            the named whole (violin, harpsichord)
  └─ actuator         a physical effector that produces sound
       └─ reach       how that effector reaches pitches
```

An **actuator** is the part of the player–instrument system that
actually makes a note: a hand on a keyboard, the breath through a wind
bore, the bow across strings. The distinction matters because a single
instrument can have several independent actuators with disjoint ranges
— a keyboard's two hands — and because the polyphony and reach limits
are properties of the actuator, not of the instrument as a whole.

A keyboard has two actuators (`right_hand`, `left_hand`) with separate,
conventionally non-overlapping ranges. A wind instrument has one
actuator (`breath`). A bowed string instrument has one actuator (`bow`)
whose reach is mediated by the string set.

---

## 4. Schema reference

### 4.1 Top level

```yaml
name: <string>            # the instrument identifier; should equal the filename stem
actuators:                # one or more actuators (list)
  - <actuator>
```

`name` is the identity used by a scoring to request the instrument.
It **should** match the filename stem (`violin.yaml` → `violin`); §9
notes the one file that currently breaks this.

### 4.2 Actuator

```yaml
- name: <string>          # right_hand | left_hand | breath | bow | ...
  range: [low, high]      # inclusive sounding-pitch MIDI bounds; low < high
  max_simultaneous: <int> # pitches this actuator can sound at once; 1 = monophonic
  max_leap: <int>         # hard ceiling on a melodic leap (semitones)
  tessitura_high: <int>   # optional planning ceiling (see §5)
  tessitura_low: <int>    # optional planning floor (see §5)
  reach:                  # the reach model (see §4.3)
    <reach>
```

`range` is the **effortless compass** — the band a competent player
commands without strain, authored as the comfortable range rather than
the instrument's theoretical extreme. It is the enforced limit: a note
outside it is a fault (§8). `tessitura_*` is an optional finer planning
band, used only where a soft hint distinct from the range is genuinely
needed (currently the keyboard hand-split, §5); most instruments carry
the single `range` band and no tessitura.

`max_simultaneous` declares chordal capacity: `1` for a wind or any
truly monophonic line, `2` for the violin's double stops, `3` for a
keyboard hand or the flat-bridged viol.

### 4.3 Reach — three methods

The `reach` block selects one of three models by its `method` key. The
method captures *how the actuator gets from one pitch to another*, which
is what makes a passage idiomatic or awkward.

#### `monophonic`

```yaml
reach:
  method: monophonic
```

One pitch at a time, every pitch in `range` directly available, no
geometry. Winds. Carries no further fields; `max_simultaneous` is `1`
by definition.

#### `span`

```yaml
reach:
  method: span
  span: <int>             # max interval (semitones) under one hand without shifting
```

A keyboard hand. Any subset of up to `max_simultaneous` pitches whose
outer interval is `≤ span` can sound together. `span: 10` is a tenth
(period keyboard technique); `span: 12` an octave-and-a-fourth (the
looser `piano.yaml`). There is no shifting cost — the hand moves freely
across the actuator's `range`.

#### `strings`

```yaml
reach:
  method: strings
  strings:                # open-string pitch map; one entry per string
    <string_name>: <midi>
  max_position: <int>     # how far up a string the hand shifts (semitones above open)
  finger_reach: [<int>…]  # semitone offsets a hand position covers from its base
  combinable: [[a, b], …] # string pairs the bow can sound together (double/multi stops)
  max_gap: <int>          # max string-index gap allowed in a combination
```

A bowed (or plucked) string set. A stopped pitch is `open_string +
position_shift + finger_offset`, where `position_shift ≤ max_position`
and `finger_offset ∈ finger_reach`. Chords come from `combinable`: only
the listed string pairs sound together cleanly, and `max_gap` bounds how
far apart combined strings may sit (1 = adjacent strings only).

`finger_reach` encodes the instrument's stopping geometry. The violin
is unfretted, so its hand frames a diatonic shape: `[0, 2, 3, 5]`
(open, whole-step, minor-third, perfect-fourth). The viol is fretted —
gut frets a semitone apart — so four fingers cover four consecutive
frets: `[0, 1, 2, 3, 4]`. This single field is most of what separates
a viol from a violin in the model.

String names are the map keys, so they must be unique within an
instrument. The violin uses bare letters (`G D A E`) because its open
strings are distinct letters. The viol has two D strings (D2 and D4),
so it uses scientific names (`D2 G2 C3 E3 A3 D4`) to avoid a key
collision.

---

## 5. Range, and the optional tessitura (#0018, v1_5 OD-C)

`range` is the one band an instrument normally carries: the **effortless
compass**, what a competent player commands without strain. We do not
author the theoretical extreme and then walk it back — the range *is*
the comfortable band, and the checker enforces it directly (§8). For a
bowed instrument the bottom is the lowest open string (effortless); the
top is trimmed to where the instrument stops being comfortable. This
keeps every voice in the register where its patch sounds right, which is
the whole of the playability guarantee for monophonic scoring.

`tessitura_high` / `tessitura_low` are an **optional** second band, used
only where a soft planning hint must differ from the enforced range. The
sole current case is the keyboard, whose full compass is effortless but
whose register *budget* is narrower (#0018): the planner caps arcs and
apex pitches inside the tessitura (soft, **L003** hints) while the range
fault stays bound to the full compass. A wind or string instrument needs
no tessitura — its range already is the idiomatic band.

`tessitura_high` must satisfy `sounding_low < tessitura_high ≤
sounding_high`; `tessitura_low` must satisfy `sounding_low ≤
tessitura_low < planning_high()`. Both are asserted in
`Instrument.__post_init__` (`domain.py`). The harpsichord declares both
(right hand `tessitura_high: 84` = C6 per OD-4; left hand
`tessitura_low: 41` = F2 per OD-C); the exordium reads the right hand's
ceiling as the single source of truth for its register budget
(**L017**).

---

## 6. From YAML to the domain model

`src/common/domain.py` defines the concrete instrument:

```python
@dataclass(frozen=True)
class Instrument:
    name:          str
    sounding_low:  int   # concert-pitch MIDI
    sounding_high: int
    written_low:   int   # equals sounding for non-transposing instruments
    written_high:  int
    transposition: int   # written = sounding + transposition; 0 for non-transposing
    monophonic:    bool
    tessitura_high: int | None = None
    tessitura_low:  int | None = None
```

`planning_high()` / `planning_low()` return the tessitura when present,
else the sounding bound — these are what register planning reads.

The **transposition** machinery exists in the model but no instrument
file exercises it yet: the loader (`driver.harpsichord_scoring`) sets
`written = sounding` and `transposition = 0`. A transposing instrument
(e.g. an A or D baroque trumpet, a transposing recorder convention)
will need the loader extended to carry written ranges and the
transposition interval from the YAML — see §9. The musical logic works
entirely in concert pitch; transposition is applied only at MIDI output
time (design.md §9).

A `Scoring` (`domain.py`) maps voice index → `Instrument` plus a
register preference (`high` / `mid` / `low`). `driver.harpsichord_scoring`
builds the only one wired today: voice 0 → right hand (high), voice 1 →
left hand (low).

---

## 7. Implementation status — what is enforced

This is the part to read before trusting a field. The schema is richer
than the current engine consumes; the surplus is declared intent, not
behaviour.

### Consumed by live code

| Field | Read by | Effect |
|---|---|---|
| `actuators[].name` | `driver`, `exordium_writer` | locate `right_hand` / `left_hand` |
| `actuators[].range` | `driver` → `Instrument.sounding_*` | per-voice compass clamp (§8) |
| `actuators[].tessitura_high` | `driver`, `exordium_writer` | register ceiling, exordium budget |
| `actuators[].tessitura_low` | `driver` | register floor |

The driver loads **two scoring paths** (v1.7 Forces, A003): the default
`harpsichord_scoring()` (the duet — one body, both hands) when a genre
names no `forces:`, and `scoring_from_forces()` (one monophonic
instrument per voice) when it does. So the recorders are live data for a
consort genre (`sinfonia`), and the range of each scored instrument is
enforced per voice (§8, #0074). `violin.yaml`, `flute_concert.yaml`,
`piano.yaml`, `cello.yaml`, the oboe/bassoon, and `viol_bass.yaml` remain
a documented library no genre scores yet — their `range` would be live
the moment a `forces:` named them; everything past `range` (reach,
polyphony) is still inert (below).

### Consumed by the playability seam (v1.7 Phase 2b, #0075)

`src/forces/playability.py` is the consumer for the reach/polyphony
fields that the vertical veto needs:

| Field | Read by | Effect |
|---|---|---|
| `actuators[].reach.method` | `playability` | dispatch span / monophonic / strings |
| `actuators[].reach.span` | `playability.ActuatorReach.can_hold` | keyboard hand-span veto |
| `actuators[].max_simultaneous` | `playability.body_can_hold` | polyphony cap per actuator |
| the whole file (shape) | `playability.validate_instrument_data` | falsifiable schema validator |

The veto is inert in the live engine (one monophonic line per voice, no
chords today); it is the seam Phase 3c wires through the chordal solve.

### Declared but inert (no consumer in `src/`)

- The string-reach **geometry** — `strings` as a reach map, `max_position`,
  `finger_reach`, `combinable` (as a *reachability* relation), `max_gap`.
  The veto treats a `strings` actuator by `max_simultaneous` only; the
  fret geometry is recorded but unenforced (no chordal string texture
  exists). The schema validator does check its *shape* (the `strings` map
  and `combinable` pairs). The residual slice of #0075.
- `actuators[].max_leap` — never read. (The leap ceiling that *is*
  enforced lives on `InstrumentProfile.max_leap`, which is resolved from
  the brief/affect, not from these files — a separate path. The two
  share a name and must not be confused.) The residual slice of #0075.
- The `monophonic` flag on `Instrument` — the loader hard-codes it to
  `True` for the harpsichord hands; no YAML field feeds it.

### The single live check

`piece_checker._check_ranges` is the whole of playability enforcement.
The driver collapses the actuator ranges to one piece-wide band —
`[min(sounding_low), max(sounding_high)]` across all assigned
instruments — and applies it to **every** voice:

```python
inst_lo = min(i.sounding_low for i in scoring.assignments.values())
inst_hi = max(i.sounding_high for i in scoring.assignments.values())
voice_ranges = {v: (inst_lo, inst_hi) for v in scoring.assignments}
```

So even the per-hand range distinction is not enforced at the gate: a
right-hand line dipping into the left hand's territory is ordinary
keyboard writing, not a fault (**S001**: hand redistribution is
performance practice, out of scope). A note outside the union band
yields a `range` fault — an **error**-tier kind (`constants.py`,
`PIECE_ERROR_KINDS`), so it counts against the acceptance gate. The
fallback when no scoring supplies a band is `PIECE_DEFAULT_RANGE =
(29, 89)`.

### Consequence for new instruments

Adding an instrument file is purely additive and breaks nothing — no
test enumerates or schema-validates the directory. But until a consumer
exists, a new file contributes **only its `range`**, and only if a
scoring loads it (none does outside the harpsichord). The fields that
distinguish instrument families — reach geometry, chordal capacity —
are recorded for the future, not active today. State this plainly when
adding one; do not imply a viol plays differently from a violin in the
current engine, because it does not.

---

## 8. The range fault

```
kind:     "range"
severity: "error"
detail:   "pitch <n> outside [<low>, <high>]"
```

Emitted per offending note by `_check_ranges`. It is the only fault in
`PIECE_FAULT_KINDS` that derives from the instrument model; the others
(`parallel_perfect`, `spacing`, `voice_crossing`, …) are counterpoint
and texture rules independent of the instrument.

---

## 9. Authoring an instrument

1. **File and name.** Create `data/instruments/<name>.yaml`. Set `name`
   to the stem. Mirror an existing family naming where one exists
   (`recorder_bass` → `viol_bass`).
2. **Pick the reach method** by physical type: wind → `monophonic`;
   keyboard hand → `span`; bowed/plucked → `strings`.
3. **Range in concert-pitch MIDI = the effortless compass.** Author what
   a competent player commands without strain, not the theoretical
   extreme. `range[0]` is the lowest sounding pitch — for a bowed
   instrument the lowest open string, which is effortless; trim the top
   to where the instrument stops being comfortable. Do **not** add
   `tessitura_*` unless a planning band distinct from the range is
   genuinely needed (the keyboard hand-split, §5).
4. **Fill the reach block** even though it is inert (§7): it is the
   documented intent and the reference for when the consumer is built.
   For `strings`, ensure the open-string map keys are unique (use
   scientific names if letters collide) and list only the string pairs
   the bridge actually lets the bow sound together.
5. **A worked example — the bass viol.** `viol_bass.yaml` models the
   6-string *basse de viole* (viola da gamba), lute/viol tuning
   `D2 G2 C3 E3 A3 D4`. It differs from the violin in exactly the ways
   the model can express: a 6-string set tuned in fourths-around-a-third
   rather than 4 strings in fifths; a chromatic `finger_reach`
   (`[0,1,2,3,4]`, fretted) rather than the violin's diatonic
   `[0,2,3,5]`; `max_simultaneous: 3` for the flat bridge's three-string
   chords rather than the violin's `2`. Every one of those distinctions
   is currently inert (§7) — recorded so the viol is *right* when reach
   enforcement lands, not so it sounds different today.

A validator that enforces this schema and rejects malformed files does
not yet exist (§10) — author with care; the data is unchecked.

---

## 10. Known gaps and inconsistencies

- **Reach and polyphony unenforced.** The entire `reach` block,
  `max_simultaneous`, and `actuators[].max_leap` have no consumer (§7).
  The scoring path that loads non-harpsichord instruments now exists
  (v1.7 Forces, `scoring_from_forces`), and the per-voice `range` clamp
  is live (#0074). What is still missing is a playability evaluator that,
  given a chord or a passage and an instrument, decides reachability from
  the reach model — #0075. Until then the model under-constrains: any
  pitch in a voice's compass is deemed playable regardless of chordal
  density or string geometry (no consort voice emits a chord today, so
  nothing fails on it yet).
- **Schema validator — landed (Phase 2b).** `forces.playability.
  validate_instrument_data` enumerates and validates `data/instruments/`
  in `tests/forces_playability_test.py`, rejecting a missing `range`, a
  `span` method with no span, a monophonic actuator claiming polyphony, a
  duplicate actuator name, and a `combinable` pair naming an unknown
  string. The library is now answerable for its own shape.
- **`piano.yaml` declares `name: keyboard`.** The stem and the declared
  name disagree. Resolve by renaming the file to `keyboard.yaml` or the
  field to `piano` once a consumer cares which is correct.
- **Transposition is modelled but unused.** `Instrument` carries
  `written_*` and `transposition`, but the loader hard-codes the
  non-transposing case (§6). Baroque transposing conventions (trumpet in
  D, recorder fingering pitch) will need the loader and schema extended.
- **`max_leap` is overloaded.** The actuator field and
  `InstrumentProfile.max_leap` share a name but come from different
  sources (instrument file vs brief/affect) and only the latter is
  enforced. A future reader of the actuator field must not assume the
  profile value already covers it.

These are tracked as findings where a concrete repro exists; this
section is the standing list so the gap between schema and engine is
never silent (CLAUDE.md: doc drift is a defect).

---

## 11. Laws touched

- **A003** — instruments are data (YAML), added without code changes.
- **A006** — the musical logic reaches the instrument through the model,
  in concert pitch; no instrument assumption is hard-coded in generators.
- **L003** — tessitura bounds are soft planning hints, not hard limits.
- **L017** — the harpsichord's `tessitura_high` is the single source of
  truth for the exordium register budget.
- **S001** — hand redistribution is performance practice, out of scope;
  the range gate uses the instrument union band, not per-hand bands.

---

*End of Playability document.*
