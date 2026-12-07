# Plan, then execute

The planner chooses a detailed, plausible plan. The executor commits local choices from left to right, and the checker reads the resulting piece. The capriccio conversion landed first. The woven and block paths have partial conversions, with their measured results and open steps in section 7. The dated screens below describe the roster and gates at the time they were run.

**Where it stands (2026-12-07).** Phase 1 (the capriccio) is done (S7.2.1). Phase 2 (the woven fugue) is a strict executor on master with the subject certificate; S7.3.2's steps 1 and 2 are done (S7.3.3, S7.3.4), and its steps 3 (capriccio_work's 180 s seeds) and 4 (the Bob spot-check) and phase 2's rest are next. The weave as a planned path (S7.3.5) measured NO-GO on 2026-12-04 and awaits the operator's ruling. Phase 3's first cut, the block path's entry/episode seams (S7.4.1), landed on master in `e15621192`.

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
| Small give-ways | `arioso_pulse_accompaniment` cands[0], `spun_weave` skip, `surface_companion` rest, grip "none", `duo_trades` skip, ladder widenings | each a plan fact or an assert | -- | the give-way |
| Already the right shape | cadence finals (`seatable_in`, `final_drawable`), `draw_route`, `admitting_skeletons`, `greedy_line`, `canon_line.build_canon` | -- | -- | -- |

The checker in the loop: `check_piece`, `gate_faults`, `support_cost` and the pair predicates are called from about
forty generator sites. Under the contract they survive in two places only: the executor's local scoring, and the one
final verification (`driver_pipeline.py`, its `check_piece` call).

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

The exhibition ledger owes every scheduled overlap. On a woven plan a pile wave ends before a
stretto whose predecessor's follower would still be sounding. Journey reservation and span
placement use the same wave split. After the journey, grid and register are drawn, the planner
certifies the development and closing stretti together. Each station needs complete subject lines
and support in the planned register, time for the whole follower, and a clean dovetail when the
follower reaches into the next statement. An unsupported station names its bar, key, delay,
lead and failed constraint. The executor takes a certified block that fits the surrounding music.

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

### 7.2.1 Phase 1 done (2026-10-11)

**Measured** (step 1): each of the three searches made a strict executor -- strike by strike, the best of the passing
choices committed, a dead step ASSERTING with its counts per hard check -- and 24 capriccios screened at once (seeds
1000-1023, major on the even seeds, minor on the odd, each under `timeout 180`, one machine-lock job). All 24 died, early.
The causes, grouped (each seed dies once, so a later screen exposed the next):

| Cause (the missing fact) | Seeds at first sight |
|---|---|
| A part ends a strike on a dissonance the next strike offers no head to resolve (the top's step outside its next line, an inner part's onto the next bass's key) | 14 |
| Every set holds as struck, but the top's line then moves out of the hand holding it with an inner part | 2, then 10 once the first was in |
| A support's every walkable set fails the hands with the runner's reserve (the inner homes too far over a low bass) | 7 |
| Two parts' resolutions collide (one key, the bass, a held key); a struck 2nd left open across the strike | 5 |
| A walk reaches its next head only by restating the slot before | 1 |
| A cell's own top line is a literal loop from every head (E/1004 b15's variant) | 1 |
| A sweep run's anchor, clamped at the band's floor, can only restate (the old retry returned the restatement silently) | 1 |
| (Bob, D/1016 b19-20) A dissonance "resolved" by step onto a note itself dissonant over the new chord, then left by a ninth | 1 BLOCKER |

**The facts built** (step 3), each read before the choice it guards:
- `planner.chordal_lands.lands` -- a part ends strike k on a dissonance only where strike k+1 offers it a head that
  resolves it by step, off the bass's key, in a set the strike can play alone (`completes`), itself landing: read
  backward, memoised on the request. Exact, no rendering, no checker (decision 1).
- `planner.chordal_keys.strike_holds` -- the hands hold every onset of a strike, not only the struck chord.
- `planner.chordal_lands.strike_clean` -- no struck 2nd resolved by neither part inside the strike; a 2nd left open
  (`_owed`) and two dissonances at once are owed to strike k+1, which must offer ONE set meeting all of it
  (`joint_lands`, memoised on the endings).
