# Spec: Publication-Grade Notation Output (score -> MusicXML + LilyPond)

**Status:** Tier-4 specification. Supersedes and absorbs the former
`docs/Tier4_Specs/musicxml_writer.md` (voice->part mapping, divisions, lyric
contract). Reactivates the SUPERSEDED design of finding
[[0064-genre-aware-staff-assignment-for-notation-output]] (disposition
`superseded`; its staff-layout resolver was parked pending a writer existing).
Consumes the delivered pure functions of
[[0065-affect-sourced-tempo-term-for-score-output]] (disposition `implemented`;
it delivered planner functions `engraved_tempo_marking`/`derive_tempo_bpm`
ONLY -- no writer -- per its Resolution).

**One input, one path.** The notation subsystem consumes exactly ONE input:
`common.domain.Note` objects (each carrying `degree`) plus the
`FormalPlan.harmonic_grid` and the `ResolvedBrief`, exactly as the main
`compose()` pipeline produces them for every composition model (the
`device_schedule` model, for instance, emits real `Note`s through the
harmonic grid and reaches the `.note` writer like every other). Every genre
arrives by this one path; a PlanStep/PeriodEvent adapter has no place in it
(see section 2.4).

**Blocked-by / build order:** the letter-spelling engine first (rung 0), then
the resolver, then the MusicXML backend (interchange floor), then the LilyPond
backend (the finish). See section 12.

**Scope (packages):** `output/score_source` (new), `output/staff_layout`
(new), `output/spelling` (new, letter layer over the pitches the
`theory.grid_harmony.spell_line` raise engine already decided at emission),
`output/musicxml_writer` (new file, moved
from the old top-level path -- section 13), `output/lilypond_writer` (new).

---

## 1. Goal and the acceptance bar

Emit, from the composed SCORE, a compressed `.mxl` file (MusicXML zipped into
its standard container) and a `.ly` file that an
expert Baroque engraver, shown a printed page, cannot distinguish from a
hand-set urtext edition (Henle / Baerenreiter grade). The engine (LilyPond,
MuseScore) is not the limiter; the symbolic layout handed to it is. This spec
owns that layout.

**The "fools the experts" bar, ranked by how loudly each domain betrays a
computer setting (loudest first). The spec must guarantee each in this
priority order:**

1. **Enharmonic spelling by harmonic function (THE verdict-maker).** Every
   accidental derived from function and voice-leading DIRECTION at that moment
   -- applied-dominant leading tones sharp-side, raised degrees ascending /
   lowered descending, melodic-minor 6/7 raised only ascending, double
   accidentals where function demands them, deliberate cross-relations
   preserved, and an accidental printed exactly where the pitch requires one
   (L027: no courtesy accidentals, section 4.3). A modulating prelude dies here
   first. Section 4.
2. **Beat-semantic beaming.** 4/4 continuous sixteenths beam in HALF-BAR
   groups (break only at the mid-bar), with the secondary sixteenth-beam
   subdivided at each beat while the primary eighth-beam runs unbroken; never
   spanning the 4/4 mid-bar; slopes shallow and quantised. Sections 3.6, 7.
3. **True two-voice engraving.** Physical-position stems, context-relative
   rests, merged unisons, collapse to one voice where parts coincide.
   Sections 3.4, 3.9.
4. **Ledger-line minimisation.** Cross-staff and clef change, not ledger
   pileups. Sections 3.7, 9, 10.1.
5. **Optical (non-grid) horizontal spacing**, collision-aware curves,
   ornaments-as-signs, complete cautionary page furniture, anacrusis. Sections
   6, 8, 10.

Acceptance is by two gates run together (section 11): a battery of falsifiable
layout/spelling tests with REJECT fixtures (E004/E007), and the by-eye expert
gate -- a NAMED reviewer/mechanism (section 11.7), not a placeholder, since the
operator judges by ear and does not read notation.

---

## 2. Architecture

### 2.1 Pipeline

```
composed score (Note objects + FormalPlan.harmonic_grid + ResolvedBrief)
   |
   v
score_source.build_score_source(...)      # unit validation + spelling + rests
   |   -> tuple[NotatedNote, ...] + ScoreHeader
   v
staff_layout.resolve_layout(notes, header, config)   # pure, deterministic (A005/A008)
   |   -> ResolvedLayout: tags (one LayoutTag per note, positional) + homes (each voice's A1 home staff)
   v
   +--> musicxml_writer.write_musicxml(...)   # backend 1 (interchange floor)
   +--> lilypond_writer.write_lilypond(...)   # backend 2 (the finish)
```

The resolver runs ONCE; both backends consume the identical
`(NotatedNote, LayoutTag)` stream and differ only in serialisation. No backend
re-derives layout, spelling, stems, beams, rests, or tie-splits -- that would
fork logic (A007/L017) and let the two formats disagree.

### 2.2 Where it sits: the output boundary (A006, A008, A009)

Everything in this spec lives in the imperative shell at the realisation edge.
The functional core is `spelling`, `rhythm_split`, `resolve_layout` and its
passes (pure, no IO, no RNG -- A005/A008); the two writers are the IO adapters.

**Import direction (A009).** The output package imports only DOWN the tree
and from read-only edge packages: `common.*` (domain records, constants),
`theory.*` (read-only helpers such as `theory.grid_harmony.slot_at` /
`natural_scale_pcs`, `theory.metre`, `theory.tempo_notation`,
`theory.voice_line`, `theory.leading_tone`), and the analysis and demo
consumers it serialises -- `annotation.*` (the analysis overlay),
`scorer.evaluation_scorer` (the `PieceScores` the annotation reads) and
`midi.*` (the subject-demo timeline). The generation packages
(`src/planner/`, `src/composition_model/`, `src/device_schedule/`,
`src/realizer/`) sit sideways/up and stay outside its imports: an import of
any of them is an A009 violation. `build_score_source` receives
already-frozen `Note` objects + grid and reads them as given, never reaching
into the generators that produced them.

Generators construct correct output; the writers emit it as-is and NEVER
adjust, transpose, re-spell, re-quantise, or patch the sounding surface (D008;
the notation-legitimate transforms -- rest gap-fill and tie-splitting -- are
argued in section 2.6). If a note is out of compass or a duration is not in
`VALID_DURATIONS`, that is an upstream fault -- the writer asserts, it does not
repair.

### 2.3 Module layout (M006 unique names; M008 <= 80 SLOC/module, <= 30/function)

New modules, each one cohesive job:

| Module | Responsibility |
|---|---|
| `src/output/score_source.py` | `build_score_source`: unit validation (2.5) + call spelling + gap-fill rests + tie-split (`NotatedNote`, `ScoreHeader`, `KeyRegion` live in `score_types.py`). |
| `src/output/spelling.py` | `spell_voice` (a voice's LINE) and `spell_member` (a chord member): the letter layer over the already-raised pitch -> `(letter, alter, octave)` (section 4). |
| `src/output/score_spelling.py` | `spell_part`: one part spelled as its line (`spell_voice`) plus its chord members (`spell_member`). |
| `src/output/rhythm_split.py` | notated-duration -> tied `(type, dots)` symbols, beat-revealing splits (shared, section 7). |
| `src/output/rest_fill.py` | shared gap-fill: uncovered spans per bar/voice -> rest `NotatedNote`s (section 2.6, 3.9). |
| `src/output/staff_layout.py` | `LayoutTag`, `LayoutConfig`, `resolve_layout` -> `ResolvedLayout` (tags + homes): the shared resolver orchestrator (a fold). |
| `src/output/staff_assign.py` | A1 staff/hysteresis/min-dwell pass (pure). |
| `src/output/staff_home_planned.py` | A1's planned HOME staves for a texture preset (S3.3 step 1; prelude_voices.md §4.10). |
| `src/output/stem_assign.py` | A2 stem pass (pure). |
| `src/output/beam_assign.py` | `assign_beams`: A3 per-level beam roles, secondary-beam subdivision and beamlet hooks (pure). See M008 note below. |
| `src/output/beam_units.py` | `build_groups`: metre beam-unit tables and the ONE beam-group construction authority (A2 and A3 both read it, section 14). |
| `src/output/cross_staff.py` | A4 cross-staff flagging (pure). |
| `src/output/accidental_state.py` | `assign_accidentals`: A5 accidental state machine (pure). See M008 note below. |
| `src/output/courtesy.py` | `assign_courtesy`: A5's four cautionary triggers (section 4.3). |
| `src/output/chord_group.py` | same-(onset,voice) grouping into chords (section 3.10). |
| `src/output/layout_check.py` | `check_layout`: the falsifiable REJECT validator. |
| `src/output/musicxml_writer.py` | MusicXML 4.0 backend. |
| `src/output/lilypond_writer.py` | LilyPond backend. |

**M008 feasibility (as shipped).** Two passes exceed one 30-SLOC function
and are decomposed across modules:

- A5 carries barline seeding from key regions, per-`(letter,octave)`-per-voice
  state, natural cancellation, double accidentals, four courtesy triggers and
  the cross-relation exemption. It ships as `accidental_state.assign_accidentals`
  (the glyph state machine) plus the pre-planned courtesy split:
  `courtesy.assign_courtesy` with its helpers `courtesy_bar` (one bar's
  trigger hits) and `courtesy_index` (bar index, key-region starts).
- A3 carries the beat-cell partition, half-bar primary grouping, per-beat
  secondary-beam subdivision, beamlet hook direction and the syncopation
  flag. It ships as `beam_units.build_groups` (metre tables and group
  construction, also read by A2) plus `beam_assign.assign_beams` (per-level
  roles, the beat breaks and the beamlet hooks, `_hook`); the hooks stay in
  `beam_assign.py`, so no separate `beamlets.py` was split out.

The passes are separate modules precisely to hold the cap while keeping each
pass pure and independently testable. A pass that overruns is a D014 event
with a named split, never a silent M008 breach.

### 2.4 One input path -- no adapter, no prelude bypass

The writers emit from the SCORE, never from the rendered `.mid` (95%-gated
MIDI durations, L013, no spelling). The single input is the main `compose()`
representation:

Rich `Note` objects (`pitch, onset, duration, voice, degree`) plus the
`FormalPlan.harmonic_grid` and `ResolvedBrief`. Spelling is recoverable from
`degree` + the slot's `local_key` + `function` + `raised_natural_pcs` (section
4); the NOTATED (pre-humanisation, composed) `duration` is used directly.

**The PRELUDE engraves through this SAME path -- it is NOT a second input.** This is now simply the
case: the `src/figuration/fortspinnung/` `PeriodEvent`/`PlanStep` scaffold and its interim
`compose()`-wiring debt are GONE — the VM migration (commit 2bf281de) deleted the whole fortspinnung
tower package, and the prelude composes on `device_schedule` + the VM. It arrives as `Note`s + grid
like every other genre, so the notation subsystem builds NO prelude-specific source path and never had
to grow an adapter around `PlanStep`/`PeriodEvent`. (Had that scaffold survived, an adapter would have
cemented deletable code and reached `output/` -> a generator package, an A009 import-direction
violation — which is why none was built.) The interim shim the draft allowed
for that scaffold (a throwaway `PlanStep` -> `Note` converter in the
fortspinnung subtree) retired with it.

### 2.5 Units -- validation, not conversion (amended at build, 2026-07-03)

The draft claimed `Note.onset`/`duration` were in beats and mandated a
`* 1/denominator` conversion. That was doc-rot in a `domain.py` COMMENT, not
in the code: the whole tree -- the `.note` writer's bar arithmetic, the
figuration/cadence onsets, `HarmonicSlot.start`, `bar_length()` -- is in
WHOLE-NOTE units, exactly as Tier-1 `definitions.md` ("Duration Units")
states. Applying the draft's conversion would have INTRODUCED the off-by-
metre bug it claimed to fix (its own safety assert would have caught it on
the first real piece). The `domain.py` comment is corrected in the same
commit as this amendment.

`build_score_source` therefore VALIDATES instead of converting: every onset
and duration must be a whole multiple of the engraving grid `SCORE_GRID`
(1/64 of a whole note, `common/constants_notation.py`, fine enough for
written-out ornaments), the duration positive, and the note inside the piece
span (R016). Membership of `VALID_DURATIONS` alone is NOT the invariant --
the composed universe legitimately includes the cadential broadenings
(`CADENCE_BROADENING_DURATIONS`, hoisted to `common/constants.py` so the
cadence renderer and this layer share one definition, A007/L002) and
suspension-merged sums (`tie_suspensions`). The hard
representability gate lives where symbols are made: `rhythm_split` asserts
every split piece is an engravable (type, dots) symbol and never quantises
(D008).

### 2.6 D008: why rest gap-fill and tie-splitting are notation, not forbidden patching

D008 forbids the writers PATCHING the sounding surface. Rest gap-fill and
tie-splitting do neither -- both are faithful DISPLAY of an unchanged sounding
surface:

- A **rest** adds no sound; it makes an already-present silence legible. The
  set of sounding pitches and their onsets/durations is identical before and
  after gap-fill.
- A **tie-split** replaces one sounded duration crossing a barline/beat with
  two notated durations tied together -- the SOUND is one held note (the tie
  restores it exactly); only the notation reveals the beat. No pitch, onset, or
  total duration changes.

Neither invents, moves, deletes, or re-pitches a sounding event, so neither is
the surface synthesis D008 forbids downstream of the generator. To keep them
from forking across backends (A007), BOTH live in the SHARED `score_source`
layer (`rest_fill.py`, `rhythm_split.py`), producing `NotatedNote`s the
resolver and both backends consume identically. They are NOT run inside each
backend.

