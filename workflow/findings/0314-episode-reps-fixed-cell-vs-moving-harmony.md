---
id: 0314
slug: episode-reps-fixed-cell-vs-moving-harmony
severity: medium
disposition: open
scope: src/episode/episode_planner_transposition.py, src/episode/episode_planner_build.py, src/episode/render_repetition_frame.py, src/episode/render_certified_exchange.py, src/episode/solver_pair.py, src/episode/render_knots_complete.py
rules: [D010, L028, L030]
blocked_by: []
---

# Episode repetition plays a fixed cell against a moving harmony

Driving `invention --home-key C --seed 1000 --bars 30 --subject prize_Cm_45_45` to zero
faults got it from 21 -> 15 (this session: cadence-grid exemption, key-change-arrival
retirement, and a breach-only follower chord-completion — all landed). The residual 15
(chord_not_stated x8, masked_resolution x4, literal_repeat x2, exposed_second_over_sustain x1,
+1 warning) share ONE deep root the individual checker faults hide: the episode repetition
renderer realises a **fixed melodic cell against a half-bar-moving harmony, with no joint
per-half-bar guarantee that the two voices state each chord.**

## UPDATE 2026-08-22 — family-1 RENDERER prescription DISPROVEN; go via the PLANNER

The "family 1" prescription below (align the leader cell to its slot's chord root/third **in
`_build_rep_slice`**) was implemented and **falsified by one confirming compose: 15 -> 18
errors**, with follow-on faults. literal_repeat 2->0 and exposed 1->0 (good) and the 4 diatonic
chord_not_stated it targeted cleared — but **8 NEW chord_not_stated appeared in previously-clean
episodes** (bars 4/11/13/14/16/17/25), masked 4->5, and a NEW parallel_perfect. Coupled-space
collateral; the design is wrong.

**Verified root of the surprise** (trace bar 13, I of G, needs G/B/D): the rule targeted the
leader's opening on the ROOT G; the seat placed **C4·B3·A3 — G never sounds.** Therefore the
skeleton opening-degree is only a **register anchor** (`_compute_pl_range`); the sounding
pitches are chosen downstream by the diminution + objective ranking (certified path) or the
joint solve. **Chord statement is a POST-SEAT property the skeleton target does not control** —
nudging it only perturbs (breaking literal loops AND already-clean slots, indiscriminately; it
is not breach-only). This also refutes any PLANNER variant that merely emits a per-rep
transposition **scalar/vector expecting the skeleton to carry through**: the seat reinterprets
it regardless.

**Operator ruling (2026-08-22): fix it in the PLANNER, not the renderer skeleton-nudge and NOT
by more post-seat completion** ("post-seat feels like a hack" — the existing breach-only
follower completion STAYS as the safety net, it is not the primary fix). The legitimate planner
mechanism: turn a static (same-key) episode into an effectively *modulating-like* **harmonic
sequence** — a coherent per-rep transposition that TRACKS the local chord-root grid and so moves
the register WINDOW per rep (which the seat DOES honor, exactly as a working modulating episode
already states its harmony). Must NOT reintroduce the monotone per-rep drift `transposition_for`
deliberately removed. The full go-forward — verified seams, the two ruled-out routes, the
planner design forks (data model, grid access into `transposition_for`, track-vs-co-plan,
follower/pedal), and first moves — is the handoff prompt
`workflow/prompts/0314_episode_planner.md`.

## UPDATE 2026-08-22 (2) — the episode REJECT blocker was a tail-knot repeat, not a register seat

Pursuing the planner path surfaced that any move to the episode pitches tripped an L030 whole-piece
REJECT the reject message blamed on a register-blind seat (`_compute_octaves`, #0054). Investigated
and DISPROVEN: the baseline reject (rate ~3/16 on the C sweep; seed 1004 in all keys) is octave-
INVARIANT. When a rep's fragment is shorter than its grid, the grid extends and `_build_knots`
padded the mandatory last knot by REPEATING the last skeleton pitch (`pitch_levels[-1]` fallback) --
a forbidden cantus repeat that failed the LEADER SOLO solve for every transform, before the pair
solve. VERIFIED by debug (bar 27.5: struct pl(0,-1), tail pl -1 = duplicate, leader_result=None)
and by A/B.

FIXED (landed this session): the `_build_knots` repeat-fallback is deleted (it now asserts --
fallback is a sin, L030); the extended-grid tail RESOLVES onto an actual chord tone of its slot
(`render_knots_context.chord_resolving_tail`; both leader `_leader_tail_knot` and follower
`_prepare_follower`; a genuine sequence keeps its directional tail). Result: C-sweep rejects 3/16 ->
0, G/D seed-1004 also render, seed 1000 unchanged (15), 4 seeds improved, none regress;
`tests/episode_tail_knot_test.py`. The reject message + archived #0054 are corrected (the register
misattribution). This UN-BLOCKS the episode path; the 15 chord_not_stated faults (the figure
redesign) are still OUTSTANDING. It also un-masked a SEPARATE pre-existing crash on Am seed 1004 (a
1/64-duration note off the 1/32 grid, D008, at bar 29) -- a distinct diminution/grid defect, not
caused by the tail fix (A/B-confirmed); PAUSED by the operator, not yet a finding.

Everything below is the ORIGINAL analysis, kept for the record. Its "family 1" seam
(`render_repetition_frame.py`) is now the DISPROVEN route; families 2/3 stand as written but are
now the safety net / lowest priority, not the primary plan.

## Root cause (verified against the running trace, not inferred)

