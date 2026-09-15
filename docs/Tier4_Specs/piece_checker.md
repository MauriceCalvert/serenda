# Spec: piece_checker.py

**Responsibility:** Check a complete rendered piece — the flat
`list[Note]` across all voices that the driver assembles before
writing `.note`/`.mid` — for the hard-fault classes of acceptance
criterion 2 (v1_plan ruling 6), plus the chromatic warrant of the
amended L007/L010 (v1.2). Report every fault; never raise on a
musical fault (D015); never modify anything (D008).

**File:** `src/checker/piece_checker.py`
**Tests:** `tests/piece_checker_test.py` — mutation fixtures; every
check has at least one fixture it must reject (a validator that has
never failed proves nothing).
**CLI:** `tools/check_piece_cli.py` — runs the checker over `.note`
CSV files.

---

## Types

```python
@dataclass(frozen=True)
class PieceSpan:
    name:  str
    start: Fraction     # whole-note offset, inclusive
    end:   Fraction     # whole-note offset, exclusive

@dataclass(frozen=True)
class PieceFault:
    kind:     str              # one of PIECE_FAULT_KINDS
    onset:    Fraction
    voices:   tuple[int, ...]
    detail:   str
    severity: str = "error"    # "error" | "warning" (D012 tiers)
```

`PIECE_FAULT_KINDS` (common/constants.py): `parallel_perfect`,
`unprepared_dissonance`, `range`, `spacing`, `span_boundary`,
`unwarranted_chromatic`.

### Severity tiers (D012; v1_3_plan item 10, ruled 2026-06-11)

`check_piece` assigns a severity to every fault; the criterion-2
gate and the entry planner's realisation gate count ERRORS only,
warnings stay on the dashboard/trace:

| kind | severity |
|---|---|
| range, literal_repeat, span_boundary, unwarranted_chromatic | error |
| spacing, cross_relation, chord_not_stated, unrooted_arrival, parallel_perfect, voice_crossing, voice_unison | warning (chord_not_stated / unrooted_arrival demoted from error, operator ruling 2026-08-26, "perfection is not reachable"; parallel_perfect / voice_crossing / voice_unison demoted from error on the Bach calibration, operator ruling 2026-08-28, ruled to stand 2026-09-15, #0396 -- `docs/Tier3_Design/checker_bach_calibration.md`) |
| unprepared_dissonance, masked_resolution, exposed_second_over_sustain | cadence-scoped (D012): error inside a cadence section (name starts with `cadence`). OFF a cadence they split (operator ruling 2026-08-24): the SILENT-off kinds (`PIECE_CADENCE_SILENT_OFF_KINDS` -- `masked_resolution`, `unprepared_dissonance`) are DROPPED on a span-carrying surface -- idiomatic two-voice writing Bach does regularly, not warned; `exposed_second_over_sustain` stays a warning off-cadence (#0313, a real ugliness). With NO sections given (partial fixtures, the entry gate, the context-free two-voice gates) nothing is dropped and every cadence-scoped flag is a warning, so a gate reading BY KIND still sees masked/unprepared. All three stay hard UNCONDITIONALLY at the two-voice subject/seat gates (`TWO_VOICE_HARD_ERROR_KINDS` / `PAIR_GATE_HARD_KINDS`). masked_resolution and exposed_second_over_sustain were cadence-scoped by operator ruling 2026-08-23 (revising the 2026-08-19 uniform-error ruling) |

### `cross_relation` (R014 class 4; v1.3 item 6)

Grid-dependent: a raised diatonic (pc one semitone above a natural
pc of the slot's local key) in one voice against the natural form in
another voice with an onset inside the same slot window. Generation
prevents these (spell_lines coordination); the guard proves it.

### `voice_crossing` (L004; v1.3 item 7, #0015)

The lower-index voice sounding BELOW the higher-index voice over a
contiguous run of common offsets of ANY length
(`VOICE_CROSSING_MIN_BAR_FRACTION = 0` since the operator ruling
2026-08-22: any unplanned crossing is reported. That ruling made it an ERROR; the 2026-08-28
Bach calibration demoted it to a WARNING, ruled to stand 2026-09-15, #0396). Sections with `crossing_exempt=True` (the driver marks
development/peroration entries led by voice 1 — intentional invertible
counterpoint) are silent. The exemption is PAIR-SCOPED: `PieceSpan.exempt_pairs`
names the ascending voice pairs it covers, and `None` — an entry span's value —
covers every pair. A `crossing_exempt` canon preset declares its IMAGE pairs over
the body spans (#0356: `FormalPlan.crossing_exempt_pairs`), so the accompanied
canon's composed free bass keeps reporting its crossings with the strict voices. The entry realisation gate prefers the fewest
warnings among error-free anchor candidates, so huddling/crossing
candidates lose deterministically.

### `voice_unison` (L004 boundary; #0325)

The BOUNDARY case of `voice_crossing`: two INDEPENDENT voices sounding
the EXACT SAME pitch (`==` where crossing reads `<`) over a contiguous
run of common offsets of any length. The two-voice frame folds into one
audible line — a texture collapse, a WARNING by parity with crossing (demoted from error
2026-08-28, ruled to stand 2026-09-15, #0396).
Shares the crossing check's engine, its zero-tolerance threshold, and
its shared-body topology scoping (#0103) — silent on distinct-body
consorts, fired on a keyboard's two hands (the duetto, which surfaced
#0325, is a harpsichord). It exempts a `crossing_exempt` span (under the same
pair scoping) AND a CADENCE span (`name` starts with `cadence`): two voices converging on
the tonic at a cadence is an idiomatic arrival (the species rule permits
a unison on the final note), not a mid-phrase collapse — so mid-flow
collapses fire while a cadential unison does not. A single
voice's DOUBLE-STOP (the duetto's Device D) shares ONE voice id, so the
simultaneous-pair applicator never pairs it against itself — a chord is
not two voices colliding, and an OCTAVE (12 apart) is two distinct
pitches, so neither fires. Detection only (D010: the checker detects);
narrowing the generator so a bass voice cannot climb into the soprano's
register is the ear-gated compass-calibration half, tracked in the
finding, coordinating with #0074.

Topology-scoped (#0103): the crossing prohibition is the keyboard
hand-identity constraint (#0015) — it only applies between two voices on
the SAME physical body. `check_piece` takes `voice_bodies`
(`Scoring.voice_bodies()`); the check visits shared-body pairs only, so a
keyboard's two hands are still gated while a consort's distinct
instruments (where register inversion is idiomatic counterpoint) are
silent. With `voice_bodies` omitted (partial fixtures, the entry/CS
pre-grid gates) every pair is treated as shared — the historic all-pairs
behaviour.

### Pedal exemption (R015 as amended, same ruling)

A dissonant strong-beat interval is NOT flagged when the lower of
the two sounding notes belongs to a pedal point: one pitch sounding
continuously (held or re-struck without interruption) for at least
one full bar (`_is_pedal_at`). Dissonance over a pedal is assessed
among the voices above the pedal; in two-voice texture that leaves
the upper voice answerable only for its own melodic conduct.

## Function: `check_piece`

```python
def check_piece(
    notes: list[Note],
    metre: tuple[int, int],
    sections: list[PieceSpan] | None = None,
    voice_ranges: dict[int, tuple[int, int]] | None = None,
    harmonic_grid: HarmonicGrid | None = None,
) -> list[PieceFault]:
```

### `unwarranted_chromatic` (amended L007/L010, OD-1/B2)

Runs only when `harmonic_grid` is given (the driver passes the
plan's grid; the entry planner's realisation gate renders pre-grid
and passes None). For every note: the pitch class must be diatonic
to the slot's `local_key` natural scale, or licensed as a raised
diatonic — `(pc - 1)` listed in the slot's `raised_natural_pcs`
(chord-required leading tones, including tonicised degrees of
secondary dominants), or the melodic-minor 6th in a slot that raises
the 7th. Everything else is one fault per note, voices = the
sounding voice.

Faults come back sorted by (onset, kind, voices) and are logged at
INFO (L016). The caller decides what zero-hard-faults means for its
gate; the checker only reports.

### The report is in MUSIC, not in the checker's units (operator complaint 2026-08-15)

**File:** `src/checker/piece_checker_render.py`
**Tests:** `tests/piece_checker_render_test.py`

The checker detects in whole-note `Fraction` onsets, MIDI integers and pitch
classes, and it reported in them too — `chord_not_stated at 12 voices=(): the V
slot in C plans pitch classes [2, 7, 11] but [11] never sound in [12, 13)`. The
operator judges by ear; that line names nothing he can act on. Every unit a
fault carries is now rendered as music in ONE module, which each rule asks for
rather than formatting its own (A007):

| unit | rendered |
|---|---|
| onset `Fraction(12)` | `bar 13` (1-based), `bar 23 beat 4.75` off the downbeat |
| slot window `[23, 47/2)` | `bar 24 beats 1-2` — the beats it REACHES, the end being exclusive |
| pitch classes `[2, 7, 11]` | `D G B` (`annotation.vocab`, sharp default) |
| MIDI `83/59` | `B5/B3` |
| `voices=()` / `(0, 1)` | `both voices` / `soprano and bass` |

Bar/beat is `theory.metre.bar_and_beat`; spelling is `annotation.vocab`. Neither
is re-implemented here, and the `.trace` adapter (`driver_reprise._faults_to_trace`)
reads both from the same place, so console and trace cannot drift into two
vocabularies.

A fault names its LOCATION once, in the line stamp, so a rule's detail carries a
time only where that time is not the fault's own onset — the far end of a slot
window, the end of a crossing run. The vertical a parallel moved FROM is not one
of those (it is by definition the preceding common offset) and is named by its
pitches alone.

This is REPORT only: `metre` reaches `check_chord_stated`, `_check_cross_relations`
and `_check_span_boundaries` for the rendering and reaches no decision. Detection
is unchanged.

Input invariants (asserted — these are renderer bugs, not musical
faults): non-empty note list, positive durations, monophonic voices
(no overlapping notes within a voice), valid metre denominator,
well-formed non-overlapping sections.

### Common offsets (D013)

For a voice pair, the common offsets are every attack onset of either
voice at which both voices are sounding. All pairwise checks walk
these offsets and compare SOUNDING pitches, not attacked pairs: when
one voice sustains while the other attacks, they share an offset that
is not an attack of the sustaining voice, and attack-only checking
misses what happens there.

The walk lives in one place: the `for_simultaneous_pairs` applicator
selects which voice pairs and which common offsets every vertical rule
sees, handing each rule that pair's `VerticalPair` sequence (Strasheela
`ForSimultaneousPairs`; docs/Tier3_Design/strasheela.md §2.3).
`find_pair_parallels` — the at-source generator authority — shares the
same `_verticals_for_pair` offset walk, so checker and generator cannot
drift to attack-only sampling independently.

### `parallel_perfect` (D013)

At each pair of adjacent common offsets: fault when the semitone
interval class is perfect (0 or 7 mod 12) at both offsets, the class
is the same, and BOTH voices changed pitch in the same direction.
A repeated or sustained pitch in either voice is oblique motion and
never a parallel; contrary motion into a perfect is the hidden-motion
class (R014 rank 6.5), not a hard fault here.

### `unprepared_dissonance` (R015)

At each common offset on a metrical strong beat
(`subject_generator.metre.is_strong_beat_onset`): if the interval
class is not in `PIECE_CONSONANT_SEMITONE_CLASSES` ({0,3,4,7,8,9} —
the fourth is dissonant in two-voice texture, matching the
generators' degree-class standard), the dissonance is assessed.

**Figuration gate.** The dissonance is a structural vertical only when
both sounding notes carry harmonic weight: if either member is shorter
than `PIECE_VERTICAL_MIN_DURATION` (a sixteenth, lowered from an eighth
2026-08-19), the clash is a passing/turn note merely coinciding with the beat — melodic
figuration the ear does not hear as harmony — and is not flagged. This
keeps R015 from penalising stretto and ornamented episodes for fast
figures that brush a strong beat (D012: never apply strict rules
uniformly across all phrase positions).

Otherwise the dissonance must be justified by at least one of the two
voices:

- **accented passing/neighbour:** that voice attacks at the offset,
  approached by step (<= 2 semitones, contiguous predecessor) and
  left by step (contiguous successor);
- **suspension:** that voice sustains into the offset and its
  contiguous successor resolves DOWNWARD by step. No exception
  (R015).

Otherwise: fault. Weak-beat dissonances are not checked (D012: never
apply strict rules uniformly across all phrase positions).

### `range`

Every note's concert pitch must lie within its voice's
`(low, high)`. Voices without an entry in `voice_ranges` use
`PIECE_DEFAULT_RANGE` (harpsichord sounding span, 29..89).

### `spacing` — REMOVED (2026-07-11)

The vertical-spacing ceiling was removed as a checker verdict: Bach's own WTC
preludes routinely exceed 30 semitones between the outer voices (pooled p99 = 36,
max 44; all 48 breach 30), so the gate flagged real music. Wide two-voice spacing
is judged by the ear now (operator ruling 2026-07-11), never a mechanical proxy.
`PIECE_MAX_SPACING_SEMITONES` survives only as a *generator* voicing guide
(arpeggio voicing/walk, cadence-octave planning, ground variation).

### `span_boundary` (R016)

When sections are provided: a note whose onset falls in no section is
a fault (it should have been dropped by its renderer); a note whose
`onset + duration` crosses its section's `end` is a fault (it should
have been truncated to the boundary). The check verifies the
renderers honoured the time-window contract; it never truncates
anything itself.

---

## The notes against the PLANNED chord (operator ruling 2026-08-07)

**Why these exist.** Every rule above polices the two voices against **each
other** — parallels, crossing, dissonance, exposed seconds, leaps — or against
the **key** (`unwarranted_chromatic` reads `slot.local_key` and
`slot.raised_natural_pcs`). Before this ruling **`slot.chord_pcs` was read by no
rule anywhere**: the checker asked *is this note in the key* and never *is this
note in the chord*.

The consequence, measured on the seed-1000 `prelude`: a piece whose upper voice
rocks between two tones of the wrong chord, whose every tonic bar puts the third
in the bass, and four of whose first ten bars are byte-identical, scored **0
errors**. It was contrapuntally spotless and harmonically empty. Both rules
below were `error` severity (they gated); they are now `warning` severity
(**demoted from error, operator ruling 2026-08-26, "perfection is not
reachable"** — the root-pin campaign closed the prelude path but the residual
plan-gaps across the other genre paths were diminishing-returns whack-a-mole, so
a harmonic-plan gap informs and steers but no longer bars an audition). Both
still **detect, log and continue** (D015); they are `PIECE_WARNING_KINDS`.

These are `piece_checker_harmony`, and they **detect**. The cure is in the
figure generator — D010, guards detect and generators prevent; D008, nothing
downstream repairs.

### `chord_not_stated`

Every pitch class of `slot.chord_pcs` must **sound** somewhere in
`[slot.start, slot.end)`, **save the two implied tones — the perfect fifth and
the perfect third**. Sounding means overlapping the window — attacked inside it
*or* sustained across it — because that is what the ear has.

The **root** is the chord's identity and is essential **everywhere**: Bach omits
it 0% of strict-2-voice windows (measured 2026-08-23). The **perfect fifth**
(`root_pc + 7`) and the **perfect third** (`root+3/4`) are redundant over the
root — the tonal line implies them — so their absence is not a hole. Bach omits
the chordal third in **11-18%** of 2-voice windows, so requiring it forced an
accumulating pile of per-span exemptions (retrieved, free-tail, episode); the
**operator retired them (ruling 2026-08-24)** for one rule — *the root is
essential, the third and perfect fifth are implied* ("if Bach does it, so can
we"). The fault fires only when the **root**, a **diminished** (`root+6`) or
**augmented** (`root+8`) fifth (the tone that names the chord's quality), or an
unstated **seventh** is missing. A bare fifth (root+fifth, third absent) is now
**stated**; a rootless or wrong-quality voicing still faults.

The check remains the one that reads the notes against the **planned chord** (the
2026-08-07 ruling): without it the tonal journey is unfalsifiable — the plan can
say V/V and the surface play tonic with nothing noticing. It now catches exactly
that — a planned chord whose **root** never sounds (the dominant-pedal abdication).

Read over the **whole slot, never the downbeat**: two voices cannot sound four
tones at once, so a seventh spread across the bar is stated. Any stricter read
is unsatisfiable in a two-voice texture.

**Known tension, not deferred (D014):** a four-note chord planned for a slot in
which only two notes sound — the final chord of a two-voice piece — cannot state
its seventh. That is a **planning** fault, not a checker one: per L021 the fix is
at source (do not draw a seventh for a two-note close), never a relaxation here.

### `unrooted_arrival`

At a **structural** onset the lowest note sounding **at that instant** must
carry `slot.root_pc`. The two structural kinds:

| kind | source |
|---|---|
| the piece's first sonority | `grid.slots[0]` |
| each cadence | `cadence_onsets`, passed by the driver — **not derivable from the grid** |

Omitting `cadence_onsets` leaves only the piece start checked.

A bare **key change is NOT an arrival** (corpus revision of the 2026-08-07 "each
key arrival" clause). Measured on the 15 two-part inventions (canonical.db
BWV 772-786): the first sonority of a structural key area (≥ 6 bars) plants the
new tonic in the bass in only **2/26 = 8%** of modulations — a tonicisation
onset is inverted 92% of the time. The root is planted by the **confirming
cadence** (finals 15/15 = 100% rooted), which the driver already names in
`cadence_onsets`. Demanding a rooted bass at the bare key-change onset over-fired.

**Structural points ONLY** (operator ruling 2026-08-07). An interior inversion
stays legal: campaign §5.15 measured that 100% root position is worse than
allowing some, and its residual first- and second-inversion chords are real
music. What is not real music is a piece in C whose opening sonority is E in the
bass under G — which is the case that produced this rule.

The report names the notes, never the pitch classes: *the lowest sounding note is
E, not the root C*.

**Known limitation, not deferred (D014):** a **cadential six-four** — the tonic
in the bass under a dominant slot, a standard baroque approach gesture — is
flagged by this rule, because the plan carries no inversion field to declare it
(the third option of the 2026-08-07 ruling, deferred with it). Until the plan can
say "this arrival is deliberately inverted", the fault at a final cadence should
be read as *check this one*, not *this is wrong*.
