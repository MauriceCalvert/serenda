# Completed

## 2026-06-19 23:30 — #0067 fix wired (crossed minor 2nd), corrected from a wrong first diagnosis

Clearing the M0 subjects findings (operator: "ready for phase b"), #0067
first. Re-diagnosed it from the data and **reversed the initial call**:

- First hypothesis (terminal exposed 2nd) was **wrong** — seed 3331
  (liked) has a byte-identical close, so it can't be the discriminator,
  and gating it would have silently re-rolled an approved subject.
- The real fault, confirmed across the whole M0 batch in the C-major
  home-key statement (the key the subjects tab plays): a **crossed minor
  2nd** at onset 1.75 ("bar 2.5") — the CS a *semitone* above the
  subject. Seed 44 is the only seed with one; the liked seeds have none,
  an uncrossed minor 2nd, or a crossed *major* 2nd (all tolerated).
  check_piece misses it entirely (stepwise, so #0062's leap-isolation
  never fires).

**Landed (wire-but-zeroed):** `REJECT_CROSSED_MINOR_SECOND`
(sg_tunables `reject_crossed_minor_second`, default 0). `_attempt_pair`
rejects a pair whose **home-key** statement holds a crossed minor 2nd
(`_crossed_minor_seconds` over `_realise_pair_statement`). Home-key only
because a crossing's quality is mode-dependent (unlike the
transposition-invariant parallel/dissonance walk) — judging every mode
would re-roll 13/3331 on their A-minor crossings. Lab toggle added
(subject·pair group). Four falsifiable fixtures.

**Evaluation (real lab audition path, same operator knobs):** with the
flag armed, 13/42/43/3331 are **byte-identical** (no regression) and
seed 44 alone changes to `4d05b06d…` with no home-key crossed minor 2nd.
Suite 576 green; validate.py OK.

**Not closed:** awaits the operator arming the lab knob, regenerating
seed 44, and auditioning the replacement (closes on the ear, not a soft
term). #0062 episode-side and #0063 still to clear.

## 2026-06-19 22:45 — M0 subjects listening: seed-44 fault filed as #0067

Operator ran the M0 sixth-listening **subjects** pass (lab subjects tab,
3 each from seeds 13 / 3331 / 42 → strips 13-15, 3331-3333, 42-44). All
sang except **seed 44** (key C, saved `full-C-44`): a clash "around bar
2.5."