### 2.7 `NotatedNote` and `ScoreHeader` (the frozen writer input)

`NotatedNote` carries the spelling (owned upstream, L025 -- octave explicit,
never inferred), so the resolver and writers never guess a name. It also
carries a `bar` index so A5 can seed per-measure state without re-deriving bar
boundaries from onsets.

```python
@dataclass(frozen=True)
class NotatedNote:
    onset:     Fraction   # WHOLE-NOTE units from piece start (section 2.5)
    duration:  Fraction   # ONE engravable symbol value (post beat-revealing split)
    bar:       int        # 1-based bar index; 0 = anacrusis pickup (section 10.5)
    voice:     int        # 0-based generator voice identity
    is_rest:   bool       # True => pitch fields are the SENTINEL below
    midi:      int        # concert-pitch MIDI (authoritative sounding pitch); -1 if is_rest
    letter:    str        # spelled note letter A-G; "" if is_rest
    alter:     int        # -2..+2 semitone offset of the spelling; 0 if is_rest
    octave:    int        # scientific-pitch octave; middle C = C4 (L025); 0 if is_rest
    tie_start: bool       # tied INTO the next piece of the same sound
    tie_stop:  bool       # tied FROM the previous piece
    degree:    int = 0    # 1-based degree in the local key (lyric line 1); 0 if is_rest
```

**Tie state rides the stream (added at build, 2026-07-03).** The draft's
record carried no tie fields, yet section 5.7 demands dual-encoded ties.
Re-deriving ties in a backend from pitch adjacency would fork logic (A007)
and falsely tie re-struck repeated pitches, so the beat-revealing split
bakes `tie_start`/`tie_stop` into the shared record. `degree` is carried
for the analytical lyric contract (section 5.11) -- like `midi`, it is
per-note compositional data, not grid-slot data, so it does not share the
`function` denormalisation hazard below.

**Rest sentinel (defensive construction).** A rest MUST be constructed with
`is_rest=True, midi=-1, letter="", alter=0, octave=0`. The pitch invariant
(below) is asserted ONLY when `not is_rest`. `build_score_source` asserts this
on every rest it creates; a rest carrying a real pitch, or a note with
`midi=-1`, is a construction fault with an obvious message.

**Pitch invariant (sounding notes only).** For `not is_rest`: `midi` equals the
pitch of `(letter, alter, octave)` -- the spelling is an enharmonic respelling
of the sounding pitch, never a different pitch (this is what makes G-sharp vs
A-flat a display choice, section 4.2). `letter/alter/octave` come from
`spelling.py`; the writers copy them verbatim.

**`function` is NOT stored on `NotatedNote` (fixes the redundancy).** Function
is a property of the grid SLOT, not the note. It is needed only during spelling
(section 4) and, for a possible harmonic label, during writing -- both of which
read it fresh from the grid via `slot_at(grid, onset).function`. Storing a
denormalised copy on the note invites drift (grid vs note disagreement after
any transform, with no defined winner). The resolver and writers read the grid;
the note carries only the baked `letter/alter/octave` that spelling already
resolved.

```python
@dataclass(frozen=True)
class ScoreHeader:
    home_key:     str                # "C" / "Am"
    metre:        tuple[int, int]    # (numerator, denominator)
    total_bars:   int
    anacrusis:    Fraction           # whole-note length of the pickup; Fraction(0) if none (section 10.5)
    scoring:      Scoring            # voice -> Instrument body (D008 dispatch signal)
    genre:        str
    tempo_term:   str | None         # from #0065; None = unmarked (first-class)
    tempo_bpm:    int                # derived from term (#0065)
    key_regions:  tuple[KeyRegion, ...]  # printed key-signature spans (section 10.2)
    span_marks: tuple[int, ...]   # 1-based bar indices of major structural breaks (section 10.3)
```

`key_regions` and `span_marks` derive from the `FormalPlan` -- available on
the one input path (section 2.4). (The former prelude-bypass had no
`FormalPlan`, so it could not seed these; on the single compose() path the
problem does not arise.)

---

## 3. The shared staff-layout resolver

Supersedes the naive `Voice 0 -> P1, Voice 1 -> P2` mapping of the old
`musicxml_writer.md` and the fixed voice->staff idea rejected in #0064: voice
identity is stable across crossings BY DESIGN (L004), which is exactly what
makes it unreadable on a grand staff. Assign by REGISTER + genre, not voice.
A texture preset's HOME staff is PLANNED (S3.3 step 1): the register frame's home
register -- a plan fact, not the voice identity the crossings make unreadable; its
excursions still follow the sounding register. A texture preset whose plan carries no
frame is refused (every texture genre declares a register slice since prelude_voices.md
S1.1a).

### 3.1 Signature and types

```python
def resolve_layout(
    *,
    notes:  tuple[NotatedNote, ...],   # includes rests (section 2.6)
    header: ScoreHeader,
    config: LayoutConfig,
    planned_homes: dict[int, int] | None,   # voice -> home staff, a texture preset's (S3.3 step 1); None asks
                                            # for the realised median -- required, never defaulted
) -> ResolvedLayout:          # .tags: one LayoutTag per note, positional; .homes: voice -> A1's home staff
```

Pure, deterministic (A005: no RNG, no state), one `LayoutTag` per input note,
positional (`len(out) == len(notes)`; `out[i]` tags `notes[i]`).

```python
@dataclass(frozen=True)
class LayoutTag:
    staff_index:  int          # 1 = upper (treble), 2 = lower (bass); 1 for one-staff-per-voice
    stem:         str          # "up" | "down" | "none"
    voice_number: int          # engraving voice 1..4, keyboard convention (section 3.3)
    beam_group:   int | None   # id shared by a beamed run; None = unbeamed
    beam_levels:  tuple[BeamLevel, ...]   # PER-LEVEL beam state (section 3.6); () if unbeamed
    cross_staff:  bool         # this beam group spans both staves (section 3.7)
    clef_here:    str | None   # "treble"|"bass" if a clef change is printed AT this note, else None
    accidental:   str | None   # glyph to print: "sharp"|"flat"|"natural"|"double-sharp"|"flat-flat"|None
    courtesy:     bool         # accidental is cautionary/parenthesised (section 4.3)
    chord_head:   bool         # True on the FIRST note of a same-(onset,voice) chord; else False (section 3.10)
    chord_member: bool         # True on the 2nd..nth note of such a chord (section 3.10)

@dataclass(frozen=True)
class BeamLevel:
    level: int   # 1 = eighth-beam (primary), 2 = sixteenth, 3 = thirty-second
    role:  str   # "begin" | "continue" | "end" | "forward-hook" | "backward-hook"

@dataclass(frozen=True)
class LayoutConfig:
    policy:        str    # "grand_staff" | "one_per_voice" | "single_staff" (section 3.2)
    split_point:   int    # register divide MIDI; default MIDDLE_C (60), common/constants_notation.py
    hysteresis:    int    # semitones of dead-band around split_point (section 3.3)
    min_dwell:     Fraction  # minimum sustained excursion (whole-notes) to commit a clef/staff migration
    ledger_limit:  int    # ledger-line count that forces a clef/cross-staff migration (section 3.7, 10.1)
    courtesy_on:   bool   # cautionary accidentals; default False, never on in production (L027, section 4.3)
    slope_quantum: Fraction  # beam-slope quantisation unit in staff-spaces (section 3.6)
```

**`MIDDLE_C`** is `MIDDLE_C: int = 60` in `common/constants_notation.py`,
re-exported by `common/constants.py` (L002; shared across output modules).

`split_point`, `hysteresis`, `min_dwell`, `ledger_limit`, `slope_quantum` are
named constants in `common/constants_notation.py` (re-exported by
`common/constants.py`); the eye-sized ones
(`hysteresis`/`min_dwell`/`ledger_limit`/`slope_quantum`) are calibrated
against rendered output (section 12 deferral), NOT derivable a priori.

Intermediate structures (`StaffRun`, `BeatCell`, `MeasureAccidentalState`) are
private to the passes -- never surface to the writers.

### 3.2 Policy branch -- on the instrument set, not voice count (D008)

`config.policy` is decided by `header.scoring`, not `voice_count`:

- **All voices ride ONE keyboard body** (`Scoring.voice_bodies()` returns a
  single body id) => `grand_staff`: one braced 2-staff part, register
  distribution. A 3-voice keyboard fugue is STILL grand staff.
