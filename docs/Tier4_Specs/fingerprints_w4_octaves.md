# Spec: fingerprints W4 — beat-level octaves: one predicate, a warning kind, priced at the seats

**Status:** Specification, **NOT BUILT** (re-verified 2026-09-22 on `master` `4680697a4`: no
`is_beat_octave_pair`, `find_pair_beat_octaves`, `beat_octave_cost`, `law_beat_octaves` or
`"beat_octaves"` kind anywhere; the dead HC7 is still in `solver_constraints_hard.py`). Session S4. **Its
IMITATIVE arm may build now; only its PRELUDE arm — §4.3's spun seats, which are the n-voice
preludes' — waits for that campaign's S1.0** (charter `algorithmic_fingerprints.md` §5.1 item 1,
replacing the index order that held all of S4 behind S1.0). S0's T3 input is on `master`, re-mined on
the 2026-09-21 corpus (`924f55268`, `f6e59269d`). **Homed here 2026-09-22 (§5.1 item 13):** the bare
quarter-note octave both voices strike on beat four (invention C/1000 bars 4, 6, 10, 22, 29, 33;
#0496 "Also observed, unowned"); §3's predicate reads two CONSECUTIVE octave beats, so whether it
sees this single one is unmeasured. §2's `beat_length` already exists — see its note. The common contract is
`docs/Tier4_Specs/algorithmic_fingerprints_specs.md`.

**Ruling (2026-09-18, approved):** a new checker kind `beat_octaves` at WARNING tier (the tier list
is ruled; #0396: "the checker tiers win"); at the seats the class is PRICED, never vetoed at zero;
the ceiling is Bach's per-piece distribution (S0's T3), never one mean.

**Responsibility:** Add the metric arm the D013 note-to-note rule cannot see — two beat verticals
on consecutive beats both a perfect octave/unison class while at least one voice moved (similar,
contrary or oblique; intervening notes allowed) — as ONE predicate with one beat model, report it at
warning tier, price it in the episode solver's two live paths and in the certified carriers' ranking,
and forbid it in the subject solver's legal set. Retire the dead HC7. Leave the note-to-note rule,
`TWO_VOICE_HARD_ERROR_KINDS`, `PAIR_GATE_HARD_KINDS` and the weave gate untouched.

**Design:** `algorithmic_fingerprints.md` §2 R4, §4 W4; `checker_bach_calibration.md` (its §5
proposal is superseded here). Corpus ground: S0's T3 `data/mined/<slice>/beat_verticals.yaml`
(per-piece octave-beat and consecutive-octave shares by metre class).

**Prerequisites:** S0 landed (T3). **The prelude arm (§4.3) after the n-voice preludes' S1.0 is on
`master`** (the spun seats are that campaign's); the imitative arm does not wait for it (charter §5.1
item 1). And after the cello prelude's checker stage has landed or in one session with it (both
touch `checker/`) — that is `cello_prelude.md` §8.9's **"S5 — the checker"** (§8.6's three changes
with their must-reject fixtures, plus the Bach calibration test), NOT `cello_prelude_rules_layer.md`'s
S5 ("restore the pooled surface"). [2026-09-22: of that stage only #0491's repeat-run law is on
`master` (`piece_checker_repeat_runs.py`, `004006ba3`) (an ungated WIP salvage; its commit reads
'NOT gated, do not merge'; #0491 open); §8.6's three changes are not built.]

**Depends on:** `checker.piece_checker_parallels`, `checker.piece_checker_applicator`,
`checker.piece_checker_timeline._sounding_walk`, `checker.piece_checker_faults`,
`common.constants_piece`, `theory.metre_beats`, `theory.metre`, `episode.solver_costs_pairwise`,
`episode.solver_types_config`, `episode.solver_constraints_hard`, `counterpoint.law_parallels`
(pattern), `counterpoint.laws`, `counterpoint.solve_layered`, `counterpoint.geometry.CellGeometry`,
`counterpoint.episode_exchange` (`rank_seated`, `rank_seated_refusing`), `realizer.spun_vertical`.

---

## 1 · Scope

### 1.1 In scope

The beat model (`metre_beats`), the predicate and its checker walk, the kind and its tier, the price
in the episode solver (both live paths) and in the certified carriers' ranking, the ranking key in
the spun vertical seat, the CP-SAT law in the subject solver, HC7's retirement, the calibration
reading, tests, docs.

### 1.2 Out of scope, deliberately

- `is_parallel_perfect_pair` and `find_pair_parallels` (D013): unchanged in body and contract.
- `TWO_VOICE_HARD_ERROR_KINDS` (the local generation literal, ruling 2026-08-28) and
  `PAIR_GATE_HARD_KINDS` (the weave/canon gate): unchanged — a warning kind does not enter them.
  The woven body is W8's (#0411).
- Beat-level FIFTHS: not in the kind. T3 measures both classes; extending the kind to fifths is a
  ruling on those numbers, not this session's.
- The nine four-pitch seam callers in eight modules that hold no onset (`render_free_tail_seam`,
  `render_knots_decouple_rules`, `render_repetition_lines`, `render_seams` ×2, `solver_pair._seam_ok`
  — the joint solve's boundary the charter names, unpriced here because §4.1/§8 forbid growth in
  that file — `gait_walk_line`, `spun_suspension`, `surface_companion`) and the note-list backstops that only log
  (`realize_dialogue`, `realize_emit`, `realize_seam`, `surface_contract`) and the hard filters that
  cannot price (`realize_parallel_filter.clean_own_side`, `pseudo_third._drop_parallels`,
  `arioso_accompaniment`, `canon_gate.seat_penalty`): untouched and named. They judge note-to-note
  seams; the beat class is priced where candidates are RANKED (§4).
- The solver's `classify_beat` strong/moderate/weak model: untouched; the new term reads the one beat
  model of §2 from onsets, not from `beat_strength`.

---

## 2 · The beat model — `src/theory/metre_beats.py` (12 statements today; ≤ 80)

```python
def beat_length(*, metre: tuple[int, int]) -> Fraction
    """One beat of the metre in whole-note units: Fraction(1, metre[1]) times _COMPOUND_GROUP (3)
    when is_compound_metre(metre=metre) -- the expression beat_onsets_in_range already holds
    inline, hoisted so it has one home (L017). 4/4, 3/4, 2/4 -> 1/4; 2/2 -> 1/2; 3/8 -> 1/8;
    6/8, 9/8, 12/8 -> 3/8; 9/16 -> 3/16."""
def is_beat_onset(*, onset: Fraction, metre: tuple[int, int]) -> bool
    """(onset % bar_length(metre)) % beat_length(metre=metre) == 0 -- same-unit arithmetic
    (time by time), marked `# lawcheck: L028 a coordinate conversion within one unit (time)`."""
```
`beat_onsets_in_range` calls `beat_length`. `theory/metre.py` (at 80) is not touched.

[2026-09-22: `theory.metre.beat_length(metre)` already exists (`src/theory/metre.py:40`,
`a155126fd`) and #0476 made it the one beat authority (`038290ad1`); the `beat_length` above would
duplicate it, and `beat_onsets_in_range` restates its formula inline with its own `_COMPOUND_GROUP`.
Reconciling §2 is the S4 settle's.]

---

## 3 · The predicate and the checker

### 3.1 `src/checker/piece_checker_beat_octaves.py` (new, ≤ 80)

```python
def is_beat_octave_pair(*, a1: int, b1: int, a2: int, b2: int) -> bool
    """Both verticals a perfect octave/unison class ((a - b) % 12 == 0, marked as a pitch-class
    identity) and at least one voice changed pitch (a2 != a1 or b2 != b1). Motion direction is not
    tested: similar, contrary and oblique all count. A held octave (nothing moved) is not a fault."""
def motion_name(*, a1: int, b1: int, a2: int, b2: int) -> str        # "similar" | "contrary" | "oblique"
def _beat_verticals_for_pair(*, va: int, vb: int, a_notes: list[Note], b_notes: list[Note],
                             metre: tuple[int, int], end: Fraction) -> list[VerticalPair]
    """The beat-sampled sibling of the applicator's common-offset walk: positions =
    beat_onsets_in_range(start=Fraction(0), end=end, metre=metre); one _sounding_walk per voice
    over those positions; a VerticalPair only where both voices sound. `end` is the last
    offset + duration over both voices."""
def _pair_beat_octaves(verticals: list[VerticalPair], *, beat: Fraction) -> list[PieceFault]
    """Consecutive verticals whose onsets differ by exactly one beat (an open beat between two
    verticals breaks the chain) and satisfy is_beat_octave_pair -> PieceFault(kind="beat_octaves",
    onset=cur.t, voices=(cur.va, cur.vb), detail=f"beat octaves ({motion}): {midi(prev)} -> {midi(cur)}")."""
def _check_beat_octaves(by_voice: dict[int, list[Note]], *, metre: tuple[int, int]) -> list[PieceFault]
    """Every unordered voice pair once (the applicator's _all_voice_pairs), higher voice first."""
```

`check_piece` (grandfathered, 32) adds one call, beside the parallels walk, passing `metre`. The
fault's severity comes from `_assign_severities` as for every kind.

### 3.2 The kind — `src/common/constants_piece.py`

`"beat_octaves"` added to `PIECE_FAULT_KINDS` (comment: `# W4: octave/unison on two consecutive
beats with a voice moving between them -- invisible to D013's common-offset walk`) and to
`PIECE_WARNING_KINDS` beside `monotone_pitch_field` with the same clause: "informs and steers, never
gates; promote only on an operator ruling (2026-09-18: warning)". Same commit (an untiered kind
trips `_assign_severities`). The pre-existing omission — `masked_resolution` and
`exposed_second_over_sustain` are emitted but absent from `PIECE_FAULT_KINDS` — is fixed in the same
commit and named in the log.

### 3.3 The seat-side sibling — `find_pair_beat_octaves`

```python
def find_pair_beat_octaves(a_notes: list[Note], b_notes: list[Note], *, metre: tuple[int, int],
                           va: int = 0, vb: int = 1) -> list[PieceFault]
    """The realised-pitch beat-octave detector over two monophonic voices -- the sibling of
    find_pair_parallels, in the same module as the predicate so the seats and the checker cannot
    drift (L017). Needs the metre; a caller without one cannot call it (no default metre, L021)."""
```

---

## 4 · Pricing at the seats

### 4.1 The episode solver's two live paths (`solver_costs_pairwise.py`, 72/80)

**The fact first:** `interval_quality_cost` is reached only through `transition_cost`, which no
production module calls (the same reason HC7 is dead); the two live DP loops INLINE the
perfect-on-strong price themselves — `solver_path._find_path` (`total_c += cfg_perfect_strong`
under `curr_bi == 2` and a perfect class) and `solver_pair.solve_episode_pair` (`c +=
cfg.perfect_on_strong_cost` under `bs == "strong"`), a stated contract
(`tests/solver_cost_equivalence_test.py` replicates the inlined expression). Both files are
grandfathered and over cap (458 / 295): NO new statement. The route that prices the class in
production without growth is **rewrite in place**: the RHS of those two existing statements becomes
a call of one new pricing function (a MODIFIED statement, zero growth), and the equivalence test is
extended to replicate the rewritten expression.

```python
# solver_costs_pairwise.py (72 -> <= 80; else a sibling solver_costs_beat.py called from here)
def beat_octave_term(*, metre: tuple[int, int], prev_onset: Fraction, onset: Fraction,
                     prev_follower_degree: int, prev_leader_degree: int,
                     follower_degree: int, leader_degree: int, config: SolverConfig) -> float:
    """config.beat_octave_cost when both onsets are beat onsets exactly one beat apart
    (metre_beats.is_beat_onset / beat_length), both verticals are a degree-unison class
    ((follower - leader) % 7 == 0, marked as a degree identity) and at least one voice's degree
    changed; else 0.0. The ONE beat model (§2); never beat_strength."""
```
- `solve_episode_pair` holds `metre`, the merged onsets and the DP-loop degrees: its statement
  becomes `c += cfg.perfect_on_strong_cost + beat_octave_term(...)` (the strong-beat condition
  stays on the first term; the second guards itself).
- `_find_path` holds onsets as `grid[i].onset` and the degrees as loop locals but has NO `metre`
  in scope: `metre: tuple[int, int]` is threaded from `solve_episode_voice` (which has it) — a
  modified `def` line, no growth — and the statement becomes `total_c += cfg_perfect_strong +
  beat_octave_term(...)`. (The alternative, a per-position beat flag pre-derived onto `GridPosition`,
  changes `solver_types_data.py` and its builder and is not chosen.)
- `interval_quality_cost` itself is unchanged (a dead path is not extended); `transition_cost`
  keeps calling it.

`SolverConfig` gains `beat_octave_cost: float` and the loader its line;
`data/episode/solver_config.yaml` gains:

```yaml
# beat_octave_cost -- W4 (2026-09-18): an octave/unison on two consecutive beats with a voice moving
# between them. Priced ABOVE a hidden octave (direct_perfect_cost 60.0) and below an unprepared
# strong dissonance (120.0): the solver takes any consonant alternative before it, and takes it
# rather than refuse. Bach's own rate per piece is the ceiling (data/mined/<slice>/beat_verticals.yaml).
beat_octave_cost: 90.0
```

The value is data (the index's "thresholds are data" clause), the ordering is the rationale.
`tests/solver_cost_equivalence_test.py` replicates the two rewritten inline expressions;
`tests/solver_costs_pairwise_test.py` tests `beat_octave_term` directly (§6).

**HC7 retired.** `solver_constraints_hard._strong_beat_parallels_veto` (a hard, degree-domain beat
veto reachable only from `transition_cost`, which no production module calls; it also carries the
`leader_prev_degree` stand-in defect) is deleted with its wiring in `_transition_hard_veto`, and
`episode_solver.md:384-390` stops documenting it as live. The price above is its replacement.

### 4.2 The certified carriers' ranking (`counterpoint/episode_exchange.py`, 63/80)

`rank_seated` and `rank_seated_refusing` (used by the certified exchange, the compound carrier and
the plain arpeggio) sort seated pairs by `(beat_octave_count, -objective_score)` where
`beat_octave_count = len(find_pair_beat_octaves(subject_notes, cs_notes, metre=metre))` over the
seated pair's realised notes (both functions already receive `metre`). Lexicographic: a clean seat
always outranks one with the class; a pair with no clean seat is still seated (priced, not vetoed).

### 4.3 The spun vertical seat (`realizer/spun_vertical._first_parallel_free`, 32/80)

Gains `beat_onsets: tuple[Fraction, ...] = ()`; its choice becomes the first candidate whose
`find_pair_parallels` count does not exceed the baseline AND, among those, the lowest
`find_pair_beat_octaves`-class count restricted to `beat_onsets` (computed over the same
`fig_objs` / `prev_objs + [cand]` lists with a beat-sampled walk over the given onsets — a local
helper in the same module reusing `is_beat_octave_pair`). Every caller passes the FULL beat grid of
its window — `strong_onsets` is never a substitute: `window_strikes` yields strong beats two beats
apart in every simple metre, so a class restricted to them is identically zero, and the held support
sounds THROUGH the intervening beat where the class lives. `spun_peer` and `spun_leapbass` (metre in
scope) pass `beat_onsets_in_range(...)` for the bar; `spin_bar_support` and `spin_bar_suspension`
gain a keyword `beat_onsets: tuple[Fraction, ...]` (35 and 59 statements, room under cap), built at
their wrappers as `beat_onsets_in_range(start=req.bar_start, end=req.bar_end, metre=req.metre)`
(`SecondVoiceRequest` carries all three; `spun_leapbass` already does this) and threaded to
`_first_parallel_free`; `strong_onsets` stays for the strike loop. The prelude's "octave doubling of
see-saw figures" is this seat.

### 4.4 The subject solver — `src/counterpoint/law_beat_octaves.py` (new)

```python
def add_beat_octaves(gm: GridModel, vt: Verticals, md: Melodic, hi: int = 0, lo: int = 1) -> None
    """For each pair of consecutive BEAT cells (p, c) of the geometry: forbid
    unison_class[p] and unison_class[c] and moved_between, where unison_class[x] reifies
    vt.icls[x] == 0 and moved_between reifies (gm.midi[hi][c] != gm.midi[hi][p]) or
    (gm.midi[lo][c] != gm.midi[lo][p])."""
```
`CellGeometry` gains `beat: tuple[bool, ...]` (from `is_beat_onset` over `unit * c`; `geometry.py`
27/80). Registered in `laws.build_legal_model` after `add_parallel_perfect` and in
`solve_layered._new_pair_terms` per pair. Hard in the subject standard (the legal set is
"deliberately stricter than the piece tiers", `laws.py`); the falsifier fixture per
`tests/counterpoint/conformance_falsifier_test.py` (`_VERTICAL_LAWS` gains `add_beat_octaves`;
`_FIXTURES` gains a QUARTER-NOTE oblique or contrary octave pair in 2/4 — the `_pin` idiom pins
quarters only, so the passing-sixteenth variant is not expressible there — that trips no other
subject-hard kind: admitted without the law, refused with it). The oracle needs the kind:
`tests/counterpoint/support.py::SUBJECT_HARD_KINDS` (test-local; `detector_hard_faults` filters
`check_piece` to it) gains `"beat_octaves"`, else the fixture's `faults == {kind}` assertion fails
regardless of the law. `TWO_VOICE_HARD_ERROR_KINDS` is untouched.
**Consequence:** the committed subject frames were swept without this law; W7's sweeps run under it
and the prize counts may fall. [2026-09-22: W7's six-frame re-sweep runs NOW, before W4 (charter
§5.1 item 3); if this law then moves the legal set a second sweep is accepted, its ear cost paid only
if prizes move.] `TWO_VOICE_HARD_ERROR_KINDS` (the certify GATE) is not changed: the
solve is stricter than the gate, as the law file's docstring already states.

---

## 5 · The calibration reading

T3's per-piece `consecutive_octave_share` (per slice, by metre class) is the ceiling distribution.
The matrix sweep (index spec §4) reports per composed piece
`beat_octaves warnings / (beats − open beats − 1)` from the checker's fault list and the piece's beat
count, and flags a piece above the slice's per-work p90. `tools/analysis/corpus_check_cli.py` run
over the inventions now tallies `beat_octaves:warning=N` — the note-to-note calibration numbers
(16/10/5 over 14 inventions) are unchanged and re-recorded beside it.

---

## 6 · Tests (`check_*`, must-rejects per E007, authored bars per E008)

- `tests/metre_beats_test.py`: `beat_length` for 4/4, 3/4, 2/4, 2/2, 3/8, 6/8, 9/8, 12/8, 9/16; a
  refused denominator; `is_beat_onset` on and off the grid.
- `tests/piece_checker_beat_octaves_test.py` (the idiom of `piece_checker_test.py`: `_n(pitch,
  onset, duration, voice)`, `_kinds`): must-reject — octave→octave on beats 1→2 with a passing
  sixteenth between (similar); contrary octaves (B4/B3 → F♯5/F♯3); oblique (one voice holds, the
  other moves an octave); a 12/8 case at dotted-quarter beats; a 3/8 case at eighth beats. Must-pass
  — octave on beat 1 then a third on beat 2; a held octave over two beats; an octave, a rest beat,
  an octave (the chain breaks); an octave at beat 1 and beat 3 with a sixth at beat 2. Severity:
  `beat_octaves` is warning with no spans; tier membership (in `PIECE_WARNING_KINDS`, not in
  `PIECE_ERROR_KINDS`, not in `TWO_VOICE_HARD_ERROR_KINDS`).
- `tests/piece_checker_walk_test.py`: the beat-sampled walk skips a beat where a voice rests.
- `tests/solver_costs_pairwise_test.py` (new): `beat_octave_term` is `config.beat_octave_cost` on a
  beat-to-beat degree-unison with motion, 0 on a held unison, 0 off-beat, 0 two beats apart;
  `tests/solver_cost_equivalence_test.py` replicates the two rewritten inline expressions.
- `tests/counterpoint/conformance_falsifier_test.py`: the new law's fixture.
- `tests/counterpoint/episode_exchange_test.py`: a seat with a beat octave ranks below a clean one
  of lower objective; a pair with only octave-bearing seats still returns them.
- `tests/spun_peer_test.py` / `tests/spun_support_clearance_test.py`: `_first_parallel_free` prefers
  the beat-clean candidate and still returns a candidate when none is clean.
- `tests/episode_solver_test.py`: no HC7 fixture exists (nothing asserts `rule ==
  "strong_beat_parallels"`); the existing `transition_cost` call (a strong-beat dissonance case)
  must still pass after `_transition_hard_veto` loses the HC7 branch.

---

## 7 · Predictions

- Matrix: error-clean counts unchanged (a warning gates nothing; the seats price, never veto); every
  piece gains a `beat_octaves` warning count; the per-piece share sits inside T3's per-work p10–p90
  for most cells — a cell above p90 is reported, not tuned.
- Duetto G/1: bars 23, 26, 28 (certified carriers) re-seat where a clean seated pair exists; bar 32
  (compound carrier) likewise; the checker reports what remains.
- Invention C/1000: the strong-beat octave share Bob counted (34 of 64) falls; the number is read
  off the checker and T3's histogram, not asserted.
- Subject sweeps (W7): fewer prizes; the count is recorded (the sweep AFTER W4 is the second one
  §5.1 item 3 accepts — the first re-sweep runs before W4).

---

## 8 · Gate

The index matrix; the tests above plus `tests/piece_checker_test.py`, `tests/masked_resolution_test.py`,
`tests/counterpoint/exposed_slice_test.py` (tier pins), `tests/weave_realizer_test.py` (unchanged
gate); lawcheck `--new-only` on every touched file (the `% 12` / `% 7` sites carry their L028
marker); `validate.py`; M008 direct: `solver_costs_pairwise.py` ≤ 80 after the extension (else the
new term lives in a sibling `solver_costs_beat.py` called from it), `solver_path.py` and
`solver_pair.py` with NO statement growth, `metre_beats.py`, the two new modules. Bob blind on the
episode bars of one seed per genre; no A/B (a correction with corpus ground); Chaz reads the warning
counts against T3.

---

## 9 · Doc drift (same commit)

`laws.md` D012 (the warning list gains `beat_octaves`), D013 (the metric arm is a second, beat-sampled
predicate beside the common-offset rule), E010 (the exempt-warnings list); `constants_piece.py`
comments; `docs/Tier4_Specs/piece_checker.md` (tier table; a "Beat octaves" section beside
"Common offsets"; the pre-existing drift — `PieceSpan` fields and the stale six-kind list with
`spacing` — fixed while there, as `nvoice_checker_rules.md` prescribes); `checker_bach_calibration.md`
§5 (superseded by the ruling: warning, priced; the ceiling's home); #0396's resolution note (a kind
added under the 2026-09-18 ruling); `piece_checker_parallels.py` docstrings (the sibling);
`episode_solver.md` (HC7 removed; the new term's contract; `SolverConfig` field lists);
`src/episode/_readme.md` and `solver_costs*.py` docstrings; `solver_config.yaml` comment;
`counterpoint_solver_legal_set.md` §4 law table (a row for `beat_octaves`, kind H; its §8 is prose
on code location and lists no modules, and `src/counterpoint/_readme.md` does not exist — the
session creates that readme, naming the law modules, and says so); `laws.py` docstring and
`solve_layered` comment; `src/theory/_readme.md` and `metre_beats.py`
docstring; `weave_realizer_wiring.md` / `weave_gate.py` docstring (the gate reads hard kinds only;
`beat_octaves` is W8's); `bicinium_genre.md` §9.3 (the carriers now rank by the class);
`algorithmic_fingerprints.md` §4 W4 (the settled design; correct "`perfect_on_strong_cost` is a
function" to the field + `interval_quality_cost`, and the call-site count to 10 + 9); `nvoice_checker_rules.md`
(procedure followed).

---

## 10 · Hard stops

- A seat that VETOES the class (a candidate refused at zero because of it): the ruling is priced.
- A file over cap growing by one statement (`solver_path.py`, `solver_pair.py` — the rewrite in
  place of §4.1 is the only admissible form there — `surface_companion.py` at 79,
  `render_repetition_frame.py` / `render_certified_*` at 80).
- A second beat model (a seat reading `beat_strength == "moderate"` as "on a beat").
- A fixture extracted from composed output instead of authored.
- The one confirming compose per cell; a surprise is a stop.
