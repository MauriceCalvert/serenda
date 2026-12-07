# Spec: domain.py

**Responsibility:** All shared data types. Pure data containers; their only logic is
construction-time validation (`__post_init__` asserts) and small accessors (e.g.
`EpisodeSpec.pair_other`).

**File:** `src/common/domain.py`, a re-export facade over the `src/common/domain_*.py` modules
(59 of them, split under M008: `domain_plan.py` holds `EntrySpec` and `EpisodeSpec`,
`domain_cadence.py` `CadenceSpec` and `DramaturgicArc`, `domain_form.py` `FormalPlan`,
`domain_note.py` `Note`, `domain_subject.py` `GeneratedSubjectPair` and `SubjectZones`,
`domain_brief.py` `ResolvedBrief`, `domain_instrument.py` `Instrument`, `domain_scoring.py`
`Scoring`). Importers read `common.domain`. Each listing below shows a class's core fields; the
class itself is the authority, and where a listing is abridged it says so.

---

## Degree convention

All diatonic degrees are **1-based**: degree 1 = tonic, degree 7 =
leading tone. This matches the data files in `data/`. Zero is never a
valid degree.

## Pitch convention

All pitches are concert-pitch MIDI integers (0–127). Transposing
instruments are handled at output time; the rest of the system never
sees written pitch.

## Duration convention

All durations and onsets are in WHOLE-NOTE units: `Fraction` on the plan and subject types,
`common.ticks.Ticks` (the same values on the 3840-tick grid) on `Note`. Beat 1 of bar 1 =
`0`. A crotchet = `Fraction(1, 4)`. A 4/4 bar = `Fraction(1)`. A 3/4 bar = `Fraction(3, 4)`.

---

## Data Types

### SubjectPair — RETIRED