Located it: the pair's statement alignment **ends on an exposed,
voice-crossed, unresolved major 2nd** — subject cadences C–B–G (degree 5)
under the countersubject's sustained final A (degree 6, half note to the
close), CS a tone above. Ran the real `check_piece` on the statement
realisation: it fires exactly one fault, `exposed_second @ 2.75` (the
#0062 detector). But the subject-pair gate
`generate._pair_statement_faults` filters to a two-kind allowlist
(`parallel_perfect`, `unprepared_dissonance`), drops `exposed_second`,
and admits the pair — which the audition then reports `clean: true` by
construction. Filed as **#0067** (medium); repro fixture committed at
`tools/lab/subjects/full-C-44.subject.yaml`.

OD-1 consequence: the subjects pass is **not** clean — the drain is not
yet ratified. #0067 is the subject-generation sibling of #0062. The
full-piece M0 batch and the operator's B-tier ranking (OD-2/OD-3) remain
outstanding. No fix attempted (Phase-B, wire-but-zeroed, ear-gated).

## 2026-06-19 22:30 — lab: system player follows the loaded roll; save shows full path

Two operator-reported lab papercuts, both in `tools/lab/`.

**System player opened the wrong thing.** `#opensys` was hardwired to
`state.selected` (the selected composed run), so while auditioning a subject
candidate it opened a *piece*, not the subject on screen. Added a
`state.openTarget` that every loader sets — `{kind:"run",id}` in `loadNotes`,
`{kind:"audition",name}` (or null) in `loadNotesDirect` via the card's
`playDirect`. New server route `POST /api/audition/<name>/open` →
`_api_audition_open`, mirroring `_api_run_open`, opens the content-addressed
audition `.mid` in `output/lab/auditions/`. The handler dispatches on the
target; with nothing loaded it says so.

**Save gave no path feedback.** `/api/subjects/save` already returned the full
path; the UI discarded it. Added an `info()` green status bar (mutually
exclusive with `err()`) and the save handler now shows `saved <full path>`.
This also explains the "lost" file: the subject saved fine as
`tools/lab/subjects/full-C-44.subject.yaml` — the default name uses hyphens
(seed 44), gets a `.subject.yaml` suffix, and lives under `tools/lab/subjects/`,
none of which the silent UI surfaced.

Three falsifiable tests on `_api_audition_open` (rejects path-escape names,
rejects a missing `.mid`, starts an existing one with `os.startfile`
monkeypatched). Full suite 572 green; validate.py OK. No composition output
changed, so no Bob/Chaz checkpoint applies.

## 2026-06-19 22:05 — #0062 detection landed (exposed weak-beat 2nd); entry-side prevented, episode-side re-scoped

First v1.6 fix, taken from the M0 sixth-listening (operator flagged seed-42
bars 17 and 24 as dissonant). Diagnosed the class: a literal vertical 2nd on
a WEAK beat where a voice is leap-isolated (leapt in AND out), which the
strong-beat-scoped R015 check never sees and whose either-voice lenience
forgives (at bar 17 the lower voice is a clean neighbour while the upper is
plonked in by leap and leaps an octave away).

**Landed (detection, D010):** `_check_exposed_seconds` in `piece_checker.py`
+ the `_voice_leap_isolated` exposure test; new `exposed_second` warning kind
(never gates). Four falsifiable fixtures (reject the isolated 2nd; accept a
neighbour 2nd; no double-flag with the strong-beat guard; sub-eighth
figuration gate). Suite 569 green; validate.py OK.

**Root cause corrected to TWO sub-classes** (the finding's stated direction
was wrong):
- *Entry-side* (bar 24): the stretto-pair vertical. **Prevented for free** —
  the #0050 entry-planner realised-fault grid already keys on
  `(errors, warning_count)`, so the new warning makes it pick a stretto
  delay that does not add the clang. Seed-42's bar-24 second is gone on
  re-compose (298→299 notes, no new strong-beat fault).
- *Episode-side* (bars 14/17/18): between FIGURATION sub-beat notes, NOT
  skeleton knots — the #0023/#0028 realised-pitch-leak class at the sub-beat
  level, entangled with #0063's figuration leaps. A `solve_episode_pair`
  prototype (interior + terminal surcharge) was **corpus-inert** (the notes
  aren't in the skeleton solve) and was **reverted** (#0058 precedent).

#0062 stays `open`: the episode sub-class is not yet PREVENTED (a figuration-
engine change, v1.6 Phase B2 with #0063). Final corpus: seed 13 clean (0
exposed), 42 has 2 (bars 14/17, episode), 3331 has 1 (bar 18, episode); all
still 0 errors.

**Bob.** The second voice's downbeat clang in the seed-42 stretto (the bar-24
spot) is gone — the entry now sits on a clean delay where it used to grind a
2nd. The two episode rubs the ear catches (bars 14–17, the wide-leap zigzag)
are unchanged: they live in the figuration, not the entry, and were not
touched this pass. Re-rendered seed-42 WAV for the operator to confirm the
stretto improved.

**Chaz.** The exposed second is one fault class with two generation loci.
The checker is the single authority that sees both; adding the guard there
(D010) makes the class visible and, because the #0050 grid already consumes
realised warnings, prevents the entry-side at no extra cost. The episode-side
is architecturally distinct — the joint solve owns skeleton attack verticals
only, so a solver-side price is inert against figuration sub-beat notes; that
is the long-tracked #0023 realised-pitch-coupling gap and belongs to the
figuration pass, not here. The inert prototype was removed rather than
shipped dark.

## 2026-06-19 — #0050 implemented (stretto subject-vs-subject clang: render-level delay selection)

