# Plan, then execute: the search code removed

**Status:** DESIGN, reviewed by the operator 2026-10-10 (decisions in section 6). **ON HOLD for about a month** from
2026-10-10; section 7 is the work to be done, written to be picked up cold. No search code has been removed yet.
**Ruling** (the operator, 2026-10-10): *"the problem is that we're searching when we should have planned"* -- *"remove
all the search code. back to basics. plan properly and then execute, it must pass or there's a bug"*. Refined the same
day:
- the plan is *"explicit, sufficiently detailed and plausibility-checked that it will actually work. but not down to
  the individual note level - we have a planner and an executor"*;
- *"the executor is allowed to choose the best amongst several options, but left-to-right without backtracking"*;
- the executor MAY score its options with checker predicates (local, windowed): *"YES"*;
- the planner may take its next option when a plausibility check fails: *"if a subject is implausible, try another,
  but the process remains left-to-right"*;
- every auditioned piece will change, accepted: *"that's fine"*.

## 1. Why

Every slow or failing path measured on 2026-10-10 had one shape: make a candidate, run the checker on it, keep or
reject, repeat. Runtime is candidates x checker cost at four nested levels (the substitute walk over subjects, the
weave's backtracking assembler, the stations' candidate streams, the note pickers), so whether a seed composes in 180 s
depends on how much search it happens to need. On a 12-seed `capriccio_work` screen five seeds refused or overran
**on master** (A/1008, Dm/1001, F/1004, Bb/1010, Fm/1011; D/1010 too), before any change of this day. The one-note
ficta repair removed in toccata_implement.md S4gg was the purest case: a search for a chromatic note until the checker
was quiet. It inverts D010 (*"guards detect, generators prevent"*) and D008 (*"generators construct correct output"*).

## 2. The contract

| Layer | Does | Never does |
|---|---|---|
| **Planner** | Every decision that constrains a later one, explicitly: the subject, the key route, the entry schedule (station, level, lead, voice order, treatment, device parameters), episode models and levels, cells and suspensions, register homes and arches, run anchors. Choices are drawn and ranked from rules and mined data (R10). | Choose notes. Render and check a candidate. |
| **Plausibility check** | Proves, from precomputed facts, that the executor will find an acceptable option at every step: a clean level exists, the hands can reach, a walk can arrive, a cell is playable after the planned resolution. Where a check fails, the planner takes its NEXT option, strictly left to right, one pass, nothing composed. | Compose to find out. |
| **Executor** | Left to right, at each step chooses the best of a few local options (a voicing, a dwell pitch, a seat octave, a clip), scored by local costs including windowed checker predicates; commits; moves on. | Backtrack, retry, give way, substitute, redraw, widen, keep a budget. |
| **Checker** | Verifies the finished piece once. | Steer generation. |

**Failure is a bug.** An executor step with no acceptable option, or an ERROR from the final checker, asserts with
the plan's coordinates: the plan, its plausibility facts or the executor's option rule is wrong, and is fixed there.
WARNINGs stay what the 2026-10-07 ruling made them: costs the executor's scoring reads, reported by the final check.

**What this supersedes:** "greedy is a fallback, which is illegal" (toccata_implement.md S4f.2) now forbids greedy only
as a rescue after a search; greedy left to right IS the executor. R17's substitute walk, the give-way and traced hold
(S4k.2), L030's fewest-warning fallback seat, the node budgets (plan_fidelity_spec.md S28), the R014 relaxation as a
runtime retry and "additive, never replacing" (way_of_working.md) all yield to the ruling for this change. R1 (device
or nothing) stands, moved to plan time: a device the subject cannot carry is known before it is planned.

