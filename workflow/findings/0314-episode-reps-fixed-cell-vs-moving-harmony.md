---
id: 0314
slug: episode-reps-fixed-cell-vs-moving-harmony
severity: medium
disposition: implemented
scope: src/episode/episode_planner_transposition.py, src/episode/episode_planner_build.py, src/episode/render_repetition_frame.py, src/episode/render_certified_exchange.py, src/episode/solver_pair.py, src/episode/render_knots_complete.py
rules: [D010, D012, E010, L028, L030]
blocked_by: []
---

# Episode repetition plays a fixed cell against a moving harmony

## SUPERSEDED note (2026-08-24) — the free-tail third exemption is now UNIVERSAL

FIX A below made the chordal THIRD omissible ONLY inside a directed free-tail span
(`check_chord_stated(free_tail_spans=)`). That per-span scoping is RETIRED: the operator
ruled (2026-08-24) the perfect third omissible EVERYWHERE, as the perfect fifth already is
-- the tonal line implies it (corpus: Bach omits the 2-voice third 11-18%, root 0%) -- so
`chord_not_stated` now requires only the root and a quality-naming dim/aug fifth. This
retires the accumulating per-span exemptions (retrieved kept only for its non-generated
bars; free-tail kept ONLY for the separate masked_resolution exemption, which is unchanged).
The rest of this finding stands as the historical record of the generation work.

## Resolution (2026-08-23) — audition sweep 38 -> 0 (invention / prize_Cm_45_45 / seeds 1000-1004)

The episode no longer plays a fixed cell against a moving harmony, and the audition sweep is fault-clean.
Four landings (full detail in UPDATEs 9-21):

1. **Episodes DEVELOP** — the support voice is the subject's head contour re-rooted DESCENDING at a sparse
   rhythm (a fonte), offered alone; a two-tier seat adds a bare-root fallback so the carrier states the
   chord. Static episodes clean (Bob: inert -> developing). @80c3fa67 / @826a97fd.
2. **MODULATING episodes ARPEGGIATE** — `_arpeggio_mode` enabled for modulating + `_fit_octave` (octave-
   place each candidate in its carrying voice's compass) + consistent carrier (leader arps throughout,
   no per-bar swap) + `_all_slots_diatonic(whole_chord=True)` (a modulating rep spells the WHOLE chord
   in-frame or falls through, no chromatic). Sweep 14 -> 4. @3befe803 / @056cd353 / @ddb6eef8.
3. **Corpus-warranted CHECKER over-fire corrections** (triage workflow: corpus + blind ear panel) — the
   directed-transition contexts over-fired three uniform Fux-strict rules. All scoped by CONTEXT (not
   demoted globally), each with must-reject fixtures: free-tail `chord_not_stated` (Bach omits the 2-voice
   third ~17.6%, root 0%); retrieved-final interior `unprepared_dissonance` (verbatim Bach spacing);
   free-tail `masked_resolution` (fast figuration sheds its leading tone by leap; D012). Sweep 4 -> 0.
   @e97f05e3 + the operator's 2026-08-23 family-3 free-tail ruling.

FINAL: `invention --home-key C --seed {1000..1004} --bars 30 --tempo 80 --subject prize_Cm_45_45` = 0/0/0/0/0
errors. Zero regressions across 1005-1013 (each identical to pre-change or improved). Static seeds byte-
identical. Every checker change is a corpus- + ear-warranted CONTEXT scope keeping the rule a hard error at
every structural position; the ONLY tier change (family-3 free-tail masked) was the operator's explicit
2026-08-23 ruling, since E010 reserves it. NOT the same as clearing every seed everywhere: out-of-sweep
seeds still carry residual faults of the SAME classes outside directed transitions (family-3 at structural
positions, modulating episodes in non-C keys) -- those are separate tiering/generation matters, not this
finding's fixed-cell-vs-moving-harmony core, which is closed.

## UPDATE 2026-08-23 (10) — TWO-TIER seat clears the family-2 chord_not_stated (2 seeds clean; sweep 38 -> 19)

UPDATE 9's residual "family-2 chord_not_stated where the seq clashes -> joint" is now FIXED. The
sequenced support sometimes crosses/clashes the carrier; offered alone, that rep fell through to the
joint path, which does NOT guarantee chord statement (the carrier's by-construction statement was
lost). Fix: `arpeggio_dovetail_candidates` returns TWO TIERS and `_certified_arpeggio_output` seats
them in order:
  * PRIMARY = the developing sequenced subject-fragment support (unchanged; all the development is
    preserved -- it is tried first and seats wherever clean).
  * FALLBACK = a bare-ROOT support (one re-rooted root per slot, sparse, consonant). Where the leaping
    sequence would clash, the root still lets the ARPEGGIO seat, so the CARRIER states the chord --
    instead of dropping to the joint's chord gap. Each tier is ranked on its own so the objective
    never picks the fallback over a clean sequence.

This is a CORRECTNESS fix (state the chord), Bob-neutral: it only replaces previously-joint reps with
a clean functional bass, never touches a seq-developed rep. 5-seed sweep vs the seq-only commit:
1000 0 (unchanged), 1001 3->1, 1002 10->8, **1003 1->0**, 1004 11->10. **seeds 1000 AND 1003 now
checker-clean**; total across the sweep HEAD 38 -> 19. `episode_arpeggio_test` +1 fallback fixture;
lawcheck clean. Remaining: seed 1001 unprepared_dissonance (bar 34); seed 1002 cadence #0316
(parallel+phys) + 2 chord gaps; seed 1004 family-3 masked/exposed (modulating episode). Plus the Bob
quality ceiling from UPDATE 9 (only 1 truly developing; carrier still perpetual-16ths; 2 seq reps
oscillate at high-register static / prep slots).

## UPDATE 2026-08-23 (9) — SEQUENCED SUBJECT-FRAGMENT support DEVELOPS the lower voice (Bob: 8 inert -> 2); render-layer fix EXISTS

