# Completed

## 2026-06-12 (14:00) V1.5 N8: S1 verdict landed (0.5), batch output/v1_5 — new error class found (#0023)

Operator's S1 audition verdict ruled gesture_pool_bias = 0.5 (the
0.25-0.75 "nice" plateau's midpoint; 1.0 was original-but-wide, 0
pitch-circling). Landed in sg_tunables.yaml; suite 439 green.

Batch output/v1_5 (5 seeds, deterministic — seed-2026 re-cut
hash-equal): the smoothest yet (C_13 0.604/3.35 mean iv; Am_2026's
stepwise share up a tenth in both hands), one gesture-born subject
(C_7 triadic_leap_fill), Am_99 byte-identical (its selection
unaffected by the bias). BUT 6 criterion-2 errors in a class the
zero-error N6 batch never exercised: D013 parallels INSIDE episode
bodies (3 on Am_2026, incl. parallel UNISONS 53/53 -> 55/55 — the
texture collapsing to one voice). The seam contract held (zero seam
errors; vetoes fired and traced). Filed as #0023 (high, open) with
the suspected mechanism: the soft leader-aware fallback prices
parallels instead of blocking them, and free positions admit
distance-zero unisons knots exclude. Bob->Chaz checkpoint appended
(workflow/bob_chaz_v1_batch.md). v1.5's zero-error acceptance is NOT
met pending #0023 — the fix is the next milestone; the sixth
listening proceeds with the dashboard visible.

## 2026-06-12 (13:15) Lab: candidate cards persist + delete; gesture knob takes fractions

Operator-reported during the S1 audition setup:
- Generating new subject candidates WIPED the pane (state.candidates
  reset per run), killing knob A/B comparison. Cards now accumulate;
  each snapshots the brief + overrides that generated it, and save /
  compose-piece use the SNAPSHOT (not the current toolbar), so
  provenance stays honest after knob changes. Per-card "delete"
  (pane only) and a "delete all" header control added.
- gesture_pool_bias 0.5 died with "Integer knob cannot take
  fractional value": the lab coerces overrides to the YAML default's
  type and the default was written 0 (int). Fixed at source: the
  default is 0.0 (regression check in lab_core_test asserts the float
  type, the 0.5 override path, and the curated step <= 0.05).

Byte-identity unaffected (seed 42 .note hash-equal to output/n6_check
after the 0.0 change); 24 lab+gesture checks green; index.html script
block node --check clean.

## 2026-06-12 (12:30) V1.5 N7: Phase S S1 head gestures wired-but-zeroed - AWAITING AUDITION

The dormant head_gestures.yaml vocabulary (23 curated openings,
shape+rhythm coupled) now seeds the kopfmotiv search
(subject_generator/gestures.py): metre- and zone-filtered gestures
instantiate into (interval-tuple, rhythm) candidates that run the
IDENTICAL v8 gate path; survivors carry their gesture name through
KopfmotivCandidate -> ContinuationCandidate ->
GeneratedSubjectPair.gesture into the driver trace (D003), the
subjects-tab candidate card (badge), and the sweep report.
gesture_pool_bias (sg_tunables, default 0, lab-curated 0-1) is both
the score bonus (secures the per-rhythm pool slot) and the positional
promotion fraction in the shuffled pool - the as-built delta from the
design doc, recorded there: a score bonus alone cannot bias selection
through the rng-shuffled pool. At 0 the gesture path is not even
instantiated: .note/.mid byte-identity verified on seeds 42/2026.

Sweep (tools/gesture_sweep.py -> workflow/gesture_sweep.md): at bias
<= 0.25 gestures enter pools but never win selection; 0.5 selects
triadic_leap_fill on seed 7; 1.0 selects gesture-born openings on 4/5
seeds (triadic_leap_fill x2, triadic_wide_4 x2; Klage 2026 stays v8).
Gate attrition is as predicted: holds die at the no-repeat gate,
all-step gestures at the characteristic-leap gate - in 4/4 only the
leap-bearing triadic/dance gestures can be heard at S1. Note: any
non-zero bias changes ALL seeds' output (pool composition + rng
draws), gesture selected or not - visible in the sweep's km columns.

Suite 438 green; validate clean. STOPPED at the audition gate (OD-2
protocol): the operator auditions gesture-born subjects in the lab's
subjects tab (gesture_pool_bias knob curated; badges name the
gesture) and rules the default in chat. NO default move made. N8
(verdict landing + batch output/v1_5 + sixth listening) follows the
verdict; S2/S3 only if S1 survives the ear.

## 2026-06-12 (11:00) V1.5 N6: seam contract at all seams (#0008 closed) - FIRST ZERO-ERROR BATCH

