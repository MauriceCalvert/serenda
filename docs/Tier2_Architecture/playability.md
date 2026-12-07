# Playability

An instrument describes what its actuators can play. A formation assigns the parts to players and a consort binds them to instruments. The planner and checker follow that binding, so the same note or grip can be playable in one scoring and out of reach in another.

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
data/instruments/<name>.yaml      one file per instrument (range, leap, breath)
src/common/domain_instrument.py   the Instrument / VoiceCapability model
src/driver_scoring.py             scores a formation binding (scoring_from_formation)
src/exordium/exordium_writer.py   reads the tessitura ceiling
src/checker/piece_checker.py      enforces the range fault
```

Current inventory — the Baroque collection, grouped by family:

| File | `name` | actuators | reach method | range (effortless compass) | poly |
|---|---|---|---|---|---|
| `harpsichord.yaml` | `harpsichord` | `right_hand`, `left_hand` | `span` | 53–89 / 29–65 | 3 |
| `piano.yaml` | `piano` | `right_hand`, `left_hand` | `span` | 48–96 / 36–72 | 3 |
| `organ.yaml` | `organ` | `right_hand`, `left_hand` | `span` | 53–96 / 36–67 | 3 |
| `organ_two_manual.yaml` | `organ_two_manual` | `manual_1`, `manual_2`, `pedalboard` | `span` / `span` / `monophonic` | 36–84 / 36–84 / 36–62 | 3 / 3 / 1 |
| `clavichord.yaml` | `clavichord` | `right_hand`, `left_hand` | `span` | 48–84 / 36–64 | 3 |
| `recorder_soprano.yaml` | `recorder_soprano` | `breath` | `monophonic` | 72–95 | 1 |
| `recorder_alto.yaml` | `recorder_alto` | `breath` | `monophonic` | 65–91 | 1 |
| `recorder_tenor.yaml` | `recorder_tenor` | `breath` | `monophonic` | 60–83 | 1 |
| `recorder_bass.yaml` | `recorder_bass` | `breath` | `monophonic` | 53–76 | 1 |
| `recorder_great_bass.yaml` | `recorder_great_bass` | `breath` | `monophonic` | 48–71 | 1 |
| `flute_concert.yaml` | `flute_concert` | `breath` | `monophonic` | 60–91 | 1 |
| `oboe.yaml` | `oboe` | `breath` | `monophonic` | 60–84 | 1 |
| `bassoon.yaml` | `bassoon` | `breath` | `monophonic` | 34–69 | 1 |
| `trumpet.yaml` | `trumpet` | `breath` | `monophonic` | 57–84 † | 1 |
| `horn_natural.yaml` | `horn_natural` | `breath` | `monophonic` | 50–77 † | 1 |
| `violin.yaml` | `violin` | `bow` | `strings` | 55–96 | 2 |
| `viola.yaml` | `viola` | `bow` | `strings` | 48–81 | 2 |
| `cello.yaml` | `cello` | `bow` | `strings` | 36–74 | 2 |
| `viol_treble.yaml` | `viol_treble` | `bow` | `strings` | 50–84 | 3 |
| `viol_tenor.yaml` | `viol_tenor` | `bow` | `strings` | 43–79 | 3 |
| `viol_bass.yaml` | `viol_bass` | `bow` | `strings` | 38–72 | 3 |
| `violone.yaml` | `violone` | `bow` | `strings` | 26–60 | 2 |
| `harp.yaml` | `harp` | `hands` | `span` | 31–91 | 8 |

† the natural (valveless) trumpet and horn sound only the
harmonic series of their fundamental, not a chromatic compass; this is now
modelled and enforced by `harmonics_fundamental` + `harmonic_veto` (§4.4,
finding #0106), so the `range` bounds which partials are reachable rather than
declaring a chromatic band. All pitches are concert-pitch MIDI integers
(middle C = C4 = 60).

A visual companion to this inventory — every range as a horizontal bar on a
MIDI axis, sorted high to low and coloured by family — is in
[`../Tier6_Reference/baroque_tessiture.md`](../Tier6_Reference/baroque_tessiture.md).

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
name: <string>            # the instrument identifier; must equal the filename stem
label: <string>           # the instrument's words in Bob's FORMATION line ("alto recorder")
gm_program: <int>         # the General MIDI program (0-based program_change) the .mid carries
actuators:                # one or more actuators (list)
  - <actuator>
```