**The wall to respect** (the design record's lesson): of five earlier plan-first designs one worked -- the walking-bass
episode's construction (design_fortspinnung.md S8.14) -- and three of the four that failed fixed a plan BLIND to the
constraint it later had to meet (the seat plan before reach, S8.7/S8.10; the cells before the heads, toccata_implement.md
S4k/S4k.1; the walk before the packing, key_plan.md S9). Every plan below therefore names its plausibility facts, and
each fact is computed from the material BEFORE the choice it guards.

## 3. The inventory (four sweeps, 2026-10-10)

About 110 search sites; the full tables with file:line live in the session's sweep reports and are reproduced per
phase as each is built. Classes: **P** a plan decision (moves into the planner with its plausibility facts), **E** a
local executor choice (kept as best-of-options, its backtracking/budget/fallback removed), **X** scaffolding (deleted).

| Subsystem | Searches | Main P | Main E | Main X |
|---|---|---|---|---|
| Capriccio chordal body | `chordal_search.plan_chordal`, `head_sets`, `give_way` | cell and suspension placement per half bar, walker | head voicing per strike | BRANCH/UNWIND, attempt loop, give-way, `_finish` re-price |
| Capriccio support | `support_inner_search.plan_inner`, `support_beats_search.plan_beats`, `support_cost` | inner head plan with the runner; runner HEAD pitches; skip-or-not per span | walk path, step path between planned heads | BUDGET 4000 x2 passes, BUDGET 6000, `support_cost` as a generator judge |
| Capriccio sweep | `sweep_line._run_notes`, `_target` | run anchors (no restated run) | ladder path | restate-shift retry and its silent give-way |
| Weave (woven fugue) | `first_woven`, `plannable`, `weave_itinerary`, stations, marches, dwell/free/chord pickers, rest pass, demud | the subject by certificate; per station level, order, breath, displacement, variant, stretto follower, inversion axis; episode model and support set | dwell, free-part, chord-support pitches; seat octave; clip | substitute walk, assembler + node budget, Unplaceable probe, `_SUBSTITUTE_DELTAS`, novelty double streams, `deployed_first`, R16 post-refusal |
| Imitative entries (block path) | `_search_anchor_grid`, `entry_variation.variants` | delay, lead drop, CS anchor; one variant per statement | octave per note | render + `check_piece` per grid cell, 24-draw breadth |
| Register | `solve_placements` (Viterbi), `apply_ladder`, `draw_frame`, `fit_register` | the register plan | -- | the 4-rung re-solve ladder, widen ladders |
| Episodes | carrier cascade, window escalation, beam DPs, transform substitute | carrier per repetition | pitches left to right | cascade, escalation, beam, substitutes |
| Spun lines | `spun_runner_solve`, `solve_span` DP, `solve_chain` | member and shift per statement | pitch per onset | reverse-order solving, whole-span DP |
| Canon | `draw_canon_pair`, `draw_engine_pair`, `canon_solver` DFS | the subject by admission; the cell per span | dux seat (already left to right) | redraw loops, DFS + 2000-node budget |
| Subject drafts | `compose_subject`, `inversion_counter`, `paired_vary` | class; "this entry has a counter-line" | -- | 24x16, 20x16, 200 redraw loops |
| Small give-ways | `arioso_accompaniment` cands[0], `spun_weave` skip, `surface_companion` rest, grip "none", `duo_trades` skip, ladder widenings | each a plan fact or an assert | -- | the give-way |
| Already the right shape | cadence finals (`seatable_in`, `final_drawable`), `draw_route`, `admitting_skeletons`, `greedy_line`, `canon_line.build_canon` | -- | -- | -- |

The checker in the loop: `check_piece`, `gate_faults`, `support_cost` and the pair predicates are called from about
forty generator sites. Under the contract they survive in two places only: the executor's local scoring, and the one
final verification (`driver_pipeline.py:304`).

## 4. The design, per subsystem

### 4.1 Capriccio body and support (first)

**Plan** (per half bar, from `t2.yaml adagio_body` and the harmonic grid, all already upstream): the cell (counts in
`cells`), the chord, the bass, the walker (from `Role.kind` and the cell's inner line), the suspensions -- which part,
which strike -- placed by the row's `suspensions_per_bar` and `suspension_places`, never sought to meet a quota; the
top's arch and the inner homes; for a struck support, the runner's HEAD pitches per strike and its skip-or-step per span.

**Plausibility facts** (computed before each choice, the S4k lesson): a cell is playable at strike k given strike k-1's
planned resolution (its top line from some head in range clears the wrong-note and resolvable rules); every planned
suspension is prepared, dissonant and resolvable by step; the hands can hold each strike's planned register span
(`body_can_hold` on the planned head ranges); each walk can arrive (`support_walk_skips.reach`); consecutive runner
heads are step-reachable in their notes. A failed fact takes the next option (the cell's next alternate, the
suspension's next place), left to right.

**Executor:** strike by strike, the head voicing that minimises `head_cost` plus a windowed local `support_cost`
(two bars back), committed; the walk path and the runner's step paths between planned heads, the same.

**Deleted:** `_search`, `_priced`'s BRANCH cut, UNWIND, the attempt loop, `give_way`, `_finish`'s re-pricing, both
support searches' budgets and second pass, `support_cost` as a judge outside the executor's scoring.

**Why first:** self-contained (one form, three searches, one judge), the mined facts exist, and it carries a live
refusal to retire (Dm/1001's runner approach, on master).

### 4.2 The woven fugue (second, the largest)

**A subject certificate**, computed once per subject and transposition-free where it can be (today's tables are
recomputed per station key and per variant because their memo keys carry the key): clean levels as written, the seat
orbit, the displacement table, stretto followers per delay, inversion axes that certify, sequence models, and whether
each device the genre owes is carried (R1 at plan time). Stored in the library where it depends on the subject alone.

**Plan:** the planner ranks subjects and takes the first whose certificate covers the planned route and devices
(left to right; the operator's "try another"). Per station: level (a certified clean level, the key journey's first),
lead, voice order (from the orbit), breath, displacement, treatment, ONE variant (screened against the certificate),
stretto follower and delay, inversion axis. Per episode: model, levels, support set. Register homes fixed so R16 holds
by construction, not by refusal after the weave.

**Executor:** station by station: dwell, free-part and chord-support pitches, the seat octave among the planned
order's few, the rest clips -- each the best local option by windowed gate predicates; no assembler, no backtracking.

**Deleted:** `first_woven` and `plannable` (the walks), `weave_itinerary`'s assembler and its node budget, the
Unplaceable probe, `_SUBSTITUTE_DELTAS`, the novelty double streams (novelty becomes a plan fact), `deployed_first`,
the march-to-walk replacement work, `weaver_tables.admissible` (dead; superseded by the certificate).

### 4.3 The rest, in order

3. **Imitative entries and register:** the anchor grid planned from certified delays, the seat ledger and register
   facts computed without rendering; the register plan without its re-solve ladder. *Question 1 below.*
4. **Episodes and spun lines:** carrier chosen by plan facts; beam and span DPs replaced by left-to-right best-of-options.
5. **Canon:** an admission predicate for the subject; the cell per span planned with its images' clearance.
6. **Subject drafts and the small give-ways:** each redraw loop a ranked option list or a plan fact; each give-way an
   assert or a plan fact.

## 5. How each phase is done and accepted

- **One subsystem at a time**, the old search deleted in the same change (the ruling overrides "additive").
- **Acceptance:** a 24-seed screen, ALL seeds launched at once, each under `timeout 180`: every seed composes, zero
  ERRORs, no search code left in the subsystem. No before/after or byte-identity test (the operator, 2026-10-10: every
  auditioned piece changes). Bob spot-checks a few pieces chosen for risk, as always.
- **An assert in the screen is the work, not a setback:** it names a missing plausibility fact or a wrong rule, fixed
  at its source.
- **The suite gate** runs on `pytest -n 16 --dist loadfile` (pytest-xdist, added to the dev extras).

## 6. Decisions (the operator, 2026-10-10)

1. **The planner may use exact optimisation** -- a DP or Viterbi over PLAN-level choices, with no rendering and no
   checker (the register plan's `solve_placements`, the walking bass's construction S8.14). The EXECUTOR stays strictly
   left to right, best of its local options, never backtracking.
2. **The capriccio first** (4.1), then the woven fugue (4.2), then the rest in 4.3's order.
3. **The 2026-10-10 speed-ups not committed are discarded** (windowed chordal pricing, memoised lines, incremental
   candidate lines, walk workers through `capriccio_fugue`); pytest-xdist in the dev extras is kept. The committed
   S4gg speed-ups (Ticks fast paths, bisected `clear` and `pos_sounding`, the pair relations parsed once) stay: they
   serve every caller, search or not.

## 7. The work to be done (the hand-over, 2026-10-10)

### 7.1 Where things stand

- **Landed with this document** (master): S4gg -- the one-note ficta repair search removed, `level_feasible` reads a
  level clean as written, `Deviation.TONAL_ANSWER_FICTA` unlawful (toccata_implement.md S4gg); identity-preserving
  speed-ups that serve every caller (Ticks Fraction/compare fast paths, bisected `chordal_clear.clear` and
  `line_steps.pos_sounding`, the pair relations parsed once per file text); pytest-xdist in the dev extras.
- **Measured on master before any of this** (12-seed `capriccio_work` screen, 2026-10-10, each under `timeout 180`):
  A/1008 the fugue planner refuses its first 8 subjects; Dm/1001 the approach's runner refuses (`support_beats_search`,
  "no runner over the inner parts passes the HARD checks"); F/1004, Bb/1010, Fm/1011 and D/1010 overrun inside the
  fugue. These are the failures the redesign exists to end; none is to be patched by search.
- **Red on master at hand-over:** `tests/counterpoint/law_metric_class_test.py::check_the_priced_solve_is_decline_only_and_removes_members` (fails identically on master; the rest of the suite, 13,235 tests, passes under `pytest -n 16 --dist loadfile` in about 5 minutes).
- **Discarded:** a day of further speed-ups to search code (windowed chordal pricing, memoised lines, walk workers
  through `capriccio_fugue`), on the operator's word: optimising code this design deletes.
- **Inventory:** four read-only sweeps of 2026-10-10 found about 110 search sites (section 3). They were session
  reports, not files; RE-RUN them at the start of each phase (read-only Explore agents, one per package group, asking
  for file:function, what it chooses, how judged, failure behaviour, and the P/E/X class) -- the code will have moved.

### 7.2 Phase 1 -- the capriccio (do first)

Scope: `planner/chordal_search.py`, `chordal_suspend.py`, `chordal_give_way.py`, `chordal_cost*.py`,
`planner/support_inner_search.py`, `support_inner*.py`, `realizer/support_beats_search.py`, `support_beats.py`,
`support_cost.py`, `realizer/sweep_line.py`; callers `composition_model/sectional_chordal.py`, `sectional_inner.py`,
`sectional.py`, `sectional_arioso.py`, `sectional_fast.py`.

1. **Measure first (an afternoon).** Turn `chordal_search._search` into the executor -- strike by strike, the best of
   `_priced`'s passing choices, committed, no unwind, no give-way after execution -- and make a dead strike ASSERT
   with counts at each hard check (head sets; past the held-key rule; the hands hold; pass the hard price). Do the
   same to `support_inner_search.plan_inner` and `support_beats_search.plan_beats` (no budget, no second pass).
   Screen 24 capriccios at once (`tools/compose.py --genre capriccio --home-key K --seed S --out ... --no-pdf`, seeds
   1000-1023 over major and minor keys, every one launched together, each under `timeout 180`, under one
   `tools/machine_lock.py run` job with Git Bash's full path). Classify every assert by cause. **The causes ARE the
   missing plausibility facts**; do not design them by guesswork (the walls of S4k/S4k.1).
2. **Build the plan** (section 4.1): per half bar the cell, the walker, the suspensions placed by the row's
   `suspensions_per_bar` / `suspension_places` (never sought for a quota), the top's arch, the inner homes; for a
   struck support the runner's HEAD pitches and skip-or-step per span. The planner may optimise exactly over these
   plan-level choices (a DP over strikes with no rendering and no checker is allowed, decision 1).
3. **Write each plausibility fact** found in step 1 as a precomputed check the planner reads BEFORE the choice it
   guards; a failed check takes the planner's next option.
4. **Delete** the search scaffolding: `_search`, UNWIND, BRANCH as a search cut, the attempt loop, `give_way` and
   `chordal_give_way.py`, `chordal_why.py`'s held-reason trace, `_finish`'s re-pricing, both supports' BUDGETs and
   second pass, `support_cost` as a generator judge (its predicates survive in the executor's local scoring only).
   `sweep_line._run_notes`' restate-shift retry becomes planned run anchors.
5. **Accept:** the 24-seed screen composes every seed, zero ERRORs, each capriccio well inside 180 s; the tests that
   pinned search behaviour rewritten to pin the plan and the executor (REJECT fixtures for each plausibility fact);
   Bob spot-checks one major and one minor piece.

### 7.3 Phase 2 -- the woven fugue

Section 4.2. Start with the **subject certificate**: everything the stations recompute per station key and per
variant (clean levels, orbit, displacements, stretto followers per delay, inversion axes, sequence models, devices
carried) computed once per subject, transposition-free where possible, stored in the subject library where it
depends on the subject alone. Then the planner picks the first subject whose certificate covers the route and its
devices (left to right) and plans every station; the executor replaces `weave_itinerary`'s assembler. Delete
`driver_weave_walk.first_woven`, `driver_weave.plannable`, the node budget, the Unplaceable probe,
`_SUBSTITUTE_DELTAS`, the novelty double streams, `deployed_first`, R16's refusal after the weave, and the dead
`weaver_tables.admissible`. Accept on 24 `capriccio_work` seeds at once (the fugue is what overruns today), every one
under `timeout 180`, and an invention/sinfonia screen alongside.

### 7.4 Phases 3-6

In section 4.3's order: imitative entries and register; episodes and spun lines; canon; subject drafts and the small
give-ways. Each phase: re-run its inventory sweep, measure with asserts, plan, delete, screen 24 seeds at once.

### 7.5 Rules for whoever resumes

- The contract (section 2) is the operator's ruling, not a preference: no retry, redraw, give-way, substitute, widen
  or budget anywhere after the plan. A dead executor step or a checker ERROR is a bug, fixed at its source.
- No before/after or byte-identity acceptance: every auditioned piece changes (decision, 2026-10-10).
- Every compose under `timeout 180` with stdin from /dev/null; a screen's seeds launched all at once, never in waves.
- The full suite: `.venv/Scripts/python.exe -m pytest -n 16 --dist loadfile tests` (run `setup.cmd` once in a new
  worktree so pytest-xdist is installed).
