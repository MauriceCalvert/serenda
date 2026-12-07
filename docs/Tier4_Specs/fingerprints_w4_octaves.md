# Spec: fingerprints W4 — beat-level octaves: one predicate, a warning kind, priced at the seats

**Status:** Specification. **Imitative arm BUILT 2026-09-23** (the as-built bracket at the end of
this paragraph); before that **NOT BUILT** (re-verified 2026-09-22 on `master` `4680697a4`: no
`is_beat_octave_pair`, `find_pair_beat_octaves`, `beat_octave_cost`, `law_beat_octaves` or
`"beat_octaves"` kind anywhere; the dead HC7 is still in `solver_constraints_hard.py`). Session S4. **Its
IMITATIVE arm may build now; only its PRELUDE arm — §4.3's spun seats, which are the n-voice
preludes' — waits for that campaign's S1.0** (charter `algorithmic_fingerprints.md` §5.1 item 1,
replacing the index order that held all of S4 behind S1.0). S0's T3 input is on `master`, re-mined on
the 2026-09-21 corpus (`924f55268`, `f6e59269d`). **Homed here 2026-09-22 (§5.1 item 13):** the bare
quarter-note octave both voices strike on beat four (invention C/1000 bars 4, 6, 10, 22, 29, 33;
#0496 "Also observed, unowned"); §3's predicate reads two CONSECUTIVE octave beats, so whether it
sees this single one is unmeasured. §2's `beat_length` already exists — see its note. The common contract is
`docs/Tier4_Specs/algorithmic_fingerprints_specs.md`. [2026-09-23, S4 settle: the imitative arm's
design is SETTLED before code — charter §4 W4 "Settled design" (with predictions P1–P12) and §9's S4
table (R1–R10). Each refuted claim below carries a dated bracket; where this text and the settled
design disagree, the settled design governs.] [2026-09-23, AS BUILT: the imitative arm is **BUILT**
on `s/w4-octaves` (§2, §3, §4.1, §4.2, §4.4 and their tests). Where the build departed from the
settled design, an "as built" bracket in that section says what was built. §4.3 (the prelude arm)
and pricing `_find_path` stay deferred; the §4.4 law reaches `master` only after the W7 re-sweep.
The gate is charter §4 W4's P1–P12, then Bob and Chaz.] [2026-09-25, metric parallels (C1 of
`docs/Tier4_Specs/metric_parallels.md`): the metric arm grows a SECOND kind beside this one. `metric_parallels` samples each
pair on the beat grid AND its first subdivision, takes D013's similar perfects (fifths included) and
contrary octaves with both pitch classes moved, and reports only what neither `parallel_perfect` nor
`beat_octaves` reports; `beat_octaves` itself is unchanged in rule, tier and every consumer. §4.3's
prelude arm is REPLACED by that design's C2 (the seat prices the metric class, tiered under each
ranker's safety keys) and is not built as written here.]

**Ruling (2026-09-18, approved):** a new checker kind `beat_octaves` at WARNING tier (the tier list
is ruled; #0396: "the checker tiers win"); at the seats the class is PRICED, never vetoed at zero;
the ceiling is Bach's per-piece distribution (S0's T3), never one mean. [2026-12, the seats today:
the class is priced by `episode_exchange`, `surface.surface_beat_bass_price`,
`realizer/support_cost.py` and every search through `checker.fault_cost`. One seat VETOES it: the
accompanied canon's free bass (`canon/canon_bass_pair_gate._bass_pair_clean`, since 2026-11-24)
refuses a candidate bass on any `find_pair_beat_octaves` member against a strict voice, outside the
gate tuples. No ruling retires this ruling for the canon, so the ruling stands and that veto is a
code defect (§10's first hard stop). The woven path's octave-shadow veto (`weave/weave_veto.py`)
refuses a different, derived class -- three consecutive W4 links in one pair, which Bach's trio
sonatas never write -- and leaves single members to the price.]

**Responsibility:** Add the metric arm the D013 note-to-note rule cannot see — two beat verticals
on consecutive beats both a perfect octave/unison class while at least one voice moved (similar,
contrary or oblique; intervening notes allowed) — as ONE predicate with one beat model, report it at
warning tier, price it in the episode solver's two live paths and in the certified carriers' ranking,
and forbid it in the subject solver's legal set. Retire the dead HC7. Leave the note-to-note rule,
`TWO_VOICE_HARD_ERROR_KINDS`, `PAIR_GATE_HARD_KINDS` and the weave gate untouched. [2026-09-23, S4
settle: ONE live path prices episodes, `solve_episode_pair` — not two (R5, §4.1); and
`SUBJECT_CLASS_HARD_KINDS` is untouched too, because it gates a seat (R9, §4.4).]

**Design:** `algorithmic_fingerprints.md` §2 R4, §4 W4; `checker_bach_calibration.md` (its §5
proposal is superseded here). Corpus ground: S0's T3 `data/mined/<slice>/beat_verticals.yaml`
(per-piece octave-beat and consecutive-octave shares by metre class).

**Prerequisites:** S0 landed (T3). **The prelude arm (§4.3) after the n-voice preludes' S1.0 is on
`master`** (the spun seats are that campaign's) [2026-09-25: S1.0 is on `master`; the prelude arm
is now `docs/Tier4_Specs/metric_parallels.md`'s C2, not §4.3; C2 was analysed and NOT built (docs/Tier4_Specs/metric_parallels.md, C2 status)]; the imitative arm does not wait for it (charter §5.1
item 1). And after the cello prelude's checker stage has landed or in one session with it (both
touch `checker/`) — that is `cello_prelude.md` §8.9's **"S5 — the checker"** (§8.6's three changes
with their must-reject fixtures, plus the Bach calibration test), NOT `cello_prelude_rules_layer.md`'s
S5 ("restore the pooled surface"). [2026-09-22: of that stage only #0491's repeat-run law is on
`master` (`piece_checker_repeat_runs.py`, `004006ba3`) (an ungated WIP salvage; its commit reads
'NOT gated, do not merge'; #0491 open); §8.6's three changes are not built.] [2026-09-23, S4
settle: the stage is still not built and no live worktree edits `checker/` or `constants_piece.py`.
The imitative arm proceeds under the build-now ruling; the cello checker stage rebases over W4 and
registers its own kinds in the tier-partition assert of §3.2.]

**Depends on:** `checker.piece_checker_parallels`, `checker.piece_checker_applicator`,
`checker.piece_checker_timeline._sounding_walk`, `checker.piece_checker_faults`,
`common.constants_piece`, `theory.metre_beats`, `theory.metre`, `episode.solver_costs_pairwise`,
`episode.solver_types_config`, `episode.solver_constraints_hard`, `counterpoint.law_parallels`
(pattern), `counterpoint.laws`, `counterpoint.solve_layered`, `counterpoint.geometry.CellGeometry`,
`counterpoint.episode_exchange` (`rank_seated`, `rank_seated_refusing`), `realizer.spun_vertical`.
[2026-09-23, S4 settle: also `episode.solver_pair` (the one live loop) and `episode.solver_types`
(`PairState` moves there), `analysis.harmony.beat_verticals` (its motion rule delegates to the
checker), `episode.render_exchange_interval`, `episode.render_certified_exchange` /
`render_certified_arpeggio`; `theory.metre.beat_length` is the one beat authority;
`realizer.spun_vertical` is the deferred prelude arm's; `episode.solver_path` is not touched.]
[2026-09-25: the prelude arm's seat is `docs/Tier4_Specs/metric_parallels.md`'s C2, which would price the metric class
(`find_pair_metric_parallels`), not `find_pair_beat_octaves`; it was analysed and NOT built, so
`realizer.spun_vertical` still reads D013 only.]

---

## 1 · Scope

### 1.1 In scope

The beat model (`metre_beats`), the predicate and its checker walk, the kind and its tier, the price
in the episode solver (both live paths) and in the certified carriers' ranking, the ranking key in
the spun vertical seat, the CP-SAT law in the subject solver, HC7's retirement, the calibration
reading, tests, docs.

[2026-09-23, S4 settle: this session builds the IMITATIVE arm. The spun vertical seat (§4.3) is the
deferred prelude arm [2026-09-25: superseded by `docs/Tier4_Specs/metric_parallels.md` C2, analysed and not built]; `_find_path` is not priced (R5, deferred to the operator's word); the CP-SAT
law is built but integrated into `master` only after the W7 re-sweep lands (charter §5.1 items 3,
14). Added fix-not-file: `tools/mine_cello_prelude_checkcal.py`'s reach tables gain `beat_octaves`,
`dead_repeat`, `unseated_repeat` and `final_sonority` (its `_surface_rows` raises KeyError on all
four), its `_EXTRA_KINDS` union goes, and `data/mined/cello_preludes/checker_calibration.yaml` is
regenerated; `analysis/io/ornament_collapse.py` delegates to `theory.metre.beat_length` (same
values).] [2026-09-23, as built: the reach tables and `_EXTRA_KINDS` are done — `final_sonority`,
`dead_repeat` and `unseated_repeat` run on one voice, `beat_octaves` needs two, and `_all_kinds()` is
`PIECE_FAULT_KINDS`, which the tier-partition assert now makes the whole vocabulary. The YAML is
**NOT** regenerated: that needs the corpus, which lives in the main checkout only, so it still lacks
the four kinds' rows and still shows `in_PIECE_FAULT_KINDS: false` for `masked_resolution` and
`exposed_second_over_sustain` (a column the partition now makes always true). `ornament_collapse` is
done as written.] [2026-09-23, gate follow-up: the tool now passes the engine cello's own open
strings (`data/instruments/cello.yaml`'s `reach.strings`, read through the reach model it already
loads, and recorded under `meta.inputs.cello.open_strings`), so `dead_repeat` / `unseated_repeat`
run on Bach's lines as on a composed cello line. The regeneration is STILL owed, and the reason is
not the corpus's location -- `--db D:\projects\serenda\corpus\canonical.db` reaches it from a
worktree -- but its GENERATION: the tool asserts `chains.yaml` and `arc.yaml` share the DB's
corpus stamp, both were mined on the 2026-09-17 build and `canonical.db` is the 2026-09-21 rebuild,
so it refuses until `mine_cello_prelude_chains.py` and `mine_cello_prelude_arc.py` are re-run on it.]

### 1.2 Out of scope, deliberately

- `is_parallel_perfect_pair` and `find_pair_parallels` (D013): unchanged in body and contract.
- `TWO_VOICE_HARD_ERROR_KINDS` (the local generation literal, ruling 2026-08-28) and
  `PAIR_GATE_HARD_KINDS` (the weave/canon gate): unchanged — a warning kind does not enter them.
  The woven body is W8's (#0411). [2026-12: the tuples are still unchanged, but the canon's free
  bass reads `find_pair_beat_octaves` directly as a veto (`canon/canon_bass_pair_gate.py`); see the
  Ruling's bracket.]
- Beat-level FIFTHS: not in the kind. T3 measures both classes; extending the kind to fifths is a
  ruling on those numbers, not this session's. [2026-09-25: ruled under the operator's delegation
  as the SEPARATE kind `metric_parallels`, not an extension of this one — fifths (and octaves) in
  similar motion across an intervening vertical, on the beat or its first subdivision, both pitch
  classes moved; see `docs/Tier4_Specs/metric_parallels.md` §4. `beat_octaves` still reads octaves only.]
- The nine four-pitch seam callers in eight modules that hold no onset (`render_free_tail_seam`,
  `render_knots_decouple_rules`, `render_repetition_lines`, `render_seams` ×2, `solver_pair._seam_ok`
  — the joint solve's boundary the charter names, unpriced here because §4.1/§8 forbid growth in
  that file; no longer present in `episode/solver_pair.py` (2026-12) — `gait_walk_line`, `spun_suspension`, `surface_companion`) and the note-list backstops that only log
  (`realize_dialogue` (deleted at the parts core's K3, address-or-delete), `realize_emit`, `seam_carry.seam_faults` (`realize_seam` until `prelude_voices.md`
  §10 S1.5b R0), `surface_contract`) and the hard filters that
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

[2026-09-23, S4 settle (R1): RECONCILED. `metre_beats` defines no `beat_length`: it imports
`theory.metre.beat_length`, deletes `_COMPOUND_GROUP`, and `beat_onsets_in_range` steps by the
import (values unchanged, so `beat_grid` and `spun_leapbass` are byte-identical). The authority stays
POSITIONAL, not keyword-only — positional callers exist at `rhythm_split.py:125`,
`metre_seed_test.py:260-262` and `solo_line_line_test.py:84,120,133,319`. `is_beat_onset` is
`onset % beat_length(metre) == 0`: the bar is always a whole number of beats, so the `% bar_length`
above is redundant (its L028 marker is added only if lawcheck fires). `theory/metre.py` is 93
statements and grandfathered, not "at 80"; it is untouched.]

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

[2026-09-23, S4 settle (R3): `motion_name` as written would duplicate T3's classifier,
`analysis/harmony/beat_verticals.py:83` `_motion` (the same rule). This module becomes its ONE home
and returns all four names — `held`, `oblique`, `similar`, `contrary` — with `MOTIONS` moving here;
`beat_verticals._motion` delegates to it (`analysis` already imports `checker`: no new layer edge).
`is_beat_octave_pair` is therefore "both verticals octave class AND `motion_name(...) != "held"`",
so the same octave re-struck on the next beat around a neighbour figure is `held` and not a fault.
Settled with it: `_beat_verticals_for_pair` takes no `end` argument; its `start` is the earlier first
onset of the two voices (not `Fraction(0)`, so an absolute-onset fragment is phased correctly) and
its `end` the latest note end. `_check_beat_octaves` calls `find_pair_beat_octaves` per voice pair, so
the checker walk and the seats share one authority, and the walk uses `_sounding_walk` by name, which
`piece_checker_walk_test.py`'s equivalence test covers.] [2026-09-25, metric parallels C1: the walk is
renamed `_grid_verticals_for_pair(..., step)` (public, `grid_verticals_for_pair`, since the parts core's M1, which the line kernel reads) and reads `theory.metre_beats.grid_onsets_in_range`;
W4 passes the beat, so its verticals are identical. The same module now also holds the metric class
(`is_metric_parallel_pair`, `find_pair_metric_parallels`, `_check_metric_parallels`), which walks the
beat grid and its first subdivision; `check_piece`'s one D013/W4 statement gains it as a third term.
`docs/Tier4_Specs/metric_parallels.md`.] [2026-12: the walk reads each voice through
`piece_checker_timeline._walk_ticks`, and `check_piece` now dispatches through check groups
(`checker.piece_checker.run_groups`); `parallel_perfects`, `beat_octaves` and `metric_parallels` are
three groups of `checker/piece_checker_groups.py`, so the folded statement below is history.]

`check_piece` (grandfathered, 32) adds one call, beside the parallels walk, passing `metre`. The
fault's severity comes from `_assign_severities` as for every kind. [2026-09-23, S4 settle (R4): 32
was an old MODULE count. Today `piece_checker.py` is 34 statements and `check_piece` is 30 — exactly
the function cap, so an added statement is a hard stop. The call is FOLDED into the existing
statement at `piece_checker.py:174`:
`faults.extend(_check_parallel_perfects(by_voice=by_voice) + _check_beat_octaves(by_voice=by_voice, metre=metre))`
— zero growth.]

### 3.2 The kind — `src/common/constants_piece.py`

`"beat_octaves"` added to `PIECE_FAULT_KINDS` (comment: `# W4: octave/unison on two consecutive
beats with a voice moving between them -- invisible to D013's common-offset walk`) and to
`PIECE_WARNING_KINDS` beside `monotone_pitch_field` with the same clause: "informs and steers, never
gates; promote only on an operator ruling (2026-09-18: warning)". Same commit (an untiered kind
trips `_assign_severities`). The pre-existing omission — `masked_resolution` and
`exposed_second_over_sustain` are emitted but absent from `PIECE_FAULT_KINDS` — is fixed in the same
commit and named in the log.

[2026-09-23, S4 settle (a design addition, after the precedent of `PIECE_ENDING_SCOPED_KINDS`'s
assert): an import-time assert after `PIECE_WARNING_KINDS` makes the tier list STRUCTURAL — the
error, warning and cadence-scoped sets pairwise disjoint, their union equal to `PIECE_FAULT_KINDS`.
On master's constants it fails on the two omitted kinds, which is its must-reject. The module also
gains `PIECE_OCTAVE_CLASS: int = 0` and `PIECE_OCTAVE_SEMITONES: int = 12`, the interval's one home
for the checker, the CP-SAT law, the solver term and `beat_verticals` (whose private `_SEMITONES` /
`_OCTAVE_CLASS` they replace).]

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
extended to replicate the rewritten expression. [2026-09-23, S4 settle: only `solve_episode_pair`'s
loop prices episodes (R5, below); the rewrite as written fails (R6, below); the equivalence test is
not extended (R7, below).]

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

[2026-09-23, S4 settle (R5): REFUTED — `_find_path` does not price episodes. In episodes both
`solve_voice` callers are solos (`has_leader` is False), so its pairwise block never runs there; in
production it runs only for `canon/canon_bass.py:173` (canons are closed by ruling) and
`gait/gait_dev_span.py:162` (the dances' development bass). It is NOT rewritten and `metre` is NOT
threaded into it; `solver_path.py` is untouched. Pricing it is deferred and needs the operator's
word: it would move notes in the closed canon campaign and in the dances' development bass.]

[2026-09-29, the N-voice parts core's K11: `gait/gait_dev_span.py` had had no caller since D3 and is deleted, so
`canon_bass` is `_find_path`'s one production pairwise caller; pricing it would move canon notes only.
[2026-12: that call is now `canon/canon_free_line.py:117`, the accompanied canon's free line.]]

[2026-09-23, S4 settle (R6): the rewrite as written fails three ways. (a) Left inside the existing
`if bs == "strong"`, the term fires only on `classify_beat` strong beats. (b) The motion test compares
DEGREES, which wrap every 7, so an octave leap reads as no motion and §6's own oblique must-reject
would never be priced. (c) The pair DP state holds only each voice's pitch at the previous MERGED
onset, so a term comparing position p with p−1 sees two beats only when neither voice attacks
between them — the class-defining case, a passing sixteenth between the octaves, would be invisible.
Settled: `solver_costs_pairwise.py` (72) has 8 statements of headroom, not enough, so the term lives
in a sibling `src/episode/solver_costs_beat.py`:
`beat_octave_term(*, metre, onsets: list[Fraction], p: int, state: PairState, pred_map: list[dict[PairState, PairState | None]], leader_pl: int, follower_pl: int, leader_degrees: dict[int, int], follower_degrees: dict[int, int], config: SolverConfig) -> float`.
Its guards, cheapest first, each returning 0.0: the current vertical's degree class is not the unison
class (L028: a degree identity); `onsets[p]` is not a beat onset; the previous beat
`onsets[p] − beat_length(metre)` lies before `onsets[0]`; then the state at
`q = bisect_right(onsets, prior_t) − 1` is walked back along `pred_map` (a helper asserting no
`None`), and that vertical's degree class is not unison, or neither voice's PITCH LEVEL moved.
Otherwise `config.beat_octave_cost`. `solve_episode_pair`'s two statements (`:678-679`) become ONE:
`c += (cfg.perfect_on_strong_cost if bs == "strong" and curr_iv in PERFECT_INTERVAL_CLASSES else 0.0) + beat_octave_term(...)`
— identical whenever the term is 0.0. `PairState` moves to `solver_types.py` beside `State` (no
`solver_pair` ↔ `solver_costs` cycle); the term is re-exported by `solver_costs` and `episode_solver`;
`solver_pair.py` goes 295 → 293. The backpointer read is non-Markov — it prices the best path INTO
the state — and Chaz must judge it; the rejected alternative, the last beat's pitches in the state,
multiplies the state space under the fixed 500-state beam. The term, like `classify_beat`, is right
only if the grid origin is beat-aligned: a matrix cell whose `solve_episode_pair` origin is off the
beat is a stop.]

[2026-09-23, as built: `src/episode/solver_costs_beat.py` (23 statements) holds `beat_octave_term`
and a helper `_state_at`. There is NO `bisect_right`: `_state_at` walks `pred_map` back from `state`
one merged position per backpointer until the onset is at or before the previous beat, which finds
q without a separate Fraction search in the hot loop, and asserts no `None` on the way. The guards
run in the settled order — the current degree class, the beat, the solve's opening, the backpointer
walk, the previous degree class, the pitch-level motion. The origin precondition HOLDS: both callers
lay their grids in the piece's ABSOLUTE frame from bar 1's downbeat — `render_repetition_solve.py`
through `apply_transform(onset_offset=frame.rep_onset)` (absolute, not the "rep-relative" of the
S4 plan) and `render_free_tail_voices.py` from `tail_onset` — and no composing path has a pickup bar.
A #0500 `start_offset` can open a rep off the beat; the term still reads the true beats, and that
rep's first beat has no previous beat inside the solve. `solve_episode_pair` carries the single
statement above; `PairState` lives in `solver_types.py`; the term is re-exported by `solver_costs`
and `episode_solver`. Tests: `tests/solver_costs_beat_test.py` — the unit cases of §6 on authored
backpointer chains, plus the behaviour pair (the free follower takes the octave at price 0.0 and
avoids it at the shipped price).]

[2026-09-23, gate follow-up: the "`onsets[p]` is a beat" guard left a coverage gap -- a beat on
which NEITHER voice attacks (both sustain across it) was never priced, though the checker's
sounding walk reports it. The term now takes `end: Fraction` and prices the FIRST beat of p's span
`[onsets[p], onsets[p + 1] or end)`, `ceil(onsets[p] / beat_length) * beat_length`, returning 0.0
when no beat falls inside the span; the previous beat is one beat before it and the rest is
unchanged. `solve_episode_pair` passes `end` from its single pricing statement as the earlier of
the two voices' last note ends (the grids' own durations), bound in place of a dead `inf` alias,
so `solver_pair.py` stays at 293; the module is 27 statements, the term 18. Consistent, not
optimal: when a voice attacks twice or more after the previous beat, histories with different
previous-beat verticals merge at the state extended and an unpriced twin can be discarded before
the price is seen -- the same class of approximation as the 500-state beam
(`episode_solver.md` §5.11a).]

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
`tests/solver_costs_pairwise_test.py` tests `beat_octave_term` directly (§6). [2026-09-23, S4 settle
(R7): the equivalence test replicates only `_find_path`'s MELODIC costs — nothing pairwise — so
extending it covers nothing; it is NOT extended. The term is tested in `tests/solver_costs_beat_test.py`
(§6), by unit tests on authored `onsets` / `pred_map` chains and by behaviour tests on
`solve_episode_pair`. `SolverConfig` gains the field after `:55` and the loader its line after
`:119`.]

**HC7 retired.** `solver_constraints_hard._strong_beat_parallels_veto` (a hard, degree-domain beat
veto reachable only from `transition_cost`, which no production module calls; it also carries the
`leader_prev_degree` stand-in defect) is deleted with its wiring in `_transition_hard_veto`, and
`episode_solver.md:384-390` stops documenting it as live. The price above is its replacement.
[2026-09-23, S4 settle: with it go the `_pl_to_degree` import and every `_transition_hard_veto`
parameter the deletion leaves unread (read today only by the HC7 wiring at `:214-223`:
`prev_beat_strength`, `prev_prev_beat_strength`, `opening_degree`); `transition_cost` drops `prev_prev_beat_strength` if it is then only forwarded,
and `tests/episode_solver_test.py`'s fixture (`:696-708`) takes the keyword update.
`solver_constraints_hard.py` goes 56 → 42.] [2026-09-23, as built: exactly so — all three
parameters were read only by HC7 and are gone from `_transition_hard_veto`, and `transition_cost`
drops `prev_prev_beat_strength`; `episode_solver.md` §5.1 records the retirement and §5.11a the
term.]

### 4.2 The certified carriers' ranking (`counterpoint/episode_exchange.py`, 63/80)

`rank_seated` and `rank_seated_refusing` (used by the certified exchange, the compound carrier and
the plain arpeggio) sort seated pairs by `(beat_octave_count, -objective_score)` where
`beat_octave_count = len(find_pair_beat_octaves(subject_notes, cs_notes, metre=metre))` over the
seated pair's realised notes (both functions already receive `metre`). Lexicographic: a clean seat
always outranks one with the class; a pair with no clean seat is still seated (priced, not vetoed).

[2026-09-23, S4 settle (R8): as written this counts the wrong pair, from notes that do not exist.
The functions receive `SliceVoice` pairs, not notes — `subject_notes` / `cs_notes` do not exist — and
on the duetto's @10/@12 reps the pair SEATED is the LIFTED countersubject (`exchange_cs_options`
tries it first), not the pair ranked. Settled: `rank_seated` and `rank_seated_refusing` keep their
four positional parameters and gain required keywords `*, interval: int | None, onset: Fraction`.
Per surviving pair, `lifted = None if interval is None else seated_at_interval(...)`, and the count
is `len(find_pair_beat_octaves(...))` over the realisation of `[subject, lifted or cs]` shifted to
`onset + n.onset` (the rep's beat phase) and split by voice. `SeatedExchange` gains
`lifted: SliceVoice | None` and `beat_octaves: int`; the sort key is `(e.beat_octaves, -e.score)`.
`render_exchange_interval.exchange_cs_options(*, lifted, cs)` returns `[lifted, cs]` or `[cs]`, so the
lift is no longer computed twice. Callers: `render_certified_exchange.py:234-238` (passes
`interval=interval, onset=frame.rep_onset`) and `render_certified_arpeggio.py:262` (`interval=None`),
both at 80 — modified lines only. This reads the seat's own realisation, as `objective_score` already
does; it never reads the composed piece.]

[2026-09-23, as built: as settled, through a helper `_beat_octave_count(*, notes, onset, metre)`
(it moves each note to `onset + n.onset` with `dataclasses.replace`, splits by voice, and returns
`len(find_pair_beat_octaves(...))`, imported lazily). With no lift the count reuses the plain pair's
realisation, the one `objective_score` reads. `SeatedExchange` is now built by keyword. Both carriers
at 80 stayed at 80. Three consequences the build names: (1) `seated_at_interval` now runs for every
seat-clean pair on a rep with a scheduled interval, not only for the pairs the carrier's loop
reached; (2) when the lift later fails the carrier's context gates, the carrier falls back to the
plain countersubject, whose count is not the one ranked — accepted; (3) the count is taken on
pitches realised in one key with no chord-driven raise, so an octave in the count can be a semitone
off the rendered surface, exactly as for `objective_score`. Tests in
`tests/counterpoint/episode_exchange_test.py` also pin the beat phase: one pair counts 1 at onset 0
and 0 an eighth late.]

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

[2026-09-23, S4 settle: DEFERRED — this is the prelude arm, which waits for the n-voice preludes'
S1.0 (charter §5.1 item 1); the prelude and praeludium cells are report-only until then. The
seat has four callers (`spun_leapbass`, `spun_peer`, `spun_support` with its `spun_gesture` wrapper,
`spun_suspension`). Corrections recorded for then: `spin_bar_peer` has no `bar_start`, so the beat
grid is threaded from `spun_dialogue.py:81` or built as an argument inside the call at
`spun_peer.py:351` (75/80); the seat's test file is `spun_peer_test.py`, not
`spun_support_clearance_test.py`.]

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

[2026-09-23, S4 settle (R9): which gates change is misstated. The certify gate is
`PAIR_GATE_HARD_KINDS` (`counterpoint/certify.py`), not `TWO_VOICE_HARD_ERROR_KINDS`. And the spec
never names `SUBJECT_CLASS_HARD_KINDS`, which MUST stay untouched: it gates `episode_exchange._judge`,
which is a SEAT, and the ruling is that seats price the class, never veto it. All three tuples are
untouched. Only the oblique fixture is inexpressible — `pin_realised` turns a repeated pitch into a
held half note, over the default window's 1/4 cap — so the falsifier fixture is the CONTRARY pair
`("beat_octaves", (2, 4), 1, [72, 79], [60, 55])`: all tonic chord tones, inside the 55–84 ranges,
quarters only, no repeated pitch; the three existing fixtures hold no class-0 vertical and stay
single-fault. The law is settled as: the beat cells are those with `gm.geom.beat[c]`; per beat cell
one reified bool `vt.icls[c] == PIECE_OCTAVE_CLASS`; for each consecutive pair (p, c),
`gm.midi[hi][c] == gm.midi[hi][p]` and `gm.midi[lo][c] == gm.midi[lo][p]`, each enforced only if
both bools hold — realised MIDI at the two beats, as the checker compares, never `md.moved` (`md`
stays in the signature for the adders' common shape). `CellGeometry.beat` is filled inside the
existing loop by `is_beat_onset(onset=onset, metre=frame.metre)`. The law is built now and integrated
into `master` only after the W7 re-sweep branch lands (§5.1 items 3, 14).]

[2026-09-23, as built: as settled (`law_beat_octaves.py`, 13 statements; `geometry.py` 27 → 30;
`laws.py` and `solve_layered._new_pair_terms` register it after `add_parallel_perfect`; the three
gate tuples untouched). The passing-note variant this section called inexpressible IS now tested: the
falsifier's `_pin` / `_pinned_notes` take an optional shared rhythm (the existing fixtures keep
quarters), and a second fixture pins octaves on beats 1 and 2 through a passing note in both voices
(C5 B4 A4 over C4 E4 A3, eighth, eighth, quarter) — the case the parallels law cannot see. Must-pass
fixtures in `tests/counterpoint/conformance_completeness_test.py` keep octave–sixth–octave, an
octave re-struck through a neighbour, and a held octave feasible and detector-clean;
`tests/counterpoint/geometry_beat_test.py` pins `CellGeometry.beat` on authored beat and off-beat
cells for 4/4, 3/4, 2/4, 2/2, 3/8, 6/8 and 12/8, and against the checker's own beat walk; `tests/counterpoint/solve_layered_test.py` refuses the
triple S [72, 79], CS1 [64, 59], CS2 [60, 55] and admits it with the law stubbed out.]

---

## 5 · The calibration reading

T3's per-piece `consecutive_octave_share` (per slice, by metre class) is the ceiling distribution.
The matrix sweep (index spec §4) reports per composed piece
`beat_octaves warnings / (beats − open beats − 1)` from the checker's fault list and the piece's beat
count, and flags a piece above the slice's per-work p90. `tools/analysis/corpus_check_cli.py` run
over the inventions now tallies `beat_octaves:warning=N` — the note-to-note calibration numbers
(16/10/5 over 14 inventions) are unchanged and re-recorded beside it.

[2026-09-23, S4 settle (R10): the denominator `beats − open beats − 1` is not T3's, so the share
would not be comparable to the ceiling; the per-piece share is computed with T3's own `census` /
`shares`. T3 has NO sinfonia ceiling: `data/mined/sinfonias/beat_verticals.yaml` measures 0 works,
because it counts two-actuator movements only, so the sinfonia's per-pair share is reported against
the inventions' envelope as a proxy declared under §5.1 item 8. The calibration run is prediction P1:
over the barrable inventions `beat_octaves:warning` equals T3's moving count (T3's 15-work total is
11 — BWV 773 1, 776 1, 777 2, 779 1, 781 3, 782 1, 784 2 — less the work `corpus_check` refuses),
admissibly off only through BWV 779's three polyphonic beats (T3 takes the top note, the checker the
lowest) or an anacrusis phase; if the tool covers the duetti, 4 (BWV 803 2, 804 2).]

---

## 6 · Tests (`check_*`, must-rejects per E007, authored bars per E008)

- `tests/metre_beats_test.py`: `beat_length` for 4/4, 3/4, 2/4, 2/2, 3/8, 6/8, 9/8, 12/8, 9/16; a
  refused denominator; `is_beat_onset` on and off the grid. [2026-09-23, S4 settle (R2): the
  refused-denominator test is DROPPED — nothing refuses a metre there, so it has nothing to test;
  9/16 is valid there, but `check_piece` refuses denominator 16, so the checker never sees it. And
  `beat_length` is `theory.metre`'s, not this module's (R1). The file tests `is_beat_onset` — it
  rejects 1/8 in 6/8, 1/16 in 4/4, 1/4 in 12/8 and accepts 3/8 in 6/8, 1/8 in 3/8, 1/2 in 2/2 — and
  authored `beat_onsets_in_range` lists for 4/4, 3/4, 2/4, 2/2, 3/8, 6/8, 9/8 and 12/8;
  `tests/metre_seed_test.py`'s anti-fork test (`:253-262`) gains "the step equals
  `theory.metre.beat_length`" for every metre in its sweep.]
- `tests/piece_checker_beat_octaves_test.py` (the idiom of `piece_checker_test.py`: `_n(pitch,
  onset, duration, voice)`, `_kinds`): must-reject — octave→octave on beats 1→2 with a passing
  sixteenth between (similar); contrary octaves (B4/B3 → F♯5/F♯3); oblique (one voice holds, the
  other moves an octave); a 12/8 case at dotted-quarter beats; a 3/8 case at eighth beats. Must-pass
  — octave on beat 1 then a third on beat 2; a held octave over two beats; an octave, a rest beat,
  an octave (the chain breaks); an octave at beat 1 and beat 3 with a sixth at beat 2. Severity:
  `beat_octaves` is warning with no spans; tier membership (in `PIECE_WARNING_KINDS`, not in
  `PIECE_ERROR_KINDS`, not in `TWO_VOICE_HARD_ERROR_KINDS`). [2026-09-23, S4 settle: also
  must-reject a three-voice piece whose fault names the right voice pair; must-pass the same octave
  re-struck on the next beat through a neighbour figure (`held`, R3); `motion_name` returns all four
  names; `find_pair_beat_octaves` returns `[]` on an empty voice and phases a fragment starting at
  1/8 correctly; the tier pins add membership of `PIECE_FAULT_KINDS` and absence from
  `PAIR_GATE_HARD_KINDS` and `SUBJECT_CLASS_HARD_KINDS` (R9). The idiom's `check_piece` import is
  aliased.]
- `tests/piece_checker_walk_test.py`: the beat-sampled walk skips a beat where a voice rests.
- `tests/solver_costs_pairwise_test.py` (new): `beat_octave_term` is `config.beat_octave_cost` on a
  beat-to-beat degree-unison with motion, 0 on a held unison, 0 off-beat, 0 two beats apart;
  `tests/solver_cost_equivalence_test.py` replicates the two rewritten inline expressions.
  [2026-09-23, S4 settle (R6, R7): the file is `tests/solver_costs_beat_test.py`, and the
  equivalence test is not extended. Unit tests on authored `onsets` / `pred_map` chains: adjacent
  beats in contrary motion → cost; passing notes between, reached through the backpointers → cost;
  an OBLIQUE octave leap (pitch levels 7 apart, the same degree) → cost — the fixture that refutes
  the degree-based motion test; held, off-beat, two beats apart and no previous beat in the solve → 0.
  Behaviour tests on `solve_episode_pair`: every knot pinned into contrary octaves still returns a
  result (priced, never vetoed); with the cost armed a follower left free on beat 2 avoids the
  octave, and the same fixture with `beat_octave_cost=0.0` (`dataclasses.replace`) takes it.]
- `tests/counterpoint/conformance_falsifier_test.py`: the new law's fixture. [2026-09-23, S4 settle
  (R9): the contrary fixture of §4.4, with `"beat_octaves": add_beat_octaves` in `_VERTICAL_LAWS`;
  `tests/counterpoint/support.py::SUBJECT_HARD_KINDS` gains the kind; and
  `tests/counterpoint/solve_layered_test.py` refuses a pinned second countersubject in contrary
  octaves with voice 0.]
- `tests/counterpoint/episode_exchange_test.py`: a seat with a beat octave ranks below a clean one
  of lower objective; a pair with only octave-bearing seats still returns them. [2026-09-23, S4
  settle (R8): also `:73` is restated as sorted by `(beat_octaves, -score)`, and with an interval
  set the count reads the LIFTED countersubject.]
- `tests/spun_peer_test.py` / `tests/spun_support_clearance_test.py`: `_first_parallel_free` prefers
  the beat-clean candidate and still returns a candidate when none is clean. [2026-09-23, S4 settle:
  deferred with the prelude arm (§4.3); the file is `spun_peer_test.py`.]
- `tests/episode_solver_test.py`: no HC7 fixture exists (nothing asserts `rule ==
  "strong_beat_parallels"`); the existing `transition_cost` call (a strong-beat dissonance case)
  must still pass after `_transition_hard_veto` loses the HC7 branch. [2026-09-23, S4 settle: its
  fixture (`:696-708`) takes a keyword update for the parameters HC7's retirement drops (§4.1).]

[2026-09-23, as built — every fixture authored, none extracted from composed output:
`tests/metre_beats_test.py` (the `is_beat_onset` rejects and accepts above, a later bar read on the
piece's beats, one bar's authored beats, and the predicate and the grid naming the same beats);
`tests/metre_seed_test.py`'s anti-fork check also asserts `beat_onsets_in_range` steps by
`theory.metre.beat_length` on every metre it sweeps; `tests/piece_checker_beat_octaves_test.py` as
settled, plus the checker-and-seat-detector one-authority check and three IMPORT-TIME must-rejects
for the tier-partition assert (an emitted kind missing from the vocabulary, an untiered kind, a kind
in two tiers); `tests/piece_checker_walk_test.py` (the beat walk skips a beat where one voice rests);
`tests/solver_costs_beat_test.py` (15 checks: the settled unit cases, plus a walk that follows the
state extended and not its neighbours, a sustained octave through the previous beat, dotted beats in
compound metre, an absolute frame far from the origin, a refused `None` backpointer, and the two
`solve_episode_pair` behaviour checks); the §4.2 and §4.4 test files as their as-built brackets say.
`tests/solver_cost_equivalence_test.py` is untouched (R7); `spun_peer_test.py` is untouched (§4.3,
deferred).]

---

## 7 · Predictions

- Matrix: error-clean counts unchanged (a warning gates nothing; the seats price, never veto); every
  piece gains a `beat_octaves` warning count; the per-piece share sits inside T3's per-work p10–p90
  for most cells — a cell above p90 is reported, not tuned.
- Duetto G/1: bars 23, 26, 28 (certified carriers) re-seat where a clean seated pair exists; bar 32
  (compound carrier) likewise; the checker reports what remains. [2026-09-23, S4 settle (P5): each
  bar's path and current count are named from the rebased baseline trace first; a re-seat is
  predicted exactly where a PRICED alternative exists — a lower-count seated pair for the carriers,
  a clean beat for the joint solve; the piece's count after is at most the count before; its
  consecutive-octave share (T3's `census` / `shares`) is reported against the duetti p90 0.0138, not
  tuned.]
- Invention C/1000: the strong-beat octave share Bob counted (34 of 64) falls; the number is read
  off the checker and T3's histogram, not asserted. [2026-09-23, S4 settle (R10): REFUTED — it will
  not fall materially: the kind prices CONSECUTIVE moving octaves, not a single strong-beat octave;
  the share is read, not predicted to fall (P6). Nor does the ruled kind address the charter goal's
  "no bass doubling the treble's root on strong beats beyond Bach's rate", nor, probably, the homed
  bare beat-four octave (a single octave; P7 tests it on a 2-bar-subject compose). Both are reported
  to the operator; the kind is not extended without a ruling.]
- Subject sweeps (W7): fewer prizes; the count is recorded (the sweep AFTER W4 is the second one
  §5.1 item 3 accepts — the first re-sweep runs before W4). [2026-09-23, S4 settle (P12): after W7
  lands, the committed `subject_prizes.yaml` rows whose realised pair carries `beat_octaves` are
  counted; if there are none, the second sweep is not owed.]
- [2026-09-23, S4 settle: the full settled predictions are P1–P12 in charter §4 W4 — among them no
  error and no path change in any cell (P2), moved notes only in bars with a priced path (P3), prelude
  C/1000 byte-identical (P4), and a compose-time rise under a quarter (P10).]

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

[2026-09-23, S4 settle: `solver_costs_pairwise.py` is unchanged at 72 — the term lives in
`solver_costs_beat.py` (R6); `solver_path.py` is untouched (R5); `solver_pair.py` 295 → 293;
`check_piece` 30 → 30 (R4); `render_certified_exchange.py` / `render_certified_arpeggio.py` at 80
take modified lines only. The gate run adds `counterpoint/conformance_{set_equality,soundness,
completeness,illegality}_test.py`, `export_roundtrip_test.py`, `solve_complex_test.py`,
`analysis/beat_verticals_test.py`, `metre_seed_test.py`, `spun_leapbass_test.py` (deleted since,
with its module; this list is the 2026-09-23 gate record),
`episode_noncross_veto_test.py`, and `cadence_renderer_test.py`'s seven unfiltered `faults == []`
stamps, whose consecutive moving octaves are predicted from their degrees before the run. Chaz
judges the backpointer read of §4.1 specifically.]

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
`beat_octaves` is W8's); `duetto_genre.md` §9.3 (the carriers now rank by the class);
`algorithmic_fingerprints.md` §4 W4 (the settled design; correct "`perfect_on_strong_cost` is a
function" to the field + `interval_quality_cost`, and the call-site count to 10 + 9); `nvoice_checker_rules.md`
(procedure followed).

[2026-09-23, S4 settle: the charter's §4 W4 settled design and §9 R1–R10 are written, before code;
`episode_solver.md`'s HC7 row is at `:390`. Also owed, which this list misses:
`src/checker/_readme.md` (a "Rules:" bullet for the new module); the `piece_checker.py` facade
docstring; `counterpoint_solver_legal_set.md:1319-1320` (it states the objective-only ranking); the
`rank_seated`, `rank_seated_refusing` and `SeatedExchange` docstrings; the `render_exchange_interval.py`
docstring; the `beat_verticals.py` docstring (the motion rule's new home); `data/episode/_readme.md:97`;
`docs/Tier5_Guides/composition_guide.html:1017` (HC7); the `solver_constraints_hard.py` docstrings
(`:1-8`, `:74-77`); `episode_solver.md`'s `SolverConfig` / YAML lists, completed with the six keys
they already omit (`melodic_tritone_penalty`, `leading_tone_bonus`, `anti_planing_pull`,
`suspension_zone_onset`, `suspension_chain_reward`, `figure_target_cost`); the stale `theory/metre.py`
count in `fingerprints_s0_measure.md:32, 242, 265` (93 today, grandfathered); the
`mine_cello_prelude_checkcal.py` comment.]

[2026-09-23, as built: DISCHARGED in the build's commit, every item above — `laws.md` D012 (the
warning list, the tier partition, the kind's seats-price-never-veto contract), D013 (the metric arm)
and E010; the `constants_piece.py` comments (including why the kind is in none of the three gate
tuples); `piece_checker.md` (the tier table, a "Beats" and a "`beat_octaves`" section beside the
common-offset ones, the partition, and the pre-existing drift: the twenty-kind vocabulary without
`spacing`, the `PieceSpan` fields and the `check_piece` signature); `checker_bach_calibration.md` §5
(marked superseded); #0396's resolution (a later-amendment note); the `piece_checker_parallels.py`
docstrings; `episode_solver.md` (HC7 retired in §5.1, the term in §5.11a, the complete `SolverConfig`
and YAML lists with the six missing keys, `max_stasis` corrected to the YAML's 1); `src/episode/_readme.md`
and the `solver_costs.py` / `solver_costs_beat.py` / `episode_solver.py` docstrings; the
`solver_config.yaml` comment; `counterpoint_solver_legal_set.md` §4 and `:1319-1320`;
`src/counterpoint/_readme.md` CREATED, naming every law module; the `laws.py` docstring and the
`solve_layered` comment; `src/theory/_readme.md` and the `metre_beats.py` docstring;
`weave_realizer_wiring.md` and the `weave_gate.py` docstring; `duetto_genre.md` §9.3; the charter's
§4 W4 and §9; `nvoice_checker_rules.md`; `src/checker/_readme.md`; the `piece_checker.py` facade
docstring; the `episode_exchange` and `render_exchange_interval.py` docstrings; the `beat_verticals.py`
docstring and `src/analysis/harmony/_readme.md`; `data/episode/_readme.md`; the Composer's Guide
(`tools/composition_guide/digests.json`, rebuilt into `composition_guide.html` with its `build.py` —
the HC7 row retired, a `beat_octave_cost` row added); the `solver_constraints_hard.py` docstrings;
the `metre.py` count in the charter's §9 and `fingerprints_s0_measure.md`; the
`mine_cello_prelude_checkcal.py` comments. NOT discharged, and not a doc: the regeneration of
`data/mined/cello_preludes/checker_calibration.yaml` (§1.1's as-built bracket).] [2026-09-25: the calibration file and its miner were deleted with the weave (`docs/Tier3_Design/cello_prelude_passage.md` §5.5), so nothing is owed; the calibration's record is the committed test `tests/analysis/checker_bowed_preludes_test.py`.]

---

## 10 · Hard stops

- A seat that VETOES the class (a candidate refused at zero because of it): the ruling is priced.
  [2026-12: the accompanied canon's free bass does so (`canon/canon_bass_pair_gate.py`), recorded as
  a code defect against this ruling; see the Ruling's bracket.]
- A file over cap growing by one statement (`solver_path.py`, `solver_pair.py` — the rewrite in
  place of §4.1 is the only admissible form there — `surface_companion.py` at 79,
  `render_repetition_frame.py` / `render_certified_*` at 80).
- A second beat model (a seat reading `beat_strength == "moderate"` as "on a beat").
- A fixture extracted from composed output instead of authored.
- The one confirming compose per cell; a surprise is a stop.
- [2026-09-23, S4 settle: `solver_path.py` is untouched, not rewritten in place (R5); `check_piece`
  at 30 is a function at cap (R4); `beat_octaves` entering `SUBJECT_CLASS_HARD_KINDS` would be a
  seat veto (R9); a matrix cell whose `solve_episode_pair` grid origin is off the beat is a stop (its
  repair would edit `render_repetition_solve.py`, the drain session's file).]