`name` is the identity used by a scoring to request the instrument.
It **must** match the filename stem (`violin.yaml` → `violin`):
`load_instrument_data` refuses a mismatch. All four keys are required: an
absent `label` or `gm_program` is refused at load — there is no harpsichord
program fallback (nvoice_parts.md §9.3), and the MIDI writer requires a
program for every channel.

### 4.2 Actuator

```yaml
- name: <string>          # right_hand | left_hand | breath | bow | ...
  range: [low, high]      # inclusive sounding-pitch MIDI bounds; low < high
  max_simultaneous: <int> # pitches this actuator can sound at once; 1 = monophonic
  tessitura_high: <int>   # optional planning ceiling (see §5)
  tessitura_low: <int>    # optional planning floor (see §5)
  harmonics_fundamental: <int>  # optional; natural-brass harmonic lock (see §4.4)
  appoggiatura_min_attack_ms: <int>  # optional; calibrated minimum spacing for the short upper appoggiatura
  turn_min_attack_ms: <int>  # optional; calibrated minimum spacing for alternating-note turns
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
outer interval is `≤ span` semitones can sound together. `span: 12` is
the octave (the harpsichord since the operator's ruling of 2026-10-09,
and `piano.yaml`); `span: 10` a minor seventh (the organ and the
clavichord). There is no shifting cost — the hand moves freely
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

### 4.4 The natural-brass harmonic lock (#0106)

A valveless natural brass — the baroque trumpet (clarino) and horn (corno
da caccia) — has no chromatic compass: the lip can select only the **harmonic
series of the instrument's fundamental**. An in-`range` chromatic pitch off
that series is unplayable. The optional actuator field declares it:

```yaml
- name: breath
  range: [57, 84]
  max_simultaneous: 1
  harmonics_fundamental: 38   # concert MIDI of the 1st partial (D2 for a D trumpet)
  reach:
    method: monophonic
```

`harmonics_fundamental` is the concert-MIDI pitch of the fundamental. The
playable set is computed (`playability.playability_natural_brass.natural_harmonics`): partial *n*
sits `round(12·log₂ n)` semitones above the fundamental, and the set is the
partials that fall inside `range`. So `range` no longer declares a chromatic
band — it bounds *which partials* the instrument reaches. The set is gapped
low (wide-spaced partials) and dense high (crowded partials); a lower
fundamental (a longer tube) crowds it, which is why the horn is nearly
chromatic in its top octave where the trumpet is still gapped.

Consumers: `Instrument.playable_pitches()` hands the series to the
generators as the part's allowed pitch set (`VoiceCapability.playable_pitches`),
and the phrase-exchange Form composes inside it
(`composition_model/phrase_exchange_score.py`): the voluntary's natural trumpet
(`trumpet_organ` consort) is the live case, so the series is PREVENTED at source
(D008). `harmonic_veto(pitch, actuator)` is the per-note guard (the analogue of
the range fault), and `can_hold` rejects an off-series pitch so `body_can_hold`
enforces it too. The field is absent on every chromatic instrument (the common
case), where `playable_pitches()` is None, the lock does not apply and
`harmonic_veto` is vacuous.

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
`Instrument.__post_init__` (`domain_instrument.py`). The harpsichord declares both
(right hand `tessitura_high: 84` = C6 per OD-4; left hand
`tessitura_low: 41` = F2 per OD-C); the exordium reads the right hand's
ceiling as the single source of truth for its register budget
(**L017**).

---

## 6. From YAML to the domain model

`src/common/domain_instrument.py` defines the concrete instrument (`common.domain`
re-exports it):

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
    gm_program:    int   # required, from the instrument file
    stem:          str   # the instrument FILE stem (data/instruments/<stem>.yaml)
    body:          str   # the formation's BODY id ("keyboard", "player_1"): the performer (L004)
    planning_body: str = ""  # "<body>/<actuator>" for a `band: own` part on a multi-part body
    # ... plus the capability port (max_simultaneous, breath, open strings)
```