Took #0050. Ran the gated instrumented solve (full/C/3331, span 10, penalty
swept to 500): `prefix_len=0` everywhere REFUTES the "pinned CS degree"
sub-cause; ZERO #0036 cost vars emitted CONFIRMS "no matching offset". The
.note/.trace show the real cause: at bars 22–26 both voices play the SUBJECT
kopfmotiv offset by the stretto delay, and the clang is the follower's sustained
leading tone (deg 7) against the leader's downbeat tonic — **no CS note
participates**, so the #0036 CS-solve price is inert by DOMAIN at any weight.

Fix at source. First prototyped a subject-generator delay re-selection screened
with check_piece at canonical pair-gate registers — **reverted**: those registers
differ from the real entry registers, so a "clean" delay clanged at render (seed
42 regressed 3→4 warnings). Moved the selection to the authority that has the
REAL registers: `entry_planner._best_candidate_for_treatment` already ranks
candidates by the faults their realised entry ADDS (#0008). Added the stretto
delay as a search dimension (`_stretto_delay_candidates`): canonical
kopfmotiv-length delay first, then nearest beat-aligned delays that keep a real
stretto (follower overlaps ≥ STRETTO_MIN_OVERLAP_FRACTION=1/2 of the subject
span). The grid picks the delay with fewest realised added faults — canonical
always in the set and first, so it is strictly non-regressing and byte-identical
where the canonical is already best.

Verified: repro stretto clangs 23.1/26.1 GONE (delay 3/4→1/2, 4→2 warns;
remaining 9.3/11.1 are #0051/#0052). v1_freude_c seed 42: 5→3 warns (3/4→1/2).
full seeds 7/13/100/200 improved; 1/42 byte-identical. No new errors;
deterministic. Full suite 565 passing (new `CheckStrettoDelayCandidates`,
rejects hollow delays). Subjects that admit no clean real stretto keep the
canonical delay + D012 warning (a real stretto with a mild warning beats a
hollow one). Manifest slider desc corrected (CS-only; cannot reach the stretto
pair). #0036 stays implemented (out of domain here, not wrong). Disposition →
implemented.

**Bob**: bars 23–26 of the audition no longer catch — where the second entry's
leading tone used to grind against the first voice's downbeat, the entries now
sit a half-bar apart and the leading tone clears before the strong beat; the
imitation still bites (a half-note overlap, a real stretto, not a limp echo).
On the seed-42 invention the same tightening removes two sour downbeats.
**Chaz**: the clang was a subject-vs-subject vertical at the kopfmotiv-length
delay; no CS variable touches it, so the #0036 CS objective term was provably
inert (zero cost vars, prefix_len 0). Prevention moved to the entry planner's
realised-fault grid, now ranging over delay as well as register; the minimiser
selects the delay whose actual rendered entry adds the fewest faults, falling
back to the canonical when none is cleaner.

## 2026-06-19 — #0042 implemented (episode free tail: tiled sub-beat grid + figure-gap tiling)

Took #0042 (episode directed free tail rhythmically dead — bare crotchets,
`invention_C_42` bars 12–14). The finding's stated fix (tile figure TARGETS
over the long gap) was **necessary but not sufficient**: figure targets only
shape pitch at existing grid positions, they do not subdivide rhythm. Compared
durations and found the real layer — the alive bars 7–10 are a diminished grid
(semiquavers/quavers), the dead bars 12–13 are uniform crotchets. Root cause:
the free tail hardcoded the `"original"` transform AND `_extend_grid` pads the
multi-bar remainder with beat-aligned crotchets, so the sub-beat surface only
covered the first ~3/4 of the span.

Two coupled at-source fixes:
1. **figure_select.py** — factored the per-gap fill into `_fill_gap`; added
   `_tile_gap` (split an over-long gap into ~5-position segments bounded on
   chord tones, emitted as SOFT figure targets — not hard knots, so the solve
   stays as feasible as the two-endpoint version; the dead-end the finding
   already ruled out). Falsifiable floor below `FIGURE_TILE_MIN_GAP`.