The contract exploits the architecture's own asymmetry: every
non-episode section is a deterministic stamp, so the driver renders
all stamps first, then episodes in time order, threading each episode
the previous music's closing vertical and the next stamp's opening
vertical (render-ahead). Episodes refuse seam-parallel pitch choices
at their boundaries: start side in the #0017 follower re-derivation
(StartSeam), end side at the free-tail target snap, the leader tail
knot over a fixed pedal (the Am_2026 8.1 class), and the last
follower knot (_seam_safe_final_pl, chord-tier escapes - octave
moves cannot escape an interval-class veto). The #0009 entry gate
now renders adjoining stamps ahead and judges candidates by the
faults they ADD (count-aware baseline subtraction) - the C_13 18.4
cadence->entry class the isolated gate could not see. D013's pair
predicate is now one function (is_parallel_perfect_pair) shared by
checker and vetoes (L017). All vetoes traced; unresolved seams left
to the checker (D015).

Batch output/n6_check: ZERO errors on all five seeds (was 7), three
end-side vetoes fired (traced), smoothness 0.32-0.53 unchanged,
seed-2026 recompose hash-equal. Suite 431 green; specs amended
(episode_renderer_v2, entry_planner); v1_5_plan item 5's wrong error
map corrected in place. Remaining toward N8 acceptance: criterion-5
listening; N7 (Phase S S1) next.

## 2026-06-12 (10:00) Finding #0022: cadenza_trillata carried parallel fifths by construction

N6's first step was verifying the live error map against the
artifacts, and the design notes' headline claim did not survive it:
the five recurring "X->cadence seam" errors (72/41 -> 74/43 and
57/38 -> 59/40 at penultimate-bar beats 2.5->3) are INSIDE the
trillata stamp, not at the seam. Template sixteenths 4-5 put soprano
degree 1 over bass 4 then 2 over 5 - fifth-class verticals, both
voices up, octave-invariant. No seam contract can fix data.

Fixed at source (#0022, implemented): the trillata bass drops its
walking fourth sixteenth and holds the dominant ([1,7,5,4,5,5,1] ->
[1,7,5,5,5,1], the historical static-dominant shape); the soprano's
degree-1 sixteenth becomes a stepwise passing fourth over the held 5.
Validator added: every template x metre x mode x suspension renders
parallel-free; falsifiability proven against the old bass. Suite 423
green. The two REAL seam errors (Am_2026 8.1 episode->cadence,
C_13 18.4 cadence->entry) remain N6 proper's targets.

## 2026-06-12 (09:15) V1.5 N5 + N6 scoping: tritone knots barred; seam-contract design banked

N5 committed: _decouple_locked_knots candidates may no longer form
the mode's tritone pair with the leader (the fifth listening's C_7
15-16 "weird intervals" class; fixture added; batch byte-stable —
the guard is preventive). Suite 420 green.

N6 scoped against the live error map (7 errors batch-wide, all
parallels): 5 are X->cadence seams with one recurring shape (the
pre-cadential section ends fifth-class and the deterministic stamp
opens a step higher on the same class); design notes — including
why staggering and octave shifts CANNOT work and where the veto
choice points are — are in v1_5_plan.md item 5. N6 implementation,
N7 (Phase S S1 gestures) and N8 (batch + audition) remain.

## 2026-06-12 (08:30) V1.5 N4 (OD-B): cadence budget lowered + the long-episode repairs it forced

CADENCE_BUDGET_BARS_PER 10 -> 14: 2 interior closes for the 30-33
bar range (was 3); lowest-tension arrivals demote to passing
modulations. The longer demoted spans exposed three latent defects,
all fixed at source:
- sequential drift was unbounded (|trans| * (n_reps-1)); a 9-rep
  episode dove a fifth below the instrument. EPISODE_DRIFT_CAP_
  DIATONIC = 4 caps the reps; remaining bars go to the directed
  free tail (target_pitch_level), which recenters on the last
  statement's frame.
- the free-tail path was dead code: its _compute_pl_range calls
  predated M3's instrument_range parameter (TypeError), and the
  tail follower hard-solve ABORTED on failure (D015) — both fixed
  (param threaded; soft leader-aware fallback added).
- a gap straddling a key change rendered one diatonic frame against
  the other key's slots (8 unwarranted_chromatic on Am_2026):
  split_gaps_at_journeys cuts every gap at interior journey
  arrivals, one frame/register/drift-budget per sub-episode — which
  is what a passing modulation is.
Batch: errors 7 (1/1/1/2/2, best yet), 3 closes per piece, registers
inside the tessitura band, smoothness up again (C seeds 0.47-0.54).
Fixtures in tests/episode_planner_form_test.py. Suite 419 green.

## 2026-06-12 (07:30) V1.5 N3: tessitura_low 41 (OD-C) — the bass floor