- `chordal_suspend._resolves`, `chordal_lands._resolves_to` -- a dissonance resolves by step ONTO A CONSONANCE of the new
  slot (Bob's BLOCKER on D/1016 b19-20: A5 over E to G#5 struck over A, a major seventh left by a ninth).
- `planner.chordal_figure.loops_alone` -- no top head whose line loops on its own.
- `planner.chordal_search._next_plays` -- the committed choice leaves the next strike a choice passing the hard price:
  the one fact no strike-local reading gives (a literal repeat is the whole line's). Read on the committed lines; the
  first passing choice ends it; nothing is unwound.
- `planner.support_inner_plan.plausible` -- each strike's sets the hands hold with the runner's reserve and whose walk
  arrives at a plausible set after it, read backward; `continues` -- the walk goes on without restating itself.
- `realizer.sweep_line._run_notes` -- the run's anchor is planned: on the contour's way, then back against it where
  the ladder's end stops it; a run every anchor of which restates is refused.

**Deleted** (step 4): `_search` and UNWIND, the attempt loop and the give-way after execution, `_finish`'s whole
re-pricing (the plan's cost is the executor's committed costs), `_priced`'s BRANCH cut (the executor prices in
batches of `BRANCH` passing until one's next strike plays), both supports' BUDGETs and the inner parts' second pass
(the skip is a tier, steps first, in one pass), `_refusal`, the sweep's restate-shift retry.

**Kept, deliberately:** the plan-time give-way (`chordal_give_way`): a half bar whose cell no set plays even alone takes
its kind's next cell, else its chord held, BEFORE execution -- section 7.2 step 3's "a failed check takes the planner's
next option". `chordal_why.why_held` traces those holds. The runner's candidate heads stay the nearest `BRANCH` and
`SHAPES` paths: they are the options offered, no longer a search's cut.

**Accepted** (step 5): the 24-seed screen composes every seed, 0 checker ERRORs, each 22-84 s (well inside
180); Bob spot-checked D/1016 (major) and Am/1001 (minor): one BLOCKER on D/1016 (the resolution above, fixed at its
source), then none -- FLAWs only (the inner parts filler, the body's cell stamped over and over: TASTE/FLAW for the
operator, not this phase's). Tests: the one that pinned the search's BRANCH cut rewritten to pin the executor;
`tests/capriccio_plan_test.py` ships each fact's REJECT fixture. The 2026-10-10 red test
(`law_metric_class_test`) re-seeded on its own instruction (seed 1's draws carry no member to remove).

**Measured cost:** the plan's facts made capriccios slower than a lucky search but bounded: 22-84 s, the longest the
46-strike bodies. The three tests red on master at landing (`harmonic_planner_test` minor HC, `gait_test` message,
`analysis/readme_drift_test` pattern/style readmes) come from the scarlatti line and were reported to it.

**Follow-up, the same day:** phase 1's screen composed `--genre capriccio` only; phase 2's first screen
(`capriccio_work`, 24 seeds) reached textures it never had and three capriccios died in phase 1's executors -- D/1016
and Em/1023 at the approach runner's first head (the least hollow head committed alone had no segment the hands could
hold: the first head is now chosen WITH its first segment, `support_beats_search.plan_beats`), F/1018 at a chordal
strike none of whose choices left the next strike a set (a resolution an inner part could only HOLD was vouched for by
sets in which it WALKED: `chordal_lands.completes` now names the walkers, read under the head's own). Re-screened: no
capriccio assert in 24 `capriccio_work` seeds; their fugues still overrun or refuse (phase 2's target). **A phase's
screen covers every suite its code runs in.**

### 7.3 Phase 2 -- the woven fugue

The inventory sweep was re-run 2026-10-11: `plan_execute_phase2_inventory.md` (32 sites, three beyond section 4.2).
Section 4.2. Start with the **subject certificate**: everything the stations recompute per station key and per
variant (clean levels, orbit, displacements, stretto followers per delay, inversion axes, sequence models, devices
carried) computed once per subject, transposition-free where possible, stored in the subject library where it
depends on the subject alone. Then the planner picks the first subject whose certificate covers the route and its
devices (left to right) and plans every station; the executor replaces `weave_itinerary`'s assembler. Delete
`driver_weave_walk.first_woven`, `driver_weave.plannable`, the node budget, the Unplaceable probe,
`_SUBSTITUTE_DELTAS`, the novelty double streams, `deployed_first`, R16's refusal after the weave, and the dead
`weaver_tables.admissible`. Accept on 24 `capriccio_work` seeds at once (the fugue is what overruns today), every one
under `timeout 180`, and an invention/sinfonia screen alongside.

### 7.3.1 Phase 2 measured (2026-10-11)

Step 1 on 24 `capriccio_work` seeds at once (1000-1023, major even, minor odd; `timeout 180`; one machine-lock job):
`weaver_search._try` made the executor (the first candidate whose sounded block adds no hard fault, committed, the rest
assembled after it; no backtracking, no budget; a station with none ASSERTS with what it drew and why), and the weave's
other refusals (R16's home-median drift, a walked episode PLAN-EMPTY) made asserts, so no substitute subject is woven.

**First screen:** 19 of 24 died at a station whose candidate stream was EMPTY -- novelty-blind and context-free, the
old `Unplaceable` proof -- the drawn subject's, which the substitution walk had hidden by weaving a later subject.
**The subject certificate** (`weave.weave_certificate.uncovered`, read by `driver_weave.plannable` through
`driver_weave_attempt.certify`): before a subject is woven every fixed station of its plan (exposition steps,
development entries) must offer a candidate; the plan walk takes the first certified subject, ranking on through the
pool (`_WEAVE_SUBSTITUTION_CAP`) -- certification is the subject's, never the form's (eight planner refusals in a row
still refuse the FORM, `_PLAN_WALK_CAP`). Seeds walked 0-36 subjects to a certified one.

**With the certificate:** 13 of 24 compose, every one with no search and no substitute. The rest, by cause:

| Cause | Seeds | What it needs |
|---|---|---|
| Over 180 s (time in the chordal capriccio's pricing, the certificate's full entry streams -- variant ranking and orbit gates -- and the walked episodes' `compose_episode`) | A/1010, Cm/1021, Dm/1003, E/1004 | cost: the certificate to read only a station's first candidate cheaply; the episode walk as the exact DP the design allows, its verify loop gone |
| R16: a drawn part's body median 1-2 semitones outside its home window | Am/1015, Dm/1017, Gm/1019 | homes held by construction: the executor's seat octave steered by the running median (a plan fact, never a refusal) |
| A walked episode PLAN-EMPTY: no walk content at the episode's first half bar (the lead-in cannot join the bass note before it, Bm/1013), at a middle half bar (the subject's sets admit none, Bb/1012), or at its last (no landing on the next block's bass, Fm/1011) | Bb/1012, Bm/1013, Fm/1011 | the certificate to read each episode's sets context-free (subject-level); the seams' bass pitches planned so the walk can join and land (register facts at the entry before and after an episode) |
| An exposition step clashing with the committed step before it (`parallel_perfect`, `unresolved_struck_second`) | F/1018 (and Gm/1019 on another subject) | the exposition planned jointly: its steps' breaths and seats chosen together (an exact choice over a few candidates) |
| The form plans for no subject on the route and its shorter one | G/1008 | the planner's development draw (phase 3's grammar), not the weave |

Phase 1's executors also fail inside `capriccio_work` where `--genre capriccio` never reached (S7.2.1's follow-up,
landed); and `chordal_lands.completes` read the JOINT fact on every set it built, which multiplied through the strikes
(Dm/1003 past 180 s): it now reads the strike alone (`head_sets(joint=False)`), the joint fact being the executor's on
the set it takes. Branch `s/fugue-plan` holds the measurement code (not on master: it composes no more pieces than
master's search yet).

**Progress on the branch, later the same day** (`s/fugue-plan`, WIP commits; not on master):
- the exposition CERTIFIED (`weave.weave_expo_plan`): the opening assembles as the executor lays it, each step leaving
  the next a clean candidate -- a fact of the subject alone, the piece opening on nothing (F/1018's first subject: one
  first-step candidate that left the second none); and each step reads the next before it commits (`expo_plays`);
- R16 STEERED (`weave.weave_home_steer`): where a station's first passing candidate leaves a drawn part's running
  median outside its window (narrowed a semitone; since S7.3.3 read under the demud's and the rest pass's own bound
  instead), the executor prices up to six passing candidates and takes the
  least drift -- two of three R16 deaths cured (Dm/1017, Gm/1019). Am/1015 is the SEAT RULE's: every candidate leaves
  the bass equally low from the exposition on (the alternatives differ in other parts), so its homes must be held
  where the plan seats a part's line, not where the executor picks among blocks;
- a context-free walk check per episode added to the certificate caught none of the episode deaths (reverted): they
  are CONTEXT -- the bass note before the episode, the aim after it, and the run memory of the episodes before (a
  walk never repeats a heard bar).

Branch screen: 14 of 24 compose (master: 17 of 24 with its search; the branch has no search and no substitute). Left:
walked episodes PLAN-EMPTY (Bb/1012, Bm/1013, Em/1005, F/1018, Fm/1011), over 180 s (A/1010, Cm/1021, E/1004), the
seat rule (Am/1015), the form (G/1008). **Next:** compose each walked episode IN STEP with the assembly -- when the
station after it is placed, the walk's context (bass before, aim after, the memory) is known, so the station's choice
can read whether the episode walks (a plausibility fact) instead of the walk refusing after the whole weave; then
plan the seat octaves against the homes; then the cost.

**Tried, the same day, and reverted:** the in-step reading built (each block placed right after a walking episode
taken only where the episode still admits a walk over the surface so far, `walkable`: the walk DP reaching every half
bar). It cured none of the five: at Fm/1011's bar-13 entry every one of 10 candidates, and at Em/1005's bar-7 entry 38
of 63, left the episode before it unwalkable -- the walk cannot travel from the bass note BEFORE the episode to any aim
the next block offers in the half bars it has -- and the reading's cost put Bb/1012 and F/1018 past 180 s. **The
episode's two seams must be planned together:** the bass's register where the episode starts and where it lands, read
from the walk's reach before either block is chosen (a register plan for the foundation around each walking episode),
never discovered by the block after it.

**Progress, later still (2026-10-11, branch `s/fugue-plan`, WIP):**
- **The block after it** (`weave.weave_next_block`): every block -- exposition step, march chunk, stamp, entry --
  commits only a candidate that leaves the NEXT block a clean candidate (`plays`, generalising `expo_plays`). It cured
  fugue4's march deaths (F/1018, Fm/1011, Gm/1007, C/1000). A station empty in context is now refused one block early,
  and the refusal names what killed the block after (`after <station>: <kind>`).
- **The substitution walk deleted:** `driver_weave_walk` (and `first_woven`), `driver_weave_attempt.attempt` /
  `Substitute`, `_weave_body_substituting` (now `driver_weave.weave_body`: the certified subject woven once), the node
  budget (`_NODE_CAP`; `weave_search_budget` is now `weave_varied_tally`, the varied seats' record only),
  `Unplaceable`, every `None` out of the weave, and `--walk-workers` (it sized only the substitutes' pool). The
  R16 and walked-episode MEASUREMENT asserts are refusal messages naming the fact at fault.
- **The certificate reads "a candidate clean ON ITS OWN"** (`weave_certificate._exists`), not mere existence: a
  block's own hard fault is added to any surface, so such a station is dead under every earlier choice. trio_sonata
  F/1018 died at a bar-7 march because the bar-8 inversion's three candidates each faulted alone (2 unresolved
  struck 2nds, 1 parallel); with the fact the plan walk goes to draw offset 27 -- the very subject master's
  27-substitute search ended on -- and composes, 0 errors.

Screens (24 seeds at once, `timeout 180`, BLAS 1 thread; master = `dc51226c7` with `--walk-workers 1`), before the
clean-alone fact: capriccio_work branch 20 vs master 18 (branch's failures A/1010, E/1004, Fm/1011 over 180 s and
G/1008's form are all master's too); sinfonia 23 vs 20; fugue4 22 vs 19 (left: G/1008, Dm/1017, form refusals master
shares); organ_trio 23 vs 23 (Dm/1017 both); **trio_sonata 20 vs 23** -- F/1018 (cured by the clean-alone fact,
confirmed on one compose), Cm/1021 (R16: part 1's body median 70 under its window 71-81, still after the fact) and
Bm/1013 (over 180 s: the plan walk re-plans each subject and the entry planner's anchor-grid search refuses many,
phase 3's cost). **Landed anyway** (the operator, 2026-10-11: *"commit, merge, ff, prune. this project is on hold for
a month"*), with trio_sonata short of master, the five suites not re-screened with the clean-alone fact, no Bob
spot-check and no full-suite run. S7.3.2 is what remains.

### 7.3.2 Restart (November 2026): where phase 2 stands

**On master:** the weave is a strict executor (`weaver_search`: first passing candidate committed, no backtracking,
no budget); the subject certificate (`weave_certificate`: every fixed station offers a candidate clean on its own;
the exposition assembles, `weave_expo_plan`) is read by the plan walk (`driver_weave.plannable`, through the pool to
`_CERTIFIED_WALK_CAP`); every block reads the block after it (`weave_next_block.plays`); R16 is held at the seat
(`weave_place.home_seat`) and steered (`weave_home_steer`); walked episodes' openings are read in step
(`weave_episode_check`). Nothing substitutes a subject after the weave; a dead block asserts with what killed it.

**Do first, in order:**
1. **Re-screen all five suites** (capriccio_work, sinfonia, fugue4, organ_trio, trio_sonata) on master with the
   clean-alone fact, and run the full suite (`pytest -n 16 --dist loadfile tests`) -- neither was done at landing.
2. **trio_sonata back to master's 23/24** (it was 20 on the branch; master's numbers are in the table below):
   - Cm/1021: R16 -- part 1's body median 70 under its window 71-81 at the end of the weave, though the seat and the
     steer hold. Read where the steer's running median and the final body median part (the rest pass and the demud
     move notes after the steer read them, `weaver._demud`, `weave_rest_pass`): the fact must read what is finally
     sounded.
   - Bm/1013: over 180 s -- the plan walk re-plans every subject it ranks through, and the block path's entry planner
     (`_search_anchor_grid`, phase 3's search) refuses many ("every candidate of the delay x lead-drop x CS-anchor grid
     fuses or collides"). Either a cheap certificate read BEFORE the plan, or phase 3.
3. **capriccio_work's three over 180 s** (A/1010, E/1004, Fm/1011; master fails them too): the same cost -- a subject
   walk of up to 14+ re-plans. Phase 3 (the entry planner's anchor grid as a plan) is its cure.
4. **Bob spot-check** one major and one minor fugue (fugue4 D/1016 and Am/1015 were chosen: seeds master never
   composed), then log.
5. **Phase 2's rest** (section 4.2, inventory rows 12-30): `_SUBSTITUTE_DELTAS`, the novelty double streams,
   `deployed_first` and the plain backstop, the march parity backstop, the episode walk's verify-retry
   (`compose_episode`), the stretto hold's fallback, the supports' rests -- each a plan fact or an assert.

**Measured 2026-10-11** (24 seeds 1000-1023, major on even seeds, minor on odd: C Am D Dm E Em F Gm G Cm A Fm Bb Bm
Eb Am D Dm F Gm G Cm A Em; all launched at once under `tools/machine_lock.py run`, each `timeout 180` with stdin from
`/dev/null` and `OPENBLAS/OMP/MKL_NUM_THREADS=1`; master `dc51226c7` with `--walk-workers 1`):

| Suite | Branch | Master | Branch fails | Master fails |
|---|---|---|---|---|
| capriccio_work (`tools/capriccio_fugue.py --occasion capriccio_work --no-render`) | 20 | 18 | A/1010, E/1004, Fm/1011 (180 s), G/1008 (form) | those + Am/1015, Cm/1021 |
| sinfonia | 23 | 20 | G/1008 (form) | G/1008, Am/1015, Cm/1021, Em/1023 |
| fugue4 | 22 | 19 | G/1008, Dm/1017 (form) | those + Am/1015, D/1016, F/1006 |
| organ_trio | 23 | 23 | Dm/1017 (form) | Dm/1017 |
| trio_sonata | 20 | 23 | F/1018 (cured since), Cm/1021, Bm/1013, Dm/1017 | Dm/1017 |

`--walk-workers` is gone from `tools/compose.py` (it sized only the substitutes' pool): a screen passes no such flag.

### 7.3.3 Step 1 done (2026-11-15): the re-screen and the full suite on master

**Re-screen** on master `d4852f407` (the same 24 seeds and keys as S7.3.2's table, `timeout 180` each, BLAS threads 1,
one suite at a time with its 24 seeds launched together, one machine-lock job; record and logs in the scratch folder
`output/screen_20261114/`):

| Suite | Composed | Fails |
|---|---|---|
| capriccio_work | 20 | A/1010, E/1004, Fm/1011 (180 s), G/1008 (form) |
| sinfonia | 23 | G/1008 (form) |
| fugue4 | 22 | G/1008, Dm/1017 (form) |
| organ_trio | 23 | Dm/1017 (form) |
| trio_sonata | 21 | Bm/1013 (180 s), Cm/1021 (R16), Dm/1017 (form) |

Every number is the branch's of S7.3.2, but trio_sonata 21 (F/1018 cured by the clean-alone fact, as recorded). The
four form fails are "the planner refuses the first 8 subjects for seed N on the route": a FORM the development walk
cannot seat, whatever the subject. Every composed piece is 0 checker ERRORs but **sinfonia D/1016** (1 ERROR: bar 7
beat 3.5, unresolved_struck_second soprano/alto G4-F#4, both leap away) -- not in S7.3.2's table, not yet compared with
the branch's piece.

**Full suite.** It did not finish twice: `tests/two_tune_plan_test.py::check_spans_too_short_for_his_rates_are_refused_never_short_changed`
never returned, and the machine (no page file: commit limit = RAM) went down once while it ran. Root: `two_tune_plan._maps`
follows a return to its first source (`d4852f407`), and the test's pairs `((5, 25), (25, 5))` are a cycle. Fixed: a
cycle of returns is refused by name, with its REJECT fixture; the test's case is `((25, 5), (15, 35))`. `pytest -n 16`
dies at start-up with MemoryError on this machine as it stands (commit, not RAM); `-n 8` runs. With the hang excluded:
**4 FAILED**, 1 xfail, all else passed --
- `tests/repetition_test.py::check_real_bach_openings_are_clean`
- `tests/analysis/readme_drift_test.py::check_no_module_is_undocumented`
- `tests/packaging_test.py::check_py_modules_lists_every_loose_src_module`
- `tests/analysis_imports_no_engine_test.py::CheckA009Boundary::check_analysis_imports_no_engine_module`

Not yet diagnosed; the last three read as housekeeping after the scarlatti/essercizio line (October's log already
reported a readme-drift red from it). A full-suite run with the cycle fixed is owed.

**The four reds, fixed (2026-11-15, `s/suite-reds`):**
- `readme_drift`: `analysis/style/two_tune_params.py` (essercizio T3) is in its folder's readme.
- `packaging`: `driver_weave_walk` (deleted with the substitution walk, 9cd228df9) is no longer in `pyproject.toml`.
- A009: `analysis/phrase_heads.py` (H1) imported `head_reach` / `unison_share` from the engine's `register`. They are
  pure interval arithmetic, so they now live in `theory/head_shape.py`, read by all three callers.
- `repetition_test`: the `.note` writer wrote times `:g` (6 digits), so a canonical offset 1711/480 came back as
  3.56458, off the 3840 grid the ticks change made `Note` assert. The canonical sample reader now emits EXACT
  Fractions (the offset from the ticks, the duration recovered from its stored float, both asserted), and
  `note_format` writes them in lowest terms. Read exactly, 3 of 1,298 Bach openings are still off the grid
  (performance-timed files at 384 / 360 / 1024 ppq): the test reads only the openings the grid carries, under a 1%
  ceiling on what it leaves out. The main checkout's `corpus/samples/bach` must be regenerated when this lands
  (`tools/corpus/build_samples_cli.py --db canonical.db bach`). Done on landing (`9b3d98552`); the old 2,520 files,
  from an earlier DB build, were moved aside to `corpus/_samples_bach_pre_20261115`.

**Trio_sonata Cm/1021 (R16), fixed (`s/trio-r16`).** Measured by stage: part 1 (window 71-81) leaves the weave and the
demud at a median of 72, the steer's one-semitone-narrowed edge, and the rest pass takes it to 70. Same 243 notes,
some tails shortened. A time-weighted median of a diatonic line moves by SCALE STEPS (C minor has no 71), so no
semitone margin holds it. The steer (`weave_home_steer`) now reads the stages' own bound instead of a margin:
- The rest pass removes at most a share s of a part's time (`weave_rest_pass.breath_share`: the longest breath over
  the part's cell target, since a cell of length L takes at most L / target clips).
- So the floor is read at the quantile 1/2 - s/2 on the notes as they stand (a lift only raises).
- The ceiling is read at 1/2 + s/2 with every liftable note lifted (`weave_demud_reach.liftable`, now the demud's own
  predicate).

Prediction: Cm/1021 composes with part 1 at home and adds no new fault kind. Confirmed with one compose: 39 bars,
0 ERRORs, 51 s.

**Follow-on fault: a hard stop, so the line is ABANDONED** (way_of_working.md, one attempt at a structural wall). The
re-screen (one compose at a time, `s/trio-r16` output `screen_steer/`): trio_sonata 23/24 (Dm/1017, form), organ_trio
22/24. organ_trio F/1006 is NEW: R16, part 1 median 62 under 63-73. Measured by stage, the WEAVE itself ends there
(the steer's drift 1.0 at the end, the rest pass moving nothing). The correct reading changes the executor's choices at
early stations, and least-drift among six blocks per station cannot lift a part that sinks later. This is the wall
item 2 named for Am/1015: a home cannot be held where the executor picks among blocks, only where the PLAN seats a
part's line. The steer change is kept uncommitted on `s/trio-r16` for the operator's decision. Its stage measurement
and its bound (`breath_share`, `liftable`) stand whichever way R16 is planned. **Superseded by the root cause below**
(S7.3.4): the wall was a misreading, since F/1006's part sank through its dwells, not its station choices.

**Bm/1013 is under 180 s alone.** Composed on its own in the screen it took 125 s, with the same 92 refusals. The
October and November timeouts were partly 24 composes contending at once. The 92 re-plans are the cost.

What refuses them (two temporary probes, reverted). At bar 4 (31 subjects), bar 8 (23), bars 14, 17, 22 and 33, the
station's stream yields NO block at all; no counterpoint fault is read. Only the exposition entries (bars 2-3) die on
faults (`parallel_perfect`, `leading_tone_dropped`, the veto). For the bar-4 statement (Bm, home level 0), about half
the refused subjects have no feasible level at all (`weaver_station._levels`: `level_feasible` false at level 0 and
every `_SUBSTITUTE_DELTAS` substitute). That is the complex's own lines clashing as written at the STATION, although
the exposition sounds the same level. Most of the rest have feasible levels but no ordering that seats
(`_seatable_order`). The probe logged passing stations too, so the split is approximate. Next: what
`station_complex` (the grid's alterations at the station's onset) does to the lines at bar 4. The cure is S7.3.2's
"a cheap certificate read before the plan, or phase 3": a level-and-seat fact needs no counterpoint read, so it is
cheap.

**Trio_sonata Bm/1013 (over 180 s), diagnosed in part.** Not one slow plan: the plan walk re-plans 92 subjects in a
row, every one refused by the certificate ("no candidate clean on its own"). The 93rd weaves and is cut off by the
timeout. The refusals pile up on a few stations: the bar-4 statement (Bm, voice 0) 33 times, the bar-8 inversion
(F#m, voice 2) 23, the bar-3 and bar-2 exposition entries 15 and 10. A station almost every subject fails is a
station fact, not a subject fact. The kinds that refuse it were the next measurement: S7.3.4 has them, and the
cause.

The full suite with all of this is still owed: the 8-worker run died at 60% when it used up the commit limit.

**Sinfonia D/1016 is not new.** The October branch tip (9cd228df9, exported, `PYTHONPATH` on its `src`) composes the
same seed byte-identical to master's piece, the bar 7 `unresolved_struck_second` ERROR included. S7.3.2's table
counted COMPOSED pieces, not error-clean ones. Under the contract (section 2) the ERROR is a bug at its source:
the wind breaths (S7.3.4).

### 7.3.4 Three root causes (2026-11-15, `s/trio-r16`)

Each was found by a probe on one compose (temporary, reverted), and each fix names its measured case in its module.

**R16, organ_trio F/1006: the dwells ignored the home.** Part 1's time-weighted median by source: subject entries 65,
countersubject 65, episodes 63, dwells **60** (a quarter of its time), window 63-73. The executor's stations were not
the cause: the held tones were drawn nearest the part's previous note, lowest first, and never read the window. Fix
(`weave_dwell`): a lawful tone inside the part's drawn home window is drawn first, then nearest the previous note. The
lane, the octave reach and the gate are unchanged, and every dwell caller passes `cx.home_windows` (march, free part,
stretto, stretto plan and hold). The certified tables read no home window (`certify_complex` clears it): it is
register plan, and their memo key does not carry it. The steer reading what is finally sounded (S7.3.3) stays: both
together compose Cm/1021 and F/1006 (part 1 at 64). Some dwells stay low where the parts around them leave no
lawful home tone. At F/1006 bar 5, Bb4 sat between the two moving parts and masked part 0's D5-A5 leap, so the
strict per-note gate took Bb3. (The next fix admits that masked resolution off a cadence, as the block gate does, at
the dearer tier: a support's home window outranks its tier.)

**Bm/1013 (124 s, 92 subjects refused): the context-free gates were stricter than the block gate.** Of 359 refused
entry-level reads (`level_feasible`, `weave_entry._stmt_clean`), 9 in 10 were refused on `masked_resolution`,
`exposed_second_over_sustain` or `unprepared_dissonance`. The block gate that finally judges every block admits those
three off an interior cadence (`weave_gate.relaxed_kinds`, S20 of plan_fidelity_spec.md), so the table refused levels
the station would place, and the certificate refused the subject. Certified versus deployed seating was NOT the cause:
the two readings agreed in 92% of the refusals.

First fix, REFUSED by Bob: one context-free verdict, the block gate's off a cadence, read by every certified table and
support. Bm/1013 composed in 34 s with 0 ERRORs, and the re-screen below held every count, but it took the relaxed
entry wherever it came FIRST, the strict-clean one behind it unread. Over the 24 seeds, `exposed_second_over_sustain`
rose 12 -> 209 in trio_sonata and 8 -> 170 in organ_trio. Bob refused two of three spot-checks: trio_sonata Bm/1013
bars 37-38 (the flutes swapping E#4/F#4, then A#4/B4, a semitone apart on the downbeat) and organ_trio F/1006 bar 26
(an F#4 against a held G4, new in that run).

The fix kept, a COST, never a veto (operator ruling 2026-10-07): `weave_gate.clean_tier` reads a context-free surface
as tier 0 (clean strict), tier 1 (clean only under `relaxed_kinds`) or refused. A context-free read cannot know
whether what it certifies will sound inside an interior cadence, where those kinds are hard, so the strict-clean is
cheaper.
- Every certified table (the orbit, the displacement, the sequence models planned and stepped, the stretto delay)
  RANKS its entries cheapest tier first, each tier in its given order (`weave_gate.cheapest_first`). The executor
  commits the first candidate that gates clean, so the order is the preference. (Keeping the cheapest tier ALONE
  was a cut, refused by the re-screen below.)
- A station's levels (`weaver_station._levels`: the key level and its substitutes) do the same. `level_feasible`
  still admits either tier, so the variant screen, the certificate's existence read and the viability check refuse
  nothing the block gate admits.
- The supports (`weave_dwell.lawful_holds`: dwell, dwell pair, free part) take the home window first, then in each
  group the strict-clean before the relaxed-only.
- The cadence stamp's own chord tones stay strict.

Four confirming composes, 0 ERRORs each:

| Piece | Time | `exposed_second_over_sustain` |
|---|---|---|
| trio_sonata Bm/1013 | 40 s | 12 |
| organ_trio F/1006 | 49 s | 7 |
| sinfonia D/1016 | 44 s | 1 |
| fugue4 Em/1023 | 53 s | 1 |

The prediction (Bm and F back to about 0-2) was WRONG. Their remaining 2nds all lie between the two upper parts, the
subject against its countersubject. Each piece now plays its FIRST subject, which the strict tables had refused:
F/1006's `subject_Am_1446_260` was refused before, and Bm/1013's first subject replaced its 93rd. A subject whose lines
meet in exposed 2nds is a cost the plan pays, never a refusal. Bob read both blind and released both, with no BLOCKER.
His FLAWs: the moving part running through the other upper part's held note (bars 7, 15-19 and 29-30 of Bm; bars 3,
13, 15, 29-33 of F), and a static run-in to the close in both. Bar 37 of Bm and bar 26 of F are clean.

**Sinfonia D/1016 bar 7 ERROR: the wind breaths.** The woven, rested and walked bodies were all clean at bar 7 (G4 and
F#4 each stepping on as quavers). `playability.breath.apply_breaths`, run on the final stream after the weave, took
both flutes' breaths on those quavers and left neither resolving. Fix: `apply_breaths` takes an *admits* predicate and
breathes the best-ranked carrier it admits. Voices are breathed in turn against the updated stream, and a run with no
admitted carrier waits for its next carrier (R9). The driver's predicate (`driver_breath_admit`) reads the checker's
ERRORs on the clip's window (the rest pass's `clip_window`), with the final gate's pair input, compass and spans.
D/1016: 0 ERRORs, 44 s.

**Re-screen of the refused first fix** (all five suites, one compose at a time, `s/trio-r16` output `screen_all/`, 24 seeds each): sinfonia 23, fugue4 22,
organ_trio 23, trio_sonata 23, capriccio_work 23 -- as predicted. Every composed piece 0 ERRORs. The six refusals are
the two known FORM seeds only (G/1008: sinfonia, fugue4, capriccio_work; Dm/1017: fugue4, organ_trio, trio_sonata --
"the planner refuses the first 8 subjects"). Bm/1013 34-80 s across the five suites (was over 180 s); the slowest
seeds are capriccio_work E/1004 174 s (step 3's), fugue4 F/1006 91 s, sinfonia Em/1023 84 s.

**Re-screen of the cheapest-tier CUT** (the four confirms above; the same 120 composes, output `screen_tier/`):
sinfonia 23, fugue4 22, organ_trio 22, trio_sonata 22, capriccio_work 21. Every composed piece 0 ERRORs. Four new
deaths against the first fix: organ_trio D/1016 and trio_sonata G/1008 (the march/stamp block: "no candidate", the
certificate having vouched for one), capriccio_work Am/1001 (R16, part 2 median 48 under 49-59) and capriccio_work
Fm/1011 (over 180 s, master's fault, cured by the first fix). Root: keeping a table's cheapest tier alone dropped
relaxed-only entries the block gate admits; where the strict entries died in context, the executor had nothing left
(a cut that drops a hard-legal choice). Fix: the tables rank, never cut (`cheapest_first`, above). Prediction: the
three new deaths compose with 0 ERRORs and Bm/1013's 2nds stay about 12. Confirmed, one compose at a time (output
`confirm_rank/`):

| Piece | Time | `exposed_second_over_sustain` |
|---|---|---|
| organ_trio D/1016 | 25 s | 6 |
| trio_sonata G/1008 | 26 s | 5 |
| capriccio_work Am/1001 | 88 s | 3 |
| trio_sonata Bm/1013 | 36 s | 11 |

Bob read organ_trio D/1016 and capriccio_work Am/1001 blind and released both, with no BLOCKER. His FLAWs: D/1016's
episodes repeating half bars and bars nearly verbatim (bars 9, 14, 17-21, 23-25, 34-37), and the countersubject's held
dotted quaver rubbing a second against a passing note (bars 3, 10, 35); Am/1001's toccata a sampler of textures
(bars 1-35) and a bare major seventh at bar 45. The held-note rub is the cause his Bm/1013 and F/1006 FLAWs named
too: three seeds, one cause (the subject against its countersubject), left for its own step.

Four tests whose fixture clash is a relaxed kind now read it as the dearer tier: `weave_level_table_test` (Example
A's level 0 at centre 76 costs tier 1, never served as tier 0), `weave_displace_test` (the table in two ascending
runs, one per tier), `weave_dwell_pair_test` (unclear, the pair holds the exposed 2nd; clear, it rests), and
`woven_fidelity_weave_test` (Example A's planned inversion now seats; R1's empty station is built with no mirror axis).

**Sinfonia Dm/4476 (grail, over 180 s): the certificate never read a march (2026-12-04).** The executor refused all
294 candidates of the bar-4 statement, each because the march after it had no clean block (`after march/stamp:
leading_tone_dropped` 5,500, `parallel_perfect` 406). The march dropped the minor dominant's leading tone on its own
(`weave_leading_tone`): a fact of the march against the grid, not of the seam. `unmarchable_gap` asks only whether a
sequence model exists. Fix: `weave_certificate._dead_march` reads each gap's opening chunk as `next_block` draws it
(`_next_chunk`, `marchable_copies`, the parity direction, the planned levels), novelty-blind and context-free like a
fixed station; a gap with no candidate clean on its own refuses the subject before weaving. A gap holding an interior
cadence marches toward its stamp and is not read. Dm/4476 now composes in 62 s, 0 ERRORs, after one subject refused
by the new read. Sinfonia D/1016 and trio_sonata Bm/1013 compose with 0 ERRORs and no march refusal. Trio F/1006 and
fugue Em/1023 exceed 180 s with and without the change on the new PC.

**Next:** S7.3.2 step 3 (capriccio_work's 180 s seeds) and step 4 (the Bob spot-check).

### 7.3.5 The weave as a planned path (DRAFT for the operator, 2026-12-04)

**Status: NO-GO at step 1 (measured 2026-12-04, S7.3.5.7).** The atlas as specified costs about 28 hours of offline
certification per subject, and one hard kind reaches past a junction. Nothing is built. It replaced an earlier draft
(rule kernels inside the existing searches), which the operator discarded the same day as fundamentally flawed: it
made each test cheaper and kept the tests.

#### 7.3.5.1 Why

At its own length the four-voice fugue composes in 218-261 s (Em/1023, Bb/6217, 0 ERRORs; the length fix of the same
day). A profile of Em/1023 calls `check_piece` 13,177 times in one compose: once per episode-walk node
(`weave_ep_uppers.unary`, 63% of the time), once per candidate support tone over the whole surface
(`weave_dwell.lawful_holds`), once per station candidate and its lookahead (`added_faults`, `plays`), once per
certificate read and once per breath clip. Every one of them asks the same question at compose time: *does this
fragment sound clean beside that one?* Section 2's contract forbids exactly that ("Never: render and check a
candidate"); the conversion of S7.3 moved the loops about without removing the question.

The question has a property that makes it answerable once, in advance: the woven body is built from a FINITE stock of
fragments of ONE certified complex, and whether two fragments sound clean side by side depends only on what each
sounds where they meet. That is a fact about the subject, not about the piece.

#### 7.3.5.2 The idea

Three layers, each doing one thing:

1. **The atlas** (per subject, computed once, stored with the frozen subject like its certificate). Every block the
   weave can use, and every junction between two blocks that is clean, enumerated and certified offline. Compose time
   reads it; it never checks.
2. **The planner** chooses the piece as a PATH through the atlas: one block per station and per episode cell, every
   consecutive pair a certified junction, the path the cheapest by the genre's costs. A shortest path over a finite
   layered graph, solved exactly (Viterbi), which section 2 permits the planner. No path means the subject cannot
   carry the plan: the planner takes its next subject, as today, decided in milliseconds.
3. **The executor** renders the path: transposes each block to its station's key and seat, writes the notes. It has
   nothing left to choose and nothing to check. `check_piece` runs once on the finished piece; any ERROR is a bug in
   the atlas and asserts with the block and junction named.

#### 7.3.5.3 The atlas

**Blocks.** A block is one complete texture unit, every part's notes over its span, written in scale degrees relative
to its local key and in octaves relative to its parts' seats. The kinds the weave uses today, each a finite family
generated from the complex and the authored rules (YAML), never from the piece:

| Kind | Generated from | Indexed by |
|---|---|---|
| Exposition step | the complex's lines, the orbit, the tonal answer | step, voice order |
| Entry (statement, inversion, stretto, mirror stretto) | the certified levels, orbit seats, stretto delays, inversion axes, the variants | treatment, level, seat, delay, variant |
| Episode cell (a march copy or a walk half bar) | the certified sequence models, the walk idiom's figures and bass seats | model, copy index, direction, support set |
| Cadence stamp | the cadence vocabulary | cadence kind, seat |

The SUPPORT of a block (the held tones, the free fourth part, the chord fill) is part of the block, enumerated with
it, not picked at compose time: for each block the atlas keeps every support voicing that is clean within the block,
ranked by the cost tier of S7.3.4. The BREATHS (the rest grammar) are part of it too: each block carries its rest
pattern, drawn from the mined cell lengths, so no clip is tried afterwards.

**Within-block legality** is certified once per block, as the complex is today (`counterpoint.certify`): a block
with a hard fault inside itself is not in the atlas.

**Junctions.** A junction is clean or not by what the two blocks sound at the seam: each part's last note(s) before it
and first note(s) after, the notes held across it, and the harmonic slot on each side. The atlas reduces each block
to its two BOUNDARY SIGNATURES (entry side, exit side: per part, the degree, octave and duration of the boundary
notes, the held notes, the slot), certifies every compatible (exit signature, entry signature) pair once by
`check_piece` on the joined boundary bars, and keeps the clean pairs as a table. Blocks share signatures heavily, so
the table is over signatures, not over block pairs. The relative KEY step across a junction (same key, up a fifth,
to the relative, and so on: the key relations the route planner can draw) is part of the signature pair.

**Reach of a fault.** The junction table is complete only if every hard kind is decided within the boundary bars of
two adjacent blocks. Most are (parallels, crossing, struck and exposed seconds, unprepared and masked dissonance,
the leading tone of R23, range, the veto's fusion and collision). `literal_repeat` spans up to four bars and the home
median R16 spans the body; S7.3.5.5 says how each is held.

#### 7.3.5.4 The planner's path

The layered graph: one layer per plan slot, in time order (each exposition step, each development station, each
episode cell, each stamp), its nodes the atlas blocks admissible there (the slot's treatment, key, voice lead and
device, as the plan already fixes them), an edge between consecutive layers wherever the junction table holds the
pair. Costs on nodes and edges, all already defined: the checker's WARNING kinds as costs (2026-10-07), the
cheaper cost tier first (S7.3.4), novelty (a block repeated costs), the episode idiom's preferences, the register
home's distance. Viterbi gives the cheapest complete path; ties break by the seeded order, so the piece stays a
function of the seed (A005).

The plan decisions that today happen inside the searches become the path: the level and seat of each entry, the
stretto follower, the march model and direction, the walk's figures, the support voicings, the breaths.

#### 7.3.5.5 What the goal needs that this design must still answer

- **The long-range hard kinds.** `literal_repeat` (a set of notes three times in a row, up to four bars): the path
  state carries the last few block identities, so a repeat is a forbidden transition, not a check. R16 (each part's
  body median in its home window): held by construction, by admitting at each slot only seats whose register sits in
  the part's home band, with the band's width taken from the measured drift (S7.3.3); measured on the screen before it
  is trusted.
- **The atlas's size and cost.** Blocks per subject: the product of levels, seats, delays, variants and support
  voicings, of the order of thousands; signatures far fewer. The offline cost is the number of signature pairs times
  one boundary `check_piece` (about 17 ms today). It must be measured on two subjects before anything else is built,
  and it decides whether the atlas is built when a subject is frozen into the library (preferred: once, ever) or on
  first use and cached.
- **The grid's alterations.** A block's spelling depends on the harmonic slot it sits in (the raised leading tone,
  `weave_station_key`). The slot is part of a block's identity, which multiplies blocks by the slot kinds the grid
  uses; measured with the size above.
- **What carries over.** The certified tables (levels, orbit, stretto delays, sequence models, the walk idiom), the
  route and entry planners, the exhibition ledger, the cadence vocabulary, the rest grammar's mined targets: all are
  inputs to the atlas. What goes: the executor's stations and their streams, `plays`, `added_faults`, the walk's
  forward search and its unary reads, `lawful_holds` at compose time, the rest pass's clips, the certificate's reads
  (the certificate becomes "a path exists").

#### 7.3.5.6 Order of work

1. **Measure the atlas** for two subjects of the fugue's frame (one that composes, Em/1023's; one the certificate
   refuses): blocks per kind, boundary signatures, signature pairs, the offline time. Prove the reach of each hard kind
   on Bach's four-voice fugues and on composed pieces: every hard fault the final checker finds lies within the
   boundary bars of two adjacent blocks. Stop and report if either fails.
2. Build the atlas for the fugue alone, with its tests (each block kind and the junction table ship with fixtures they
   must reject, E007).
3. The planner's path and the rendering executor, for the fugue, beside the current path, selected by the genre file.
4. The screen: the S7.3.2 fugue seeds, each composed alone, under 180 s with 0 ERRORs; the operator's ear on two.
5. The other woven genres (sinfonia, trio, trio sonata, capriccio work), then the current executor deleted.

#### 7.3.5.7 Step 1 measured (2026-12-04): NO-GO

Two temporary scripts (session scratch, not committed), one subject: fugue Em/1023's.

**The atlas's size.** Today's streams, enumerated context-free at each of the plan's stations and march gaps (2, 3 and
4 copies, both directions), each block reduced to its two boundary signatures (per part, the boundary note's pitch
relative to the local tonic, its offset from the block's edge, its duration). The enumeration alone took 434 s.

| Kind | Stations | Blocks | Entry signatures | Exit signatures |
|---|---|---|---|---|
| Exposition step | 4 | 11 | 11 | 4 |
| Statement | 7 | 1,554 | 677 | 817 |
| Stretto, mirror stretto | 3 | 25 | 25 | 25 |
| March, 2 / 3 / 4 copies | 16 each | 7,152 | about 1,100 | about 3,200 |
| **All** | | **8,880** | **1,484** | **3,996** |

The signature pairs number 5.9 million at most, the march-to-march pairs alone about 4.7 million: about 28 hours at
one boundary `check_piece` each (17 ms), for ONE subject, before the walked episodes, the largest family, are counted.
The marches carry the count: their support voicings (the dwells) multiply each model's copies.

**The reach of each hard kind** on Bach's four-line movements (`trusted4`, 89 read, 4 refused by the checker for a
partial overlap in one voice; up to 150 faults per kind), the least context that still produces each fault:

| Kind | Found | Before the fault | After it |
|---|---|---|---|
| unprepared dissonance, exposed 2nd over a sustain, unresolved struck 2nd, range | 1,904 / 519 / 43 / 14 | none | none |
| masked resolution | 2,449 | none | half a bar or less in 96%, at most a bar and a half |
| `literal_repeat` | 33 | none | one to three bars (the path state's, as designed) |
| parallel perfect | 349 | half a bar or less in 73%, a bar or less in 82%; 18% need a bar and a half to over four bars | none in 94% |

Every kind but one is local to a junction. The parallels are not: the checker reads them on each pair's whole streams,
across rests, so a fifth struck after a rest is parallel to the fifth before it however long the rest.

**What it teaches.** The junction is the right unit for six of the seven hard kinds, and the parallels need each
pair's last sounding interval carried across rests, a state rather than a window. The atlas's size comes from
treating every complete texture (the subject's level, seat and every support voicing) as a block of its own; the
junction's verdict depends on far less than that. A redesign must decide what a block IS before it can be costed.
The operator's ruling is owed.

### 7.4 Phases 3-6

In section 4.3's order: imitative entries and register; episodes and spun lines; canon; subject drafts and the small
give-ways. Each phase: re-run its inventory sweep, measure with asserts, plan, delete, screen 24 seeds at once.

### 7.4.1 Phase 3, first cut (2026-11-16, `s/duetto-device`): the block path's entry/episode seams

**Status: BUILT 2026-11-16 on the operator's word ("Build it"), landed on master in `e15621192`**
(`src/episode/render_seam_clash.py`, `tests/seam_clash_test.py`; `_PLAN_WALK_CAP = 8` in `src/driver_weave.py`). As
built, see *Built* at the end of this section for where it differs from the design.

**The case.** The published duetto `publish\004_Duetto_A_Major_Harpsichord` (A, seed 12241, grail, harpsichord;
republished on the fix in `41326b785`; index 4 was rebriefed on 2026-11-22, `f40100b7e`, and holds
`004_Canon_F_Major_Harp` today; today's `publish\002_Duetto_A_Major_Clavichord` is a different brief, seed 4514) no
longer republishes. Library re-sweep `4776321d5` deleted its subject `prize_C_17_74`. The seed now draws
`prize_C_47_2299`, and the piece has two checker ERRORs, both `unresolved_struck_second`:

1. **Bar 24 beat 2.25, B3/A3.** Both notes belong to the bar-23 mirror stretto (delay 7/16, leader voice 1). By note
   count (11 + 15, as traced), the B3 is the follower's last subject note, which then rests. The A3 is the leader's
   carried tail, rounded up to the beat (`entry_handoff`, #0500). The A3 runs to 24:3.00, where the link episode
   (bars 24-26) opens on A3 again, a repeat. So the clash is settled by the EPISODE's first attack, which the entry
   grid never sees.
2. **Bar 35 beat 4.5, E4/D4.** The link episode (bars 33-35) ends on that 2nd. The bar-36 statement opens with E4
   (a repeat) and A3 (a leap). The entry-seam law (`counterpoint.entry_seam_law`, fingerprints W1 S4.7c) admits each
   voice's move on its own, a repeat into a moving opening and a consonant fourth. But it has no clause for the
   PAIR's struck 2nd, so the episode handed it over.

**Root (one cause, both faults).** A seam between an entry and an episode is owned by neither side for the one
pair rule that spans it. The entry grid (`entry_planner_build._search_anchor_grid`) judges a candidate against
`_adjacent_context_notes`: the cadence and the planned entry either side. Episodes are planned after entries, so it
reads a clash at its own last notes as unresolved (`_steps_on`: no successor), whatever the episode will do. The
episode reads both neighbours (`driver_pipeline.episode_seam_inputs`). But its end-side law is per-voice plus
parallels, and its start side (`render_repetition_boundary`, rep 0) reads only the `prev_seam` vertical's
parallels. Neither reads the struck-second rule, which is an ERROR kind. So hard (2026-10-07 rule 2), never ranked.

This is NOT the earlier hypothesis that the bar-23 device had no clean seat in its key: the grid's one residual
ERROR there is the seam's. Whether the grid has a seat free of every DECIDED error is read by the build below, not
assumed.

The automatic prize planner can exhaust a subject-length frame before reaching a legal plan
(operator ruling 2026-11-23). It walks distinct eligible prizes in the preferred seeded frame, then
the other allowed lengths in weighted seeded order. An automatic home key follows the affect's
other seeded keys when all eligible lengths at the preferred key exhaust planning. A stated
length or key stays fixed, and an imported subject pins both. The selected key and frame are
recorded on the brief before execution. Failures during execution or checking report against
the selected plan.

**Design (four parts, one authority: the checker's `struck_second` and `steps_on_any`, L017).**
- **(A) The entry grid reads its episode-facing end as UNDECIDED.** Where the span after the entry is an episode, a
  clash on the entry's last notes is excluded from the candidate's errors, as `unresolved_struck_second`'s own
  `decided_from` does for a search frontier. The **plausibility fact** that admits it: at least one voice of the
  clash sounds up to the seam (its note is contiguous to the episode's onset), and a step from that pitch lies inside
  the episode's planned band for that voice (`EpisodeSpec` band). Where neither holds, the clash is decided now and
  counts. A clash undecided here becomes the episode's obligation, (D).
- **(B) The end-side law gains its pair clause, HARD.** At a repetition abutting the next stamp
  (`render_entry_seam.entry_seam_rule`): if the closing vertical strikes a literal 2nd (both voices attack it
  together), at least one voice must step on into its opening. The clause REFUSES a candidate. It is not ranked like
  the per-voice clauses: it is an ERROR kind. This applies to the certified carriers (`render_certified_seams`) and
  the joint solve's termination (`entry_seam_boundary`) alike.
- **(D) The start side gains the same clause, HARD.** A new seam input, `prev_clash`, is the preceding stamp's
  closing struck 2nd that is still undecided, and which of its voices sound up to the episode's onset. It is computed
  in `episode_seam_inputs`, its one home, and recorded in `EpisodeSeams` so the emitter's tripwire re-reads it.
  At rep 0 (`render_repetition_boundary`), the episode's first attack in a sounding voice must step from its pitch.
  An episode that has no such option ASSERTS with the seam's coordinates. That is a hole in (A)'s plausibility fact,
  and it is fixed there.
- **(C) A residual DECIDED error refuses the SUBJECT, never the piece.** The grid stops keeping a least-faulty seat
  that carries an ERROR. It records the entry's decided errors on its `EntrySpec` (a plan fact). A block-path
  `certify` returns the first entry carrying one, and the block path walks subjects through the existing
  `driver_weave.plannable` (draw offsets, `_CERTIFIED_WALK_CAP`, `.brief` records the subject played, D003). This is
  the operator's "if a subject is implausible, try another" on the block path. A brief that PINS `drawn_subject` is
  refused with the entry's coordinates rather than walked: the pin is an instruction. (D) is the fact (A) promises.
  (C) is what catches a seat that has a real error after (A).

**What it does NOT address.**
- The grid is still a search: it renders and checks 36 cells per entry. Replacing it with computed seat facts is the
  rest of phase 3 (S4.3 item 3).
- Clashes struck INSIDE an episode, and seams between an entry and a cadence. Both are already read in one context
  by the grid and the cadence stamp.
- Republish not pinning `drawn_subject` (`tools/publish_folder._PASSED_KEYS`), so 005, 006, 010, 012, 013 and 014 may
  have republished as different pieces. That was reported to the operator 2026-11-16 and is not acted on here.
- The woven path, which has its own certificate (S7.3.2).

**Prediction.**
- (B) and (D) refuse only candidates that would sound this ERROR. So they move no note of a piece that is
  error-clean today, at either seam.
- (A) can re-rank an entry whose chosen seat carried exactly one frontier "error". Such a piece moves at that entry
  only, and its next episode then settles the clash.
- (C) changes the subject only where today's piece carries an entry ERROR, a piece E010 already refuses.
- 004 (seed 12241) keeps `prize_C_47_2299` and composes with 0 ERRORs:
  - Bar 24: the episode's first voice-1 note steps from A3 (G#3 or B3). The bar-23 stretto may reseat.
  - Bar 35: the episode's last vertical changes.
  - No new ERROR kind anywhere.
- Hard stops: a follow-on fault; a (D) assert on a duetto or invention seed of the screen; (C) walking past a
  handful of subjects on any seed.

**Acceptance.** Targeted tests, each with REJECT fixtures:
- (A): a frontier clash with a contiguous voice is undecided; one with neither voice contiguous is decided.
- (B): the bar-35 shape is refused.
- (D): the bar-24 shape forces a step.
- (C): a seat with a decided error refuses the subject; a pinned subject is refused, not walked.

Then:
- One confirming compose of 004's brief.
- A screen of four (E012): 004 plus one major and two minor duetto/invention seeds, one compose at a time, each
  under `timeout 180`.
- Bob on 004.
- 004 republished from the main checkout into index 4, the old bundle kept aside.

**Built (2026-11-16).** Where the build differs from the design above:
- **(A)'s plausibility fact is contiguity alone.** The episode's band is planned after the entries, so the grid
  cannot read it. A clash is open where one of its notes is its voice's last and ends exactly at the frontier
  (`unresolved_struck_second`'s new *open_at*). The grid reads it at its end (the candidate's last offset), and its
  baseline at its onset (a clash the context leaves open there is the candidate's, so it is not excused). This also
  hands an entry-to-entry seam to the later entry's grid, which sees the earlier one as context.
- **(B) and (D) are one module** (`episode/render_seam_clash.py`), read by the checker's own predicate on real notes:
  the candidate, plus the episode's sounding neighbours within a bar either side (a new seam input, `neighbours`,
  recorded in `EpisodeSeams` for the emitter's tripwire), with *decided_from* at the seam. The certified carriers
  refuse a clashing candidate (`priced_faults`). The joint solve's win is not seated clean (`_clean_joint`) and is
  ranked, where the ERROR refuses it. `planner.episode_cascades` asserts the finalised episode clean
  (`_assert_seams_treated`), so a path that misses it (the free tail, a prep rep) names itself. No `prev_clash`
  field was needed.
- **(C) walks on ANY planner refusal** of an imitative, unpinned piece (`driver_weave.walks_subjects`, `plannable`
  without a certificate, `_PLAN_WALK_CAP` = 8 subjects, then `block_refusal`). The grid's refusal is an assert in
  `_build_entry`, so it is one of these refusals.

**Measured.**
- 004's brief, seed 12241, one compose in 12 s: `prize_C_47_2299` kept (draw offset 0), **0 ERRORs** (was 2), 22
  warnings (was 25). Only faults were removed: both ERRORs, their two `exposed_second`s, and a bar-36
  `metric_parallels`. 51 of 863 notes moved, all inside the two episodes (bars 24-25, 35). The bar-23 stretto did
  not reseat. Bar 24's episode now opens B3 over the held A3. Bar 35's lower voice now closes B2-A2-G#2-B2 into the
  entry's A3. As predicted.
- Screen: invention C/1002, duetto Dm/1001 and invention Gm/1005, one compose at a time, each under `timeout 180`.
  All 0 ERRORs, and byte-identical before (master `f199795ca`, the main checkout) and after: as predicted, no
  error-clean piece moved. Neither (C)'s walk nor (A)'s re-ranking fired on these seeds; (C) is covered by
  `tests/seam_clash_test.py` and the woven walk it reuses.

### 7.5 Rules for whoever resumes

- The contract (section 2) is the operator's ruling, not a preference: no retry, redraw, give-way, substitute, widen
  or budget anywhere after the plan. A dead executor step or a checker ERROR is a bug, fixed at its source.
- No before/after or byte-identity acceptance: every auditioned piece changes (decision, 2026-10-10).
- Every compose under `timeout 180` with stdin from /dev/null; a screen's seeds launched all at once, never in waves.
- The full suite: `.venv/Scripts/python.exe -m pytest -n 16 --dist loadfile tests` (run `setup.cmd` once in a new
  worktree so pytest-xdist is installed).