2. **episode_renderer.py §13** — the tail inherits the last repetition's
   diminish-class transform and `_tiled_tail_grid` tiles that sub-beat pattern
   across the whole `[tail_onset, episode_end)` span (no crotchet padding); the
   tail-figure cadence window moved 0.8–1.0 → 0.0–1.0 (the directed tail is a
   passing transition, not a cadential close).

Constants in common/constants.py. **Verified**: bars 12–13 now a
quaver/semiquaver neighbour/passing surface in both voices, 0 errors,
byte-identical re-run; 5-seed batch feasible, no new errors (seed-100 bar-9.2
parallel-fifths is pre-existing). Full suite 560 passing (5 new fixtures:
`CheckLongGapTiling`, `CheckTiledTailGrid`). Disposition → implemented.

**Bob**: the dead bars now move — the upper voice circles C with neighbour
quavers while the lower voice walks in quavers and the odd held crotchet, the
hands trading sub-beat motion instead of trudging in lock-step. It breathes
where it was inert; low-confidence caveat that the upper voice circles C rather
heavily (B–C–D neighbour idling) — purposeful winding-down vs mild aimlessness
is a judgement for the ear, but it is unmistakably no longer a skeleton.
**Chaz**: the tail grid derives from the last rep's `diminish_two` transform
tiled by `_tiled_tail_grid` (replacing `_extend_grid` crotchet padding); the
#0057 joint pair solve free-fills the dense positions under its existing
voice-leading cost (passing/neighbour motion), and the figure tiler shapes the
gap where the segment (interval,length) has vocabulary. No fault introduced in
the tail; the run's 5 warnings sit at bars 4/8/22/23/29, none in 11–13.

## 2026-06-19 — #0058 investigated, re-scoped (NOT a merged-grid phantom; a pinned last-rep→free-tail seam)

Took #0058 (joint solve misses a parallel across a rest, seed 200 error
`10.4 parallel_perfect 75/8->39/4: 79/67->76/64`). Implemented the finding's
stated fix -- a rest-aware merged grid: precomputed per-voice sounding masks,
tracked the last common-sounding vertical `(pcl, pcf)` in the `PairState`, and
gated the perfect-consonance guards (HC3/HC6/direct) and the cross-rep
`PairBoundary` veto on it (byte-identical for rest-free pieces; falsifiable
unit fixture). It did NOT clear the repro.

Instrumentation showed why: the two paralleling notes are in **two different
solves**. `79`@9.375 is the last note of the last normal repetition; `76`@9.75
is the **free tail's pinned opening seed**. Voice 0 rests across the seam. No
single merged grid spans 9.375 and 9.75, and the last-rep→free-tail seam has
**no boundary veto** (the `PairBoundary` cross-rep veto is only for non-last
reps; a last rep with a free tail gets `boundary=None`). So it is a
**continuity-pinned seam parallel** -- the #0054/#0060 structural class, not
the merged-grid phantom-sustain the finding described.