harpsichord.yaml left_hand gains tessitura_low: 41 (F2);
Instrument.planning_low(); consumers mirror M3: arc apexes computed
on the planning band, register_target + episode registers clamp at
the floor, and pl_anchored_octaves gains a keyboard-wide floor so
the breach sum compresses wide lines instead of letting them dive.
Voice-1 minima across the batch: 30/35/36/38/40 -> 38/38/41/38/41
with 0-4 notes below F2 per piece (visits, not camping). Errors
8 total (seed 42 improved to 1); fixtures in tessitura_test.py;
suite 414 green.

## 2026-06-12 (06:45) V1.5 N2 (#0021 implemented): CS prefix pls linked to their degrees

Root cause was in the CS CP-SAT model, not the exordium: the span
table skipped the degree<->pl linkage for prefix-internal
transitions (transformed CS kopfmotiv), leaving those pls free for
the objective to park on fake scalar shapes — mod-7-lucky on most
seeds, plainly inconsistent on the repro (degrees [1,4,7,5], pls
[0,-1,-2,-3]). Fixed with a dedicated bidirectional pl linkage to
the known degree pair, leap cap waived. Repro composes; 4/5 batch
seeds byte-identical to the approved v1_4; Am_2026 legitimately
changed (its CS prefix was silently corrupt; warnings 19 -> 5).
Phase S prerequisite cleared. Suite 411 green.

## 2026-06-12 (06:00) V1.5 N1 (#0020 implemented): deterministic CP-SAT budget, zero flips

v1_5 fully ratified (OD-A route c staged, OD-B lower budget, OD-C
tessitura_low 41, OD-D deterministic budget, OD-E all seams; Phase S
design in docs/Tier3_Design/subject_gestures.md). N1 executed:
max_deterministic_time replaces the wall-clock CP-SAT limit, 1:1
unit mapping, no backstop. All five seeds byte-identical to the
approved output/v1_4; two concurrent seed-13 composes under full
pytest CPU load both hash-equal (the wall-clock limit demonstrably
flipped that seed). Criterion 1 now holds across machine states.
Suite 411 green.

## 2026-06-12 (05:00) FIFTH LISTENING: v1_4 preferred on all five seeds

Operator A/B verdict (v1_3 vs v1_4): Am_99, Am_2026, C_13, C_42
better; C_7 slightly better. Criterion 5 passed relative to v1_3.
Recorded in workflow/bob_chaz_v1_batch.md; the v1.5 agenda stands
(subject quality headline + the interim notes).

## 2026-06-12 (04:30) V1.4 M8: weights landed (OD-2 = S40/L10), M5b figure draw + Rule of Three, batch output/v1_4

Operator rulings in chat: OD-2 audition verdict "all equally bland"
-> S=40/L=10 landed on the census tiebreak (subject_step_weight 40,
stepwise_bonus 40, leap_bonus 10 in sg_tunables.yaml — the ruling-3
calibration move); figuration fixes folded in; v1_5 skeleton next.

M5b (the Andante figuration lessons): figure selection now DRAWS
from the best tier weighted by the table's historical frequencies
via a stable gap hash (no RNG, A005) instead of argmax — "style is
the distribution of figures, not their legality" — and the Rule of
Three blocks a third consecutive statement of one figure
(repeatable attribute honoured; forced repeat only when the pool is
a blocked singleton). Per-voice history threads through the
renderer; spec section 12 amended.