`_build_rep_slice` (render_repetition_frame.py:133) transposes each rep by
`transposition_interval * r + pl_offset`. For a NON-modulating episode
`transposition_interval == 0`, so every rep replays the identical cell at the identical
pitch. On seed 1000 the bar-7 and bar-32 leader is the 4-note descending tetrachord
`deg (2,1,7,6)` repeated **4x / 6x** — a literal loop (`literal_repeat`) — while the bass
harmony walks `I - ii - iii` (bars 7-8) and `V/V - V` over the dominant pedal (bars 32-33).
A fixed scalar cell states neither the moving chords' thirds (`chord_not_stated`) nor varies.

NOTE — earlier analysis blamed `figure_select_tiling._tile_gap`; that is WRONG. `_tile_gap`
is never called on this piece (verified: 0 calls). The loop is the rep repetition, not gap
tiling.

## The three fault families and their real seams

1. **literal_repeat (2)** — `render_repetition_frame.py:133`. A static-interval episode needs a
   per-rep sequence that TRACKS the harmony (align each rep's cell to its slot's chord root),
   not a constant transposition. Pedal-prep reps (bars 32-33) transpose the LEADER only —
   `trans` currently moves both voices, which would move the held pedal. Corpus (diag): Bach
   fills a static episode / dominant-pedal prep with a step/third sequence, never a literal cell.

2. **chord_not_stated (8)** — no joint per-half-bar chord statement. This session added
   `render_knots_complete.complete_understated_slots` (a breach-only follower retarget that runs
   regardless of the #0017 contour lock — the lock gate was too narrow). It clears where it runs
   (monotone-safe on the seed sweep: 16->15, 26->25, 17->16, 25->24; never regresses) but its
   COVERAGE is partial: (a) reps rendered by the CERTIFIED path (`render_certified_exchange`,
   used for exchange/development reps) never see it — `rank_seated` certifies parallels /
   dissonance / masked / exposed / literal_repeat but NOT chord statement; (b) the raised
   leading-tone thirds (V of Dm needs C#, a raised deg-7) need the completion target RAISED, not
   just placed; (c) the dominant pedal follower is held, so only the leader can state the chord
   there. A full fix adds chord-statement to the certified seat gate AND makes the leader
   harmony-tracking (family 1).

3. **masked_resolution (4) + exposed_second_over_sustain (1)** — `solver_pair.py:500`. The
   joint-solve departed-vertical hard veto is beat-scoped (`prev_bs == "strong"` AND cadence
   zone) and proximity-blind, so a weak/moderate-beat dissonance that leaps away — the exact
   shape both checkers gate — is only soft-priced and the figure-target pull seats it. Corpus
   (diag): Bach produces ~0 of either, so the fix is to CONSTRAIN THE GENERATOR — extend the veto
   to weak/moderate beats for the proximity/sustain shapes. RISK (L030): the certified path
   already refuses these reps, so a joint solve that also hard-refuses them can make a rep
   infeasible -> `_reject_infeasible_rep` throws -> whole-piece rejection (the pre-existing #0054
   register-seat-blind reject rate). Scope the veto to the clear-artefact leap band (> a fourth)
   and seed-sweep for new rejections before trusting it.

## Why this deserves its own session

- All three touch the episode generation core, which serves every imitative genre; each is a
  broad, EAR-GATED texture change (operator taste, not just Bob correctness) and needs auditioning
  across seeds. Forcing them blind is the coupled-space whack-a-mole `way_of_working.md` forbids.
- Family 3's hard vetoes can convert "21 errors" into "piece rejected" on other seeds; it must be
  measured against the reject rate, not just this seed.
- `transposition_interval == 0` is set by the planner (`episode_planner_build.transposition_for`);
  whether the FIX belongs in the planner (plan a real sequence) or the renderer (harmony-track a
  static interval) is a design decision for the operator.

## Bob (blind, isolated) on the 15-fault seed-1000 output

**VOID by E010 (operator ruling 2026-08-22): a piece with errors is not fit for audition.** The
15-fault surface below carries checker ERRORS, so it never reaches the ear — Bob's read is a proxy
consulted only on an error-clean piece. The "fit to audition, with reservations" verdict is retired;
the diagnosis it contains (family 1 is the perceptually urgent defect) stands as *diagnosis*, but it
does not license auditioning this surface. The gate is now: drive the 15 to zero, then audition.

Verdict (superseded): ~~**fit to audition**, with reservations.~~ No parallel octaves/fifths at any beat;
every accented dissonance resolves by step. The audible core defect is exactly family 1 —
the descending tetrachord run as a literal ostinato (bar 7 x4, bars 32-33 x7 over the
pedal) and the stuttering repeated-note cadence (bar 34) — "filler-by-repetition rather
than a developing sequence; sequence the pedal figure, give the cadence a trill/turn."
The bare-octave final he calls idiomatic-but-thin (a cadence SELECTION axis via
`cadence_retrieval._appropriate`, distinct from chord statement). He did NOT flag the
weak-beat `masked_resolution` / `exposed_second_over_sustain` as audible — the ear reads
those dissonances as resolving cleanly. So PRIORITISE family 1 (perceptually urgent);
weigh family 3's L030-throw risk against its low perceptual weight before hard-vetoing.

## Related

- #0310 (cadence grid vs renderer disagree, half-bar) — the STAMPED-clausula analog of this
  session's retrieved-final cadence exemption; both are "the renderer is right, the grid is a
  fiction", handled by exemption for the retrieved gesture and by grid-repair for the stamped one.
- #0313 (episode semitone passes checker, fails ear), #0246 (pedal abandons surface / bare octave),
  #0312 (episode organum fallback) — all in the same episode surface.