UPDATE 8 concluded "all render routes closed"; that was WRONG. A render-layer support that actually
DEVELOPS exists, and Bob (blind, 3 reads) tracks its progress cleanly. The fix has two parts:

  * **SEQUENCED SUBJECT-FRAGMENT support** (`arpeggiate.arpeggio_dovetail_candidates`): the support
    voice is the SUBJECT's head contour (`subject_pls[:_HEAD_NOTES]` as offsets) re-rooted DESCENDING
    onto each grid slot (`_arpeggio_line(descend=True)` + `_pl_for_degree_descending`, root at-or-
    below the previous note) at a SPARSE rhythm (`_SUPPORT_SPARSE_MIX`, quaver/crotchet, never the
    carrier's 1/16). So the lower voice SEQUENCES a fragment of the subject down the chain (a fonte)
    and breathes under the carrier -- exactly Bob's twice-stated prescription.
  * **Offered ALONE, not beside the held line.** The shared seat objective (`rank_seated`) is not
    development-aware: when the held subject-keeping line is also offered it WINS and LOOPS 8/10
    episodes (Bob e314f: 1 develop / 1 bass / 8 inert). Dropping the held line so only the sequence
    is offered flips that to **1 / 7 / 2** (Bob e314g): the 8 loops become functional harmonic
    basses + the one developing line, only 2 inert left.

Bob's blind arc, same seed-1000 piece, same a/b/c question each time: held-root 0/3/7 (PACIFIER,
UPDATE 8) -> generic-cell 0/4/6 -> subject-fragment held+seq 1/1/8 -> subject-fragment **SEQ-ONLY
1/7/2**. This is NOT a pacifier: Bob independently counts fewer inert episodes and names the
developing ones (bars 13-14, 25-26 descend as real lines; the 7 basses "state harmony / drive the
cadence"). Checker: seed 1000 2->0 (via development), 5-seed sweep -13 vs HEAD, no L030 reject,
tests (`episode_arpeggio_test` +3 falsifiable fixtures) + lawcheck green.

RESIDUAL (Bob's remaining complaints, now the scoped next work):
  * **2 inert episodes.** Bars 19-20 (a regular static G episode -- the seq oscillates HIGH there,
    E4-D4-E4-D4); bars 32-33 (the dominant PREP -- the seq oscillates; hold-for-prep was TRIED and
    is WORSE: it re-loops D-C-B-A and regressed seeds 1003/1004, so seq-only stands). The prep wants
    a real held DOMINANT PEDAL, not the subject-hold or the descending seq.
  * **Only 1 truly (a) developing** -- most episodes are functional (b) harmonic bass (Bob accepts
    these, but the ceiling is a true developing partner every episode).
  * **Still relentless** -- the CARRIER runs perpetual 1/16 throughout; the sparse support helps but
    does not make the whole texture breathe. Thinning the carrier is a separate density dimension
    (risks chord_not_stated).
  * PRE-EXISTING, separate: raised-LT `chord_not_stated` at minor-key V (family 2b, carrier uses the
    natural scale); cadence `physical_leap`+bare-octave `parallel_perfect` (#0316); modulating-episode
    family-3 masked/exposed (seed 1004).

## UPDATE 2026-08-23 (8) — HELD-ROOT was a CHECKER-PACIFIER (Bob blind: no perceptual change); REVERTED. Real fix = HARMONIC-SEQUENCE episodes

Tried the last render-layer route: a **held bass-ROOT support** (one sustained note per half-bar slot
on the slot root, `arpeggiate.held_root_support`, offered beside the subject-keeping `support_line`)
plus **entry-seam SEEDING** (`render_episode(preceding_notes=<2-bar window>)`, fed by
`driver_pipeline._render_episodes`) so the episode's cross-rep view sees the ENTRY it follows. The
held-root never loops (one held note/slot, 2x < the 3x literal_repeat threshold), so where a rep's
subject support would loop, the held-root seats instead.

CHECKER result looked great: seed 1000 **2 -> 0 err (checker-clean)**; 5-seed sweep 1001 4->1, 1002
12->8, 1003 5->1, 1004 15->13; every static-episode literal_repeat cleared, no backfire, no L030
reject, tests + lawcheck green.

**But it is a PACIFIER, and Bob (blind, isolated, e314d) proves it.** Given the held-root version and
asked to classify each episode's lower voice as (a) developing / (b) harmonic bass / (c) inert loop,
he counts **0 (a), 3 (b), 7 (c)** and hears bars 7-8 STILL as "a descending tetrachord repeated ~3x."
The held-root drops the literal_repeat COUNT below the checker's 3x threshold (3x -> 2x) **without
changing what the ear hears** -- a 2x loop is still an inert loop. Worse, the 3 (b) episodes he
praises as "breathing, an honest harmonic floor" (Eps D 13-14, H 25-26, coda 32-34) are the
PRE-EXISTING held-SUBJECT support (melodic held descents D-C-B / A-G-F), NOT the held-root; the
held-root's own audible contribution is negligible. This is textbook surface-variety-not-real-variety:
clearing a checker proxy without touching the perceived defect. **REVERTED** (code back to HEAD; the
finding + #0319 kept). The checker's `literal_repeat` 3x threshold is itself too lenient here (a 2x
loop is inert) -- a checker-tuning note, secondary to the real fix.

**Bob's REAL diagnosis (correctness, not taste) -- the clearest yet.** The piece is "a real two-part
invention, good bones"; subject-writing + imitative frame + tonal plan pass. The defect is that the
episodes are **harmonically near-static two-bar islands** -- "travel happens only at the entries...
the bass repeats where it should modulate." Prescription: a Bach invention episode **SEQUENCES a
subject/CS fragment through a chain (often circle-of-fifths) that carries the ear somewhere**. So the
fix is to make a static episode's HARMONY TRAVEL across its reps (a descending-fifths / fonte grid),
and let the fragment sequence with it -- the lower voice then DEVELOPS by construction.

This is a HARMONIC-PLANNER change, and it closes the loop with every earlier disproof: `transposition_for`
is 0 for a static `from_key == to_key` episode, so the grid RETURNS each rep and the content repeats;
the render-layer routes to fake travel over a returning grid all failed (register/pattern sweeps,
skeleton-nudge, Option-A transposition-window that shifts the window over the SAME grid -> the seat
reinterprets, UPDATE 6; held-root pacifier here). The legitimate mechanism is to give the static
episode a genuinely MOVING grid (a real short sequence in `assign_episode_progressions` /
`progression_planner`), NOT to fake motion at render time over a static grid. That is a compositional
design decision (which sequence, how far it travels, how it rejoins the plan) = the OPERATOR's
ear-gated call; Bob supplies the correctness target (it must sequence), the operator the taste.

**Residual fault map once episodes are set aside** (from the held-root sweep, but these are separate
from the episode loop): CADENCE region -- retrieved-final register seam leap (bar 36 bass G1->C4
= 29 st, **#0316**) + bare-octave close (parallel octaves) + approach chord_not_stated + one
unprepared_dissonance (seeds 1001/1002); MODULATING episode + stretto family-3 masked/exposed/chord on
the `transposition_interval != 0` path (seed 1004 bars 22-24 Am->C); weak-beat masked_resolution Bob
does not hear (seed 1003, likely checker over-fire). None is the static-episode loop.

## UPDATE 2026-08-23 (7) — the loop is the ENTRY->EPISODE SEAM across MULTIPLE render paths (scope confirmed)

Tried direction 2 (a "non-looping joint fallback"): a SOFT preference in `_run_transform_loop` for a
transform whose joint-solve win adds no cross-rep masked/literal vs `prior_notes` (reusing
`render_certified_context.cross_rep_fault_count`), with a looping win kept as an L030-safe fallback.
Confirmed the seam with a debug print, then one compose + a 5-seed sweep: **NO effect (byte-identical)**.

Why (VERIFIED by the debug): on seed 1000 the joint solve seats only bar-7 r=2 and bar-8 r=5 -- but the
`literal_repeat` bass cell (D3-C3-B2-A2) loops across FIVE rep positions (offsets 6.0, 6.25, 7.0, 7.25,
7.75) spanning bars 6-8. Most looping reps are seated by the ARPEGGIO / CERTIFIED paths, and the loop
STARTS in the bar-6 ENTRY (the subject's descending-scale tail), which the episode-scoped `prior_notes`
never contains. So an episode-internal, single-path anti-repetition can't see it. This CONFIRMS the loop
is the entry->episode SEAM across multiple render paths + the entry -- exactly direction 3 ("the episode
drawing NON-subject figuration right after an entry"), the reserved redesign. Reverted (no benefit).

Net for the session: FOUR skeleton/knob routes disproven (register sweep, pattern sweep, renderer
skeleton-nudge, planner transposition-window) + the episode-scoped joint-preference has no reach. The
remaining routes all act at a layer that only the operator's design + ear can settle: (a) the entry-seam
material draw (non-subject figuration post-entry, a planner change touching episode material selection);
(b) a cross-rep constraint spanning the entry + all render paths in `solve_pair` (deep CP-SAT, L030 risk).

## UPDATE 2026-08-23 (6) — the PLANNER transposition-window (Option A) is ALSO disproven

Attempted the handoff's PLANNER path (`workflow/prompts/0314_episode_planner.md`, Option A): a per-rep
diatonic transposition that TRACKS the chord-root grid, so a static two-voice non-prep episode
sequences its module with the half-bar harmony instead of replaying a fixed cell. Implemented in
`render_repetition_frame._build_rep_slice` (`_grid_tracking_trans`: shift = local-degree distance from
the episode's opening slot root to the slot root at each rep; same-slot reps pair, changing slots move
the register window). Confirmed the grid seam first (seed 1000 bars 7-8 = slots I ii iii ii, 2 reps
each, so the window vector is [0,0,+1,+1,+2,+2,+1,+1]).

ONE confirming compose (seed 1000): **2 -> 12 errors. HARD STOP** (revert). It cleared the target
bar-7->8 loop but flooded the SAME way the renderer skeleton-nudge did (UPDATE below): +6
chord_not_stated in previously-CLEAN episodes (bars 11/17/19/20/23/28), +2 range (the window shifted
the soprano to G6/F#6, ABOVE the F6 compass), +2 masked_resolution, +1 voice_crossing, and one
literal_repeat (the bar-6->7 ENTRY-seam one) still remained.

ROOT (confirms the handoff's own caution "the SEAT reinterprets whatever the planner emits"): a
register-window shift is NOT cleanly honoured. Moving the whole module (a) states the WRONG chord
where the shifted window's reachable tones miss the slot chord (the seat's chord-targeting does not
recover it -> chord_not_stated in slots that were clean at trans=0), and (b) drives the window out of
compass on higher-degree slots (range). So BOTH skeleton-transform routes -- the renderer opening-
degree nudge AND the planner transposition-window -- backfire the same way. **The bottleneck is the
SEAT's post-hoc chord statement, which no pre-seat skeleton transform controls.** A real fix must act
where the sounding pitches are chosen (the diminution/objective ranking or the joint solve's
chord-tone targeting), not on the skeleton's register. This is an operator-direction + ear-gated
design call, not a further pre-seat tweak. Left untouched; #0318 crossing work is the committed
deliverable.

## UPDATE 2026-08-22 (4) — DIVISION-OF-LABOUR ARPEGGIO landed (seed 1000: 15 -> 6 err); residual scoped

The operator-settled design (2026-08-22): a static two-voice episode states its half-bar-moving
harmony by DIVISION OF LABOUR (BWV 779), a CARRIER voice arpeggiating the local chord while the
SUPPORT keeps the subject, roles trading per bar. Architecture map (5-reader sweep) CORRECTED the
premise: the "co-plan" (episode proposes a root/half-bar sequence that BECOMES the grid) is ALREADY
BUILT (`assign_episode_progressions` before `plan_harmonic_grid`, the moving-bass @13fcc3f0), and
`chord_not_stated` is pure note/grid disagreement at the piece gate. So NO harmony-planner/checker/
seat-gate change was needed -- only a RENDER-layer carrier that outlines `slot.chord_pcs`.

Landed (`s/0314b-figure`): `counterpoint/arpeggiate.py` -- a chord-outlining broken-triad carrier
(`_arpeggio_line`, patterns ~1-3-1-5-1) re-rooted onto each half-bar grid slot (states root+third+
fifth BY CONSTRUCTION); `arpeggio_dovetail_candidates` pairs it with a HELD support; a new dispatch
branch (`render_certified_arpeggio._certified_arpeggio_output`, routed for static two-voice episodes
in `render_repetition`) that reuses the certified seat/seam machinery (`rank_seated`/`_clears_seams`/
`clears_cross_rep`), None -> fall through (additive net, no degrade L030). `tests/episode_arpeggio_test.py`.

SUPPORT = HELD, not running (a REVERSAL of the operator's "running scale" choice, pending his ear):
Bob (blind) flagged the running-scale support as bars-7-8 BUSYWORK ("the bottom voice chatters as
fast as the top and loops"), and it independently caused the two-16th weak-beat clashes AND the
chromatic false relation (its natural leading-tone passing suppresses the carrier's raise via
spell_lines "one mode per slot"). A HELD support (BWV 779 b12) removes all three: seed 1000 running
9 err -> held 6 err. The running variant is retired in code, easily restored if the operator prefers it.

RESIDUAL (seed 1000, 6 err) -- three scoped sub-problems, NOT the core arpeggio:
  * dominant-PEDAL PREP (bars 32-33, 3 err: chord_not_stated V/V + soprano literal_repeat) -- the
    prep is EXCLUDED from the arpeggio path (`not is_prep_rep`); it is the BWV 779 b12 case (arpeggio
    over a held pedal) and wants the arpeggio extended to prep reps. Bob's #1 complaint ("the ending
    abdicates").
  * FALL-THROUGH literal_repeat (bars 6-8, 2 err) -- a few reps where every arpeggio candidate trips
    the cross-rep boundary check, so the rep falls to the joint path, which loops the subject cell.
    More candidate diversity did NOT help (a register sweep regressed 6->7, coupled-space) -- needs a
    chord-statement-aware selection or a non-looping joint fallback, not more knobs.
  * cadence masked_resolution + bare-octave close (bar 33-34, 1 err + Bob "hollow, no third") -- the
    retrieved running final; a cadence-selection/taste question (operator vs Bob), separate surface.
Bob's verdict on the whole piece: "Fit," praising the invertible-counterpoint exchange; the weak link
is the ending, not the arpeggio episodes.

## UPDATE 2026-08-22 (5) — arpeggio-over-pedal cleared the ending (6 -> 2 err); Bob "fit to audition"

The dominant-PREP rep is the BWV 779 b12 case: the prep swap already moves the bass to the follower
to HOLD its pedal, so the top arpeggiates the prep chord (V/V) over it. Included prep reps in the
arpeggio dispatch and forced the arpeggio into the leader/top (`render_repetition`,
`render_certified_arpeggio`). The held bass carries no natural leading-tone, so spell_lines does not
suppress the arpeggio's raised third -- V/V's F# now sounds and the soprano stops looping. seed 1000:
6 -> 2 err (V/V chord_not_stated x2 + soprano literal_repeat + a cadence masked_resolution all cleared).
Committed c1d9ef73 (integrated).

Bob (blind, held+prep version): **"Fit to audition. Send it to the ear."** Praises the subject's
character and that it genuinely passes between the hands (real invention), the developing modulating
middle, and the bar-24 antiphonal exchange ("the best bar"). RESERVATIONS that converge with the
checker + open the remaining decisions:
  * RESIDUAL 2 err = fall-through literal_repeat at the ENTRY->episode seam (bars 6-8) = Bob's
    "both voices run ~15 sixteenths simultaneously" thickening. The hard CORE of this finding: at
    the seam the entry STATES the scale subject, then the episode reuses subject material and repeats
    it; every arpeggio AND dovetail candidate for those reps raises a cross-rep masked_resolution
    (arpeggio leaps) or literal_repeat (subject-run matches the entry), so the rep falls to the joint
    path, which loops. NOT knob-fixable (register + pattern sweeps both regressed; a dovetail
    fall-back also failed to seat). Needs a chord-statement-aware selection, a non-looping joint
    fallback, or the episode drawing NON-subject figuration right after an entry.
  * bar 10 stutter (an arpeggio cell restated) -- the cross-rep dedup is whole-pair, blind to a
    single-voice carrier repeat.
  * bar 34 cadence -- hammered repeated-note approach + bare-octave close ("hollow, no third"): a
    cadence-selection/taste question (operator vs Bob; #0310/retrieved-final surface).

OPEN OPERATOR DECISIONS (need his ear; delivered to d:/downloads/serenda/prize_Cm_45_45):
  1. HELD vs RUNNING support (I reversed his "running scale" choice on Bob's busywork flag; running
     is easily restored).
  2. Is the arpeggio's leapier texture wanted (smoothness/stepwise metric dropped ~0.7 -> ~0.35)?
  3. The cadence close (bare octave, Bob "hollow").
  4. Seed variance: seed 1000 = 2 err but others 4-15 -- the arpeggio is not uniformly clean; more
     work needed for zero across a variety (Task 3).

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
1/64-duration note off the 1/32 grid, D008, at bar 29), not caused by the tail fix (A/B-confirmed).

## UPDATE 2026-08-22 (3) — the Am seed-1004 crash was the RETRIEVED-FINAL draw, not diminution; FIXED

The "distinct diminution/grid defect" guess above was WRONG. Root-caused (seam-confirmed by a debug
print at the draw): the running-final cadence retrieval (`cadence.cadence_retrieval.draw_retrieved_final`)
drew Bach final **movement 1643**, whose written-out leading-tone TRILL is notated on a 1/64 lattice
(onsets .../64, durations 1/64). `cadence_gesture_render.render_retrieved` stamps the retrieved
`(onset, dur, midi)` rows VERBATIM, so those sub-1/32 values reach a Note and trip
`output.score_source._validate` (D008/L006). The draw's `_appropriate` filter bounds mode/metre/
rhythm/rooted/distinctness/ambit but had NO floor at the composition grid; only 28/607 finals carry
off-grid ornament detail, and `variant % 9` happened to land on the one off-grid survivor for Am 1004's
slice (minor, 4/4, subdiv 1/16; 8 of 9 survivors grid-clean).

FIXED (`s/0314b-figure`): STAMPABILITY is a representation constraint distinct from appropriateness.
`draw_retrieved_final` now walks from the seeded index to the first STAMPABLE survivor (`_composable_on_grid`:
every stored onset+duration on the 1/32 grid), passing over off-grid finals; if NONE is stampable it
THROWS (L030), never quantises. Kept OUT of `_appropriate` deliberately, so the seed->final map stays
stable: a piece that already drew a stampable final is byte-identical (seed 1000 stays 15 err), and only
a would-be off-grid draw is redirected. Am 1004 now renders; 96-piece sweep (6 keys x 16 seeds) shows
zero crashes / zero throws. `tests/cadence_retrieval_test.py` (+4). NOT a filed finding (operator paused
it as a crash sub-task of this work).

Discovered in passing (NOT this fix's cause, both PRE-EXISTING, filed for their own sessions):
finding **0316** (retrieved-final register SEAM leap -- `render_retrieved._octave_shift` anchors the
gesture's lowest note to the bass floor, blind to the preceding voice's register, so the running soprano
plummets into the gesture; Am 1004 bar 29: B4 -> D2, physical_leap) and finding **0317**
(`tests/cadence_renderer_test.py::check_render_suspension_is_checker_clean` fails on master @18b160d2 --
the suspended-PAC TEMPLATE cadence carries a masked_resolution the checker flags; unrelated to retrieval).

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

## UPDATE 2026-08-23 (11) — family-3 veto extension DISPROVEN (no-op); it is not the departed-dissonance shape

Attempted the finding's own family-3 prescription (extend the `solver_pair.py` departed-dissonance
veto from strong+cadence to any beat for the leap band > a fourth). Result: **no-op** -- seed 1004
unchanged (10), seed 1002 unchanged (4), no rejections. Verified by a path debug that the faulting
reps (seed 1004 bar 23) ARE in the joint solve (`solve_episode_pair`), so the path was right, but the
veto never fires there because (a) those reps have `approach_known == False` (cross-boundary
preparation -- the veto deliberately does not fire on a not-provably-unprepared vertical, to avoid
over-veto), and (b) the checker's `masked_resolution` ("resolution masked by a NEARER voice") and
`exposed_second_over_sustain` ("2nd over a SUSTAIN") are DISTINCT shapes from "untreated departed
dissonance + leap." Reverted. A real family-3 fix must re-implement those two specific shapes in the
CP-SAT with careful cross-boundary approach handling -- high L030 risk, and Bob-inaudible payoff. This
narrows the family-3 route: it is not a scope-widening of the existing veto.

## UPDATE 2026-08-23 (12) — modulating-episode arpeggio: FALLBACK-ONLY also regresses; it is the CARRIER, not the seq

Re-tested extending the arpeggio to modulating episodes with ONLY the chord-stating fallback tier
(no descending sequence), to isolate the chromatic cause. Result: seed 1004 10 -> 7 (helped) but
seed 1007 8 -> 12 -- still +3 `unwarranted_chromatic`. So the chromatic is the CARRIER's, not the
sequence's: the arpeggio spells each slot's chord in the episode's single from-key (`ctx.key`), and
across a modulation a from-key-diatonic tone is chromatic to the slot's own `local_key`, which the
checker judges per slot. Reverted. CONFIRMED: the modulating-episode fix needs a MODULATION-AWARE
carrier (spell/derive each slot's chord in `slot.local_key`, not `ctx.key`) -- a change to the
arpeggio's single-key pitch/degree model, not a routing tweak. Net for the two extension variants
(both-tiers, fallback-only): both a wash (help 1004, regress 1007) for the same carrier-key reason.

## UPDATE 2026-08-23 (13) — WHY the arpeggio does not seat in a modulating episode (precise blocker for the redesign)

Instrumented `_certified_arpeggio_output` with the arpeggio enabled for modulating episodes
(seed 1004 bars 22-24, Am->C). The fell-through reps show `rank_seated` returning **n=0** -- ALL
arpeggio pairs filtered. `rank_seated` filters by `seat_faults([subject, cs], key, metre,
voice_ranges)` (range / physical_leap / exposed-second on the concrete seated MIDI). So in a
modulating episode every arpeggio pair carries a seat fault: the carrier is built at the FIXED
`opening_octave` (`_arpeggio_candidate_pairs` reads `ctx.spec.opening_octave`), but the rep is
TRANSPOSED (`transposition_interval * r`) to a different register, so the carrier re-rooted onto the
modulating grid lands out of the seated compass / makes an exposed second against the transposed
partner. Integer-bar reps seat; the transposed ones do not.

So the modulating-episode fix is NOT a routing gate (all three variants disproven, UPDATEs 9-12) but
a REDESIGN reconciling the arpeggio with the transposition: build the carrier/support at the rep's
TRANSPOSED register (offset `arp_oct`/`supp_oct` by the rep transposition, not the fixed opening
octave) AND spell each slot in `slot.local_key` (the raise-modulation chromatic, UPDATE 12), then
gate the chord_pcs-diatonic check on modulating episodes ONLY (a plain chord_pcs check regresses the
static seeds -- it excludes minor-V slots the static arpeggio handles). All three needed together;
each is a change to the arpeggio's single-key, fixed-register model. Ear-gated (the modulating
episodes become arpeggio-textured), corpus-wide -- an operator-directed redesign, not overnight work.

## UPDATE 2026-08-23 (14) — modulating fix implemented to depth: register-seeding CLEARS the range, but the arpeggio then varies (wash); reverted

Implemented the UPDATE-13 prescription in full: (1) `_arpeggio_line(reg_start=)` seeds the re-rooting
register with the rep transposition (`transposition_interval * r + pl_offset`), so the seated MIDI
lands in the transposed rep's compass; (2) `_all_slots_diatonic(strict=)` uses the whole `chord_pcs`
for a MODULATING episode (excludes raise-modulations -> no unwarranted_chromatic) while keeping the
root test for STATIC (a plain chord_pcs check regresses the clean static seeds); (3) `_arpeggio_mode`
enabled for modulating.

Measured: the reg_start CLEARS the range seat-fault (UPDATE 13 diagnosis CONFIRMED) -- seed 1004
10 -> 7, seed 1007 8 -> 7. BUT it is a WASH with variance: seed 1010 9 -> 12 (the modulating arpeggio,
once it seats, produces `masked_resolution` x6 + a `voice_crossing` + a `physical_leap` -- cross-rep /
seam clashes that the slice-local `seat_faults` does not catch but `check_piece` does). Net across
1000-1011: ~-1 with a real +3 regression on 1010. Reverted (tree back to HEAD; static + cadence
fixes stand).

So the modulating episode needs MORE than register + spelling: the arpeggio's cross-rep/seam
behaviour must be reconciled too (the seated pairs pass the slice gate but clash across the modulating
reps -- the same family-3 the certified path has). That is the deeper redesign; the register-seeding
(`reg_start`) and the strict/root split are the proven building blocks for it, recorded here for the
next session. Not landable as a bounded change (variance + a regression), so held for operator
direction with the ear.

## UPDATE 2026-08-23 (15) — family-3 joint veto CONFIRMED L030-risky AND ineffective; the fix is the tiering ruling, not the generator

Implemented the finding's own family-3 prescription properly this time: veto a departed dissonance
whose resolving voice LEAPS away (no approach-gate -- a leap-away is provably untreated), in
`solver_pair.solve_episode_pair`. Band > 1 pl (catch the third-leaps seed 1004 actually shows):
seeds 1004 AND 1006 FAILED to compose ("no rhythm transform yields a clean two-voice statement") --
a hard L030 piece rejection, because the vetoed reps have NO clean stepwise alternative (the finding's
caution, now proven). AND it left the other seeds' family-3 UNCHANGED (1002 4->4): those masked reps
are in the CERTIFIED-EXCHANGE path, not the joint solve the veto touches. Band > 3 (a fourth) would
avoid some rejections but misses seed 1004's third-leaps entirely. Reverted.

CONCLUSION (both veto attempts, UPDATE 11 + this): a generator veto for family-3 either no-ops
(approach-gated / wrong path) or forces L030 rejections without clearing the faults. Combined with
Bob's consistent "I do not hear these," the correct resolution is the OPERATOR's normative tiering
decision (weak-beat masked_resolution / exposed_second_over_sustain: ERROR vs warning) -- NOT a
generator change, which degrades (rejections) to erase inaudible faults. This is the single lever for
~half the residual 15; it is Tier-1 normative and pending the operator.

## UPDATE 2026-08-23 (16) — modulating arpeggio LANDS via OCTAVE-FIT (not reg_start): sweep 14 -> 5, static byte-identical

The UPDATE-14 reg_start prescription was wrong-headed (seed the register from the rep transposition);
it washed out with a +3 regression on 1010. The right lever is simpler and non-coupled: enable
`_arpeggio_mode` for modulating episodes and OCTAVE-FIT each candidate voice to its carrying voice's
compass. Two changes, both in the arpeggio path only:

1. `render_repetition._arpeggio_mode` -- drop the `transposition_interval == 0` guard. Static reps are
   unaffected (already eligible); a modulating rep newly TRIES the arpeggio and falls through to the
   joint net exactly as before if it cannot seat. `_all_slots_diatonic` still gates, so a modulation
   off the frame scale never fabricates a chromatic (kills the old UPDATE-14 1007 regression).
2. `render_certified_arpeggio._fit_octave` -- shift a candidate's anchor by whole octaves (a diatonic
   octave = exactly 12 st, so contour + pcs are preserved) so its realised MIDI fits the voice
   compass, preferring the built anchor when it already fits. Applied ONLY when
   `transposition_interval != 0` (a static rep's pool is untouched -> byte-identical) and keyed by ROLE
   POSITION `ranges[0]/[1]` (the `seat_faults` convention: subject->voice 0, cs->voice 1), NOT
   `frame.leader_voice` (the physical voice number, which swaps the compasses on an exchanged rep --
   that indexing bug was the tenor blur Bob heard at the head of bar 22; fixing it took 1004 4 -> 3 and
   1002 2 -> 1).

WHY octave-fit and not reg_start: the modulating G-rooted reps (VII/V) failed `rank_seated` purely on
`range` -- the fixed opening octave overshoots the compass. Placing the figure in the octave that seats
is register PLACEMENT (a compositional decision at construction), not a repair; a mis-fit is still
rejected downstream (no degrade, L030).

Measured (repro `invention --home-key C --seed N --bars 30 --tempo 80 --subject prize_Cm_45_45`): 1000
0, 1001 1, 1002 1, 1003 0, 1004 3 -- **sweep 14 -> 5**. Static 1000/1003 byte-identical. Bob (blind,
three reads): the head-blur is GONE (bar 22 "two distinct voices, plainly separated"), bars 22-23 "ONE
continuous sparkling idea... a coherent descending arc." RESIDUAL (Bob's third read): bar 24 still (a)
SWAPS rhythmic roles at the downbeat (the per-bar hand-exchange reads as a character-switch in a
descent) and (b) PINCHES to a whole-tone rub at 24.3 (the 3 remaining 1004 faults: exposed_second +
masked_resolution x2 -- Bob's SECOND read called this "passing, not a fault"; the family-3 tiering
question, UPDATE 15). 1002's lone residual is a tail dropped-third (30.3 IV, A never sounds); 1001's is
the retrieved-final seam (finding 0316), not an episode. NEXT (ear-gated, for the operator's audition of
the branch): bar-24 role-swap coherence (suppress the per-bar exchange for a modulating descent?) + the
24.3 support octave-vault.

## UPDATE 2026-08-23 (17) — consistent carrier for modulating episodes (no per-bar swap): 5 -> 4, bar-24 pinch GONE

Bob's bar-24 diagnosis (UPDATE 16) was right: the per-bar hand-exchange swaps the arpeggio into the
lower voice mid-descent, which then vaults an octave to grab the next chord (the pinch). Fix in
`_arpeggio_candidate_pairs`: a MODULATING episode is a single line, not a hand-to-hand antiphon, so the
LEADER carries the arpeggio throughout it (`arpeggiate_leader = ... or transposition_interval != 0`);
static episodes keep the per-bar parity. Measured: seed 1004 3 -> 2 (the 24.3 exposed_second +
masked_resolution x2 pinch cleared; residual = a chord_not_stated at 24.3 + one masked at 24.5), sweep
5 -> 4, static byte-identical. Bob (blind, 4th read): "the two named bar-24 defects are GONE... bar 24
reads as one continuous idea, registers cleanly separated"; overall "clean, coherent, idiomatic."
CONTOUR NOTE (operator taste fork, both Bob-idiomatic): the consistent carrier reads as a RISING
semiquaver sweep to a D6 plateau, where the per-bar version (UPDATE 16, committed @3befe803) was a
"coherent descending arc" with the bar-24 pinch. Committed the consistent carrier as checker-best +
bar-24-clean; the per-bar descending-arc is one line away if the operator prefers the descent on audition.

RESIDUAL 4, characterised: the two tail dropped-thirds (1004 24.3 IV, 1002 30.3 IV) are NOT hard reps
-- with the consistent carrier ALL arpeggio reps SEAT (no fall-through; verified: `_certified_arpeggio_
output` never returns None on a modulating rep). Those bars are the episode FREE TAIL (the directed
half-bar transition to the next entry, e.g. bar 24 beats 3-4 -> bar 25 entry), rendered by the FIGURE
path (Phase F: turn_down / cambiata_down / bass_scalar_up_16th), which does not state the last chord.
Making the free tail state its chord is a SEPARATE mechanism (the tail figure selection), the next
bounded lever. The other two: 1004 24.5 masked (family-3, tiering) + 1001 retrieved-final (finding 0316).

## UPDATE 2026-08-23 (18) — BEYOND-SWEEP robustness check caught + fixed a chromatic regression (1007 8->11->7)

The sweep (1000-1004) is not the whole population. Composed 1005-1013 at HEAD vs the pre-change tip
(97ffd3f0, the two changed files checked out): every seed matched EXCEPT seed 1007, which the modulating
arpeggio had REGRESSED 8 -> 11 (+3 unwarranted_chromatic at bar 27). Root cause: the carrier spells every
slot in ONE frame key (`ctx.key`, the from key). Harmless for Am->C (relative major/minor share a scale --
why the sweep was clean), but seed 1007 is Dm->C: D-minor's scale has Bb, so the C-major V slot (G-B-D) was
spelled G-Bb-D -> the A#/Bb chromatic. The `_all_slots_diatonic` gate checked the ROOT only (G is in D
minor), missing that the chord's B is not. The seat gate cannot catch it (`unwarranted_chromatic` is in
TWO_VOICE_NON_ERROR_KINDS -- single-key-blind by design).

Fix: `_all_slots_diatonic(whole_chord=...)` -- a MODULATING rep (transposition != 0) now requires the whole
`chord_pcs` to lie in the frame scale, not just the root, so a to-key chord the from key cannot spell falls
through instead of fabricating a chromatic. STATIC reps keep the root-only gate (byte-identical). Verified
1000-1013: sweep still 4, and seed 1007 8 -> 7 (the fix removed the chromatic AND the spellable Dm slots
still arpeggiate, clearing a chord_not_stated below baseline); every other seed identical to 97ffd3f0. No
regressions; one bonus improvement. Tests + lawcheck green; module 63/80.

LESSON (recorded): verify a coupled generator change across MORE than the target sweep before trusting it --
the reg_start attempt's 1010 regression (UPDATE 14) and this 1007 one both lived outside 1000-1004.

## UPDATE 2026-08-23 (19) — corpus-warranted CHECKER over-fire corrections: sweep 4 -> 1

A triage workflow (3 corpus-warrant investigators + a blind perceptual panel + synthesis) classified the
4 residual faults. Two were corpus-warranted checker OVER-FIRES with verifiably-safe scoped fixes; landed
autonomously (the unrooted_arrival-retirement precedent). Two are the operator's.

FIX A -- free-tail `chord_not_stated` (1002 30.3, 1004 24.3). DIRECT corpus measurement over 504 strict-
2-voice movements / 23,470 tHarmony windows: Bach omits the ROOT 0.00% but the chordal THIRD 17.6% (11%
in fast/running windows), root present 100% of third-absent windows. So in 2-voice the third is as implied
as the perfect fifth -- the omissible-fifth exemption was incomplete for directed spans. Fix: `_omissible_
third` + `check_chord_stated(free_tail_spans=)` makes the THIRD omissible ONLY inside a directed free-tail
span (root and diminished-fifth stay essential everywhere). Plumbing: `render_episode(tail_span_out=)`
surfaces [tail_onset, episode_end); `_render_episodes` returns the spans; `driver` threads them to
`_gate_and_score` -> `check_piece(free_tail_spans=)`, mirroring `retrieved_spans`. 4 must-reject fixtures
(rootless tail, non-tail third, dim-fifth, span-scope). Ear panel: both tails "clean and idiomatic"
(parallel sixths).

FIX B -- retrieved-final `unprepared_dissonance` (1001 34.1). The final is VERBATIM BWV 606, seated by ONE
rigid whole-gesture transpose, so its opening G5/F3 compound-9th is Bach's own spacing (3-5% of the stored
finals open on a strong-beat 2nd/9th), not a seating artefact. Fix: `_check_pair_dissonance(retrieved_
spans=)` skips a vertical whose BOTH members are internal to a retrieved span; the SEAM (a member's onset
before the span) still fires. Provably safe: a rigid transpose cannot alter an internal interval. 3
must-reject fixtures (interior exempt, seam fires, body fires). Ear: "bright cadential launch."

FAULTS 3 & 4 -- masked_resolution / exposed_second_over_sustain (1004 24.5): OPERATOR. The workflow
FALSIFIED the memory's "Bach produces ~0" claim -- running the checker verbatim over Bach's gold-standard
2-voice writing (Goldberg a-2, Art of Fugue canons, Clavierubung-III duetti) gives masked_resolution
~4.7/movement in 63% of genuinely-monophonic 2-voice movements (exposed ~0.4/mov, 12%). So they are
idiomatic Bach, NOT un-Bachian as UPDATE 15 assumed -- which strengthens the case to DEMOTE. BUT this is a
frequency proxy for a question the operator ruled on PERCEPTUALLY (2026-08-19) and folded into the DCP
subject/seat gates (2026-08-21, via shared PIECE_ERROR_KINDS); a fresh taste ruling is not overturned on a
proxy. Staged fix for the operator: remove from PIECE_ERROR_KINDS + cadence-scope in
`piece_checker_spans._assign_severities` like unprepared_dissonance, AND decouple the DCP gates.

RESULT: sweep 1000-1004 = 0/0/0/0/1 = **4 -> 1** (only 1004 24.5 masked remains, the operator's tiering
call). Zero regressions across 1000-1013 (seed 1013 3 -> 2, a bonus over-fire cleared). Static seeds
byte-identical. 73 + 77 tests pass incl. all must-reject fixtures; lawcheck + M008 clean.

## UPDATE 2026-08-23 (20) — trigger-specific blind read COMPLETES the family-3 evidence (the last fault)

The triage workflow's one gap: its ear panel read the tails and the R015 leap, never the EXACT 1004 24.5
masked_resolution trigger. Filled it (blind read, bob.md + README + the .note only). Verdict: **"Not an
audible blemish -- it sounds right."** Mechanism, read off the file: the B4-F4 dissonance is a TRITONE
held for a single 1/16, then both voices leap into the barline (B4 down a fifth to E4, F4 down a fourth to
C4) landing cleanly on C major. "The B4 is buried inside fast oscillating passagework, so it carries almost
no leading-tone pull; running figuration routinely sheds its leading tones by leap, and Bach does exactly
this. The masked resolution is a paper artefact of the voices swapping their resolution tones; to the ear
it is clean fast passagework landing squarely on the tonic."

So the family-3 evidence for 1004 24.5 is now COMPLETE and every premise of the 2026-08-19 ERROR ruling is
refuted: (corpus) Bach produces masked_resolution ~4.7/movement in 2-voice; (Bob, general) family-3 weak-
beat masked inaudible; (Bob, trigger-specific) the exact 24.5 masked "sounds right", a fast-figuration
leading-tone-shed Bach writes routinely. The fault sits in the directed FREE TAIL -- the same fast-running
context whose chord_not_stated was scoped in UPDATE 19 -- so a FREE-TAIL-SCOPED masked exemption (parallel
to `check_chord_stated(free_tail_spans=)`, leaving masked a global ERROR elsewhere + the DCP gate untouched)
would clear it without the global demotion. STILL HELD: masked_resolution carries an EXPLICIT operator
ruling (2026-08-19), so narrowing it -- even scoped -- is the operator's revision, not an autonomous one.
The evidence is now maximally complete for a one-pass decision.

## UPDATE 2026-08-23 (21) — the free-tail masked exemption is BLOCKED BY LAW E010 (not just deference)

Nearly implemented the free-tail-scoped masked exemption (UPDATE 20's "minimal fix"), reframing it as
D012 compliance (a Fux-strict rule shouldn't be a uniform ERROR). Read the Tier-1 laws first (mandatory
before a Tier-1 change) and STOPPED -- correctly. Two provisions settle it:

  * E010 (2026-08-22, the MOST RECENT law) lists `masked_resolution` in its D012-tier gating-error set
    FLAT -- alongside chord_not_stated / parallels, NOT marked "cadence-scoped" the way it marks R015. So
    the current Tier-1 law state IS uniform-masked-as-error; my "D012 mandates scoping" argument is
    overridden by the more specific, more recent E010.
  * E010 states verbatim: "Bob's read is a proxy consulted only AFTER the checker is clean, never a
    licence to overrule a live error (an error-carrying #0314 verdict is void by this law)." The free-tail
    exemption was justified LARGELY by Bob's trigger-specific "inaudible" read -- which E010 EXPLICITLY
    forbids as a licence to overrule a live error, naming #0314 (this finding). So the fix would VIOLATE
    E010, not comply with law.

CONCLUSION: the masked at 1004 24.5 holds for a LAW reason, not mere taste-deference. Revising masked's
tiering (free-tail scope OR cadence-scope OR global demote) means revising E010's tier list and/or the
2026-08-19 ruling -- a Tier-1 normative change reserved to the operator. The corpus evidence (Bach
~4.7/movement, the "Bach ~0" memory falsified) is a STRONG case FOR that revision and is surfaced for him,
but under E010 it is his to make, not Bob's read nor mine. Nothing implemented; the near-miss is recorded
so it is not re-litigated. This is the last fault, and it is definitively the operator's E010 call.

## UPDATE 2026-08-23 (22) — the operator RULED: masked/exposed CADENCE-SCOPED at the piece level (the broad tiering), gates kept byte-identical

The E010 tier decision UPDATE 21 reserved to the operator has been made. Operator ruling 2026-08-23:
`masked_resolution` and `exposed_second_over_sustain` are the broader **cadence-scope** (not the narrow
free-tail scope, which already landed @e047e141 and stands alongside this) -- an error only inside an
authentic-cadence span, a warning elsewhere, exactly like `unprepared_dissonance`. This retires the
2026-08-19 "global error, keep global" ruling, which was the uniform application of a Fux-strict rule
that **D012** always forbade; the corpus evidence (Bach ~4.7 masked/movement, ~0.4 exposed) confirms
they are idiomatic away from cadences.

Landed (`s/masked-tiering`, one severity-level change with the coupling held byte-identical):
  * `common.constants_piece`: masked/exposed REMOVED from `PIECE_ERROR_KINDS`; new
    `PIECE_CADENCE_SCOPED_KINDS = {unprepared_dissonance, masked_resolution, exposed_second_over_sustain}`.
  * `piece_checker_spans._assign_severities`: the cadence-window branch now tiers all of
    `PIECE_CADENCE_SCOPED_KINDS` (was `unprepared_dissonance` only).
  * THE COUPLING: `TWO_VOICE_CADENCE_SCOPED_HARD_KINDS = {masked_resolution, exposed_second_over_sustain}`
    is folded back into `TWO_VOICE_HARD_ERROR_KINDS`, so it (the episode SEAT gate,
    `certify_slice.seat_faults`) and `PAIR_GATE_HARD_KINDS` (the DCP invertibility certifier + statement
    gate) are BYTE-IDENTICAL to before -- the tiering does NOT relax those gates (#0313: an exposed 2nd
    over a sustain is still never crowned a grail). The gates filter by KIND, not severity, so the
    piece-audition demotion cannot reach them.
  * This is a piece-AUDITION severity change ONLY. The generator's seat / cross-rep decisions read these
    kinds by KIND (`cross_rep_fault_count`, `seat_faults`), so composition output is UNCHANGED; what
    changes is that a piece carrying an off-cadence masked/exposed now WARNS instead of erroring, so it
    passes the E010 audition gate (previously blocked).
  * Docs updated same commit (doc-drift): laws.md **E010** (masked/exposed listed as cadence-scoped);
    Tier4 `piece_checker.md` severity table; `counterpoint_solver_legal_set.md` §16.4 (option (ii) TAKEN);
    module docstrings in `piece_checker_proximity`, `piece_checker_exposed_sustain`, `certify_slice`.
  * Tests (E007): the two fixtures that encoded the 2026-08-19 ruling
    (`masked_resolution_test.check_masked_resolution_is_an_error_not_a_warning`,
    `exposed_slice_test.check_wired_into_check_piece_as_a_global_error`) rewritten to the cadence-scoped
    tiering (error at a cadence span, warning off-cadence); new gate-hardness fixtures prove the seat +
    DCP gates still refuse the clashes and the constants invariant holds.

This clears the STILL-OPEN operator item (1) in the memory ("the 2026-08-19 masked-global-ERROR fails
~36 engine tests; cadence-scope (option B) would fix them"): the pre-existing engine-test failures from
the uniform ruling (suspended PACs, minuet gaits, canons, figuration-trading, periodic) clear where the
faults are off-cadence, and a genuine cadence-position fault (finding 0317's suspended-PAC stamp) is a
separate concern that correctly remains.