The hand-authored `SubjectPair` type and its library are gone (`planner/entry_planner.py`'s module
docstring; `cadence_planner.py`, #0479). Every planner reads the as-built
`GeneratedSubjectPair` (Subject Generator Types, below), which carries the subject, its answer,
its countersubjects and their certified capabilities (`invertible_at`, `stretto_offsets`,
`inversion_stretto_offsets`).

### EntrySpec

```python
@dataclass(frozen=True)
class EntrySpec:
    bar:          int                          # 1-based
    local_key:    str                          # key string, e.g. "C", "Am"
    lead_voice:   int                          # 0-based: the PLANNED lead part (the parts a stretto
                                               # sounded: sounding_parts)
    treatment:    str                          # see Treatment Vocabulary below
    register:     dict[int, tuple[int, int]]   # voice_index -> (min_midi, max_midi)
                                               # keys == {lead_voice} | {active CS voice indices}
                                               # exactly the voices that produce notes in this entry
    delay:        Fraction | None              # stretto/imitation offset in WHOLE-NOTE units (added to the
                                               # entry's onset); None for all other treatments
    entry_bars:   int                          # bars CLAIMED: ceil(sum(pair.subject_durations) / pair.bar_length)
                                               # never counts `delay` (its extra time is `overhang`, #0500)
                                               # set by entry_planner at plan time; used by note_writer
    octaves:      dict[int, list[int]]         # voice_index -> [octave per note in that voice's rendered sequence]
                                               # lead voice: one octave per degree in pair.subject_degrees
                                               # (for inversion: octaves of the *inverted* degrees, pre-computed by planner)
                                               # CS voice: one octave per degree in pair.cs_degrees
                                               # (for stretto CS: one octave per degree in pair.subject_degrees)
                                               # assigned by entry_planner at plan time
                                               # keys == register.keys()
    key_windows:  tuple[tuple[Fraction, str], ...] = ()
                                               # (offset from the entry's start, key) at 0 and at each key
                                               # change INSIDE the entry; empty when the whole entry sounds in
                                               # local_key; set only on the exposition's tonal answer (#0436)
    cause:        str = ""                     # WHY this entry is here (common.domain_development.ENTRY_CAUSES);
                                               # empty only on a bare test DTO (fingerprints W1)
    combination:  int | None = None            # the ExhibitionLedger ordinal this entry EXHIBITS; None = a plain
                                               # statement (fingerprints W2)
    overhang:     Fraction = Fraction(0)       # whole notes this entry's material sounds PAST its claimed bars
                                               # (#0500); includes `carry`; 0 on every undelayed entry
    start_offset: Fraction = Fraction(0)       # whole notes INTO `bar` where this entry begins (#0526): non-zero
                                               # only where the preceding delayed entry overhangs this bar
    carry:        Fraction = Fraction(0)       # the part of `overhang` the LEADER alone sounds, so the next span
                                               # opens on a beat (rulings 2026-09-28); under one beat
    sounding_parts: tuple[int, ...] | None = None
                                               # a stretto's (lead, the part that answered it), written where
                                               # the body is realised: woven, a DEPLOYED stretto's, by
                                               # driver_weave.sounded_strettos; block, every stretto's and
                                               # mirror_stretto's lead and companion, by
                                               # entry_renderer.rendered_strettos. Read ONLY by the mix
                                               # (mix_resolve_timeline), which exempts these parts over the
                                               # entry's sounding window (common.entry_window);
                                               # None = lead_voice alone
    stretto_options: tuple[StrettoOption, ...] = ()
                                               # complete seats certified on the registered woven plan,
                                               # in preference order
    varied:       tuple[tuple[tuple[int, ...], ...], ...] | None = None
                                               # a VARIED statement's ranked variants (the pitch levels of
                                               # every line of the complex), drawn at plan time by
                                               # planner.entry_variation; None = the plain complex
```

The block mirrors `src/common/domain_plan.py`'s `EntrySpec` (brought up to the class 2026-09-30 at
the parts core's WS, `nvoice_parts.md` S10.6 items 150-151: `lead_voice` is the PLANNED lead,
`delay` is in whole notes -- it read "voice index carrying the subject" and "in beats" -- and
`sounding_parts` is new; `key_windows` through `carry` were missing; `lead_voice`'s and
`sounding_parts`' comments restated the same day at WS2, items 164-165, when the block path began
writing the field; `stretto_options` and `varied` added 2026-12-07).

### EpisodeSpec

```python
@dataclass(frozen=True)
class EpisodeSpec:
    start_bar:             int
    bars:                  int
    from_key:              str
    to_key:                str
    lead_voice:            int
    follower_voice:        int                         # the lead's companion (common.imitative_parts.companion,
                                                       # nvoice_parts.md S10.6 item 122); != lead_voice
                                                       # (__post_init__); the exchange swaps the two;
                                                       # pair_other(v) is the other member (asserts v in the pair)
    skeleton:              PairedSkeleton              # the two lines the repetitions transpose (domain_skeleton.py)
    transposition_interval: int                        # signed diatonic steps per repetition
    repetition_count:      int
    fragmentation_schedule: tuple[int, ...]            # per repetition: skeleton notes to use
    transform_schedule:    tuple[str, ...]             # per repetition: leader rhythm transform
    follower_transform_schedule: tuple[str, ...]       # per repetition: follower rhythm transform
    register:              dict[int, tuple[int, int]]  # voice_index -> (min_midi, max_midi)
    opening_octave:        dict[int, int]              # voice_index -> opening octave (planner decides)
    pl_offset:             int = 0                     # diatonic shift applied to all pitch levels (register drift)
    exchange_at:           int | None = None           # repetition index where the voices swap; None = no exchange
    exchange_interval:     int | None = None           # the certified exchange this episode exhibits (8/10/12)
    pseudo_third_voice:    bool = False                # duetto Device D
    start_offset:          Fraction = Fraction(0)      # whole notes into start_bar where the episode begins (#0500)
    implied_polyphony:     bool = False                # duetto Device E
    target_pitch_level:    tuple[int, int] | None = None  # (upper_pl, lower_pl) endpoint for the free passage
    harmonic_progression:  tuple[int, ...] = ()        # one root degree (in from_key) per half-bar
    device:                str = ""                    # the walked device this episode realises (fingerprints W1)
    sequence_step:         int = 0                     # a D.sequence panel's per-unit diatonic step (W6)
    root_pin:              RootPinRule | None = None   # the planned root-statement rule
    material:              tuple[tuple[int, ...], ...] | None = None   # the authored variation (toccata S4c)
    laps:                  tuple[tuple[int, bool], ...] = ()
    returns:               int | None = None
```

