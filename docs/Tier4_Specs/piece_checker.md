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
**CLI:** `tools/check_piece_cli.py --metre N/D <file.note> ...` — runs the
checker over `.note` CSV files. `--metre` is required (the CSV carries no
metre, and every metric arm reads the beats from it; it was hard-coded to
4/4 until 2026-09-25). The exit status is 1 when any file carries an
ERROR and 0 otherwise; the error count is logged, never returned (a
shell reads a status modulo 256, and argparse's usage error is 2).
Warnings are logged and never counted (it returned every fault until
2026-09-25).

---

## Types

```python
# src/checker/piece_checker_faults.py
@dataclass(frozen=True)
class PieceSpan:
    name:  str
    start: Fraction     # whole-note offset, inclusive
    end:   Fraction     # whole-note offset, exclusive
    crossing_exempt: bool = False    # an intentional inverted-register span (L004)
    exempt_pairs: frozenset[tuple[int, int]] | None = None   # None: every pair (#0356)

@dataclass(frozen=True)
class PieceFault:
    kind:     str              # one of PIECE_FAULT_KINDS
    onset:    Fraction
    voices:   tuple[int, ...]
    detail:   str
    severity: str = "error"    # "error" | "warning" (D012 tiers), assigned by check_piece
```

`PIECE_FAULT_KINDS` (`common/constants_piece.py`, the authority) — thirty kinds: `parallel_perfect`,
`beat_octaves`, `metric_parallels`, `unprepared_dissonance`, `masked_resolution`, `exposed_second_over_sustain`,
`range`, `ground_mismatch`, `literal_repeat`, `source_copy`, `span_boundary`, `unwarranted_chromatic`,
`cross_relation`, `voice_crossing`, `voice_unison`, `exposed_second`, `parallel_seconds`,
`unresolved_struck_second`, `chord_not_stated`, `unrooted_arrival`, `bar_shape_repeat`,
`monotone_pitch_field`, `final_sonority`, `dead_repeat`, `unseated_repeat`, `part_fusion`,
`part_collision`, `unmarked_handoff`, `part_never_leads`, `hand_reach`.
(`spacing` is no longer a kind — removed 2026-07-11, below.) [2026-09-23, W4: this list, the
`PieceSpan` fields and the `check_piece` signature had drifted since the six-kind v1 list; brought
to the code.] [2026-09-25: `metric_parallels` added, the twenty-first.] [2026-09-29, the parts
core's K9d: `part_fusion` and `part_collision` added, the twenty-second and twenty-third.]
[2026-12-07: brought to the code again — `ground_mismatch` (the planned ground), `source_copy` (a
run copied from the genre's study source, `chaconne/_readme.md` S8.6), `parallel_seconds`
(`toccata.md` S6cc), `unresolved_struck_second` (`checker.piece_checker_struck_second`),
`unmarked_handoff` and `part_never_leads` (`checker.piece_checker_handoffs`, T1d.2g) and
`hand_reach` (`checker.piece_checker_hand_reach`) make thirty.]

### Severity tiers (D012; v1_3_plan item 10, ruled 2026-06-11)

`check_piece(kinds=...)` runs only the check groups (`checker.piece_checker_groups`) that can emit one of the
kinds the caller reads and returns only faults of those kinds, each as the whole check reports it; the default
(`None`) is the whole check.

`check_piece` assigns a severity to every fault; the criterion-2
gate and the entry planner's realisation gate count ERRORS only,
warnings stay on the dashboard/trace:

| kind | severity |
|---|---|
| range, literal_repeat, ground_mismatch, source_copy (chaconne/_readme.md S8.6: only a copy reaches it), span_boundary, unwarranted_chromatic, final_sonority (#0399, ruled 2026-09-21), dead_repeat (#0491), unresolved_struck_second (Bach 0 in the inventions' and sinfonias' 1,018 bars; also hard at the weave's gate, `weave_gate.WEAVE_HARD_KINDS`) | error |
| cross_relation, exposed_second, parallel_seconds, bar_shape_repeat, monotone_pitch_field, unseated_repeat, beat_octaves, metric_parallels, chord_not_stated, unrooted_arrival, parallel_perfect, voice_crossing, voice_unison, part_fusion, part_collision, unmarked_handoff, part_never_leads, hand_reach | warning (parallel_seconds a cost that steers every search through `checker.fault_cost`, toccata.md S6cc; unmarked_handoff / part_never_leads warnings for good, nvoice_parts.md S5.4, the onset proxy being blind to long-note subjects; hand_reach a warning, lane C 2026-10-03, Bach exceeding the body's span in 12 of 19 WTC four-voice fugues; part_fusion / part_collision warnings from birth, nvoice_parts.md S5.4: no tier before the Bach calibration, promotion decided by Bob's read of the trio, T3; chord_not_stated / unrooted_arrival demoted from error, operator ruling 2026-08-26, "perfection is not reachable"; parallel_perfect / voice_crossing / voice_unison demoted from error on the Bach calibration, operator ruling 2026-08-28, ruled to stand 2026-09-15, #0396 -- `docs/Tier3_Design/checker_bach_calibration.md`; beat_octaves a warning from birth, operator ruling 2026-09-18, W4 -- it informs and the seats price it, never gating; metric_parallels a warning from birth under that precedent, delegated ruling 2026-09-25, `metric_parallels.md`) |
| unprepared_dissonance, masked_resolution, exposed_second_over_sustain | cadence-scoped (D012): error inside a cadence section (name starts with `cadence`). OFF a cadence they split (operator ruling 2026-08-24): the SILENT-off kinds (`PIECE_CADENCE_SILENT_OFF_KINDS` -- `masked_resolution`, `unprepared_dissonance`) are DROPPED on a span-carrying surface -- idiomatic two-voice writing Bach does regularly, not warned; `exposed_second_over_sustain` stays a warning off-cadence (#0313, a real ugliness). With NO sections given (partial fixtures, the entry gate, the context-free two-voice gates) nothing is dropped and every cadence-scoped flag is a warning, so a gate reading BY KIND still sees masked/unprepared. All three stay hard UNCONDITIONALLY at the two-voice subject/seat gates (`TWO_VOICE_HARD_ERROR_KINDS` / `PAIR_GATE_HARD_KINDS`). masked_resolution and exposed_second_over_sustain were cadence-scoped by operator ruling 2026-08-23 (revising the 2026-08-19 uniform-error ruling) |

The three tiers PARTITION `PIECE_FAULT_KINDS`: `constants_piece.py` asserts at import that
`PIECE_ERROR_KINDS`, `PIECE_WARNING_KINDS` and `PIECE_CADENCE_SCOPED_KINDS` are pairwise disjoint
and that their union is the vocabulary (W4, 2026-09-23). `_assign_severities` trips on an untiered
kind only when a fault of it is actually emitted; the assert refuses the omission at import, which
is how `masked_resolution` and `exposed_second_over_sustain` — emitted and tiered, but absent from
`PIECE_FAULT_KINDS` until then — were caught. A new kind registers in the vocabulary and in exactly
one tier in the same commit, or nothing imports.

### `cross_relation` (R014 class 4; v1.3 item 6)

Grid-dependent: a raised diatonic (pc one semitone above a natural
pc of the slot's local key) in one voice against the natural form in
another voice with an onset inside the same slot window. Generation
prevents these (spell_lines coordination); the guard proves it.

### `voice_crossing` (L004; v1.3 item 7, #0015)

The UPPER voice of a pair the pair input names sounding BELOW the lower
one (at the final gate the upper by the body's order, `BodySpec.order`; on
`PAIR_DEFAULT` the lower index -- see Topology below) over a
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
the SAME physical body. `check_piece` takes the PAIR INPUT, a REQUIRED
keyword `pairs` (a `PairScope`, `src/checker/pair_scope.py`; nvoice_parts.md
S8.2, S10.6 items 85-87 and 93, built at the parts core's K9a). The final gate
passes the scoring's formation (`formation_scope`): the check visits every
pair of parts on ONE body, the upper one first by the body's order
(`BodySpec.order`) -- every such pair, not only adjacent ones -- so a
keyboard's hands are still gated while a consort's distinct instruments
(where register inversion is idiomatic counterpoint) are silent. Every
scoring-free caller (the DCP pair certification, the episode seat gate, the
exchange lift, the corpus path, the entry planner, the weave gate, the
subject statement gate, and the tools) passes `PAIR_DEFAULT`: one body,
every pair, the lower index upper -- the historic all-pairs behaviour the
retired `voice_bodies=None` gave them. There is no silent default. The
episode crossing costs (`episode.render_certified_context.crossing_faults`
/ `unison_faults`, ranked by the certified carriers since 2026-10-07, and
`episode.render_finalise.episode_texture_faults`, the cascade's report) call
`voice_crossing_faults` / `voice_unison_faults` directly on their
formation's `pair_scope.episode_scope`, built once per episode: the same
same-body pairs as `formation_scope`, oriented by `BodySpec.order`, but
named by rank, with no range and no veto bounds (the parts core's K10,
nvoice_parts.md S10.6 item 126). A fault names its voices by the pair
input's words: the parts' labels (`Formation.label_of`) at the final gate,
the rank words on `PAIR_DEFAULT` and at the episode gates.

### `part_fusion` / `part_collision` (the parts core's K9d; warnings)

**Files:** `src/checker/piece_checker_parts.py` (the wrapper), `src/checker/part_slices.py`,
`src/checker/part_fusion_ruler.py`, `src/checker/part_collision_attacks.py`, `src/checker/part_collision_ruler.py`
(the ruler core); the definitions `data/formations/_pair_relations.yaml` (`src/common/pair_relations_load.py`)
**Tests:** `tests/piece_checker_parts_test.py`, `tests/pair_relations_load_test.py`
**Calibration:** `tools/research/nvoice_part_kinds_calibration.py` -> `data/mined/nvoice/part_kinds_calibration/calibration.yaml`

The mirror of the shared-body kinds: every pair of sounding voices on DIFFERENT bodies (`PairScope.distinct_pairs`),
none on `PAIR_DEFAULT`, so every scoring-free caller is silent. The definitions are the parts census's
(`docs/Tier4_Specs/nvoice_parts_census.md` S2, S4) as `docs/Tier3_Design/nvoice_parts.md` S5.3 adopts them, and the
design's S5.4 "Built at K9d" note states them in full; in short:

- They read the NOTES, chords intact, each voice by its TOP, on the census's SLICE clock (cut at every voice's attack
  and every bar line; a note sounds to min(onset + duration, its voice's next attack)), never `by_voice` and never the
  `for_simultaneous_pairs` walk. The clock is built from `metre`, bar 1 at offset 0; the beat is
  `theory.metre.beat_length`.
- `part_fusion`: a run of FUSED bars (coverage, onset synchrony, proximity, semblant motion; a bar sounding one pitch
  class is DOUBLED, never fused) longer than the formation's `fusion_max_bars`: one fault at the run's first bar.
- `part_collision`: two or more consecutive unison JOINT attacks (the two parts' onsets paired one-to-one), or a held
  unison whose non-exempt time exceeds the formation's `collision_max_beats` beats; one fault per maximal stretch per
  pair, naming the condition(s) and pitch(es). An attack inside a cadence span (`name` starts with `cadence`), or a
  bar-line attack where the lowest-sounding voice rises a fourth (+5 mod 12) from its own previous attack, is exempt.
- The bounds are the formation's, carried only by `formation_scope`; a scope with a distinct pair and no bounds is
  refused, naming `formation_scope`.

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
    spans: list[PieceSpan] | None = None,       # the "sections" of the prose below
    voice_ranges: dict[int, tuple[int, int]] | None = None,
    harmonic_grid: HarmonicGrid | None = None,
    cadence_onsets: tuple[Fraction, ...] | None = None,   # rooted arrivals
    retrieved_spans: tuple[tuple[Fraction, Fraction], ...] = (),
    free_tail_spans: tuple[tuple[Fraction, Fraction], ...] = (),
    check_span_boundary: bool = True,            # False for the woven surface
    open_strings: dict[int, frozenset[int]] | None = None,   # the repeat-run law (#0491) and P1 (D019)
    runner_by_bar: dict[int, int] | None = None,  # the planned runner per bar (S1.0 C18, RQ5)
    *,
    pairs: PairScope,                            # the REQUIRED pair input: crossing topology (#0103), names (no range),
                                                 # and the distinct-body pairs and veto bounds of the part kinds (K9d)
    presence_rests: tuple[PresenceRest, ...] = (),   # the plan's entry marks (unmarked_handoff, T1d.2g)
    rotation_owners: dict[int, int] | None = None,   # the plan's rotation owner per bar (part_never_leads)
    ground: PlannedGround | None = None,         # the planned ground the window must sound exactly (ground_mismatch)
    kinds: frozenset[str] | None = None,         # the kinds the caller reads; None = the whole check (Severity tiers)
) -> list[PieceFault]:
```

Each keyword's contract is the function's docstring (`src/checker/piece_checker.py`).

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

**Inside a retrieved span** (`retrieved_spans`, the bars a verbatim Bach
final owns) a note is ALSO licit when it keeps the gesture's KEY CONTRACT
in its slot's key (`theory.grid_harmony_warrant.key_contract_licit`): a tone
of one of the key's scale forms -- in minor its raised 6th and 7th -- or one
resolving by semitone to the next note of its line. L010's retrieved-gesture
clause (2026-09-29): the slots over a retrieved final are a half-bar
annotation that does not follow the gesture's harmony (BWV 945 sounds V6 on
beat 2 of the planned iv half), so the grid alone refused Bach's own tones.
Additive -- every warrant above still applies -- and falsifiable
(`tests/piece_checker_test.py`: the same leading tone outside a retrieved
span, and a tone outside the contract inside one, are both reported).

Faults come back sorted by (onset, kind, voices); `check_piece` only
returns them, because it runs many times per compose as an internal
oracle (seat ranking, cross-rep counting, the DCP certifier). The two
display sites — the compose gate (`driver_pipeline._gate_and_score`) and
`tools/check_piece_cli.py` — call `report_faults` once on the final
surface, which logs each error at ERROR and each warning at WARNING
(ruling 2026-08-24). The caller decides what zero-hard-faults means for
its gate; the checker only reports.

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
| `voices=()` / `(0, 1)` | `both voices` / `soprano and bass` at two voices; otherwise by the pair input's names (`PairScope.names`): the parts' labels (`Formation.label_of`) and part count at the compose gate, the rank words and count of the voices present on `PAIR_DEFAULT` (the CLI) -- `the voice`; `every voice`, `soprano and alto` at three (S1.0 C19; labels since K9a, nvoice_parts.md S10.6 item 87) |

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
(no overlapping notes within a voice) apart from an equal-duration
co-onset GROUP (a chord one part strikes), valid metre denominator,
well-formed non-overlapping sections. A group's line note is fixed by
the line rule (`theory.voice_line._line_note`; G3d,
`docs/Tier3_Design/scarlatti_grips/design.md` S1.2): an UNMARKED group
(no `Note.grip` member — every legacy producer: Device D's double, the
struck support, the sequence stacks, the arioso octaves) reads its
lowest member; a MARKED group (any grip tone) has exactly one unmarked
member, its line note, and a group with none or two is refused; a group
of unequal durations is a partial overlap and is refused.

**Lines and sonority (G3d, design S4).** Two readings of one grouping:
each voice's LINE (`_split_by_voice` → `theory.voice_line.voice_lines`)
and, per line note, the group's other MEMBERS
(`theory.voice_line.voice_members`, marked or not: the physical pitches).

- The LINE kinds read the line alone: `parallel_perfect` (D013 is
  between voices; a member is not a voice), `beat_octaves`,
  `metric_parallels`, `literal_repeat`, `bar_shape_repeat`,
  `unprepared_dissonance` (R015), `masked_resolution`,
  `exposed_second_over_sustain`.
- The SONORITY kinds read a line note together with its members, through
  the predicates of `checker.piece_checker_sonority` (`sounding`,
  `hands_cross`, `shared_key`, `steps_on_any`; the grip search reads the
  same ones): `range` (every member inside its voice's range),
  `unwarranted_chromatic` (a member takes the HARMONIC warrant with its
  line note's ascent; no figural warrant), `unresolved_struck_second`
  (every sounding pitch of one part against every pitch of the other; a
  pitch steps on when its part's next contiguous attack sounds a pitch
  within a step; a 2nd inside one part is not this kind), `voice_crossing`
  and `voice_unison` on the hand ENVELOPE (the upper part's lowest pitch
  below the lower part's highest; any key both sound), `cross_relation`
  (members join the raised and the natural candidates, across voices) and
  `exposed_second` (any sounding pitches of the two parts; a member's leap
  isolation is its line note's).
- `chord_not_stated`, `unrooted_arrival`, `monotone_pitch_field`,
  `final_sonority`, `span_boundary`, `repeat_runs` and the part kinds
  already read the raw notes, every member included.
- `hand_reach` is filed by the compose gate (`driver_pipeline`), not by
  `check_piece`: per hand-spanned body (`playability_hand_reach`) and, on
  a keyboard body stating no `hand_span` (`keyboard_2`), per PART
  (`playability.playability_part_reach`): each group a part strikes must
  fit the one hand it rides (G3d S5.3; the duetto's Device D tenth is
  reported here).

A piece without same-voice chords is read exactly as before.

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
`ForSimultaneousPairs`; docs/archive/strasheela.md §2.3).
`find_pair_parallels` — the at-source generator authority — shares the
same `verticals_for_pair` offset walk, so checker and generator cannot
drift to attack-only sampling independently.

### Beats and subdivisions (D013's metric arm: W4 and the metric class)

The common-offset walk judges two CONSECUTIVE common offsets, so a
single passing note between two octaves breaks its pair, and it exempts
contrary motion by design: an octave on one beat followed by an octave
on the next is invisible to it at every seat. The beat walk samples the
same voice pair on the metre's BEATS instead — every quarter of 4/4 and
3/4, every half of 2/2, every eighth of 3/8, every dotted quarter of
6/8, 9/8 and 12/8 (`theory.metre_beats.beat_onsets_in_range`, stepped by
`theory.metre.beat_length`, the one beat model; never the solver's
`classify_beat` strengths). Beats are phased on the piece's bar lines
from bar 1's downbeat: the walk runs from the earlier first onset of the
two voices to the latest note end, so a fragment that starts off the
beat is read on the piece's beats, not its own.

The same walk runs on a second grid for the metric class
(`metric_parallels`, below): the beat's first SUBDIVISION
(`theory.metre_beats.subdivision_length` — half a simple beat, a third of
a compound one: an eighth of 4/4, 3/4, 6/8, 9/8 and 12/8, a sixteenth of
3/8, a quarter of 2/2). Both grids are one walk,
`theory.metre_beats.grid_onsets_in_range`, stepped by a length that must
tile the bar (asserted); `beat_onsets_in_range` is it stepped by the beat.

At each beat, one `_sounding_walk` per voice (the timeline primitive
`piece_checker_walk_test.py`'s equivalence test covers) gives the note
SOUNDING there — attacked or sustained — and a `VerticalPair` is kept
only where BOTH voices sound. A beat where either voice is silent (an
OPEN beat) yields no vertical, so it breaks the chain. The walk lives in
`checker/piece_checker_beat_octaves.py` (`grid_verticals_for_pair`, given
the step), the grid-sampled sibling of the applicator's `verticals_for_pair`; pairs are
the applicator's `_all_voice_pairs`, every unordered pair once, higher
voice first.

### `parallel_perfect` (D013)

At each pair of adjacent common offsets: fault when the semitone
interval class is perfect (0 or 7 mod 12) at both offsets, the class
is the same, and BOTH voices changed pitch in the same direction.
A repeated or sustained pitch in either voice is oblique motion and
never a parallel; contrary motion into a perfect is the hidden-motion
class (R014 rank 6.5), not a hard fault here. (Contrary or oblique
octaves on two CONSECUTIVE BEATS are `beat_octaves`, below; a similar
perfect across an intervening vertical, or contrary octaves, on
consecutive beats or subdivisions, are `metric_parallels`, below.)

### `beat_octaves` (D013's metric arm, W4; warning, ruled 2026-09-18)

**File:** `src/checker/piece_checker_beat_octaves.py`
**Tests:** `tests/piece_checker_beat_octaves_test.py` (must-reject and
must-pass fixtures, all authored), `tests/piece_checker_walk_test.py`
(the beat walk skips a beat where one voice rests)
**Spec:** `docs/Tier4_Specs/fingerprints_w4_octaves.md`

Over one pair's beat verticals (above): fault when two verticals exactly
ONE beat apart are both a perfect octave/unison class
(`(a - b) % PIECE_OCTAVE_SEMITONES == PIECE_OCTAVE_CLASS`) and at least
one voice changed PITCH between them. Direction is not tested — similar,
contrary and oblique all count, whatever notes lie between the beats —
so the class-defining case is two octaves with a passing note between,
which the common-offset walk cannot see. A HELD octave (neither voice's
sounding pitch differs between the two beats, whatever figure it made in
between — the same octave re-struck around a neighbour is held) is one
sonority and is not a fault. Motion is read on MIDI pitches: an octave
leap is motion.

`motion_name(a1, b1, a2, b2)` names the motion — `held`, `oblique`,
`similar`, `contrary` (`MOTIONS`) — and this module is its ONE home: T3's
Bach census (`analysis/harmony/beat_verticals.py`), the ceiling this kind
answers to, reads it from here (L017). The fault is
`PieceFault(kind="beat_octaves", onset=<the second beat>, voices=(va, vb),
detail="beat octaves (<motion>): <pitches> -> <pitches>")`.

`find_pair_beat_octaves(a_notes, b_notes, *, metre, va=0, vb=1)` is the
single authority: the checker walk (`_check_beat_octaves`, per voice
pair) and every seat that PRICES the class call it, as
`find_pair_parallels` is D013's. It takes the metre with no default
(L021), returns `[]` when either voice is empty, and its faults keep the
default severity — a seat COUNTS them and never filters them.

The kind is a WARNING (D012): it informs and steers and never gates the
audition. The seats price it and never veto it — the joint pair solve's
`beat_octave_cost` (`episode/solver_costs_beat.py`) and the certified
carriers' ranking (`counterpoint/episode_exchange.rank_seated`); it is
in none of `TWO_VOICE_HARD_ERROR_KINDS`, `PAIR_GATE_HARD_KINDS` or
`SUBJECT_CLASS_HARD_KINDS`. Three seats forbid it outright, each through
this module's predicates (L017): the subject solver's legal set
(`counterpoint/law_beat_octaves.py`, the stricter subject standard), the
canon's bass gate (`canon/canon_bass_pair_gate._bass_pair_clean`, which
refuses a bass that makes beat octaves or metric parallels with a line),
and the weave's octave-shadow veto (`weave/weave_veto.py`,
`find_pair_beat_octaves`). The weave also prices it at an episode join
(`weave/weave_ep_join.py`, `is_beat_octave_pair`). Its ceiling is Bach's own per-piece rate
(`data/mined/<slice>/beat_verticals.yaml`), never a pooled mean.

### `metric_parallels` (D013's metric class; warning, delegated ruling 2026-09-25)

**File:** `src/checker/piece_checker_beat_octaves.py`
**Tests:** `tests/piece_checker_metric_parallels_test.py` (must-report,
sibling-only and never fixtures, every one pinning an exact count),
`tests/piece_checker_walk_test.py` (a subdivision shape raises it)
**Spec:** `docs/Tier4_Specs/metric_parallels.md`

The CLASS (`is_metric_parallel_pair`): a grid pair — two points exactly
one step apart on the beat grid or on the subdivision grid, both voices
sounding at both — in which BOTH voices changed pitch CLASS
(`% PIECE_OCTAVE_SEMITONES`) and which is D013's similar-motion perfect
(`is_parallel_perfect_pair`, the spine, verbatim) or contrary octaves
(`is_beat_octave_pair` with `motion_name == "contrary"`, the partner).
Held, oblique, contrary-fifth and pitch-class-static pairs are never in
it; notes between the two points are allowed. One member per (voice
pair, ARRIVAL) — the two notes sounding at t2, the audible event; the
earliest grid point that samples it names it, the beat on a tie.

`find_pair_metric_parallels(a_notes, b_notes, *, metre, va=0, vb=1)` is
the whole class, the single authority its seats read: metre required, `[]` on an empty voice, an assert that every
duration is positive, faults at the default severity.

The KIND reports the class MINUS every arrival a sibling already reports,
so it never names an event a sibling names: a member is dropped when
`parallel_perfect` names its arrival (from whatever vertical precedes it
on D013's common-offset walk, a re-struck or off-grid note included), or
when `beat_octaves` does (a beat pair into that arrival satisfies
`is_beat_octave_pair`). The fault is `PieceFault(kind="metric_parallels",
onset=<t2>, voices=(va, vb), detail="<fifths|octaves/unisons> on
consecutive <beats|subdivisions> (<motion>): <pitches> -> <pitches>")`.
Both the class and the kind read one walk (`metric_members`; the
piece-wide `piece_metric_members`, which the subject library's class count
`subject_dcp_class` reads too), so the partition is a filter on the
class, never a second rule.

The kind is a WARNING (D012) and in none of the gate sets. The class
reaches generation at these seats: the canon's bass gate vetoes it
(`canon/canon_bass_pair_gate.py`, `find_pair_metric_parallels`); the spun
line's solve prices it (`planner/spun_line_memo.py`,
`is_metric_parallel_pair`); the weave prices it at an episode join
(`weave/weave_ep_join.py`); and a caller that counts every warning reads
the kind — the entry planner's candidate ranking
(`planner/entry_planner_build.py`), the design's kept I/X reach
(`metric_parallels.md` §2.4).

### `unprepared_dissonance` (R015)

At each common offset on a metrical strong beat
(`theory.metre.is_strong_beat_onset`): if the interval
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
`(low, high)`, one for every voice sounding: the checker holds no range of
its own, so `PairScope.range_of` refuses a voice without an entry, on every
pair input. The final gate passes every part's compass
(`Scoring.voice_compass`); a scoring-free caller bounds its voices itself --
unbounded (`FULL_MIDI_RANGE`) where register is not the question, or the
default binding's body compass (the harpsichord's, read from data) through
`driver_capability.default_voice_ranges(notes)` (a tool, the corpus proof, a
test). (`PIECE_DEFAULT_RANGE` was deleted into `PAIR_DEFAULT` at the parts
core's K9a, nvoice_parts.md S10.6 item 85; its pitch literal became data at
K12a and left the checker at K12c, item 159, because the DCP subject sweep
imports the checker and may reach no instrument.)

### `spacing` — REMOVED (2026-07-11)

The vertical-spacing ceiling was removed as a checker verdict: Bach's own WTC
preludes routinely exceed 30 semitones between the outer voices (pooled p99 = 36,
max 44; all 48 breach 30), so the gate flagged real music. Wide two-voice spacing
is judged by the ear now (operator ruling 2026-07-11), never a mechanical proxy.
`PIECE_MAX_SPACING_SEMITONES` survives only as a *generator* voicing guide
(arpeggio voicing/walk, cadence-octave planning, ground variation).

### `literal_repeat` (D019), the planned ground, and the open-string pedal P1

A `PlannedGround` identifies the voice, reserved window, and exact cycle. The checker validates the complete window, including where notes overlap either boundary. A mismatch is a hard `ground_mismatch` fault. With an exact match, the literal-repeat scan still covers other voices and both exterior intervals of the ground voice. Range, pitch, and counterpoint checks still receive the full score. A score-only CSV without a formal plan is checked under the ordinary repetition rule.

**Files:** `src/checker/piece_checker_repetition.py` (`_check_literal_repeats`), `src/checker/repetition.py`
(`find_loops`, `_voice_loops`), `src/checker/repetition_scan.py` (`literal_runs`),
`src/checker/repetition_pedal.py` (`pedal_exempt`)
**Tests:** `tests/repetition_test.py`, `tests/repetition_pedal_test.py` (on the literal notes of
`tests/repetition_pedal_fixtures.py`)

Each voice line (`_split_by_voice`) is scanned for a `(pitch, duration)` cell of period >= 2 and
>= 2 distinct pitches stated identically three or more times in a row (`literal_runs(hard=True)`); the
runs are unioned into maximal spans and each span is one `literal_repeat` ERROR (a 2-pitch oscillation
only across `_MIN_LOOP_BARS` bars, and only where it DRONES: one of the span's own runs -- one cell --
sounds that long, or the span holds a real figure (`_one_cell_drones`). A moving oscillation, a new pair
of pitches on every chord, is contiguous runs of different cells that the union joins without their ever
droning; #0158's ruling spares it -- `praeludium` D/52 and D/76, BWV 875's tremolo cell, 2026-09-29).

**P1** (violin V1 step 3, `docs/Tier3_Design/violin_prelude.md` S11.8; operator rulings Q5/Q5b). In an
UNACCOMPANIED BOWED line -- the one voice `piece_checker_repeat_runs.bowed_solo` returns, i.e. a piece
of one voice whose body declares open strings -- each literal run is judged BEFORE the union and is
exempt when both hold:

- (a) some open string is the k-th onset, for one fixed k, of every beat lying WHOLLY inside the run
  (at least one; a beat the run only grazes is not judged), and the chain of beats carrying it at k,
  extended both ways, covers at least `_MIN_LOOP_BARS` whole bars (a bar is `onset // bar_length`,
  whole when every onset of it lies in the chain);
- (b) fewer than two whole bars lie inside the run.

`check_piece` passes its `open_strings`; `_check_literal_repeats(*, by_voice, metre, open_strings)`
hands `find_loops` the bowed solo's strings alone, so every other texture -- and every caller passing
`None` (the keyboard episode's cross-rep count, `find_loops_in_notes` and so `tools/research/repetition_cli.py`)
-- is judged without P1. Calibration, measured on the built checker over one-line readings of the
violin family F3 and the cello preludes on today's corpus, and COMMITTED as the test
`tests/analysis/checker_bowed_preludes_test.py` (`cello_prelude_passage.md` §7.8; it replaced the cello
miners' checker-calibration file as the record, and that file left with its miner at the cello rewrite, §5.5): F3 `literal_repeat` 5 -> 3 (residues
1006/1 bars 92-93; 1005/4 bars 35-36, 95-96, all kept as errors), cello 10 -> 8. *(Corrected 2026-09-25:
this read 7 -> 5, with 1005/4 77-78, 137-138 and 197-198, measured before the 2026-09-23 corpus rebuild,
whose 1005/4 source wrote its repeats out.)*

### `dead_repeat` / `unseated_repeat` (#0491)

**File:** `src/checker/piece_checker_repeat_runs.py` (`check_repeat_runs`)
**Tests:** `tests/piece_checker_repeat_runs_test.py`

The repeat-run law of an unaccompanied bowed line (D012): a pitch sounds three or more times running
only on an open string, never more than three (`dead_repeat`, error); a run of two inside one beat is
`unseated_repeat` (warning). Silent for every texture but `bowed_solo`'s. It receives the NOTES, not
the voice lines, and groups the voices itself: a co-onset chord is a sonority and breaks the run it
would join, where the voice line keeps only the chord's lowest member and would read it as a
restatement (BWV 1008/1 bars 59-62, four chords over the stopped A2, passes; the same A2s as single
notes fail). Over the cello control (BWV 1007-1012) the chord reading takes `dead_repeat` 12 -> 10
(`tests/analysis/checker_bowed_preludes_test.py`: 1012/1 bars 1, 2, 12, 13, 54, 55, 90-93).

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