`planning_high()` / `planning_low()` return the tessitura when present,
else the sounding bound — these are what register planning reads. The
`body` is the performer, never the instrument stem: two voices with the
same body share one compass (a keyboard's hands); `planning_body` empty
means the voice plans in its body's union band.

The **transposition** machinery exists in the model but no instrument
file exercises it yet: the loader (`driver_capability.part_instrument`) sets
`written = sounding` and `transposition = 0`. A transposing instrument
(e.g. an A or D baroque trumpet, a transposing recorder convention)
will need the loader extended to carry written ranges and the
transposition interval from the YAML — see §9. The musical logic works
entirely in concert pitch; transposition is applied only at MIDI output
time (design.md §9).

A `Scoring` (`domain_scoring.py`) maps voice index → `Instrument` and carries the
formation it was scored from (the register preference, `high` / `mid` / `low`,
it once carried was deleted at the parts core's K12). One builder makes it:
`driver_scoring.scoring_from_formation` scores a FORMATION BINDING (the
formation plus one `PartBinding(part, instrument, actuators)` per part):
part i rides the instrument and actuator its row names, on the formation's
body. A genre with no consort composes on the default binding
(`data/formations/_defaults.yaml`: harpsichord, `keyboard_2`), which seats
voice 0 on the right hand (high) and voice 1, the foundation, on the left
hand (low).

---

## 7. Implementation status — what is enforced

This is the part to read before trusting a field. The schema is richer
than the current engine consumes; the surplus is declared intent, not
behaviour.

### Consumed by live code

| Field | Read by | Effect |
|---|---|---|
| `actuators[].name` | `driver`, `exordium_writer` | locate `right_hand` / `left_hand` |
| `actuators[].range` | `driver` → `Instrument.sounding_*` | per-voice compass clamp (§8, detect); and the prevent side — exordium / entry / episode / cadence seat each voice's octave inside this band via `Scoring.voice_planning_band()` (#0079) |
| `actuators[].tessitura_high` | `driver`, `exordium_writer` | register ceiling, exordium budget (per-voice band, #0079) |
| `actuators[].tessitura_low` | `driver` | register floor |

The driver scores through **one builder** (the parts core's K1, replacing
the v1.7 two-path split): `scoring_from_formation()` over the consort's
formation binding, or over the default binding (the harpsichord duet — one
body, both hands) when a genre names no consort. The `instrumentation:` key
is a retired knob since K12, refused even null. So a consort's per-voice ranges are live data
the moment a genre names the consort, and the range of each scored instrument
is then enforced per voice (§8, #0074). The genres score, through their consorts
(`data/consorts/`), the harpsichord, the organ and the two-manual organ, the violin
and cello, the recorders with the bass viol, the concert flute, the bassoon and the
natural trumpet (the voluntary's `trumpet_organ`). `harp`, `oboe`, `violone`, `piano`,
`clavichord` and the great bass recorder sit in consorts a brief may name; the
`viola`, the treble and tenor viols and `horn_natural` are a library no consort binds
yet. Each one's `range` is live the moment a consort carrying it is named. The natural
trumpet and horn carry their harmonic-series pitch lock as data
(`harmonics_fundamental`, §4.4, #0106), read as the part's allowed pitch set.

### Consumed by the playability seam (v1.7 Phase 2b, #0075)

`src/playability/` is the consumer for the reach/polyphony
fields a body's reach check needs. `playability.playability` is its facade: it
re-exports every name below from the sibling modules that implement them
(`playability_reach_model`, `playability_body_reach`,
`playability_string_geometry`, `playability_natural_brass`,
`playability_schema_loader`, with the field checks in `playability_schema_fields`):

| Field | Read by | Effect |
|---|---|---|
| `actuators[].reach.method` | `playability` | dispatch span / monophonic / strings |
| `actuators[].reach.span` | `playability.ActuatorReach.can_hold` | keyboard hand-span veto |
| `actuators[].max_simultaneous` | `playability.body_can_hold` | polyphony cap per actuator |
| `actuators[].reach.strings` | `playability.multistop_reachable` | open-string stopping geometry |
| `actuators[].reach.max_position` | `playability.StringGeometry.stoppable_on` | position-shift bound |
| `actuators[].reach.finger_reach` | `playability.StringGeometry.stoppable_on` | finger-frame offsets |
| `actuators[].reach.combinable` | `playability.multistop_reachable` | which strings the bow combines |
| `actuators[].reach.max_gap` | `playability.multistop_reachable` | string-index gap bound |
| `actuators[].harmonics_fundamental` | `playability.natural_harmonics` / `harmonic_veto` / `can_hold` | natural-brass harmonic-series lock (§4.4, #0106) |
| the whole file (shape) | `playability.validate_instrument_data` | falsifiable schema validator; the key set is closed at every level (#0380) |

The keyboard reach is LIVE (the vertical veto that wrapped `body_can_hold`
had no production caller and was deleted at K1, `body_reach` absorbing what
is left at K8). Three readers hold a keyboard's hands:

- **A hand-spanned body** (`keyboard_3`, `keyboard_4_hands`: one player
  holding more than one part per hand) is judged moment by moment by
  `playability_hand_reach.reach_faults` (`body_can_hold` at the body's
  stated `hand_span`): the woven veto refuses on it, the close's seat
  ranks by it, and the checker files a `hand_reach` WARNING.
- **Per part** (G3d, 2026-10-09, `playability_part_reach`): on a keyboard
  body stating no `hand_span` (`keyboard_2`, one part per hand) each part
  rides ONE hand — the actuator whose compass is the part's — and every
  co-onset group it strikes (its line note and the members struck with
  it) must satisfy that hand's `ActuatorReach.can_hold`: at most
  `max_simultaneous` keys within the instrument's `span`, inside the
  hand's range. A single key is always holdable (the `range` kind owns a
  lone note's compass), so a chordless part reports nothing. Filed as
  `hand_reach` (WARNING) by the compose gate; the duetto's Device D tenth
  (15-16 semitones in one hand) is what it reports today.
- **The capriccio's chordal body** reads the raw harpsichord span for its
  bass window (`sectional_chordal.bass_window`).

The string-reach geometry (`multistop_reachable`) is inert in the live
engine (no chord is composed on a bowed instrument); it decides whether a
double / multi-stop is physically reachable — every sounding pitch
stoppable on a distinct string within `max_position` / `finger_reach`, the
chosen strings a contiguous `combinable` run within `max_gap` — which is
what makes a viol play differently from a violin in the model (#0075, was
the residual).

### The `monophonic` flag

- `Instrument.monophonic` is DERIVED (G3d, 2026-10-09): `max_simultaneous
  == 1` on the actuator block the part rides (`driver_capability.
  part_instrument`), so a keyboard hand is not monophonic and a recorder
  is. No reader consumes it yet; it no longer states a falsehood.

### The range check

`piece_checker._check_ranges` is the playability ERROR (the reach
readers above report WARNINGS, `hand_reach`). It reads every pitch a part
strikes -- since G3d (2026-10-09) the members struck with a line note too
(`checker.piece_checker_sonority`). The driver collapses the actuator ranges to one band PER BODY —
`[min(sounding_low), max(sounding_high)]` across the instruments on that
body (`Scoring.voice_compass()`, #0074) — and applies it to every voice
on the body:

```python
voice_ranges = scoring.voice_compass()   # {voice: its body's union (low, high)}
```

So even the per-hand range distinction is not enforced at the gate: a
right-hand line dipping into the left hand's territory is ordinary
keyboard writing, not a fault (**S001**: hand redistribution is
performance practice, out of scope). A note outside the union band
yields a `range` fault — an **error**-tier kind (`constants.py`,
`PIECE_ERROR_KINDS`), so it counts against the acceptance gate. A
composed piece has no fallback: its pair input (the formation's,
`checker.pair_scope.formation_scope`) refuses a voice with no compass.
The checker holds no default either: a scoring-free caller bounds its own
voices -- the certifications and the planners' gates by their full or
unbounded compass, the corpus path and the tools by the default binding's
body compass, read from data through `driver_capability.default_voice_ranges`
(the harpsichord's 29..89 today; `PIECE_DEFAULT_RANGE` deleted into
`PAIR_DEFAULT` at the parts core's K9a, nvoice_parts.md S10.6 item 85, its
pitch literal retired at K12a and the range moved out of the checker at
K12c, item 159).

### Consequence for new instruments

Adding an instrument file is purely additive and breaks nothing, but it
is no longer unchecked: `validate_instrument_data` enumerates and
schema-validates the whole directory (`tests/instrumentation_playability_test.py`), so a
malformed file is rejected. Every field now has a **consumer** — range
(driver), span / polyphony (`body_can_hold`), and the string-reach geometry
(`multistop_reachable`). The live pipeline exercises `range` and the
keyboard reach (§7: the keyboard genres compose chords -- Device D, the
capriccio's stacks and octaves, the scarlatti grips); the string-reach
geometry has nothing to fire on until a bowed texture emits a chord.
So a viol *would* play differently from a violin the moment a chordal
string texture exists — the model now expresses the difference and the
consumer reads it — but no current genre scores such a texture, so today
the distinction is expressed-and-tested, not yet heard.

---

## 8. The range fault

```
kind:     "range"
severity: "error"
detail:   "pitch <n> outside [<low>, <high>]"
```

Emitted per offending note by `_check_ranges`. It is the one ERROR in
`PIECE_FAULT_KINDS` that derives from the instrument model, beside the
`hand_reach` WARNING (§7); the others (`parallel_perfect`, `voice_crossing`,
`part_fusion`, …) are counterpoint and texture rules independent of the
instrument.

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
4. **Fill the reach block** — it is now *consumed* (§7), not just
   documented intent: `validate_instrument_data` rejects a malformed
   block and `multistop_reachable` reads the geometry. For `strings`,
   ensure the open-string map keys are unique (use scientific names if
   letters collide), include `0` in `finger_reach` (the open / base
   finger), and list only the string pairs the bridge actually lets the
   bow sound together.
5. **A worked example — the bass viol.** `viol_bass.yaml` models the
   6-string *basse de viole* (viola da gamba), lute/viol tuning
   `D2 G2 C3 E3 A3 D4`. It differs from the violin in exactly the ways
   the model can express *and now enforce*: a 6-string set tuned in
   fourths-around-a-third rather than 4 strings in fifths; a chromatic
   `finger_reach` (`[0,1,2,3,4]`, fretted) rather than the violin's
   diatonic `[0,2,3,5]`; `max_simultaneous: 3` for the flat bridge's
   three-string chords rather than the violin's `2`. The string-reach
   consumer (`multistop_reachable`) reads every one of those — so a viol
   *would* play a chord the violin cannot — but the live pipeline emits no
   chord yet, so the difference is expressed-and-tested, not yet heard
   (§7).

`validate_instrument_data` enforces this schema and rejects malformed
files (§10); the directory is checked on every test run. Author with
care, but a malformed file now fails loudly rather than shipping silently.
Every level's key set is closed (#0380): an undeclared key — a misspelling,
or a field nothing reads — is refused at load, as are a `gm_program` outside
`[0, 127]` and a `tessitura_*` bound outside the range. Every reader loads the
file through `load_instrument_data`, so the compose path validates it too.

---

## 10. Known gaps and inconsistencies

- **Reach and polyphony — now consumed (#0075 closed).** Every field of
  the `reach` block and `max_simultaneous` has a
  consumer in `src/playability/` (§7): `body_can_hold` (span /
  monophonic polyphony, Phase 2b) and the string-reach geometry
  (`multistop_reachable`: `strings` / `max_position` / `finger_reach` /
  `combinable` / `max_gap` decide double-stop reachability). Each ships
  with the fixture it must reject (`tests/instrumentation_playability_test.py`).
  The keyboard reach is exercised by the pipeline (§7: the hand-spanned
  bodies, the per-part reach on `keyboard_2`, the capriccio's chordal
  bass window); chords are composed today by the duetto (Device D), the
  capriccio (its sequence stacks and arioso octaves) and, from G3d, the
  scarlatti genre's grips. The string-reach geometry stays inert (no
  chord on a bowed instrument).
- **The harpsichord hand span is 12** (operator ruling 2026-10-09, G3d:
  *hand span 12*, the octave). It was `span: 10` per hand (a minor
  seventh, so no hand held an octave), with R8's ruled 12 read only where a
  formation states it (`keyboard_3`, `keyboard_4_hands`); the ruling made
  the instrument's general span R8's, so the two agree. Organ,
  clavichord and the two-manual organ keep `span: 10` (the ruling names
  the harpsichord); the piano states 12.
- **Natural-brass harmonic lock — now consumed (#0106 closed).** The
  valveless trumpet / horn sound only the harmonic series of their
  fundamental, not a chromatic compass. `actuators[].harmonics_fundamental`
  declares it; `playability.playability_natural_brass.natural_harmonics` computes the playable
  partials within `range`; the phrase-exchange Form composes inside that set
  (the voluntary's trumpet, §4.4), and `harmonic_veto` (per-note) and `can_hold`
  (vertical) enforce it, with their rejecting fixtures in
  `tests/instrumentation_playability_test.py`.
- **Schema validator — landed (Phase 2b; closed key set #0380).**
  `playability.validate_instrument_data` enumerates and validates
  `data/instruments/` in `tests/instrumentation_playability_test.py`, rejecting
  a missing `range`, a `span` method with no span, a monophonic actuator
  claiming polyphony, a duplicate actuator name, a `combinable` pair naming an
  unknown string, an undeclared key at any level, a missing `label`, a missing
  `gm_program` or one outside the 7-bit MIDI range, a `name` that is not the
  file stem, and a tessitura bound outside the range. The library is now
  answerable for its own shape. (`piano.yaml`'s former `name: keyboard` was
  fixed to `piano` at K1.)
- **Nine `gm_program`s are data debt.** The files that named no program were
  given `gm_program: 6` (the harpsichord) verbatim when the fallback was deleted,
  so no render changed; each file flags it. Nine still carry it: `clavichord`,
  `harp`, `horn_natural`, `oboe`, `organ`, `viol_tenor`, `viol_treble`, `viola`
  and `violone`. Their true General MIDI programs are a separate, declared render
  change, already made for the piano (2026-11-16: program 0, Acoustic Grand Piano),
  the bassoon, cello, flute, recorders, trumpet, violin and bass viol. A program
  change moves only the program_change byte of the `.mid`/`.human.mid`: the REAPER
  FLAC's timbre is the consort's fx_source and never reads the program.
- **Transposition is modelled but unused.** `Instrument` carries
  `written_*` and `transposition`, but the loader hard-codes the
  non-transposing case (§6). Baroque transposing conventions (trumpet in
  D, recorder fingering pitch) will need the loader and schema extended.
- **NO leap ceiling remains.** The per-instrument **physical** ceiling was
  excised (operator ruling 2026-08-31), and the affect **stylistic** ceiling
  (`IntervalVocabulary.max_leap_semitones`) followed it on 2026-09-21
  (operator ruling, #0440): it claimed to be *clamped at generation* and
  nothing ever clamped to it. The per-instrument **physical** leap
  ceiling was ruled a mistake and removed entirely: the actuator
  `max_leap` field, the `VoiceCapability.max_leap` /
  `Instrument.physical_max_leap` DTO fields, the checker's `physical_leap`
  fault (`piece_checker_geometry`), and the generator-side
  `playability.playability_leap_veto` / `effective_leap_ceiling` seam are all
  gone. A leap is judged by the counterpoint rules alone (R014's ugly-interval
  and leap-recovery classes) and by the ear.
- **Breath enforcement — landed (2026-07-10).** A wind actuator declares
  `requires_rest: true` + a fraction-string `breath_unit` (the longest
  gapless span before a breath, whole-note units). These flow
  `actuators[]` → `Instrument` → `VoiceCapability`; the deterministic pass
  `playability.breath.apply_breaths` (driver, before the gate/writers) releases
  a note early to open a breath wherever a breathing voice would overrun
  its `breath_unit`. A keyboard/string voice declares no breath and is
  returned byte-identical. The schema validator answers for the fields
  (`playability_schema_fields.validate_breath`, with rejecting fixtures). A breath adds no checker
  ERROR (2026-11-15, plan_execute.md S7.3.4): the driver passes an *admits*
  predicate (`driver_breath_admit`, the clip's window read by the checker),
  and the best-ranked carrier it admits breathes, voices in turn against
  the updated stream.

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