The class's comments (`src/common/domain_plan.py`) give each field's contract in full.

### CadenceSpec

```python
@dataclass(frozen=True)
class CadenceSpec:
    bar:           int        # resolution bar, 1-based
    cadence_type:  str        # "PAC" | "HC" | "IAC" | "DC" | "PHRYGIAN"
    local_key:     str
    suspension:    str | None # "4-3" | "7-6" | "9-8" | None
    bars:          int        # bars consumed: 2 for PAC/IAC/DC, 1 or 2 for HC/PHRYGIAN
    octaves:       dict[int, list[int]]  # voice_index -> [octave per note in this voice's template sequence]
                                         # length == number of notes in that voice's template for this cadence type
                                         # and metre; assigned by cadence_planner from templates.yaml + arc register
```

The listing shows the core fields. A defaulted tail follows them (`src/common/domain_cadence.py`):
`template`, `slot`, `strength`, `tells`, `weight`, `soprano_close`, `voicing`, `third_quality`,
`retrieved`, `gather_target` and further fields, each documented on the class.

### DramaturgicArc

```python
@dataclass(frozen=True)
class DramaturgicArc:
    climax_bar:          int
    tension_curve:       list[float]   # one per bar, 0.0–1.0; index 0 = bar 1
    register_apex:       dict[int, int]  # per-voice MIDI pitch apex, keyed by voice index
```

### FormalPlan

```python
@dataclass(frozen=True)
class FormalPlan:
    genre:              str
    voice_count:        int
    total_bars:         int
    body_bars:          int                # the declared body length; REQUIRED
    bar_length:         Fraction
    entries:            list[EntrySpec]
    episodes:           list[EpisodeSpec]
    cadences:           list[CadenceSpec]
    arc:                DramaturgicArc
    harmonic_grid:      HarmonicGrid
    coverage_validated: bool               # set True by planner.formal_planner once the plan is validated
```

The listing shows the required fields. About twenty defaulted fields follow them
(`src/common/domain_form.py`): `figurations`, `key_areas`, `close_plan`, `canon`,
`crossing_exempt_pairs`, `register_script`, `register_frame`, `line`, `line_grips`,
`owner_schedule`, `presence_rests`, `metric_groupings`, `rotation_owners`, `ground`,
`march_follows_plan`, `episode_idiom`, `breath_plan`, `break_plan`, `episode_lines` and
`part_homes`, each documented on the class.

Every bar from 1 to `total_bars` is covered by exactly one section.
No gaps, no overlaps. This invariant is checked by the plan invariants
(`planner/plan_invariants_checks.assert_coverage`); it is not enforced by the dataclass itself.

### Instrument

```python
@dataclass(frozen=True)
class Instrument:
    name:          str
    sounding_low:  int    # concert-pitch MIDI
    sounding_high: int    # concert-pitch MIDI
    written_low:   int    # for transposing instruments; equals sounding for non-transposing
    written_high:  int
    transposition: int    # semitones: written = sounding + transposition; 0 for non-transposing
    monophonic:    bool
```