- **Distinct bodies across voices** (consort / trio) => `one_per_voice`: one
  staff per voice. The staves of any run of voices that shares ONE body are
  GROUPED (#0401): `staff_layout.body_runs` splits the voices into consecutive
  same-body runs, and a run of two or more is braced -- a flute over an
  obbligato harpsichord is a flute staff above the harpsichord's braced pair,
  not three loose staves. A run of one is never braced to itself, so a consort
  of distinct instruments is unchanged. A body whose voices are not adjacent is
  REFUSED: a brace spans a contiguous run of staves. The formation loader refuses
  it once, at load time (`common.formation_rules`, nvoice_parts.md S2.2); the
  duplicate check `body_runs` carried was deleted at the parts core's K9a.
  A voice's body is its part's formation body (`PartSpec.body`, carried on the
  scoring's `Instrument` since K1); `BodySpec.staves` stays UNREAD (nvoice_parts.md
  S10.6 item 90: reading it would move obbligato_1's and CS flute_harpsichord's
  engraving).
- **A solo melodic instrument** (the genre YAML sets `engrave_solo: true`,
  carried as `ResolvedBrief.engrave_solo`; today `violin_prelude`,
  `cello_prelude`, `chaconne`) => `single_staff`, whatever the instrument set:
  `output.engrave.laid_score` overrides the scoring-derived policy with
  `LayoutConfig(policy="single_staff")`. Every voice shares ONE unbraced staff
  (`staff_clef.solo_assignment`: voice v takes engraving number v+1, one clef
  read off the part's median register -- treble above the split, bass below --
  and no clef change inside the part). A2 forces a stem only where two voices
  SOUND in the same staff-bar cell (`staff_layout.sounding_shared_cells`);
  everywhere else the stem is `"none"` so the engine auto-stems one melodic
  line, and a voice tacet across a whole cell has its filler rests hidden
  (`staff_layout.hidden_rest_indices`). Notation only: the stream and the audio
  are the same as for any other policy.

The orchestrator is a strict one-direction fold (no back-patching, D008):
`chord_group` (A0) -> `staff_assign` (A1) -> `stem_assign` (A2) ->
`beam_assign` (A3) -> `cross_staff` (A4) -> `accidental_state` (A5). Each pass
reads the prior passes' output and never revises it.

### 3.3 A1 -- staff assignment with hysteresis + min-dwell; `voice_number` mapping

Per voice, two-stage register sweep (the hard part of #0064):

1. Each voice has a HOME staff. A part whose body DECLARES `staff_of` is homed
   on its declared staff, ahead of every rule below (`output.part_staff.declared_staff`,
   nvoice_parts.md S10.6 item 90, 2026-10-07: only `keyboard_4_hands` declares one,
   R18's {S, A} / {T, B}, so one player's four parts never put three natives on a
   staff when the alto's median falls below middle C); its excursions are still
   judged by register. Otherwise its median register decides upper (treble) or
   lower (bass); a median exactly on the split goes to the staff the part's BODY
   seats it on (`output.part_staff`, nvoice_parts.md S10.6 item 90, K9a: with the
   body's `staff_of` empty, the body's first
   part -- `BodySpec.order[0]` -- upper and every other part lower). It replaced the scoring's rank
   register preference, value-identical. A texture
   preset's voice takes its PLANNED home instead -- the register frame's home
   centre against middle C (a centre exactly on it to the same body staff), a
   frameless plan refused
   (`staff_home_planned`, prelude_voices.md S4.10, S1.0 C20, S1.1a); at most two voices
   are planned native to one staff (R18). A voice that only rests is homed on
   its planned home where the plan states one, else on the staff its body seats it on, where
   its rests sit, so A1 states EVERY voice's home;
   the resolver returns the homes beside the tags (`ResolvedLayout`), and both
   writers read them -- the LilyPond Voice's host staff and the MusicXML
   direction staff -- never re-deriving one from the tags (S1.0 C23).
2. A note within `split_point +/- hysteresis` is AMBIGUOUS: it stays on the
   current staff and prints with a ledger line. This kills flicker on a note
   that merely brushes the divide.
3. A note firmly on the other side of the dead-band opens a candidate
   excursion. A committed excursion always MOVES STAFF (amended 2026-07-03,
   operator: the occupied-destination clef-change realisation read horribly
   twice; register distribution and staff SHARING with opposed stems -- the
   very case this section's voice numbering defines -- do all the work, and
   whole-bar rests never migrate so the vacated staff shows them -- both writers
   print a rest on its tagged staff, LilyPond changing staff before a rest as
   before a note (prelude_voices.md S1.0 C27); bars both
   voices vacate get a shared-projection filler rest,
   `staff_layout.vacant_bars`). The destination must also have a free engraving voice number.
   The excursion COMMITS only when EITHER it
   is a sustained PASSAGE -- contiguous span >=
   `min_dwell` AND at least `NOTATION_MIN_RUN_NOTES` firmly-far notes
   (amended 2026-07-03: duration alone let ONE half note a step past the
   divide commit a clef event; a single note is ledger-line writing whatever
   its length) -- OR its ledger-line count would exceed
   `config.ledger_limit` (a count). Otherwise the run is absorbed back to the home staff
   (ledger lines + stem direction do the work). A single passing note above
   middle C stays home; a sustained run, or a short run that would pile past
   `ledger_limit` ledger lines, migrates. This is where the "beyond N ledger
   lines" heuristic (sections 9, 10.1) is WIRED to a resolver rule -- it is
   `config.ledger_limit`, not orphaned prose.

**`voice_number` (the ONE numbering scheme -- fixes the 3.3-vs-5.5
contradiction).** Keyboard convention, used identically by both backends:
staff-1 (upper) engraving voices are numbered 1 and 2; staff-2 (lower)
engraving voices are numbered 3 and 4. In the common grand-staff case the
home-upper voice is engraving voice 1 and the home-lower voice is engraving
voice 3. When a crossing puts two voices on ONE staff, they take the two
numbers for that staff (1 and 2 on the upper, 3 and 4 on the lower) so A2 can
oppose their stems and the MusicXML `<voice>`/`<backup>` arithmetic (section
5.6) stays consistent. There is no other numbering anywhere in this spec.

`clef_here` is set on the FIRST note of a committed migration and on the first
note back, naming the destination clef (section 10.1). In `one_per_voice`
policy A1 is trivial: every note `staff_index = 1`, `voice_number = voice + 1`,
no migration. `single_staff` is the same assignment on one shared staff, with
the one clef marked on the first sounding note (section 3.2).

### 3.4 A2 -- stem direction (physical-position, not voice identity; D011)

Never keyed to generator voice INDEX (that would be D011 soprano/bass
branching). Rules, in order:

- Whole note (no stem) => `"none"`.
- **Two engraving voices share a staff => OPPOSED by PHYSICAL POSITION at that
  onset, not by voice number.** The voice whose note is physically HIGHER at
  this onset stems up; the lower stems down. This is the fix for the
  crossing/unison trap: when the lower voice crosses ABOVE the upper (an
  intended crossing, permitted by 3.3), the stems still point outward
  correctly, because the decision reads register, not identity. Ties to the
  same pitch (unison) are handled by the shared-notehead rule (section 3.9),
  not by opposed stems. This override wins over the single-voice rule.
- **A BEAMED run sharing a staff with another voice opposes it by engraving
  VOICE NUMBER, not per-onset position** (the run's voice: 1/3 up, 2/4 down;
  the voice it shares with takes the opposite). A beam is ONE stem direction for
  the whole group, so where the run CROSSES the other voice inside the group --
  starts below it, then rises above (the 2.5-voice keyboard texture of a running
  line over a sustained inner tone) -- no per-onset rule can keep the higher
  voice's stem up at BOTH ends of the crossing. The voice-number fallback is the
  same identity rule the exact unison already uses, and the case the shared-staff
  numbering (section 3.3) exists for. Where the two voices do NOT cross this
  changes nothing: the numbering is register-derived, so number and position
  agree. `check_layout` keeps the opposition requirement here but drops the
  higher-stems-up refinement once a beam is present (finding 0154).
- Single voice on a staff => relative to the staff middle line (B4 on treble,
  D3 on bass): on/above the middle line stems down, below stems up. A beamed
  group takes ONE direction, decided by the note farthest from the middle line.
- A note that is a member of a cross-staff beam (section 3.7) takes the stem
  the beam requires (forced toward the beam), set here so A4 never revises A2.

The single-voice rule resumes the instant a staff drops back to one engraving
voice -- the resolver must not leave two-voice opposed stems running after the
texture collapses (a named REJECT fixture, section 11).

### 3.5 (reserved -- rests are a shared score_source pre-pass, sections 2.6, 3.9)

### 3.6 A3 -- half-bar beaming, secondary-beam subdivision, beamlets (beat-semantic, A003)

Beam-unit table is DATA keyed by metre (A003), in `output/beam_units.py`
(`_PRIMARY_STARTS`, `_SECONDARY_STEP`; the table below shows the principal
metres, and the module also carries 3/8, 9/8, 12/16, 3/2 and 6/4). The PRIMARY
group (eighth-beam) spans the beam unit; within it the SECONDARY (sixteenth)
beam is broken at each BEAT to reveal it:

| Metre | Primary beam spans | Secondary (16th) breaks at | Never crossed |
|---|---|---|---|
| 4/4 (C) | HALF-BAR (beats 1-2, then 3-4) | each quarter (beat) | the 2-3 mid-bar boundary |
| 3/4 | the melodic group, default ONE unit of six (amended 2026-07-03: the draft's 3+3 is EXCLUDED -- two groups of three eighths is the 6/8 signature, the exact signal the 3/4-vs-6/8 distinction exists to carry) | each quarter | -- (a hemiola beams in twos, see below) |
| 6/8 | dotted-quarter (two groups of 3 eighths) | each eighth is a full beam member; the dotted-quarter is the beat | between the two groups |
| 12/8 | dotted-quarter (four groups of 3) | -- | between groups |
| cut-C (2/2) | half-note (two groups) | each half | the mid-bar |

**4/4 continuous sixteenths (the loud case, fixes over-beaming).** Beam beats
1-2 as ONE primary eighth-beam and 3-4 as ONE primary eighth-beam (two half-bar
groups, mid-bar break sacred). Within each half-bar the SIXTEENTH (secondary)
beam is BROKEN at the beat while the eighth (primary) beam runs unbroken -- this
is beam subdivision, expressed per level (below), NOT a new `beam_group`. Do NOT
beam each quarter as a separate group (that is the MuseScore/Finale default and
reads as computer-set).

**3/4 (fixes the mechanical per-beat rule; amended 2026-07-03).** Six
continuous eighths beam by the melodic group -- ONE beam of six by default,
NOT mechanically one group per quarter, and never 3+3 (the draft offered it;
it is excluded because 3+3 eighths reads as compound 6/8 -- Gould's
disambiguation rule). A per-section grouping hint on the source may override
where a future idiom needs it. A 3/4 cadential HEMIOLA beams in twos to
reveal it (a deliberate cross-beat exception, source-flagged, below).

**Per-level beam data (fixes the single-`beam_role` data-model defect).** Each
beamed note carries `beam_levels: tuple[BeamLevel, ...]`, one entry per beam
level it participates in, each with its own `begin/continue/end/hook` role. The
primary (level 1, eighth) role and the secondary (level 2, sixteenth) role are
INDEPENDENT: a note at the start of a beat inside a half-bar beam is
`level 1 continue` + `level 2 begin`; the note at the end of that beat is
`level 1 continue` + `level 2 end`. This is exactly the state a single
`beam_role` string cannot carry, and the state MusicXML `<beam number="k">` per
level and LilyPond `\set stemLeftBeamCount`/`stemRightBeamCount` require
(sections 5.5, 6.6).

Algorithm: partition each bar into beat cells and primary (beam-unit) groups
from the table; within a primary group, a maximal run of beamable notes
(eighths or shorter) forms one `beam_group`. Assign level-1 roles across the
whole primary group (`begin ... continue ... end`); assign level-2 (and level-3)
roles that BREAK at each beat inside the group (a `continue` at the primary
level, an `end`/`begin` pair at the secondary level across the beat boundary).
Primary groups NEVER straddle the metre's sacred boundary. A lone beamable note
in a group is UNBEAMED (`beam_group=None`, `beam_levels=()`) -- flagged, not
left in a one-note beam.

**Beamlets (fractional/secondary beams at a sub-beat figure).** A sub-beat
figure (dotted-8th + 16th) gets the 16th's secondary beam as a `backward-hook`
pointing INTO the beat; the reverse (16th + dotted-8th) gets a `forward-hook`.
The hook points toward its own beat. A full secondary beam is drawn where two
adjacent notes share the sub-beat level; otherwise a hook.

**Rests inside a beam.** A short rest inside a beat does NOT break the primary
beam if beamable notes flank it within the same beat (urtext beams over a short
internal rest); a rest spanning a whole beat cell ENDS the group at the prior
note. The rest itself carries no `beam_levels`.

**Beam slope (fixes "shallow" as unfalsifiable).** The slope is QUANTISED: the
beam rises/falls by at most `config.slope_quantum` staff-spaces per unit
interval spanned, capped at 2 staff-spaces total, and snapped to the nearest
multiple of `slope_quantum` (default `Fraction(1,2)` staff-space). A run
climbing an octave under one steep beam is thereby flattened. Backends realise
the quantised slope explicitly: LilyPond `Beam.positions`; MusicXML has no
slope element, so the slope is left to the renderer EXCEPT on cross-staff runs
where LilyPond sets it by hand (section 9). The quantum is calibrated (section
12 deferral).

**Syncopation/hemiola** are deliberate cross-beat exceptions applied where the
music syncopates, driven by a per-section flag on the source, NOT by the
resolver guessing.

### 3.7 A4 -- cross-staff flagging

The intersection of A1 and A3: a `beam_group` whose members carry BOTH
`staff_index` values is a cross-staff group. Set `cross_staff=True` on every
note of that group and anchor the group to its FIRST note's staff. A4 reads
A1's staff and A3's grouping and only ADDS the flag -- strict ordering means no
back-patching (D008). The backends realise the flag natively (MusicXML per-note
`<staff>` inside one voice; LilyPond `\change Staff` inside one `[...]` beam,
section 9).

### 3.8 A5 -- accidental state machine (per `(letter, octave)` per VOICE per measure; NOT global, NOT per-letter, NOT per-staff)

Global note-level key-signature tracking is the dead X003 anti-pattern (merged
into D008) -- forbidden. The state key is `(letter, octave)` and the scope is
per VOICE within the measure -- NOT per-letter, and NOT per-staff. Two reasons,
both fixing draft bugs:

- **Per-octave (fixes the missing-octave bug).** An accidental binds the
  specific line/space -- letter AND octave. A same-letter note a different
  octave in the same bar is NOT auto-covered: it prints its own required glyph
  (a courtesy there is off under L027, section 4.3). Keying on `letter` alone mis-handles the octave case.
- **Per-voice (fixes the cross-relation contradiction).** When two voices SHARE
  a staff during a crossing (section 3.3), a deliberate cross-relation (voice A
  has F-natural, voice B has F-sharp, section 4.1 rule 5) must be PRESERVED. A
  per-staff map would judge voice B's F-sharp against voice A's recorded
  F-natural and suppress or spuriously cancel it. Keying state per VOICE keeps
  each voice's alteration history separate, so the cross-relation stands, each
  voice printing its own required glyph. (The draft added a courtesy on the
  cross-relation; L027 retires it, section 4.3.)

Seed the map at each barline from the key signature in force (from
`header.key_regions` and `NotatedNote.bar`; the note carries `bar`, so A5 needs
no onset-to-bar re-derivation). Per sounding note (rests carry no accidental):

- Compute the pitch the key signature alone would give this `(letter, octave)`
  in this voice. If the note's `(letter, alter)` differs, PRINT the glyph
  (`accidental` set) and record `(letter, octave) -> alter` in this voice's
  measure state.
- If a prior note in the same measure/voice already set `(letter, octave) ->
  alter` and this note matches, print NOTHING (the accidental persists within
  the bar for that voice+octave).
- If it differs from the recorded state, print the new glyph (including an
  explicit `natural` to cancel), and update state.
- Double accidentals (`double-sharp`, `flat-flat`) are first-class glyphs.
- Courtesy accidentals (section 4.3) are emitted only under
  `config.courtesy_on`, which production never sets (L027); the cross-relation
  stands on the two voices' own required glyphs.

Reset each voice's map at every barline to the key signature's implied alters.
The spelling itself is decided upstream (section 4); A5 owns only the GLYPH and
its cancellation logic. **A5 is the SOLE authority for accidental glyphs** --
the LilyPond backend suppresses its own accidental engraver (section 6.6) so
the two do not fight.

### 3.9 Shared score_source pre-passes (D008-clean, A007-shared)

Two concerns run in `score_source` BEFORE `resolve_layout`, producing
`NotatedNote`s the resolver and both backends consume identically (NOT forked
per backend):

- **Rests (`rest_fill.py`).** `resolve_layout` receives rests already
  materialised. Per bar per voice, uncovered spans become rest `NotatedNote`s
  (`is_rest=True`, sentinel pitch fields, section 2.6), split to beat-revealing
  durations by `rhythm_split.py`. Rest VERTICAL placement is decided in the
  backends by stem/voice context (section 5.4/6.5), not a fixed high/low:
  - A single-voice staff => rest on the MIDDLE line.
  - Two voices sharing a staff => the upper-voice rest sits in the upper half,
    the lower-voice rest in the lower half, offset by the voice's note context
    (where its notes lie), not a fixed constant.
  - A WHOLE-BAR rest is ALWAYS the whole-rest glyph hung under the middle-line
    (line 4), centred, regardless of voice.
  - A rest never carries an accidental or lyric.
- **Cross-bar and cross-beat ties (`rhythm_split.py`).** A sound crossing a
  barline OR a beat boundary is split into tied notes, each beat-revealing
  (section 7). D008-clean per section 2.6.

### 3.10 A0 -- same-voice chords

Same-voice chords are composed today by three producers -- the duetto's Device D
tenth (`episode/pseudo_third.py`), the arioso's struck octaves
(`planner/arioso_struck.py`) and the struck support (`realizer/realize_support.py`)
-- and by the scarlatti GRIP (a part's line note struck with its grip tones,
`Note.grip`; vocabulary.md S5; `docs/Tier3_Design/scarlatti_grips/design.md`).
`Instrument.max_simultaneous` / `VoiceCapability` model keyboard polyphony. They
are not an edge case to defer.

Detection and grouping (`chord_group.py`, pass A0, before A1): two or more
sounding `NotatedNote`s with the SAME `(onset, voice)` and the SAME notated
`duration` form a chord. A0 sorts them by `midi` ascending, tags the LOWEST as
`chord_head=True` and the rest as `chord_member=True`, and asserts they share
`(onset, voice, duration)` (a mismatched-duration "chord" is an upstream fault
-- keyboard voices hold equal-length simultaneities; unequal durations are a
separate-voice case, not a chord).

**The anchor is not the line.** The head is a NOTATION anchor -- the stem, beam
and cursor carrier -- and is the lowest member for every chord. The part's LINE
note is read upstream by the line rule (`theory.voice_line`: an unmarked group
by its lowest member, a marked grip by its one unmarked member, the TOP of a
scarlatti right-hand grip). The engraver needs no line (a chord is one event);
the spelling does (section 4 below, `score_spelling`).

Downstream passes treat a chord as ONE stemmed object (G3d, 2026-10-09):

- **One staff per chord** (`chord_staff.align_chord_staves`, right after A1):
  every member takes its anchor's staff, clef and engraving voice number, so no
  excursion or split leaves one pitch of a chord on the other staff. A4
  (`cross_staff`) reads a cross-staff beam's first and last notes on the anchors.
- **Stems (A2, `stem_assign`)**: a lone chord and a beamed group stem from the
  member FARTHEST from the middle line (equidistant members stem down); two
  voices sharing a staff are opposed by each chord's TOP, the reading
  `layout_check_rules` REJECT 2 asserts. Members copy their anchor's direction.
- **A3** beams the chord head; members take its group (`beam_units`).
- **Accidentals (A5)**: each member carries its OWN glyph. MusicXML writes it per
  note; LilyPond suffixes each pitch of `< ... >` with that member's own `!`/`?`
  (`ly_note_tokens.note_token`; `autoAccidentals` is off, so a raised member over
  an unaltered anchor printed without its sharp until 2026-10-09).

The backends realise the group as MusicXML `<chord/>` on members (section 5.5) /
LilyPond `< ... >` (section 6.3).

---

## 4. Enharmonic spelling contract (the #1 tell) -- the EXPLICIT algorithm

Spelling is decided in `spelling.py` and BAKED into `NotatedNote`
(`letter/alter/octave`); the resolver and both writers copy it. An expert
convicts a modulating prelude on spelling within two bars.

**The existing raise engine is REUSED, not forked (A007/L017; posture
amended at build, 2026-07-03).** `theory.grid_harmony.spell_line` /
`spell_lines` ALREADY implement the semitone-RAISE decisions this spec's
rules 2, 3, 5 describe: chord raises from `raised_natural_pcs`, the
ascending-6/7 melodic-minor rule, the descending-natural rule, and
cross-voice suppression. Every renderer routes through them AT EMISSION, so
the `Note.pitch` stream reaching this layer is the raise engine's OUTPUT
already. `spelling.py` therefore does NOT re-invoke the engine on that final
surface -- re-raising a deliberately-natural note (e.g. one spell_lines
suppressed for a cross-voice false relation) would mutate the sounding
surface, exactly what section 2.2/D008 forbids the writers. The letter layer
consumes `(pitch, degree, slot)` -- the engine's already-applied verdict --
and adds ONLY the letter choice. The reuse-proof fixture (section 11.3)
drives real `spell_line` output through this layer and asserts the
melodic-minor letters, proving no second implementation exists. The ONE
direction decision taken here: a figural chromatic carrying its TARGET's
degree while sounding a semitone below it (the figuration chromatic-
neighbour construction, which bypasses spell_lines by design) folds to
alter -1 yet resolves UP -- it is respelled sharp-side (C# before D, and B
natural before C, never Cb); a -1 that descends or is leapt away keeps its
flat-side degree reading (function outranks direction on leaps, 4.1a).

**A part is spelled as its LINE plus its chord MEMBERS** (`score_spelling.spell_part`,
G3d 2026-10-09). The neighbour rules -- 4.1a's repeated-pitch hold and the
rising-chromatic respell above -- read a voice as a melody, so only the part's
LINE notes (`theory.voice_line`) pass through `spell_voice`. Every other chord
member is spelled by `spelling.spell_member`: its own letter from its
`(degree, local_key)`, its alter folded, no neighbour rule (a member is not a step
of the line). Until then a co-onset member read as a melodic neighbour: it broke
a repeated-pitch hold, and a member a semitone above a flat-folded note respelled
it sharp. A voice without chords is all line, spelled as before.

### 4.1 The letter-choice algorithm (the missing piece the draft only wished for)

`spell_line` decides the RAISED MIDI per note; `spelling.py` turns
`(raised_midi, degree, local_key)` into `(letter, alter, octave)`:

1. **Letter.** `base_letter = base_letter_of(local_key)` (the tonic's letter,
   e.g. `A` for `Am`, `C` for `C`). `letter = advance(base_letter, degree - 1)`
   where `advance` steps up the diatonic letter cycle `A B C D E F G A ...`
   by `(degree - 1)` positions (degree 1 -> base letter, degree 2 -> next
   letter, etc.). The letter comes from the DEGREE, never from a pc->name table
   (the sharps-only table is the "always sharps" trap, section 13).
2. **Alter.** `natural_pc = natural_pc_of(letter)` (the pc of that letter with
   no accidental: C=0, D=2, E=4, F=5, G=7, A=9, B=11). `alter = fold(( (raised_midi
   mod 12) - natural_pc ) mod 12)` where `fold` maps `{0,1,2,10,11}` to
   `{0,+1,+2,-2,-1}` -- i.e. the signed semitone offset of the sounding pc from
   the letter's natural pc, folded into -2..+2. Because the letter came from the
   degree in the local key, this yields the correct sharp/flat SIDE
   automatically (a raised degree lands +1 above its own natural letter = a
   sharp; a lowered degree lands -1 = a flat).
3. **Octave.** Explicit (L025). `octave` is derived from `raised_midi` and the
   chosen `letter` so that `(letter, alter, octave)` sounds `raised_midi`: take
   the octave `raised_midi // 12 - 1` (scientific, middle C = C4 = midi 60) and
   correct by +/-1 when the letter's natural pc and the sounding pc straddle a
   C boundary (e.g. B-sharp sounds as C but is written in the octave BELOW the
   C it sounds; C-flat sounds as B but is written in the octave ABOVE). The
   correction is: if `letter == 'B'` and `alter > 0`, octave -= 1; if
   `letter == 'C'` and `alter < 0`, octave += 1 (the two enharmonic-wrap cases).

**Function source (main path, fixes "engine root gives the function").**
Function comes from the GRID SLOT at the note's onset:
`slot_at(grid, onset).function` (`HarmonicSlot.function` is `"T"|"PD"|"D"`). It
is NEVER claimed to come from an engine root -- the one input path (section
2.4) carries the grid, and the grid slot is the function's single source.
`raised_natural_pcs` likewise comes from the slot; this is the OD-1/B2 warrant
(L007/L010) `spell_line` reads at emission. The `local_key` the letter layer
spells in is the note's OWN `Note.local_key` -- the key its degree was minted
in -- read off the note and never re-derived from the grid, which could have
drifted from it on a tonicised statement (finding 0179, L017).

Direction rules (the direction of the accidental is load-bearing; these are the
outputs `spell_line` produces, restated for the letter layer):

1. **Raised degrees ascend; lowered degrees descend.** A chromatic passing tone
   rising C -> ? -> D is `C#`; the same pitch descending D -> ? -> C is `Db`.
   The direction is decided by `spell_line` from the adjacent same-voice note.
2. **Applied-dominant leading tones are sharp-side (or natural), never
   flat-side.** In C, V/ii (A major) contains `C#` (the leading tone of D),
   NEVER `Db`. Sourced from `raised_natural_pcs` under a slot whose `numeral` is
   a secondary dominant (`HarmonicSlot.numeral`, e.g. `"V/V"`) -- the warrant IS
   the function, not a key-signature default.
3. **Melodic minor: raised 6 and 7 ascending; both revert descending.** In Am
   ascending `F# G#`, descending `G natural F natural`. This is `spell_line`
   pass 1 (descent keeps natural) + pass 2 (ascending submediant raised to kill
   the augmented second). The letter layer never re-decides it.
4. **Double accidentals when function demands them.** The leading tone of
   G-sharp minor is `F double-sharp`, not `G natural`. A prelude tonicising a
   sharp-side region WILL need `F double-sharp`, `C double-sharp`. `alter` spans
   -2..+2; never enharmonically "simplify" to a natural.
5. **Deliberate cross-relations are preserved.** When one voice has `F natural`
   and another `F#` close together (idiomatic Baroque two-voice writing, R014
   tier 4), each spelling stands by its own line's logic; A5 keeps them (per-
   voice state, section 3.8), each with its own required glyph (no courtesy,
   L027).

### 4.1a Spelling tie-breaks (the holes the engraver flagged)

`spell_line` decides raises from adjacent same-voice notes; three cases have no
clean adjacent-direction signal, resolved here with explicit precedence:

- **Repeated pitch (C -> C# -> C# ...).** No melodic-direction signal between
  the repeats. Spell by HARMONIC FUNCTION: the letter/alter of the FIRST
  occurrence (decided by its own entry direction / function) is held for the
  repeats within the same slot. Across a slot change, re-decide by the new
  slot's function.
- **Leap into a chromatic tone.** When the accidental is reached by LEAP (not
  step), melodic direction is undefined. Spell by HARMONIC FUNCTION, which
  OUTRANKS melodic direction -- **precedence: function first, then direction.**
  A leapt-to leading tone of an applied dominant spells sharp-side by function
  regardless of the leap's direction. This precedence (function outranks
  direction) governs any conflict between rules 1/3 and rule 2/4.
- **First/last note of a voice.** No adjacent note on one side. Spell by the
  ONE available neighbour (the note on the present side) plus function; if
  neither side exists (a one-note voice), spell diatonically by degree in the
  local key (function only).

### 4.1b The `alter` frame limit (-2..+2) and region respelling

`alter` is clamped -2..+2; "never enharmonically simplify" holds WITHIN a
spelling frame. A modulating prelude that would require a TRIPLE accidental
(e.g. tonicising A-sharp minor through its applied dominant) is an upstream
SIGNAL that the notated key FRAME must shift, not a case to simplify or to emit
a triple. On the main path this does not arise silently: the `FormalPlan`'s
stable key regions (`key_regions`, section 10.2) already shift the printed key
signature for extended regions, moving the whole spelling frame so no triple is
generated. If `spelling.py` ever computes a required `|alter| > 2`, it ASSERTS
(defensive, obvious message: "note at onset X in voice V needs a triple
accidental -- the key region frame is wrong; extend key_regions to cover this
tonicisation"), rather than simplifying or clamping. A silent clamp would
produce gibberish; the assert surfaces the frame bug at source (D008 spirit:
fix at source).

### 4.2 Enharmonic respelling is a display choice, not a pitch change

`NotatedNote.midi` is authoritative for sound; `(letter, alter, octave)` is the
enharmonic respelling of that same pitch. To spell a sounding G-sharp as A-flat
you set `letter=A, alter=-1, octave=n` -- the pitch is unchanged (both are 8
semitones above C), only the staff line and glyph move. In MusicXML the
`<step>/<alter>/<octave>` triple fixes the line and the sounding pitch;
`<accidental>` fixes only the glyph and must NEVER contradict `<alter>`
(section 5). In LilyPond the note NAME is the spelling (`gis` vs `aes`), so the
choice is unlosable in the emitted token (section 6).

### 4.3 Courtesy / cautionary accidentals

**Law L027 (operator ruling 2026-07-10) governs the engraved output: it
carries NO courtesy accidentals.** A note prints an accidental only where the
pitch requires one (A5's required glyph). `LayoutConfig.courtesy_on` defaults
False and the production path never sets it; `layout_check_rules.check_no_courtesy`
rejects any tag carrying `courtesy=True`. The courtesy sub-pass
(`output/courtesy.py`) is kept to produce that reject fixture. The rest of this
section is the sub-pass's contract, which applies only under `courtesy_on`.

Emitted by A5 when `config.courtesy_on`, and ONLY where a competent player
could actually stumble (Henle/Baerenreiter sparingly, not carpet-bombed):

- a pitch altered earlier in the SAME bar (same voice, same octave) now recurs
  in its diatonic form;
- the same pitch-class recurs in a DIFFERENT octave after an alteration
  (per-octave state, section 3.8);
- the first note of a new bar could be misread after a heavily chromatic
  previous bar;
- a deliberate cross-relation: the same letter sounding a different alter in
  ANOTHER voice close by (section 4.1 rule 5) gets a courtesy so the clash reads
  as intended.

The failure is bidirectional and both are REJECT fixtures (section 11):
omitting all courtesies (genuine ambiguity left) AND spraying a natural on
every note-after-a-barline-that-was-altered (accidental-clutter no engraver
tolerates). `courtesy=True` marks the glyph parenthesised.

---

## 5. MusicXML backend -- element contract and round-trip gotchas

MusicXML 4.0, `score-partwise`. Target readers: `musicxml2ly` and MuseScore.
Round-trip failure modes below are contract requirements, each a test in
section 11.

### 5.1 Document and structure

- Root `<score-partwise version="4.0">`; partwise DOCTYPE (never point a
  partwise doc at the timewise DTD -- hard parse failure).
- **Element order inside `<measure>` is schema-significant**:
  `<attributes>` first, then `<direction>/<note>/<backup>/<forward>/<barline>`
  interleaved in time order. `<attributes>` may recur mid-measure (a clef
  change) but the first carries divisions/key/time/staves/clef.
- **`<note>` internal order** is fixed:
  `grace? -> chord? -> pitch|rest -> duration -> tie? -> voice -> type ->
  dot* -> accidental? -> time-modification? -> stem -> staff -> beam* ->
  notations? -> lyric*`. The schema validator and MuseScore reject a mis-ordered
  note.

### 5.2 Keyboard = ONE part, TWO staves (NOT two parts)

The number-one structural mistake is modelling piano as two `<score-part>`s in
a `<part-group>brace`. Correct model:

- ONE `<score-part id="P1">` for a keyboard body.
- The brace via a single-part `<part-group number="1" type="start">` with
  `<group-symbol>brace</group-symbol>` and `<group-barline>yes</group-barline>`
  wrapping that one part; matching `type="stop"` with the SAME `number`.
- The two staves come from `<attributes><staves>2</staves>` -- this is what
  actually creates the grand staff. Miss it and everything collapses onto
  staff 1.
- One `<clef number="k">` per staff: `number="1"` treble (G, line 2),
  `number="2"` bass (F, line 4). Clef `number` must match the `<staff>` values
  notes actually carry.
- **First-system furniture.** Solo keyboard: SUPPRESS the part name
  (`<part-name print-object="no">`) -- a printed "Piano" bracket screams
  template. First-system indent is left to the engine's default.
- **Page front matter (operator ruling 2026-07-03).** Every engraved page
  carries the title, the composer credit right below it, and the INSTRUMENT
  line. The credit is `NOTATION_COMPOSER` ("Sérenda",
  `common/constants_notation.py`) plus the date as `yy/mm/dd`; a caller may
  override both (`engrave_score(composer=, composed_on=)`), and the publisher
  passes "Serenda" with a Roman-month date. MusicXML: `<identification><creator type="composer">`
  plus typed `<credit>` elements (title / subtitle=instrument / composer) so
  MuseScore prints all three; LilyPond: `\header` title / `composer` /
  `instrument`, with air below the title block
  (`markup-system-spacing.basic-distance`). The date is injected at the IO
  edge (`engrave_score`), keeping the core pure (A008); the instrument line
  is the keyboard body's name, or a consort's distinct instrument names
  (`ScoreHeader.instrument_label`).

For `single_staff` policy (section 3.2), emit ONE unbraced `<score-part
id="P1">` with one staff and no `<staff>` element: every voice is written in
turn with a `<backup>` between them, the part's one clef is the one A1 marked,
and a tacet voice's filler rests are written invisible.

For `one_per_voice` policy, emit one `<score-part>` per voice and no
`<staves>`. Parts riding ONE body are wrapped in a braced `<part-group>`
(#0401), carrying a `<group-name>` when the run spans more than one part (the
individual hands then print no part name); a part riding its own body is not
grouped. `<part-list>` lives in `output/musicxml_parts.py`.

### 5.3 `<attributes>` -- divisions and signatures

Internal order `divisions -> key -> time -> staves -> clef`.

- **`<divisions>` per quarter note = 96.** Chosen as the LCM that keeps every
  duration in the actual `VALID_DURATIONS` set integral, INCLUDING triplets and
  32nds: `96 = 2^5 * 3`, so it divides by 2,3,4,6,8,16,32 and by 3 for triplets
  (a 32nd-triplet needs 96/24 = 4, integral). This supersedes the old spec's
  16-divisions / reject-32nds rule and its `NotImplementedError` path. 96 is
  DERIVED from the duration set, not cargo-culted from MIDI PPQ (480 is
  over-provisioned and trips old importers). 96 also holds the 64th (96/16 = 6)
  that the 1/64 `SCORE_GRID` admits for written-out ornaments
  (`output.mx_support.DIVISIONS_PER_QUARTER`). `<duration>` (in these units, the played length)
  and `<type>`+`<dot>` (the notated symbol) MUST agree.
- `<key><fifths>N</fifths><mode>major|minor</mode></key>` -- `fifths` from
  `key_to_fifths(local_key)` (delivered helper, old spec); emit `<mode>`
  (musicxml2ly picks `\minor` vs `\major` from it). Re-emit `<attributes>` with
  only `<key>` at a printed key change (section 10.2). **Key cancellation:** on
  a change that REMOVES accidentals (sharps -> fewer, or sharps -> flats),
  urtext prints explicit cancelling naturals. MusicXML expresses the new
  signature via `<fifths>`; the CANCELLING naturals of the signature change
  follow the renderer's convention. The draft had A5 also emit courtesy
  `natural` glyphs on the first occurrence of each cancelled pitch in the new
  region (courtesy trigger T4); under L027 (section 4.3) that trigger stays
  off, so a note in the new region prints only its required glyph.
- `<time>` from `header.metre`; add `symbol="common"`/`"cut"` for C / cut-C to
  print the glyph instead of numerals.
- Octave-transposing clefs use `<clef-octave-change>` -- NEVER alter `<octave>`
  (that changes the sounding pitch).

### 5.4 Pitch (sounding) vs accidental (glyph); rests

```xml
<note>
  <pitch><step>G</step><alter>1</alter><octave>4</octave></pitch>
  <duration>48</duration><voice>1</voice><type>eighth</type>
  <accidental>sharp</accidental><stem>up</stem><staff>1</staff>
</note>
```

- `<pitch>` = sounding: `<step>` A-G from `letter`, `<alter>` =
  `NotatedNote.alter` (`-1` flat, `+1` sharp, `-2`/`+2` doubles), `<octave>`
  scientific (middle C = C4). The `<step>/<alter>` pair fixes the staff LINE --
  this is how the enharmonic spelling of section 4 is realised.
- `<accidental>` = printed glyph only, from `LayoutTag.accidental`. Glyph names:
  `sharp/flat/natural/double-sharp/flat-flat` (note the ASYMMETRIC naming --
  double-flat is `flat-flat`, not `double-flat`). NEVER let `<accidental>`
  contradict `<alter>`. Courtesy => `<accidental cautionary="yes">` (or
  `parentheses="yes"`). Emit `<accidental>` on every note whose glyph you care
  about -- do NOT rely on importer inference for cautionaries (musicxml2ly drops
  them).
- **Rests.** `<rest/>` in place of `<pitch>`. Vertical placement per section
  3.9: single-voice rest on the middle line (no `<display-step>/<display-octave>`
  override needed); a shared-staff voice rest offset via
  `<rest><display-step>E</display-step><display-octave>4</display-octave></rest>`
  in the upper half (lower half for the lower voice). A full-measure rest is
  `<rest measure="yes"/>`, always centred under the middle line regardless of
  voice.

### 5.5 Voice / staff / stem / beam / chord

- `<voice>` from `LayoutTag.voice_number` (the ONE scheme: staff-1 voices 1(,2),
  staff-2 voices 3(,4) -- section 3.3); `<staff>` from `staff_index`.
- **Chord** (section 3.10): the chord head note is written normally; each chord
  member carries `<chord/>` as the FIRST child of `<note>` and does NOT
  re-advance the cursor (section 5.6). All members share one `<stem>`.
- Cross-staff (section 3.7): a note keeps its `<voice>` but carries the OTHER
  `<staff>` value; the voice must otherwise have a clear home staff or
  LilyPond's `\change` inference breaks on round-trip.
- `<stem>` from `LayoutTag.stem`; set it on EVERY note in any measure with >1
  voice.
- `<beam number="k">` per level from `LayoutTag.beam_levels` -- ONE `<beam>` per
  `BeamLevel` (level 1 = eighth, 2 = sixteenth, 3 = 32nd, 4 = 64th), each with its own
  `begin/continue/end/forward hook/backward hook`. This is the per-level state
  the draft's single `beam_role` could not carry (section 3.6): a half-bar 4/4
  sixteenth run emits `<beam number="1">continue</beam>` (primary unbroken)
  alongside `<beam number="2">end</beam>` / `<beam number="2">begin</beam>` at
  each beat (secondary subdivided). Every level that begins must end; hooks only
  where a full beam cannot be drawn. Beam everything or nothing in a bar.

### 5.6 `<backup>`/`<forward>` cursor arithmetic

MusicXML is one moving cursor per part. After writing voice 1 across a bar,
`<backup><duration>D</duration></backup>` where D EXACTLY equals the sum of
durations just written, then write voice 2 / staff 2. Invariants, per measure:

1. `sum(note+forward durations) - sum(backup durations)` per voice, and the
   cursor's max reach, equal `divisions * 4 * numerator / denominator` (for a
   FULL bar; an anacrusis or short final bar uses its actual length, section
   10.5).
2. **`<backup>` must never exceed the current cursor position** (negative time
   is a hard MuseScore bug) -- assert `backup_duration <= cursor_now`.
3. **Chord** members carry `<chord/>` and do NOT advance the cursor; only the
   chord head advances time (section 5.5).
4. **Cross-staff voice** (section 3.7): a voice that migrates staves advances
   the cursor on whichever staff its note is drawn; the backup to reach the next
   voice must count the cross-staff note's duration EXACTLY ONCE (it advanced
   the shared cursor once, on its drawn staff). This is the one case that makes
   the "deadliest measure bug" hard -- the invariant is: total advance by a
   cross-staff voice = sum of its note durations, counted once each, regardless
   of which staff each was drawn on.
5. **Grace notes** (section 5.9) have NO duration and do not advance.

### 5.7 `<notations>` -- ties, slurs, articulations, ornaments

- **Ties are DUAL**: `<tie type="start"/>` (child of `<note>`, drives the
  sound) AND `<tied type="start"/>` (in `<notations>`, draws the curve). Emit
  BOTH; the two notes must be the SAME pitch or LilyPond prints a slur. **Tie
  curve direction:** the tie curves AWAY from the notehead, opposite the stem
  (stem-up note => tie curves below; stem-down => above); on a shared-staff
  two-voice passage the tie follows the voice's stem. Encode via
  `<tied ... placement="above"|"below">`. A tie crossing a SYSTEM BREAK is drawn
  on both sides (the renderer handles the split given the balanced start/stop).
- Slurs: `<slur number="n" type="start"/>`; `number` distinguishes overlapping
  slurs (do not reuse a number before its stop). **Endpoint attachment:** a slur
  endpoint attaches to the NOTEHEAD on the side away from the stem; it rises to
  the stem TIP only when the slur spans notes whose stems all point toward the
  slur. Encode `placement="above"|"below"` from the group's predominant stem
  direction; the engine finishes the curve. "Clears the stems" is NOT the rule
  -- many correct slurs touch near noteheads.
- Articulations: `<articulations><staccato/><accent/><tenuto/>
  <strong-accent/>...`. (`strong-accent` = marcato, distinct from `accent`.)
- Ornaments: `<ornaments>` with the CORRECT-SENSE glyph plus
  `<accidental-mark>` for inflection. **Naming traps (both asymmetries):**
  `<mordent>` is the LOWER mordent, `<inverted-mordent>` the UPPER; `<turn>` is
  the turn, `<inverted-turn>` the INVERTED turn, and `<delayed-turn>` the turn
  drawn BETWEEN notes -- encode to the spec sense, not to any UI label. A trill
  with termination (Nachschlag) is a `<trill-mark/>` + `<wavy-line
  type="start"/>...stop`; a Baroque trill starting on the upper auxiliary is the
  default and needs no extra glyph. Extended trill: `<trill-mark/>` +
  `<wavy-line>`.
- Technical: `<fingering>` for keyboard.
- **Balance.** Every start has a matching stop with the same number (tie/tied,
  slur, wavy-line, tuplet, ending) -- an unbalanced pair silently vanishes on
  round-trip.

### 5.8 Tuplets -- dual encoding

`<time-modification><actual-notes>3</actual-notes><normal-notes>2
</normal-notes></time-modification>` on EVERY tuplet note (the arithmetic), plus
`<tuplet type="start"|"stop" bracket=... show-number=...>` in `<notations>` on
only the FIRST and LAST notes (the printed bracket). This is why divisions must
carry the factor 3 (section 5.3). Nested tuplets use `<tuplet number="k">`
levels. A tuplet bracket crossing a system break is drawn on both sides given
the balanced start/stop.

### 5.9 Grace notes

`<grace slash="yes"/>` (acciaccatura, slashed) or without (appoggiatura); the
grace note has NO `<duration>` -- adding one breaks the backup arithmetic. Beam
grace groups like real notes. (The composed surface carries no grace notes in
the current idiom; this contract stands for when it does.)

### 5.10 `<direction>` -- tempo, dynamics, words

Measure-level, between notes in time order, with `placement` and (for grand
staff) a `<staff>` child so a between-staves dynamic lands correctly.

- **Tempo (section 10.4) -- BEAT UNIT DEPENDS ON METRE.** For a SIMPLE metre
  (2/4, 3/4, 4/4, cut-C): `<metronome><beat-unit>quarter</beat-unit>
  <per-minute>N</per-minute></metronome>` (half for cut-C). For a COMPOUND
  metre (6/8, 9/8, 12/8): the beat is a DOTTED quarter --
  `<metronome><beat-unit>quarter</beat-unit><beat-unit-dot/>
  <per-minute>N</per-minute></metronome>`. Plus `<words>Andante</words>` and
  `<sound tempo="N"/>` so playback moves. When `tempo_term is None`, emit the
  metronome direction WITHOUT `<words>` (operator ruling 2026-07-03, section
  10.4: the page always carries a tempo; the word is never fabricated).
- Dynamics (sparse, mostly editorial in Baroque): `<dynamics><p/></dynamics>` +
  `<sound dynamics="N"/>`; hairpins `<wedge type="crescendo"/>...stop`.

### 5.11 `<lyric>` and the analysis overlay

`write_musicxml(extended=)` (default `False`) opts in ONE analytical `<lyric>`
line: line `"1"`, the scale degree of every sounding note, from
`NotatedNote.degree` (`mx_note._lyrics`). Rests carry no lyric. That is the
whole of the score's own lyric channel; the old spec's phrase-label (`"2"`)
and cadence-label (`"3"`) lines are not written (section 14).

The ANALYSIS (annotation.md) travels as `<direction>` marks, never as
`<lyric>`: `write_musicxml(annotation=)` (off by default; `engrave_score`'s
`annotate_musicxml`) places the tonal journey and boundary marks above the
treble and the harmonic grid's per-bar roman numerals below the bass, all on
one part (`output.annotation_mx`). The `<lyric>` analysis sink was retired on
2026-07-09 because its import broke MuseScore; the `<direction>` overlay
replaced it (operator ruling 2026-08-24), so an annotated `.mxl` still imports
cleanly. With no annotation the `.mxl` is the clean urtext.

### 5.12 `<barline>` -- section 10.3.

### 5.13 Round-trip invariant checklist (asserted before write)

1. Measure-duration invariant (section 5.6), including anacrusis/short-final
   bar lengths (section 10.5).
2. `<backup>` never exceeds the cursor (section 5.6.2).
3. Divisions holds every subdivision as an integer.
4. Every start has a matching stop with matching number.
5. `<alter>` never contradicts `<accidental>`.
6. Keyboard = one part / two staves / brace-on-single-part.
7. Grace notes carry no duration; chord members carry `<chord/>` and do not
   advance the cursor.
8. Ties/tuplets/beams dual-encoded (sound + print); per-level `<beam number>`
   states balance.
9. `<measure>` and `<note>` element order follows the schema.

---

## 6. LilyPond backend -- the finish

Direct emission, NOT `musicxml2ly` from the file of section 5. Direct wins on
the two loudest domains:

- **Cross-staff beaming.** MusicXML records each beam per note tied to a staff
  number; across staves the importer fragments the beam, mis-places `\change`,
  and flips stems. LilyPond's native model -- one voice, `\change Staff`, one
  `[...]` group with `Beam.positions` -- is a single beam angled by hand.
  Section 9.
- **Accidental spelling.** In LilyPond the note NAME is the spelling (`cis` vs
  `des`); emitting `gis` for a leading tone makes it unlosable, whereas
  musicxml2ly normalises enharmonics and can turn a G-sharp leading tone into
  A-flat.

The backend reads the SAME `(NotatedNote, LayoutTag)` stream; it does not read
the MusicXML file.

### 6.1 File skeleton

`\version` FIRST (governs `convert-ly` and syntax). `\header` with `tagline =
##f` (kill the LilyPond footer). A shared `global = { \key ... \time ... \tempo
... }` spliced into both staves so key/time/tempo cannot drift between hands.
`\score` wraps a `\new PianoStaff << \new Staff = "up" ... \new Staff = "down"
... >>` (grand staff) or one `\new Staff` per voice inside a `\new
StaffGroup`, with each shared-body run wrapped in its own `\new PianoStaff`
(one_per_voice, #0401), or ONE `\new Staff = "solo"` carrying every voice in
the clef A1 marked (single_staff). `\layout`
and `\paper` carry the optical settings (sections 6.7, 6.8). The staff NAMES
(`"up"`, `"down"`) are load-bearing anchors for `\change Staff`.

### 6.2 Brace, clef, key, time, part-name suppression

`PianoStaff` draws the BRACE (`SystemStartBrace`) and run-through barlines; a
bare `StaffGroup` would draw a bracket (wrong for keyboard). `\clef
treble`/`bass`, `\key c \major`/`\key a \minor`, `\time 4/4`. Suppress the
instrument name on solo keyboard (`\set PianoStaff.instrumentName = ##f`).

### 6.3 Multi-voice, stems, chords, spelling as input

- Two voices in one staff: `<< { \voiceOne ... } \\ { \voiceTwo ... } >>`.
  `\voiceOne` forces stems up, `\voiceTwo` down. BUT stem direction is owned by
  A2 (physical position, section 3.4), so where A2 opposes a crossing the
  backend emits explicit `\stemUp`/`\stemDown` overriding the `\voiceOne/Two`
  default, mirroring A2 exactly (the backend never re-decides).
- **Cross-migrated voice on an occupied staff** (section 3.3): the visitor
  arrives from its home `Voice` context via `\change Staff`, so it is never a
  second native `\\` block. The voice setting is therefore emitted INLINE and
  per-note -- `\voiceOne`/`\voiceTwo` opens on the note where a staff-bar cell
  becomes shared and `\oneVoice` closes it -- keyed off the SAME
  `voice_number`/`staff_index` the MusicXML `<voice>` consumes (A007), so both
  backends realise one numbering. A voice setting re-defaults the stem, so the
  explicit `\stemUp`/`\stemDown` is re-asserted after it. Without this LilyPond
  warns `needs a \voiceXx or \shiftXx setting` and the columns collide
  (finding 0143).
- Single voice: let the auto stem engraver decide; emit explicit
  `\stemUp/\stemDown` ONLY to serve a cross-staff beam or a deliberate
  voice-leading break (mirror A2 exactly).
- **Chord** (section 3.10): `< gis b dis >4` -- the members inside `< >`, one
  duration, one stem.
- Spelling: emit the note name from `letter/alter` (`gis`, `aes`, `fisis`,
  `ceses`). The spelling is in the NAME.

### 6.4 Ties, slurs, phrasing -- three distinct spanners

- `~` = TIE, same pitch, one sustained sound. Direction via
  `\tieUp`/`\tieDown` mirroring the tie-placement rule (section 5.7).
- `( ... )` = slur, different pitches (articulation/legato). Placement via
  `\slurUp`/`\slurDown` mirroring section 5.7.
- `\( ... \)` = phrasing slur, a separate spanner nesting OVER slurs -- the
  editorial phrase arch. Never conflate. **Editorial vs composer distinction:**
  the source model carries NO articulation/slur data, so every slur this system
  draws IS editorial -- there is no composer slur to contrast against. The
  dashed-vs-solid distinction is therefore NOT emitted (there is no upstream
  flag to drive it, and drawing all slurs solid-editorial is correct for an
  unmarked urtext surface). If a future source field carries composer slurs,
  the editorial ones become dashed (`\phrasingSlurDashed`); until then, none are
  drawn beyond what the source declares (which is none).

### 6.5 Rests

Single-voice: default rest (middle line). Shared-staff voices: `\voiceOne`
raises the rest, `\voiceTwo` lowers it (the offset the section 3.9 rule wants).
Whole-bar rest: `R1` (or the metre's whole-bar multiplier), centred.

### 6.6 Accidentals -- A5 OWNS the glyphs; suppress LilyPond's engraver

The draft's `\accidentalStyle modern` leaves LilyPond's automatic accidental
logic ACTIVE, fighting the A5 state machine (two authorities for one decision).
Resolve by making A5 the sole authority (chosen over "LilyPond owns them"
because A5 already implements the per-`(letter,octave)`-per-voice urtext rule
and both backends must agree). Concrete mechanism (amended 2026-07-03: no
`\accidentalStyle Score.none` exists in LilyPond -- the draft named a style
that is not in the engine's style set): empty the automatic rules,
`\set Staff.autoAccidentals = #'()` and `\set Staff.autoCautionaries = #'()`,
then print EXACTLY the glyphs A5 decided via explicit `!` (force accidental)
and `?` (courtesy/cautionary) suffixes. LilyPond then draws neither more nor
fewer accidentals than A5's `LayoutTag.accidental`/`courtesy` specify. This
is the fix for H1.

### 6.7 Beaming as input

Auto-beaming OFF (`\autoBeamOff`); emit manual beams from `LayoutTag`. The
primary beam is the `[ ... ]` bracket; the per-level secondary subdivision
(section 3.6) is emitted with `\set stemLeftBeamCount`/`\set stemRightBeamCount`
at each beat boundary inside the bracket, so the sixteenth beam breaks at the
beat while the eighth beam runs through -- the LilyPond mechanism for the same
per-level state MusicXML expresses with `<beam number="2">`. Beam slope on
cross-staff and steep runs set by `\once \override Beam.positions` from the
quantised slope (section 3.6).

### 6.8 Optical spacing and the engraved look

`\override Score.SpacingSpanner.common-shortest-duration = #(ly:make-moment
1/16)` plus `uniform-stretching = ##t` gives the even engraved horizontal
rhythm; `NoteSpacing.space-to-barline` tunes the pre-barline gap. Emmentaler
(LilyPond's plate-engraving music font) is the default and is WHY the output
reads as engraved -- keep it. The TEXT face (amended by operator ruling
2026-07-03, supersedes the draft's Edwin serif): `NOTATION_TEXT_FONT`
("Optima nova LT Pro Light") at NORMAL weight, set via `set-global-fonts`
plus a normal-weight `bookTitleMarkup` (the stock titling is bold); the
MusicXML backend carries the same face in `<defaults><word-font>` and on
every positioned credit so both renders agree. `\paper` justifies systems (`ragged-right = ##f`),
`\version`-pinned page furniture.

---

## 7. Rhythm, beaming, tuplets, ties (revealing the metre)

Owned by `rhythm_split.py` (durations -> tied symbols) and A3 (beaming). The
rule across all of it: note values, ties, and beams must SHOW the beat -- the
reader must SEE the downbeat.

- **Notated values (not tick length).** A sound crossing a beat boundary is
  written as tied values each revealing its beat; never a single value that
  hides the mid-bar. In 4/4 a sound from the "and of 1" to beat 3 is
  8th-tied-to-quarter-tied-to-quarter so the mid-bar and beat 3 are visible.
- **WHICH metres are compound is `theory.metre.is_compound_metre`'s answer**,
  and this layer imports it (finding #0476, operator ruling 2026-09-21).
  `rhythm_split` carried a second, private grouping test that made 3/8
  COMPOUND -- one dotted-quarter beat to the bar -- while every other reader
  read it as SIMPLE TRIPLE, three eighth beats. Settled on the convention: a
  compound numerator is 6, 9 or 12. So a 3/8 bar's VALUES now reveal the
  eighth and its rows mirror 3/4's halved (a quarter on beats 1-2; attacked,
  the quarter syncopating from beat 2), exactly as 3/2's mirror 3/4's doubled.
  Its beam TABLES are unchanged and stay in section 3.6 -- one primary group
  from the barline, no within-bar sixteenth break -- so a 3/8 bar still beams
  as one group. Its beam GROUPING does move, because group construction reads
  the beat from this layer: a beam bridges an internal rest only within one
  beat, so in 3/8 that bridge narrows from the whole bar to one eighth. This is
  3/4's behaviour halved, 3/4 having the same single primary group and a
  quarter-beat bridge.
- **Ties across the barline** are mandatory for a sound crossing the bar
  (section 3.9); D008-clean per section 2.6.
- **Dotted rhythms** spelled to the beat; a dot carrying a note across a beat
  boundary is re-spelled as tied notes.
- **Tuplets** carry a bracket+number where the beam does not already make the
  grouping unambiguous; omitted when the beam defines the group.
- **Rest consolidation** up to the beat/bar boundary, but NEVER a rest that
  hides the metre (a half-bar rest in 4/4 shows the beats where convention
  requires; a whole-bar rest is the centred whole-rest glyph, section 3.9).
- **Beaming** per section 3.6: half-bar primary groups in C with per-beat
  secondary subdivision, mid-bar break sacred, beamlets point into their beat,
  quantised slopes.

`VALID_DURATIONS` (from `theory.sg_constants`) and
`theory.harmony.degrees_to_midi_with_octave` own the duration/degree arithmetic
this layer relies on (L005/L006). `rhythm_split.py` uses the SAME greedy
beat-revealing split as the episode renderer (A007 -- reuse, do not fork).

---

## 8. Ornaments, articulations, slurs

- **Signs, not realisations.** A trill is `tr`/the wavy line, a mordent the
  zigzag, a turn the S, an appoggiatura a small grace note -- engrave the SIGN,
  leave realisation to the player. A written-out trill screams MIDI and is
  forbidden. (The composed prelude has NO humanisation ornaments; humanisation
  labels are post-engraving, S001, and never reach the writer.)
- **Placement by voice/stem.** Upper-voice ornament signs go above, lower-voice
  below; staccato dots / tenuto lines sit opposite the stem. Marks nudge to
  clear slurs, beams, fingering (collision-resolved by the engine; the writer
  places by voice, the engine finishes).
- **Turn position:** a turn OVER a note (`<turn>`) sits centred above; a turn
  BETWEEN two notes (`<delayed-turn>`) sits after the first -- distinct
  encodings (section 5.7), not one glyph nudged.
- **Accidentals on ornaments** via `<accidental-mark>` (MusicXML, section 5.7)
  / `\pitchedTrill` (LilyPond).
- **Slurs vs ties vs phrase marks** (section 6.4 / 5.7): a tie connects same
  pitches and hugs the noteheads, curving away from the stem; a slur connects
  different pitches, attaching at the notehead away from the stem; the phrase
  mark is a separate layer. Curves are asymmetric and length-proportional
  (longer = flatter), bending around obstacles -- the engine draws them; the
  writer must never emit a tie where a slur belongs or vice versa.

The planner may choose a written-out ornament or an ornament sign. A
written-out ornament is ordinary composed score material: its notes are
checked, engraved and played exactly once. A dedicated ornament producer
may use the score's 1/64 engraving grid. The ordinary subject and episode
generation lattice remains at 1/16.

A signed trill, turn, inverted turn, lower mordent or upper mordent stays attached to its host note through
engraving. MusicXML and LilyPond emit the sign on its attack, including
when the host is split into tied pieces. The shared MIDI expansion sounds
it inside the host's time before branching into mechanical and humanised
MIDI. The note CSV carries the host event; the engraved score carries the
sign. Audio rendering consumes MIDI in which the sign has already been
expanded. Replay uses the same expanded input. A written-out gesture
carries no sign for the same ornament. For example, the cadential-trill
policy signs the penultimate soprano note only when the template has not
written it out.

---

## 9. Cross-staff keyboard engraving

The crown jewel. A figure sweeping across the register divide uses cross-staff
notation, NOT a wall of ledger lines (the loudest "MIDI import" tell after
spelling and beaming).

- The A4 flag (section 3.7) marks the beam group. MusicXML realises it by the
  cross-staff note carrying the other `<staff>` value within one `<voice>`
  (section 5.5). LilyPond realises it as one voice that migrates:
  `c16 [ e g \change Staff = "up" c e g c e ]` -- one `[...]` beam bracket
  enclosing the `\change`, so LilyPond draws a SINGLE `Beam` grob across the
  brace.
- Stems forced toward the beam (`\stemUp`/`\stemDown` set by A2, restored
  `\stemNeutral` after); slope by hand where the auto-slope reads badly across
  the gap: `\once \override Beam.positions = #'(-4.5 . -2)`. For a beam that
  must physically reach across, `\override Stem.cross-staff = ##t`.
- Prefer cross-staff or a clef change (section 10.1) over ledger pileups and
  over `8va`. The migration TRIGGER is `config.ledger_limit` (section 3.3) --
  the SAME number quoted as "beyond N ledger lines" here and in section 10.1,
  now a single named constant, not two prose values.
- **`8va`/`8vb`.** Rare in Baroque keyboard idiom and NOT supported: there is no
  `LayoutTag` octave-line field and no octave-line emission. A passage that
  would genuinely want `8va` (very rare) is instead handled by clef change or
  cross-staff; if a line exceeds `ledger_limit` on BOTH staves simultaneously
  (unreachable in this idiom), A1 ASSERTS ("line at bar B exceeds ledger_limit
  on both staves -- 8va would be required but is unsupported; the register is
  out of the keyboard's engravable range"), rather than silently piling ledger
  lines. Declaring it unsupported with an assert is the honest position, not a
  silent gap.
- The voice keeps its musical identity across the brace -- a note played by the
  left hand but drawn on the treble staff still belongs to its voice (D011).

---

## 10. Page furniture

### 10.1 Clefs and clef changes

Change clef on a staff when a line would exceed `config.ledger_limit` ledger
lines (the same trigger as A1's migration, section 3.3) to keep it on the staff
(a left-hand climb goes to treble temporarily). The change sits just before the
note that needs it, printed SMALL (`<clef ... size="cue"/>` / LilyPond
`\clef "treble"` at a reduced size), and reverts as soon as the line returns.
**End-of-system restatement:** when a clef change lands at a system break, the
NEW clef is also restated small as a courtesy at the END of the preceding
system (the renderer does this given the clef change position; the writer
places the change one note early so the courtesy lands). Driven by A1's
`clef_here` tag. Prefer a clef change or cross-staff (section 9) over an 8va.

### 10.2 Key and time signatures

- The KEY SIGNATURE changes only for an EXTENDED key-area change, never for a
  short tonicisation (handled with accidentals, section 4). The printed
  key-signature spans are `ScoreHeader.key_regions` -- derived from the formal
  plan's stable regions, NOT from every `HarmonicSlot.local_key` (which
  modulates transiently). A cautionary key signature prints at the END of the
  system before a mid-piece key change; explicit cancelling naturals precede
  the new signature per section 5.3 (A5 emits them so both backends agree).
- Time signature from `header.metre`; C / cut-C print the glyph (section 5.3).
  First-bar order: clef, then key signature, then time signature.

### 10.3 Barlines and endings

- Thin single barline normally; thin-thick `light-heavy` FINAL barline at the
  end (NOT automatic -- must be emitted). Double thin `light-light` at major
  structural / key-change points -- sourced from `ScoreHeader.span_marks`
  (structural bar indices) and `key_regions` (key changes), NOT guessed. This
  wires the "structural points" rule to a header field (fixes the orphaned
  rule).
- Repeats: `<repeat direction="forward">` on the `location="left"` barline of
  the measure where the repeat begins; `direction="backward"` on the
  `location="right"` barline where it ends (swap them and both tools mangle the
  repeat). Repeats are performance, not composition (A004) -- emitted only when
  the source declares a repeated span.
- Endings (voltas): `<ending number="1" type="start">` on the left barline,
  `type="stop"` on the right; second ending `number="2"`. Every start pairs with
  a stop, or LilyPond's `\repeat volta` never closes.

### 10.4 Tempo and expression text

`tempo_term`/`tempo_bpm` from #0065 (`engraved_tempo_marking`): print the WORD
with the metronome mark, `Andante (quarter = N)`. **Amended by operator ruling
2026-07-03 (supersedes the draft's "when `tempo_term is None`, print
NOTHING"): the page ALWAYS carries a tempo.** When the affect names no term,
the writers print the metronome mark ALONE (`quarter = N`) -- the WORD is
still never fabricated (#0065's anti-fabrication core stands; the number is
playable fact either way). The planner helper `engraved_tempo_marking` keeps
its word-or-None contract; only the page behaviour changed.

**Compound-metre correction (fixed the inherited #0065 bug; the draft's
statement, kept as the record).** The delivered
`engraved_tempo_marking(tempo_term, tempo_bpm, metronome=False)` in
`src/planner/tempo.py` hard-coded the quarter-note glyph (`_QUARTER_GLYPH`) in
its metronome string, so for 6/8, 9/8, 12/8 it printed "quarter = N" when
the beat is a DOTTED quarter -- wrong for every compound-metre piece (which
section 3.6 supports). The draft offered two fixes and required one:
(a) extend `engraved_tempo_marking` to take the metre and select the beat-unit
glyph (dotted-quarter for compound), correcting the helper at source (preferred,
D008 fix-at-source); or (b) the writer wraps it -- calls it with `metronome=False`
to get the WORD only, and emits the `<metronome>` element itself with the
correct `<beat-unit>`+`<beat-unit-dot/>` per section 5.10. The spec mandates
option (a) if the helper is touchable in the same change, else (b); it does NOT
consume the helper's metronome string uncorrected. Positioned above the top
staff, left-aligned to its beat, house font. Editorial additions bracketed or
dashed.

**Resolution (built 2026-07-03, option (a) plus one correction).** The
helper (`src/planner/tempo.py`, `engraved_tempo_marking(tempo_term,
tempo_bpm, metronome=False, metre=None)`) takes a `metre` keyword (default `None` keeps every existing caller);
the beat-unit/rate arithmetic is `theory.tempo_notation` (`metronome_unit`,
`metronome_per_minute`), ONE authority shared by the helper and both
writers -- in theory because the planner and the output edge may each only
import DOWN (A009; the writers never import `src/planner/`, they print
`header.tempo_term` directly, which IS the helper's word). The correction
the draft missed: the printed NUMBER is the rate of the displayed beat
unit, not the raw quarter bpm -- a compound metre shows the dotted-quarter
rate (2/3 of the quarter bpm), alla breve the half rate. `<sound tempo>`
keeps the quarter bpm (MIDI semantics).

### 10.5 Anacrusis / pickup (fixes the on-sight computer verdict)

Many Baroque pieces begin with an upbeat. `ScoreHeader.anacrusis` (whole-notes)
is nonzero for a pickup.

- **First measure is partial.** MusicXML: emit the first `<measure
  number="0" implicit="yes">` whose note durations sum to `anacrusis` (NOT a
  full bar padded with rests -- that padded full first bar is the instant
  computer verdict). LilyPond: `\partial` with the pickup's note value before
  the first note.
- **Compensating short final bar.** The final bar is shortened by `anacrusis`
  so the piece's bar-sum is whole: `final_bar_length = full_bar - anacrusis`.
  The measure-duration invariant (section 5.6.1) uses each bar's ACTUAL length
  (anacrusis, full, or short-final), not `divisions*4*num/den` blindly.
- Bar NUMBERING: the anacrusis is bar 0 (implicit); the first full bar is bar 1
  (1-based per project convention). `NotatedNote.bar` reflects this.

---

## 11. Testing and acceptance

Every unit ships positive+negative technical AND positive+negative musical
tests (E004); coverage is branch + mutation (E005); each checker ships a
fixture it REJECTS (E007 -- a validator that never fails proves nothing). Tests
are specced before code (E003).

### 11.1 The layout validator -- `check_layout` (REJECT fixtures)

`layout_check.check_layout(notes, tags, header, config)` asserts the tag stream
is well-formed and MUST REJECT each of:

1. **Flicker clef** -- a single passing note above the divide tagged to the
   other staff (min-dwell AND ledger_limit violated). REJECT.
2. **Wrong-direction shared-staff stems** -- two engraving voices on one staff
   both stems up, OR the physically-lower note stemmed up at a crossing (fails
   the physical-position rule, section 3.4). REJECT.
3. **Beat-straddling primary beam** -- a `beam_group` crossing the 4/4 mid-bar.
   REJECT.
4. **Missing secondary-beam break** -- a 4/4 half-bar sixteenth beam with NO
   `level 2` break at the interior beat (over-run secondary beam). REJECT.
5. **Per-quarter over-beaming** -- 4/4 continuous sixteenths split into four
   quarter-length `beam_group`s instead of two half-bar groups. REJECT.
6. **One-note beam** -- a `beam_group` of a single note. REJECT.
7. **Unflagged cross-staff group** -- a beam spanning both staves with
   `cross_staff=False`. REJECT.
8. **Twice-printed accidental** -- the same `(letter,octave)->alter` glyph
   printed twice in one bar/voice with no intervening change. REJECT.
9. **Suppressed cross-relation** -- a per-staff (not per-voice) map that drops
   a deliberate cross-relation's accidental. REJECT.
10. **Carpet-bombed courtesy** -- a natural on every note-after-barline
    regardless of ambiguity. REJECT.
11. **Ungrouped same-voice chord** -- two notes at the same `(onset,voice,
    duration)` with neither `chord_head`/`chord_member` set. REJECT.
12. **Padded anacrusis** -- an upbeat piece whose first bar is full-length with
    leading rests instead of `implicit="yes"`/`\partial`. REJECT.
13. **Quantised-slope violation** -- a beam slope exceeding the cap / not on a
    `slope_quantum` multiple. REJECT.
14. **Length/order mismatch** -- `len(tags) != len(notes)` or a tag whose note
    index is out of order. REJECT.

Plus: determinism (same input -> byte-identical tags, twice), purity (no input
mutated), and a mutation guard (deliberately breaking a pass's rule flips at
least one assertion).

### 11.2 Staff-layout positive tests (from #0064)

- 2-voice invention with a voice crossing -> crossing note on the expected
  staff; stems disambiguate by PHYSICAL POSITION (the lower-sounding note stems
  down even when it is the "upper" voice by identity).
- Single passing note above the divide -> stays on home staff (min-dwell +
  ledger_limit honoured; REJECTS a layout that migrates it).
- 3-voice keyboard fugue -> one 2-staff braced part with register distribution
  (NOT three parts).
- Consort scoring (distinct bodies) -> one staff per voice, grand staff NOT
  applied.

### 11.3 Spelling tests (the #1 tell -- REJECT fixtures)

- The letter-arithmetic: degree 3 in `Am` -> letter `C`; degree 7 in `Am` with
  the raised leading tone -> `G#` (letter `G`, alter +1), NOT `Ab`.
- V/ii in C -> the leading tone spells `C#`, and a fixture spelling it `Db` is
  REJECTED.
- Am ascending line -> `F# G#`; the same descending line -> `G natural F
  natural`; a `G#` on the descent is REJECTED (this exercises the REUSED
  `spell_line`, proving the letter layer did not fork/override it).
- Chromatic passing tone rising C->D spells `C#`; the same pitch falling D->C
  spells `Db`.
- Leap into an applied-dominant leading tone -> spelled sharp-side by FUNCTION
  regardless of leap direction (function outranks direction, section 4.1a); a
  direction-only spelling is REJECTED.
- Repeated altered pitch (C# C# C#) -> all three spell `C#` (first-occurrence
  held); a fixture respelling the repeats is REJECTED.
- Sharp-side tonicisation needing `F double-sharp` -> emitted, not
  enharmonically simplified.
- A required TRIPLE accidental -> ASSERTS (section 4.1b), does not clamp or
  simplify.
- Deliberate cross-relation (`F natural` vs `F#` across voices on one staff) ->
  both preserved by per-voice A5 state; a fixture that respells or suppresses
  one is REJECTED.
- Courtesy sub-pass (under `courtesy_on` only): present where a player
  stumbles (including the different-octave same-letter case), absent
  otherwise -- both directions have a REJECT fixture. On the production path
  (L027) any courtesy tag is REJECTED by `check_no_courtesy`.

### 11.4 Tempo tests (from #0065, delivered)

- Non-None term, SIMPLE metre -> page shows `term (quarter = N)`; MIDI
  `set_tempo` matches the derived bpm.
- Non-None term, COMPOUND metre (6/8, 12/8) -> page shows `term (dotted-quarter
  = N)` with `<beat-unit>quarter</beat-unit><beat-unit-dot/>`; a `quarter`
  beat-unit is REJECTED (this is the fixture that catches the inherited #0065
  bug).
- Unmarked piece -> `tempo_term is None` prints the metronome mark ALONE
  (operator ruling 2026-07-03); a fabricated term is REJECTED.

### 11.5 Unit-validation tests (section 2.5)

- A `Note` whose onset or duration is off the 1/64 `SCORE_GRID` ASSERTS
  (never quantised, D008).
- A non-positive duration ASSERTS.
- A note outside the piece span ASSERTS (R016).
- A grid-aligned cadential broadening or suspension-merged sum outside
  `VALID_DURATIONS` is ACCEPTED and split by `rhythm_split` into engravable
  tied symbols (`VALID_DURATIONS` membership is not the invariant).

### 11.6 MusicXML round-trip tests (section 5.13)

One test per invariant: measure-duration (incl. anacrusis/short-final),
backup-not-negative, integer divisions, balanced start/stop pairs, `<alter>` vs
`<accidental>` non-contradiction, one-part/two-staves keyboard, durationless
grace, chord `<chord/>`-and-no-advance, dual-encoded tie/tuplet, per-level
`<beam number>` states, element order. Plus: the emitted file validates against
the MusicXML 4.0 XSD, and `musicxml2ly` compiles it without error.

### 11.7 LilyPond tests

The emitted `.ly` compiles under the pinned `\version` without error; a
cross-staff beam produces one `Beam` grob (not fragments); a `gis` leading tone
survives to the printed glyph (not respelled); `\set Staff.autoAccidentals =
#'()` + explicit `!`/`?` reproduces A5's glyph set EXACTLY (no LilyPond-added or
-dropped accidental).

### 11.8 The by-eye expert gate -- a NAMED mechanism (E007, not a placeholder)

The "fools the experts" bar (section 1) needs a reviewer, and the operator does
NOT read notation (he judges by ear). This gate is therefore made CONCRETE, not
left as "the operator's stand-in reviewer" (which names no one):

- **Primary mechanism (automatable, no human required to GATE the build):** the
  emitted `.ly`/`.mxl` is rendered to PDF/PNG (LilyPond / MuseScore
  headless) and diffed against a set of REFERENCE engravings -- hand-set urtext
  excerpts (Henle/Baerenreiter public-domain pages) transcribed to a reference
  `.ly` and rendered identically. The gate is a structured image/element diff on
  the known-hard features (beam grouping, accidental placement, cross-staff
  beams, rest centring, anacrusis), each a falsifiable check. This is the
  build-gating mechanism at rung 4; it needs no music-reading human.
- **Escalation to a human reviewer (D014, honestly deferred, not a
  placeholder):** the SUBJECTIVE "would this fool an expert" judgment that the
  image diff cannot make is a D014 deferral with a named escalation path: a
  qualified engraver (a contracted human reviewer, NOT the operator) is
  commissioned for a one-time sign-off of the rung-4 output BEFORE the LilyPond
  finish is declared done. Until that reviewer is engaged, the LilyPond backend
  ships as "passes the automated reference diff; expert human sign-off pending
  (D014)" -- an honest deferral with the escalation named, not a green gate.

The gate applies to the LilyPond finish (build rung 4, section 12), not the
MusicXML floor (which is gated by the XSD + `musicxml2ly` oracle, section 11.6).

---

## 12. Build order and deferrals

Ordered as a prerequisite ladder (each rung shippable and falsifiable):

0. **`spelling` (the letter engine) + `rhythm_split` + unit validation in
   `score_source`.** This is its OWN rung, not one of three co-equal helpers
   (the draft under-scoped it): the letter-choice algorithm (section 4.1) over
   the REUSED `spell_line`, with the full section 11.3 spelling REJECT fixtures
   (letter arithmetic, applied-dominant, melodic-minor reuse-proof, double
   accidental, triple-assert, cross-relation, courtesy) and the section 11.5
   unit-validation fixtures. No resolver, no writer yet. The spelling engine is
   the #1 tell and the largest new logic; it is verified alone first.
1. **`score_source` complete + `rest_fill` + `chord_group`.** The normalised
   `NotatedNote` stream: unit validation (rung 0), spelling (rung 0), gap-fill
   rests, same-voice chord grouping, tie-splitting. Tested against the compose()
   `Note`+grid input (section 2.4), the one path every genre, the prelude
   included, arrives by.
2. **`staff_layout` (+ passes A0-A5) + `layout_check`.** The resolver and its
   REJECT validator (sections 11.1, 11.2). MVP rung of #0064: grand-staff
   policy, home-staff assignment, hysteresis + min-dwell + ledger_limit, stems
   (physical-position), half-bar beat-semantic beaming with per-level secondary
   subdivision. Pure, deterministic (A005/A008).
3. **`musicxml_writer` (4.0).** The interchange FLOOR -- exercises every
   resolver tag, validates against the XSD + `musicxml2ly` (section 11.6).
   Consumes the corrected `engraved_tempo_marking` (#0065, section 10.4).
4. **`lilypond_writer`.** The finish: direct emission, cross-staff beams,
   spelling-as-input, `\set Staff.autoAccidentals = #'()`, optical spacing, Emmentaler
   (sections 6, 9). Gated by the automated reference diff; expert human sign-off
   deferred (section 11.8, D014).

**Deferred (D014 -- each carries an escalation reference):**

- **Cross-staff BEAMING (as opposed to cross-staff note placement).** Rungs 2-3
  may clef-place or ledger-place a straddling figure; the single-beam-across-the
  -brace finish is rung 4. Escalation: #0064 section 4, this spec section 9.
- **3+ voice keyboard register distribution.** Rungs 2-3 handle the 2-voice
  grand staff and the "3-voice fugue is one 2-staff part" policy; distributing
  3+ SIMULTANEOUS voices ACROSS the two staves optimally is rung-4 polish.
  Escalation: #0064 shipping ladder.
- **Constant calibration (`min_dwell`, `hysteresis`, `ledger_limit`,
  `slope_quantum`).** Eye-sized constants; tuned against rendered output at rung
  2, then pinned by a calibration test (like the exposure threshold in #0062).
  Escalation: #0064 section 3.3.
- **M008 pass-size escalations.** If `accidental_state.py` or `beam_assign.py`
  overrun the 80/30 caps after the section 2.3 decompositions, split
  `courtesy.py` / `beamlets.py`. Escalation: section 2.3. (Resolved at build:
`courtesy.py` was split out; the beamlet hooks stay in `beam_assign.py`.)
- **Expert human sign-off of the LilyPond finish.** Section 11.8; a contracted
  engraver, not the operator.
- **Syncopation/hemiola cross-beat beaming beyond the flag.** The source-flag
  mechanism is specced (section 3.6); per-idiom flag population is a generator
  concern. Escalation: section 3.6.

---

## 13. Doc-drift note (E002)

This spec SUPERSEDES `docs/Tier4_Specs/musicxml_writer.md` and must be
reconciled in the same commit that adopts it (or a finding filed,
E002/CLAUDE.md Documentation):

1. **Module path MOVE (an interface event -- was omitted from the draft).** The
   old spec and #0065's Resolution locate the writer at TOP-LEVEL
   `src/musicxml_writer.py`. This spec RELOCATES it to `src/output/musicxml_writer.py`
   and adds sibling modules under `src/output/` (currently `src/output/` holds
   only `_par_test` fixtures -- the package dir must be created). Any import,
   finding scope line, or doc naming `src/musicxml_writer.py` is updated to the
   `src/output/` path in the same commit (M006/E002 path-drift).
2. **Voice->part mapping** (old "Voice-to-part mapping") is replaced by the
   policy branch (section 3.2): keyboard = one part / two staves; only
   `one_per_voice` scoring keeps voice->part.
3. **Divisions = 16 / reject-32nds** (old "Divisions") is replaced by
   divisions = 96 (section 5.3); the `NotImplementedError` 32nd path is removed.
4. **MusicXML 3.1 -> 4.0** (section 5.1).
5. **`pitch_to_step_octave_alter` is DEMOTED to sounding-pitch-only.** The old
   spec's sharps-only `pitch_to_step_octave_alter(pitch) -> (step, octave,
   alter)` is a behavioural demotion: it now feeds ONLY the sounding-pitch
   fallback and is NEVER the source of the SPELLING. The spelling comes from
   `NotatedNote.letter/alter` (section 4). This is a documented behaviour change
   to a documented function -- a drift entry, not a passing mention.
   (Historical: the build went further and retired the function; the sounding
   pitch is `NotatedNote.midi`, and the letter vocabulary lives in
   `output/pitch_letters.py` and `output/ly_pitch.py`.)

**Reactivated / consumed findings:**

- #0064 (`superseded`) -- this spec REACTIVATES its parked staff-layout resolver
  design (it was parked pending a writer existing; the writer is now being
  built).
- #0065 (`implemented`) -- delivered PURE planner functions only (no writer, per
  its Resolution). This spec CONSUMES `engraved_tempo_marking`/`derive_tempo_bpm`,
  and CORRECTS the compound-metre beat-unit bug in `engraved_tempo_marking`
  (section 10.4) in the same change or by wrapping.

**Delivered helpers reused (A007):** `key_to_fifths` (now
`output/key_notation.py`), `duration_to_divisions` (at the new 96 divisions,
`output/mx_support.py`), the analytical degree `<lyric>` line (section 5.11),
and the theory-tree raise engine `theory.grid_harmony.spell_line`/`spell_lines`,
applied upstream at emission; `spelling.py`'s letter layer reads its output
and never re-invokes it (section 4). `theory.grid_harmony.slot_at` serves the
output package where it needs the grid slot (`output/ornament_realise.py`).
`pitch_to_step_octave_alter` was retired (item 5 above). The rhythm layer's
composition-grid `VALID_DURATIONS` comes from `theory.sg_constants`, distinct
from the wider composed set in `common/constants_duration.py`.

---

## 14. Build reconciliation (2026-07-03) -- the shipped shape

Built to rung 4 in one change; every deviation from the draft is either
amended in place above (sections 2.5, 2.7, 3.6, 4, 6.6, 10.4) or recorded
here (E002: the doc moves with the interface, same commit).

**Module decomposition (M008).** The section 2.3 table's one-file-per-pass
held; the two writers and A1 needed the pre-authorised splits:
`layout_types.py` (LayoutTag/BeamLevel/LayoutConfig -- breaking a
staff_layout <-> beam_assign import cycle), `beam_units.py` (metre tables +
the ONE group-construction authority), `staff_excursion.py` (A1's
hysteresis/dwell/commit mechanics), `courtesy.py` (the pre-planned A5
split), `layout_check_rules.py` (validator half), `bar_geometry.py`
(anacrusis-aware bar arithmetic), `pitch_letters.py`/`key_notation.py`/
`staff_geometry.py` (letter, signature, staff-coordinate vocabulary),
`mx_support/mx_note/mx_measure` + `musicxml_writer`, and
`ly_pitch/ly_voice/ly_score_frame` + `lilypond_writer`. Entry point:
`output/engrave.py::engrave_score`, wired into `driver.compose` by
`driver_outputs._maybe_engrave`. It engraves when annotation is requested
(the compose CLI's `--annotate`, ON by default for a plain compose and OFF
for `--publish`, operator 2026-07-18), when `SERENDA_NOTATION=1` is set (the
SERENDA_* env convention), or when a caller passes `notation=True`; the
library default of `driver.compose` (`annotate=False`, no knob) leaves the
corpus paths and the byte-identity guard untouched.

**The A2-needs-A3 ordering knot.** A2's group-uniform stem rule needs the
grouping A3 owns, but the fold forbids back-patching. Resolved by HOISTING
group construction into `beam_units.build_groups`, the one authority both
passes read (A007) -- the fold order stands, nothing is revised.

**LayoutTag gains `beam_positions`** (quantised between-staves beam heights,
set by A4 on cross-staff groups only): the draft demanded quantised slopes
(REJECT 13) but gave the tag no field to carry them. Everywhere else the
slope is left to the engine's optical defaults, per 3.6.

**Section 5.11 (analytical lyrics).** `extended` defaults to False. Line 1
(degree) is implemented from `NotatedNote.degree`. Lines 2/3 (phrase/cadence
labels) were deferred at build because they need plan-section data the frozen
input omits; the analysis they would have carried now reaches the score as
the annotation overlay (`<direction>` marks in the `.mxl`, markup in the
`.ly`; section 5.11, annotation.md).

**Section 10.5 (anacrusis).** `ResolvedBrief.anacrusis` is an entrance
breath INSIDE bar 1 (subject entries delayed), not a metric pickup -- it
never shifts a barline, so the current path engraves with
`ScoreHeader.anacrusis = 0`. The pickup machinery (implicit bar 0, short
final bar, REJECT 12) is built and pinned by synthetic fixtures for the day
a genre carries a true upbeat.

**One-per-voice opening clefs.** A1's `one_per_voice` branch marks each
part's opening clef as `clef_here` on the voice's first sounding note; the
writers consume it as the part's initial clef (the tags stay the writers'
only layout source -- no home-register re-derivation in a backend).

**Oracles run at build.** Both external oracles of section 11 passed on all
four in-scope genres (prelude, minuet, chaconne, invention, seed 42):
LilyPond 2.24.4 compiles every emitted `.ly` (PDF/PNG rendered), MuseScore 3
converts every emitted `.mxl` to PDF. The automated reference-diff
battery and the contracted-engraver sign-off of 11.8 remain the named
deferrals; the layout/spelling REJECT batteries (11.1-11.7) are in
`tests/notation_*_test.py`.