**Reverted** the rest-aware code (corpus-inert on the swept seeds -- it changed
no output -- so unjustified hot-loop complexity per "a validator that has never
failed proves nothing"). **Re-scoped #0058** with the corrected root cause and
a revised direction: a last-rep→free-tail seam veto that re-pitches the
resolvable side (the last rep's soft last knot / a deterministic tail-seed
re-pitch), prevention at source. Left `open`. No code committed; finding +
log + repro-offset typo (`29/4`→`39/4`) updated.

## 2026-06-19 — #0060 implemented (prevent the crossed rep seed at source; no hard veto)

A repetition could open with the upper-ROLE voice below the lower-ROLE
voice: the transposed skeleton's per-rep opening, with the fixed
`opening_octave`, can invert the hands, and the seed is the hard continuity
anchor the joint solve cannot move, so the follower sustains the crossing
(persistent, L004). `_uncrossed_opening_knots` (`episode_renderer.py`) now
shifts the whole follower knot set by the minimal whole octave(s) so its
realised opening sits on the correct side of the leader's, in the main
repetition path before the joint solve. The seed never opens crossed; the
#0059-corrected soft crossing cost handles the interior.

Deliberately did NOT add the realised-vertical hard crossing veto the
finding's Direction step 2 contemplated: the finding's own Asymmetry
section shows a per-position veto over-fires on L004-legal momentary
crossings, and concludes the persistent class must be prevented at the
opening register, not vetoed at realisation. So step 1 (prevention) is the
canonical fix; the hard veto is unnecessary and harmful.

Seed 42: both episode persistent crossings (bars 7-13, incl. the rep-2
seam) gone, hands cleanly separated (RH octave 4, LH octave 3); warnings
5 -> 3, errors 0. Corpus: persistent crossings fell on seeds 200/3331/42;
residue is the exposition and dominant-pedal paths (out of scope). No new
errors (seed 200's error is byte-identical to baseline -- the #0058
parallel-across-a-rest). Fixtures in `CheckUncrossedOpeningKnots`. Full
suite 555 green; `validate.py` OK.

## 2026-06-19 — #0059 implemented (joint-solve register costs in the realised base_pos+pl frame)

`solve_episode_pair`'s pairwise spacing and crossing costs compared the
leader pl against the follower pl directly, but a pl is an offset from each
voice's OWN `base_pos` and the two anchors differ -- so equal pls did not
mean equal register and the comparison was off by exactly
`reg_off = follower.base_pos - leader.base_pos`. Where the two voices
opened in the same octave/degree (`reg_off = 0`) the comparison was
accidentally right, which is why the bug was latent.

Threaded a required `base_pos` into `PairVoiceInput` (the same anchor
`_degrees_to_notes` uses) and folded `reg_off` into the follower's pl at
every register-distance site in the joint solve: the hard HC2 spacing
ceiling, `spacing_cost`, and `voice_crossing_cost`. Pitch-class checks
(parallels, dissonance via `_pl_to_degree`) were already frame-correct and
left untouched. Both renderer call sites (main rep, free tail) now pass
each voice's realised anchor.

Falsifiable fixtures in `CheckSolveEpisodePair`:
`check_register_costs_use_realised_frame` (pinned pair; total-cost delta
between `reg_off=5` and `reg_off=0` must equal the realised-frame
spacing+crossing delta, −78.0 -- collapses to 0 if the offset is dropped)
and `check_equal_anchors_are_register_invariant` (same-octave companion,
byte-identical when both anchors shift together). Full suite 551 green;
`validate.py` OK. Seed-42 surface: 0 errors / 5 warnings unchanged, mean
interval 3.52 → 3.32 (slightly smoother). Unblocks #0060.

## 2026-06-19 16:48 #0044 closed (resolved by #0054/#0057); split out #0059 + #0060 (hard-crossing-constraint blockers)

Took finding #0044 (episode free tail: upper voice plunges to C3 below the
bass for a full bar at the bar-12 seam -- detected, not prevented). It was
unblocked from #0054 with an instruction to re-confirm the repro and decide
whether voice crossing should become a hard realised-vertical constraint.