The listing shows the core fields. Three keyword-only fields are REQUIRED: `gm_program`
(from the instrument file; no harpsichord fallback), `stem` (the instrument file stem) and
`body` (the formation's body id, `keyboard` / `player_1`: the performer, never the stem);
`planning_body` (`<body>/<actuator>` for a `band: own` part on a multi-part body, else
empty) is set by `driver_capability.part_instrument`. A physical-capability tail defaults
after them and is read from the instrument YAML actuator (`driver_capability._capability_fields`):
`tessitura_high/low`, `harmonics_fundamental`, `max_simultaneous` (the notes one actuator sounds at
once, default 1), `appoggiatura_min_attack_ms` and `turn_min_attack_ms` (the ornament attack floors),
`open_strings` (a bowed body's open-string pitches), and
the breath constraint `requires_rest: bool = False` / `breath_unit: Fraction | None
= None` (True + a whole-note span for a wind body; enforced by `forces.breath`).
`VoiceCapability` mirrors the breath fields per voice. (The physical
per-instrument leap ceiling was excised — operator ruling 2026-08-31.)

### Scoring

```python
@dataclass(frozen=True)
class Scoring:
    assignments:  dict[int, Instrument]  # voice_index -> Instrument
    formation:    Formation | None = None  # the Formation scored from; None only for a hand-built test scoring
```

`driver_scoring.scoring_from_formation` builds every production scoring and sets
`formation`; a reader that needs it refuses a formation-less scoring by name. `preferences`
(the register layout by part count) was RETIRED at the parts core's K12 (nvoice_parts.md
S10.6 item 157): no reader; the engraving tie-break it served reads the formation's body
order since K9a.

### Note

```python
@dataclass(frozen=True)
class Note:                        # common/domain_note.py, re-exported by common.domain
    pitch:     int                 # concert-pitch MIDI
    onset:     Ticks               # WHOLE-NOTE units from piece start; bar 1 beat 1 = Ticks(0)
    duration:  Ticks               # WHOLE-NOTE units; must be > 0
    voice:     int                 # 0-based; the engine's voice IS a part (vocabulary.md S4-S5)
    degree:    int                 # 1-based diatonic degree in local_key
    local_key: str | None = None   # the key `degree` is expressed in
    ornament:  str | None = None   # composed ornament SIGN (VALID_ORNAMENTS) or None
    grip:      bool = False        # a GRIP TONE (G3d): struck with its part's line note, never the line
```

- **`onset`, `duration`** are `common.ticks.Ticks` (whole-note units on the 3840-tick grid,
  bit-identical to the Fraction they replaced; `docs/Tier3_Design/ticks_duration.md`).
  `__post_init__` is the migration seam: a Fraction (or any Rational) handed to either field is
  converted on the grid once, at construction, and an off-grid value is refused there.
- **`degree`, `local_key`** are the exact pair the emitter fed to the L025 pitch computation that
  minted this note's pitch. The speller reads them to fix the letter and never re-derives the key
  from a separate structure (finding #0179; L017). `degree` is present on every Note (no sentinel);
  `local_key` is None only for notes off the engraving path (analysis, mining), and asserted present
  at the speller.
- **`ornament`** is planner-owned (operator ruling 2026-07-03): the writers engrave the sign and never
  invent one. The `.note` writer and the checker keep the SIGN; the `.mid` and the humanise sidecar
  SOUND it (`output.ornament_realise`). `tie_suspensions` refuses to tie a signed re-strike away
  (#0361).
- **`grip`** (G3d, `docs/Tier3_Design/scarlatti_grips/design.md` S1) marks a GRIP TONE
  (vocabulary.md S5): a pitch one part strikes WITH its line note -- same voice, same onset, same
  duration -- that is not a step of the line. The invariants:
  - A co-onset group of one voice is a chord only when its members share one duration (D008); a
    group with ANY grip tone has exactly ONE unmarked member, its LINE NOTE, and a group with none
    reads its LOWEST member as its line (every producer before G3d: the duetto's pseudo-third
    double, the struck support, the sequence stacks, the arioso octaves, and every corpus double
    stop). One function names the line (`theory.voice_line._line_note`), and it refuses a lost or
    doubled marker; `voice_lines` reads the lines, `voice_members` the rest of each group (the
    physical sonority), from one grouping.
  - A grip tone carries no ornament sign (asserted in `__post_init__`), and `tie_suspensions`
    refuses to merge a note whose onset, or whose held twin's onset, strikes a grip.
  - The field is trailing and defaulted, so every Note built without it equals, replaces and pickles
    as before. No writer names it: a grip tone is one more `.note` row and one more `.mid` note.

---

## Treatment Vocabulary

Valid strings for `EntrySpec.treatment` are `TREATMENT_VOCABULARY` (`src/common/domain_plan.py`),
the treatments an emitter renders:

```
statement | stretto | inversion | fragmentation | mirror_stretto
```

Narrowed 2026-09-15 (operator ruling): `imitation`, `augmentation`, `diminution` and
`dialogue_invert` were named and never rendered. `GRAIL_DEVICE_TREATMENTS` (`stretto`,
`mirror_stretto`) are the certified two-voice devices. `data/treatments/treatments.yaml` is a
separate table, the soprano/bass expansion parameters (`common/treatment_table.py`): it holds
`statement`, `stretto`, `inversion` and `fragmentation` beside the pedal rows `pedal_tonic` and
`pedal_dominant`; the mirror stretto is realised by `entry/entry_renderer_mirror.py`.

`head_sequence` was removed from this vocabulary. It is structurally
an episode (sequential repetition of the subject head at a fixed
transposition interval, bar by bar) and is planned by `episode_planner`,
not by `entry_planner`.

---

## Key String Convention

Uppercase root = major. Lowercase root + "m" = minor.
Sharps: "#". Flats: "b". Examples: `"C"`, `"G"`, `"F#"`, `"Am"`, `"Bm"`, `"Bbm"`.

---

## Invariants (enforced by validators, not this file)

- The pair rules the retired `SubjectPair` carried here (its `inversion_interval` and
  `answer_type` ranges, the PR-020 .. PR-056 pair rules, the CS window) now belong to the
  subject library's certifier: a `GeneratedSubjectPair` reaches a plan as a certified library
  row (`data/counterpoint/subjects/_readme.md`; `counterpoint_solver_legal_set.md`), or on the
  solo rung as a bare subject composed on demand.
  `GeneratedSubjectPair.answer_type` is one of `ANSWER_TYPES` (asserted in `__post_init__`).
- `FormalPlan.total_bars >= 1`
- `len(FormalPlan.arc.tension_curve) == FormalPlan.total_bars`
- All elements of `FormalPlan.arc.tension_curve` are in [0.0, 1.0]
  (guaranteed by the piecewise construction in arc_planner.plan_arc)
- `EntrySpec.treatment` is one of `TREATMENT_VOCABULARY`'s five (statement, stretto, inversion, fragmentation,
  mirror_stretto; narrowed 2026-09-15)
- `EntrySpec.delay is None` iff `EntrySpec.treatment` is not in `GRAIL_DEVICE_TREATMENTS` (`stretto`,
  `mirror_stretto`; asserted by `plan_invariants_device`)
- `EntrySpec.register.keys() == {EntrySpec.lead_voice} | {active CS voice indices}`
  where "active" means the voice produces notes in this entry. For current
  implementation (one CS per entry), this is exactly two keys.
- `EntrySpec.entry_bars == ceil(sum(pair.subject_durations) / pair.bar_length)`
  (set by entry_planner at plan time; same value for all EntrySpecs in a plan)
- `EntrySpec.octaves.keys() == EntrySpec.register.keys()` (octaves assigned for exactly the active voices)
- `EntrySpec.sounding_parts`, when set, names two or more distinct parts (asserted where it is read,
  `mix_resolve_timeline._subject_parts`; added 2026-09-30 at the parts core's WS), and is set once,
  on a `stretto` or `mirror_stretto` entry only (guaranteed where it is written: `driver_weave.sounded_strettos` on the
  woven path, `entry_renderer.rendered_strettos` on the block path, each refusing a second write;
  the block writer also refuses a stretto seating no companion; WS2, the same day)
- `EpisodeSpec.follower_voice != EpisodeSpec.lead_voice` (asserted in `__post_init__`)
- `CadenceSpec.cadence_type` in {"PAC", "HC", "IAC", "DC", "PHRYGIAN"}
- `CadenceSpec.bars` in {1, 2}
- `CadenceSpec.suspension` must not be "4-3" when the entry uses invertible
  counterpoint at Jv = -7 (inversion_interval = 7); only "7-6" and "9-8"
  survive inversion at the octave (PR-021)
- `EpisodeSpec.from_key` equals the key active at `EpisodeSpec.start_bar`
  in the key_journey (i.e. the last key area whose bar <= start_bar)
- `EpisodeSpec.to_key` equals the key active at `EpisodeSpec.start_bar +
  EpisodeSpec.bars - 1` in the key_journey
- All bars in a key_journey list are in [1, total_bars]; every tuple
  `(bar, key)` satisfies `1 <= bar <= total_bars`
- The last key area in a key_journey list extends to `total_bars`: callers
  treat it as covering all bars from its bar entry up to and including
  `total_bars`
- `Note.pitch` in [0, 127]
- `Note.duration > Fraction(0)`
- `Note.onset >= Fraction(0)`
- `Note.degree` in [1, 7]

---

## Subject Generator Types

These types carry the brief and the subject. `ResolvedBrief` is built by `brief/brief_resolver.py`;
`GeneratedSubjectPair` and its `SubjectZones` come from the subject library (the subject source)
and are read across the planner and the renderers, which take the pair as an argument rather than
from `FormalPlan`.

### SubjectZones

```python
@dataclass(frozen=True)
class SubjectZones:
    kopfmotiv_end:   int        # exclusive: degrees[0:kopfmotiv_end] is the Kopfmotiv
    fortspinnung_end: int       # exclusive: degrees[kopfmotiv_end:fortspinnung_end] is Fortspinnung
    kadenz_end:      int        # exclusive: degrees[fortspinnung_end:kadenz_end] is Kadenz
    codetta_end:     int | None # exclusive: degrees[kadenz_end:codetta_end] is Codetta; None if absent
```

All indices are into `GeneratedSubjectPair.subject_degrees`. Zones are
adjacent and non-overlapping. `kadenz_end == len(subject_degrees)` when
no codetta is present; `codetta_end == len(subject_degrees)` when a
codetta is present.

### GeneratedSubjectPair

```python
@dataclass(frozen=True)
class GeneratedSubjectPair:
    subject_degrees:   list[int]        # 1-based diatonic degrees
    subject_durations: list[Fraction]   # one per note, whole-note units
    answer_degrees:    list[int]        # 1-based; tonal or real
    answer_durations:  list[Fraction]   # same rhythm as subject (tonal) or modified (real)
    answer_type:       str              # one of ANSWER_TYPES ("tonal" | "real" | "octave")
    cs1_degrees:       list[int]        # 1-based
    cs1_durations:     list[Fraction]   # interlocks with subject rhythm; same total duration
    cs2_degrees:       list[int] | None # 1-based; None for a two-line pair
    cs2_durations:     list[Fraction] | None  # same total duration as subject; None for a two-line pair
    subject_pitch_levels: list[int]     # cumulative diatonic offsets; pl[0] = 0
    cs1_pitch_levels:  list[int]        # cumulative diatonic offsets; pl[0] = 0
    cs2_pitch_levels:  list[int] | None # None for a two-line pair
    zones:             SubjectZones
    home_key:          str              # key string, e.g. "C", "Am"
    metre:             tuple[int, int]  # (numerator, denominator)
    cs1_transform:     str = ""         # transformation used for CS1
    stretto_offset:    Fraction | None = None  # the legacy single-offset stretto gate
    cs2_transform:     str | None = None
    cell_catalogue:    object | None = None
    cell_tables:       object | None = None
    gesture:           str | None = None       # the gesture the subject was built from
    subject_alteration: list[int] | None = None   # per-note chromatic alterations of each line
    subject_sounding:  list[Fraction] | None = None
    answer_alteration: list[int] | None = None
    cs1_alteration:    list[int] | None = None
    cs2_alteration:    list[int] | None = None
    answer_clean:      bool = True               # the CS is clean against the answer
    invertible_at:     tuple[int, ...] = ()      # the certified double-counterpoint intervals (8/10/12)
    inversion_shifts:  tuple[tuple[int, int], ...] = ()
    stretto_offsets:   tuple[tuple[Fraction, float, float], ...] = ()   # certified self strettos
    inversion_stretto_offsets: tuple[tuple[Fraction, float, float], ...] = ()   # certified mirror strettos
    source_stem:       str | None = None         # the library row's stem (the subject the piece played)
```

`cs1_degrees` / `cs1_durations` are always present. `cs2_degrees` /
`cs2_durations` are present on a three-line pair (the weave's complex, `line_count ==
WEAVE_LINE_COUNT`), otherwise `None`. Each stretto tuple is `(offset, overlap, quality)`, the
offset in whole notes, ranked source-side by the DCP sweep.

A live pair is drawn from the committed subject library and realised to the brief's key by
`subject_source_dcp` (`subject_generator.subject_dcp_render.pair_from_survivor`); the solo rung
composes one on demand (`subject_source_dcp.pair_from_subject`). The pair is not stored back:
the library rows are the stored form.

### ResolvedBrief

```python
@dataclass(frozen=True)
class ResolvedBrief:
    genre:                  str
    affect:                 str
    mode:                   str              # "major" | "minor"
    home_key:               str
    subject_key_path:       list[str]        # concrete key strings
    answer_key_path:        list[str] | None # None unless subject_modulates
    archetype:              str
    metre:                  tuple[int, int]
    voice_count:            int              # the PART count: every part the scoring carries
    thematic_voices:        int
    subject_length_bars:    int              # fixed subject length in bars
    inversion_distances:    list[int]
    stretto:                str              # "none" | "optional" | "required"
    opening_degree:         int              # 1 or 5
    harmonic_rhythm:        str              # "bar" | "half_bar" | "beat"
    scope:                  str              # "short" | "medium" | "extended"
    opening_octave:         int
    subject_modulates:      bool
    answer_interval:        int              # 5 (5th) or 8 (octave)
    exordium:               str              # recipe name, e.g. "standard_exposition"
    seed:                   int
    rhythmic_archetype:     str              # from affect
    # sequenceability_weight / notes_per_bar / contour / interval_vocabulary:
    # REMOVED 2026-09-21 (#0440) -- carried here and read by no generator.
```

Zone note counts are derived from the subject (its `SubjectZones`), and the stretto offsets
are the drawn pair's certified ones (`GeneratedSubjectPair.stretto_offsets`), so the brief
carries neither a `kopfmotiv_length` nor a `stretto_offset`.

The listing above shows the core fields; several optional fields default at the
tail of the dataclass (e.g. `figure_family`, `forces`, `simultaneity`,
`lead_strategy`). `lead_strategy` is resolved by `brief/brief_resolver_lead.py` (the parts core's K10,
nvoice_parts.md §10.6 item 119): a brief's `lead_strategy` commands it, else the genre's optional
`lead: {strategy}` block, else `round_robin`; the field's name, position, default and value are unchanged, and a
genre FILE setting `lead_strategy` is refused, naming the block. Four tail fields were deleted 2026-09-15 with consumers that had
already gone: `archetype_pinned` (the retired kopfmotiv archetype steer, #0101),
`figure_trading` and `harmonic_shape` (the excised figuration Form, T10) and `da_capo`
(the excised sectional Form, D3). The resolver refuses the three that were genre/brief
keys rather than ignoring them.

### InstrumentProfile — RETIRED (2026-07-10)

The scalar `InstrumentProfile` (a genre-authored `name` / `max_leap` /
`requires_rest` / `breath_unit`) was retired. It was a keyboard-era relic:
duplicated verbatim across every genre YAML, unwired in the live engine, and it
mislabelled a bound consort as a `harpsichord`. Its facts now live where the
instrument is:

- **Physical leap** — EXCISED (operator ruling 2026-08-31). The per-instrument
  physical leap ceiling (`Instrument.physical_max_leap` / `VoiceCapability.max_leap`
  / `actuators[].max_leap` / the checker's `physical_leap` fault) is gone; leaps
  are bounded only by the stylistic ceiling at generation (below).
- **Breath** — `Instrument.requires_rest` / `Instrument.breath_unit` /
  `VoiceCapability.{requires_rest,breath_unit}`, from the instrument YAML actuator
  (`requires_rest` + fraction-string `breath_unit`). Enforced by the breath pass
  (`forces.breath`), which opens a rest when a wind line overruns its breath.
- **Stylistic leap** — RETIRED 2026-09-21 (#0440) with `IntervalVocabulary`.
  `max_leap_semitones` was never clamped anywhere; with the physical ceiling already
  excised (2026-08-31), NO leap ceiling remains in the model.
- **Instrument identity** — the piece's `forces` / `consort` (the annotation
  header's Instrument row); a bare keyboard reads `harpsichord`.

### IntervalVocabulary — REMOVED

Retired entire 2026-09-21 (operator ruling, #0440). Its five fields (`step_bias`,
`max_leap_semitones`, `ascending_bias`, `chromaticism`,
`min_characteristic_leap_semitones`) were parsed from the affect file, range-validated and
carried on the `ResolvedBrief`; no generator read any of them. The dataclass, the affect
block and the brief field all went together.

### CellStretchMap — RETIRED

`CellStretchMap`, `subject_checker.compute_cell_stretch_map`, `SubjectLibrary` and
`EntryValidityMap` were removed in the Stage F dead-code sweep (2026-09-03). An episode's
imitation is planned from its `PairedSkeleton` and the pair's certified capabilities; the subject
library (`data/counterpoint/subjects/`) is the stored form of a subject.

---

### SubjectScore

```python
@dataclass(frozen=True)
class SubjectScore:
    inversion_consonance:       float  # [0, 1]; fraction of strong beats consonant at all Jv
    tonal_answer_compat:        float  # [0, 1]; 1 = stretto also passes against tonal answer
    cell_independence:          float  # [0, 1]; 0 = cells identical, 1 = fully independent
    melodic_quality:            float  # [0, 1]; heuristic: no augmented leaps, step recovery etc.
    cell_sequenceability:       float  # [0, 1]; nothing weights it (#0440)
    overall:                    float  # weighted sum using per-genre priority table
    genre_type:                 str    # "fugue" | "invention"
    # Pair-design components (pair_design.md §4, pair_rules.md), defaulted 0.0
    cs_rhythmic_complementarity: float = 0.0 # fraction of CS onsets between subject onsets (PR-026/028)
    cs_melodic_quality:          float = 0.0 # CS assessed as independent melody (PR-001 to PR-009)
    pair_sequenceability:        float = 0.0 # full pair clean at N transposition levels (PR-047/048)
    fragment_yield:              float = 0.0 # validated two-voice fragment count normalised (PR-055)
    cs_stretto_compatibility:    float = 0.0 # CS clean at stretto offsets vs incoming subject (PR-043)
```

`src/common/domain_subject_score.py` defines it and `common.domain` re-exports it; no module in
`src/` constructs one (the subject scorer it reported for has left the tree). It is a candidate
for removal with its re-export.

---

## Tests

None. Pure data definitions; invariants are tested in the modules that
validate them.