Batch output/v1_4 (same five seeds): smooth up on every piece
(batch 0.40 -> 0.46), mean interval down on all five, 118 figure
selections across 15 distinct figures, 8 errors all in ONE class
(cadence-seam parallels, #0008 class 5), deterministic re-cut
hash-equal. Bob->Chaz close-out + the operator's interim notes
(cadence airtime, bass floor, C_7 15-16 tritone vertical, Am_2026
16-17 praise) recorded in workflow/bob_chaz_v1_batch.md. Suite 411
green. AWAITING FIFTH LISTENING.

## 2026-06-12 (03:15) LAB (inherited): OD-2 knobs reachable, widget knobs sorted; audition batches rendered

The lab session ended and handed the lab over. Changes:
- manifest.yaml: `subject_step_weight` curated (0-80 step 5 with the
  OD-2 guidance; auto-scan had guessed 0-10 from its 0 default);
  `stepwise_bonus` help now states it was disconnected before v1.4.
- lab_core.build_manifest sorts every widget's knobs alphabetically
  by label (curated and show-all sections each come out sorted).
- tests/lab_core_test.py: +2 checks (leap-diet knobs curated with
  audition ranges; label-sort invariant). 16 lab checks green.
  OPERATOR: restart server.cmd to pick all of this up.
- OD-2 audition batches rendered to output/od2_audition/
  {v8_reference,S40_L10,S40_L5,S60_L20}/ (5 .mid each) — listen
  there OR twiddle in the lab; same knobs either way.
- Filed #0021 (medium): S=60/L=20 + Klage seed 2026 crashes on an
  L025 degree/pl mismatch in the exordium path — pre-existing
  bookkeeping bug exposed by steppier subjects; blocks weight
  landings near S=60 in minor until diagnosed. The recommended
  S=40/L=10 renders all five seeds.

## 2026-06-12 (02:30) V1.4 M7: treatments.yaml wired (OD-6)

common/treatment_table.py loads data/treatments/treatments.yaml with
_default inheritance and defensive asserts; entry_renderer's
FRAGMENT_NOTES / FRAGMENT_FOLLOWER_DELAY literals now come from the
fragmentation entry, and episode_renderer's pedal realisation reads
pedal_type from pedal_dominant (a tonic pedal becomes a data change).
Same values -> byte-identical outputs (hash-verified on 3 seeds).
POC-era entries the pipeline never reaches stay data-complete.
index.md headline gap 2 closed. Suite 406 green.

## 2026-06-12 (02:00) V1.4 M5+M6: figuration vocabulary wired (Phase F, OD-1 both voices + route A)

The entire data/figuration directory has consumers for the first
time. src/episode/figure_select.py selects a diminution figure per
episode knot gap (exact-length fit; filters: minor_safe vs frame
mode, requires_leading_tone vs the grid slot's declared raises,
cadential_safe vs the solver's cadence zone; ranking: smooth figures
first, density matched to the rep's transform class — the tension
coupling — then bass duration match, table weight, name) and the
solver gains a figure-target track (figure_target_cost in
solver_config.yaml) that replaces the generic contour pull where a
figure is active; all counterpoint costs unchanged (route A: a
figure guides, counterpoint rules). The bass voice draws from
bass_diminutions.yaml first (M6); selected figure names traced
(D003). ~114 figure selections per 5-seed batch; errors stable at 6;
census moves are modest and bounded by grid freedom (most knot gaps
are short) — the subject-weight move (OD-2) remains the heavy
lever, as the sweep predicted. Arrival-anchored short figures were
tried and REJECTED (mid-gap return to the departure pitch
manufactures a leap). Spec amended (episode_solver.md section 12);
index.md figuration entries flipped to LIVE. Suite 401 green.

## 2026-06-12 (01:00) V1.4 M3: #0018 tessitura ceiling (OD-4 = C6)

harpsichord.yaml right_hand tessitura_high: 84; Instrument.
planning_high(); consumers: arc apexes + register_target clamp,
episode _compute_register, exordium ceiling now loaded from the
instrument file (L017) with superlinear excess pricing (the #0008
class 1 G6 escape now costs more than the collision it dodged),
and pl_anchored_octaves ranks a keyboard-wide tessitura cap above
all other anchor criteria. C_13 max 91 -> 84, C_7 max 89 -> 81,
batch errors 8 -> 6 (both exordium squeaks retired; residuals are
cadence-seam parallels). Hard range untouched. Fixtures in
tests/tessitura_test.py; suite 395 green. #0018 implemented.

## 2026-06-12 (00:15) V1.4 M2+M4: leap-diet machinery, R014 guard, sweep shortlist, dotted snap

M2 (two commits): wire-but-zeroed step machinery — subject objective
gains a stepwise term scaled by the affect's step_bias
(subject_step_weight, default 0), the CS's dead stepwise_bonus knob
is actually wired (value 25 never sounded; now 0 = identical output);
byte-identity verified by hash on 4/5 seeds, with seed 13 exposing
#0020 (CP-SAT wall-clock time limit makes borderline solves
load-dependent — same code, two hashes; filed high). #0001
implemented: relaxation_order.yaml (ex-LEGACY) is loaded and
asserted against laws.md R014 at sg_constants import, with rejection
fixtures. Per-voice stepwise census added to the scorer and the
compose dashboard (stepw0/stepw1). The OD-2 sweep (12 vectors x 5
seeds, tools/leap_sweep.py, SERENDA_SG_TUNABLES override) is in
workflow/leap_diet_sweep.md: baseline subjects 0.33 stepwise;
shortlist S=40/L=10 (recommended: every seed >= 0.50, mean 0.56),
S=40/L=5, S=60/L=20. CS census does NOT follow the step push — the
accompaniment's diet must come from Phase F figuration. AWAITING
the operator's lab audition; no weight moved.

M4 (#0019 implemented): the tresillo's real cause was
_subdivide_equal halving a DOTTED base (3/8 -> 3/16+3/16), not the
extender stretch the finding guessed (it is also fixed): equal n=2
of a dotted value now yields long-short (1/4+1/8), dotted shorts
carry a dotted_short_mask, and _extend_grid appends a filler rather
than stretch a marked snap. Seed 13 bar 8: 1/4+1/8+1/8. Suite 388
green.