**Re-confirmed the repro: it no longer reproduces.** Lab compose
`full / Full / C`, seed 3331, `subject_max_span_diatonic: 10` -- the piece is
crossing-clean (no `voice_crossing` fault in `result.json`, no crossing
warning in the trace). At offsets 11.75-12.75 voice 0 now sounds E4/A4/G4/C4,
above voice 1 throughout, where it previously plunged to C3. The joint pair
solve (#0057) plus soft follower knots (#0054) restructured the free tail and
gave the solve the freedom to route the upper voice above the bass; the C3
pinned knot (this finding's lever) is now a soft knot the solve moves. No code
change was needed to close the repro -- marked #0044 `implemented` with a
`## Resolution`.

**Investigated the architectural question** (R014 ranks voice crossing
priority 2, "never relaxed", ABOVE parallel perfects, which are hard-vetoed;
crossing is only a soft cost -- an inversion of R014). Prototyped the obvious
fix: a hard crossing veto on the merged-grid vertical, mirroring the HC3
parallel veto, so the #0054 soft-knot mechanism would re-pitch around it. The
prototype surfaced two blockers and was REVERTED (it broke composition):

- **#0059** -- the solve's `spacing_cost` / `voice_crossing_cost` compare
  pitch levels across voices WITHOUT the per-voice `base_pos` offset, so they
  measure register in the wrong frame. Seed 42 rep 2: `reg_off=2`, the opening
  vertical realises a third apart yet the solve reads spacing 0 / no crossing.
  Threading `base_pos` into the comparison fixed the frame and moved the
  failure from rep 0 to rep 2 -- exposing the deeper blocker:
- **#0060** -- some repetitions OPEN already crossed at the hard seed knot
  (seed 42 rep 2: upper-role voice opens a third below the lower-role voice,
  the source of a persistent `voice_crossing` warning at offsets 7.75-9.06).
  The seed is the hard continuity pin the solve cannot re-pitch, so a hard
  veto yields infeasibility (`Joint pair solve failed at rep 2 ... pinned
  leader/seed conflict`), not a fix. Parallels never hit this because the
  planner avoids pinned-knot parallels; it does not avoid pinned-knot
  crossings. The crossed opening register must be prevented at the planner
  (#0015/#0008 territory) before crossing can be a hard solve constraint.

Also established the asymmetry that makes crossing un-like parallels: a
parallel is always illegal, but a crossing is illegal only when PERSISTENT
(>= half a bar, per the checker / L004), so a blanket per-position veto
over-fires on legal momentary crossings. The persistent class warrants a hard
guard, but at the opening register where it is decided, not at the realised
vertical where it is too late.

Full suite green (549 passed). Tree carries only finding-doc changes (the
solver/renderer prototype was reverted).

### Bob -> Chaz checkpoint (run-0001, the #0044 repro)

**Bob (perceptual).** The bar-12 into bar-13 turn now reads cleanly: the
right hand holds the upper register across the seam (E4 up to A4, back down
through G4 to C4) while the left hand stays beneath it -- you always know
which hand is which; the knotted, muddy moment where the top voice used to
dive under the bass for a whole bar is gone. Elsewhere the piece still has
four hard knocks on strong beats (around bars 9, 11, 23, 26) where the two
hands grind a tight interval with nothing to soften the landing -- those are
a different complaint, not this one.

**Chaz (architectural).** The `voice_crossing` warning that was the dominant
structural warning at onset 11.75 is absent from both `result.json` faults
and the trace. Root: the free-tail path now runs through
`solve_episode_pair` with soft follower knots (#0054), so the formerly pinned
C3 knot has solver freedom and the merged-grid solve places the leader above
the follower. The four residual faults are `unprepared_dissonance` at 8.5 /
10.0 / 22.0 / 25.0 -- the cadence-scoped R015 strong-beat family
(#0036/#0052 lineage), out of scope for #0044 and untouched by it.

## 2026-06-19 16:10 #0057/#0054/#0052 implemented -- episode joint pair solve; realised-parallel repair machinery deleted

Replaced the two sequential blind per-voice episode solves with a single
**joint pair solve** (`solve_episode_pair`) over the merged grid of both
voices' attack onsets. On that grid every position is a common offset, so the
realised vertical is always `(leader_pl, follower_pl)` and the hard
constraints -- parallel perfects (always) and unprepared strong-beat
dissonance (cadence-scoped, D012) -- are checked on the TRUE realised surface
(D013), preventing the defect at source (D008/D010) instead of repairing it.

A repetition pins every note as a knot, so a parallel baked into the
transposed subject+CS material has no solver freedom. The follower's interior
(and, on a directed free tail, last) knots are made **soft** (a tight window
with a steep pull): the skeleton stays exact except for the minimal step a
hard rule forces -- #0054's planner-side "nearest legal level", realised
through the one solve (A002). The window escalates (2->4->7) so the solve is
always feasible. Cross-rep and section-seam parallels (a per-rep solve's blind
spot) are prevented by a `PairBoundary` the solve's termination vetoes
paralleling into.

**Deleted** (the smell the operator flagged twice): `_rep_parallels`,
`_plain_skeleton_solve`, the cross-repetition look-back, the free-tail
`find_pair_parallels` fallback, the #0008 soft fallback, the independent-leader
fallback, `_voice_natural_notes`, and every "plain skeleton / left to the
checker (#0023)" trace. No repair line survives any swept seed.

**Bob.** Seed 13's two grinding parallel-fifth spots in the episodes (bars 8
and 22) are gone -- the lines now move independently where they used to lock.
Seed 123's run of five free-tail parallels is gone too. The episodes still
sing; nothing went stiff or organum-ish. Harmonic quality nudged UP (seed 13
0.600 -> 0.609). High confidence the episode parallels are gone on the targets;
the remaining blemishes are entry/stretto clangs (a different section) and a
couple of register crossings, both pre-existing.

**Chaz.** The architecture was inverted: the generator solved each voice blind
and a downstream pass detected-and-resuppressed what it produced -- a D008/D010
violation laundered as a D015 deferral. The joint solve makes the checker's
error conditions hard-infeasible on the realised surface, so the repair has
nothing left to do and is removed. The one residue a per-rep solve cannot see
-- the next rep's pinned opening -- is handed in as a boundary constraint, not
patched after. Soft knots are the load-bearing idea: the skeleton's authority
is kept (steep pull) but yields the minimal diatonic step exactly where a hard
rule would otherwise pin a defect, which is #0054's "constrain what gets
pinned" made literal. Falsified by fixtures that return None on a pinned
parallel / cadence dissonance and route around a free one.

Scope honesty: this drains the episode-realisation cluster (#0057 parallels,
#0054 pinned-degree correction, #0052 the bar-11 episode strong-beat
dissonance, now gone). It does NOT touch the SUBJECT/stretto clangs (#0050) or
the entry region -- a different solve -- which stay open. One residual,
#0058: a parallel between a voice's consecutive notes across a rest/gap (where
the merged-grid model assumes a sustain) is still missed; pre-existing,
non-regression.

## 2026-06-19 13:17 #0056 implemented -- exposition entry clangs (double counterpoint + R014 seed relaxation)

Fixed the recurring entry `unprepared_dissonance` (the 06-18 checkpoint's
loud blemish, bars 4-6 in all three seeds). Two compounding causes, both
verified; the 06-18 "knot-pinning" diagnosis below was REFUTED.

1. The CS was single counterpoint (consonant vs the SUBJECT) but the
   exposition plays it against the ANSWER. Now solved as DOUBLE counterpoint
   -- the answer is a second fixed voice in the CS1 solve (`generate.py`),
   its realised contour from `harmony.answer_pitch_levels` (shared with
   `exordium_recipe`).
2. Solver Step 2 seeded the CS degree set by interval to the TONIC (C03);
   the R014 relaxation fired only when that seed emptied ALONE, never when
   it left `{1,3,6}` and per-voice consonance then emptied THAT -- a lower-
   priority chord-membership rule manufacturing a false clang over R015.
   A/B proved 100% of the apparent duds were false. Fix: one shared gate
   `harmony.consonant_cs_degrees` (tonic seed, R014-relaxed to per-voice
   consonance; additive, feasible beats byte-identical), called by BOTH the
   solver Step 2 and a new cheap `countersubject.double_counterpoint_dud_beats`
   pre-screen so the solve and the filter agree by construction.

**Bob.** The downbeat collision when the second voice joins the theme is
gone on all three seeds -- the entries pair up cleanly. The closes still
land; the entry now reads as consonant. High confidence on the entries.

**Chaz.** The clang was never knot-pinning or a missing price; it was the
single/double-CP mismatch plus the R014 seed inversion. Removing the false-
dud wall also dissolved the subject-pool exhaustion at the default pool (no
widening needed). One consequence: removing the wall shifted seed 13's
subject selection, exposing episode parallel fifths (bars 8, 22) -- a
separate realised-surface mechanism, filed #0057.

Results: entry clangs eliminated on Full {42, 3331, 13}; full suite green
(541). #0051 (entry simultaneous-attack) implemented (superseded by #0056);
#0050 (stretto) unblocked, stays open as a separate mechanism; #0057 filed.

