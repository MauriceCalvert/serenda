# Completed

## 2026-06-30 (16:52) — Cadence catalogue P3: the grand 3-bar final (cadenza_grande)

P3 (grande slice) of the cadence catalogue (#0071). Operator chose the grand
3-bar final; the rest of P3 stays deferred. Branch s/cadence-catalogue, ear-gated.

WHAT SHIPPED
- Template-driven span: _bars_for_type removed; span = template.bars, so 1/2/3-bar
  cadences share one path.
- cadenza_grande wired as a THIRD final clausula (finale/piana/grande, variant % N),
  requires_final + requires_major. No new RNG draw (the 3rd candidate only widens
  the existing realisation draw's modulus 2->3).
- Re-authored the grande template (the placeholder failed the final-landing
  property + carried strong-beat dissonances): bass shadows the descent in parallel
  thirds (4-3-2 under 6-5-4), holds the dominant under 3-2, tonic full-bar on the
  resolution downbeat; clean strong beats both metres.
- New 3-bar _cadence_bar_protos branch (PD build | held dominant | tonic, the
  dominant resolving AT the barline); grande no-suspension (_NO_SUSPENSION_TEMPLATES,
  avoids a strong-beat-7th prep); grande descent-seating (_DESCENT_FINAL_TEMPLATES,
  floors the soprano register so the long descent doesn't fold up an octave).
- Form asserts: periodic FINAL may span 2 or 3 (medial stays 2); variation stays 2
  (major-only grande can't reach the all-minor grounds). formal_plan.als + the
  runtime mirror split PAC_IAC_DC_SpanTwo into PAC_SpanTwoOrThree + IAC_DC_SpanTwo.

BOB (perceptual)
- The final has a third face: a grand broad descent -- the whole scale falls
  6-5-4-3-2-1 in parallel tenths with the bass, the dominant gathers under 3-2, and
  the tonic arrives full-bar on a low grounded root. The weightiest of the three
  closes, a true ceremonial full stop. The descent lands smoothly on a mid tonic
  over a deep bass (no octave fold) -- one unbroken gesture.
- minuet seed 2 (3/4) and prelude seeds 9/13 (4/4) ring it out; against minuet 13
  (trill-turn) and 42 (plain descent) the three finals read clearly distinct.
- Minor (chaconne) still closes on the trill-turn -- leading tone voiced, no hollow
  dominant.

CHAZ (architectural)
- Span is template-driven (one path, 1/2/3 bars); grande is data + one grid branch.
  No new RNG; variant%2->%3 remapped some major finals (minuet_42 finale->piana) --
  intentional, goldens regen.
- Three localized grande traits (no-suspension, descent-seating, 3-bar grid). The
  parallel-thirds bass keeps every strong beat consonant in both metres (check_piece).
- Coverage: final-landing checker covers all three finals; a grande clean+landing
  render test; policy test for variant%3 + the minor gate; internal-parallel +
  self-prepared sweeps auto-cover grande. 141 targeted tests green.
- CS/CP-SAT stays out of scope (goldens deleted); only minuet_C_42 regenerated
  in-scope (prelude/chaconne byte-identical under P3).

EVALUATION: composed minuet {13,42,2}, prelude {13,42,9}, chaconne {13,42,3331} to
D:/Downloads/serenda_audition (baseline, melody-core off). 0 errors all. minuet
{13,42,2} = finale/piana/grande (the three-way A/B/C). Awaiting operator audition.

## 2026-06-30 (16:10) — Delete CS/CP-SAT goldens (OOS); main guard now non-CS only

Operator firmed the CS/CP-SAT-OOS ruling: delete the CS/CP-SAT goldens and never
regenerate them (was "leave them red"). CS = imitative (invention/fugue) + the
"full" path, all on the CP-SAT countersubject solver.

Deleted: the 5 CS .note byte-identity goldens (invention_C_42, invention_C_7,
invention_G_42, fugue_2_Cm_7, full_C_7); the whole tests/golden/cs_model_snapshot/
dir (6 .model.txt + .gitattributes); tests/cs_byte_identity_guard_test.py;
tests/cs_solver_model_snapshot_test.py. Dropped invention_C_42 from the main
byte_identity_guard_test.GUARD_INPUTS, so the main guard now pins only the three
non-CS composition models (periodic/variation/figuration). Updated cadence_notes.md
determinism/guard section.

Verified the deletions are safe: the only remaining refs to the deleted artifacts
are comments/usage-examples/live-recompose (cs_contributor_reorder_test docstring,
cs_suspension_two_voice_test live invention solve, reaper_render help example) --
none read a deleted golden file. Main guard green (3 inputs + falsifiability);
lawcheck + validate clean.

## 2026-06-30 (16:04) — Cadence catalogue P2: cross-seed final variety (cadenza_piana)

P2 of the cadence catalogue (finding #0071). Adds a SECOND strength-5 final
clausula so the close varies across seeds, and confirms the interior breadth
from P1. Branch s/cadence-catalogue; ear-gated, NOT merged (operator auditions).

WHAT SHIPPED
- P2.1 cross-seed final variety: new template cadenza_piana (mi-re-do plain
  scalar descent 4-3-2-1) paired with cadenza_finale (do-ti-do trill-turn); both
  requires_final min_strength 5, picked variant % 2. New declarative policy field
  requires_major gates the descent to major (a 2-voice descent has no raised
  leading tone -> hollow aeolian dominant in minor, #0045); realise(...) threads
  is_minor. No new RNG draw (A005 draw count/order preserved).
- P2.2 interior breadth: CONFIRMED the post-taper composta/doppia x IAC/PAC pair
  gives >=2 distinct trill-free interior gestures across seeds; the optional
  soprano-on-5 IAC (cadences.md 4.2b) DEFERRED (needs a no-new-draw mechanism +
  spec field + golden churn; composta/doppia already meets the bar).

BOB (perceptual)
- Interiors breathe: no trill-turn at any interior; the medial is a gentle 4-3
  suspension that changes shape seed to seed (composta's lean 4-2-7-1 vs doppia's
  fuller 4-3-2-7-1 over a doubled dominant) and swaps full close (PAC) for softer
  (IAC on the third). No two of the three minuets punctuate their middle alike.
- The final now has two faces across seeds: the ornate trill-turn (seeds 42/3331)
  and a plainer broad descent (seed 13). Both plant the tonic on the downbeat,
  held a full bar, over a low grounded root -- a real full stop, clearly weightier
  than the interior joints.
- Reservation: the plain-descent final gathers down (F-E-D) then jumps UP to a
  high tonic rather than settling stepwise onto it -- a bright registral lift, not
  a soft landing. Both finals ring the tonic ~2 octaves above the grounded bass;
  whether that brightness suits the close is an ear call (shared-register, both
  finals, beyond P2's second-clausula scope).
- Minor (chaconne) keeps the leading-tone turn at its close -- no hollow modeless
  final; the grounding ends the Am chaconne darker and more rooted.

CHAZ (architectural)
- Second final clausula is a pure data add: one template + one realisation
  candidate; cross-seed selection reuses the existing realisation variant draw
  (variant % 2), no new RNG. Verified: minuet_42 + chaconne_Am .note goldens and
  the CP-SAT model snapshot are byte-identical; only major finals with an odd
  variant moved (prelude all-piana by parity luck; minuet 13->piana, 42/3331->finale).
- Mode gate is a declarative RealisationCandidate.requires_major, enforced in
  realise via threaded is_minor; the cross-validator now also forbids a
  major-gated default. Falsifiable: a fixture policy without requires_major leaks
  the descent into a minor final.
- Coverage: new template auto-swept by the internal-parallel + self-prepared
  checkers; final-landing checker parametrizes both finals; new checker asserts
  cadenza_piana renders clean WITH the auto-suspension in both metres/modes (the
  727ea56 R015 weak-beat-7th trap). 40 cadence + 82 planner/genre tests green;
  lawcheck + validate clean.
- Scope held: span-2, no _bars_for_type / grid / form-math change. CS .note
  goldens left RED per operator ruling (CS/CP-SAT out of scope 2026-06-30);
  in-scope golden (prelude_C_42) regenerated in-commit.

EVALUATION: composed minuet/prelude/chaconne seeds 13/42/3331 to
D:/Downloads/serenda_audition (melody-core gate OFF = baseline). 0 errors all 9.
Awaiting operator audition before any merge.

## 2026-06-30 (15:23) — Cadence catalogue P1: decoration taper + grounded downbeat final

Branch s/cadence-catalogue (off master). Addresses the audited defect
"interior cadences all the same and heavy-handed, finals weak"
(D:/Downloads/serenda_audition, minuet seeds 13/42/3331).

Research: docs/Tier6_Reference/cadences.md (Caplin/Gjerdingen/Riepel/
partimento catalogue + gap analysis). Locked spec: docs/Tier3_Design/
cadence_notes.md (P1/P2/P3). Tier4 specs updated.

P1 (committed d2389d7 + 4/4-finale follow-up):
- Decoration tapers with strength: cadential-trill + hemiola are now
  final-only (min_strength 5); the 4-3 suspension stays at interiors.
- New cadenza_finale template, reachable only at the final slot (a new
  requires_final realisation gate), landing the tonic full-bar on the
  resolution-bar downbeat. Drops the off-beat trillata; removes the
  unrenderable PLAGAL/coda cruft.
- The final bass grounds two octaves below the soprano's close; the
  #0038 spacing lift now applies to interior cadences only.

== Bob (perceptual) ==
Before, every joint wore the same trilled, double-suspended costume and
the piece stopped on a thin off-beat octave at middle C -- the half-close
in the middle hit harder than the end. After: the mid-piece cadence
breathes (a plain 4-3 lean, no trill) and changes dress from seed to seed
(plain authentic, imperfect, doubled); the end now actually lands -- a
sustained tonic on the downbeat over a low, resonant bass, clearly the
strongest arrival in the piece. The weight runs the right way now: light
in the middle, full stop at the close.

== Chaz (architectural) ==
The cure is on the correct side of A005: all variation is the planner's
two seeded draws; the renderer and the new octave branch are RNG-free and
deterministic. The three cadence axes (function / realisation / tells) are
now genuinely orthogonal -- decoration is a strength-graded data table, the
final close is a slot-gated realisation, the grounding is a single pure
branch in _octaves_for. No if-chain growth (the requires_final gate is
declarative data, A001/A003). Every new validator ships a reject fixture
(E007); the self-prepared checker caught a latent unregistered
cadenza_grande. CP-SAT model snapshot byte-identical -- the change did not
leak into the solver. The genre-shared engine means every final changed;
byte-identity goldens regenerated for the intentional change.

Status: NOT merged (ear-gated). Before/after audition rendered to
D:/Downloads/serenda_audition_p1/{before,after} (minuet 13/42/3331 +
chaconne + prelude; identical settings, only the cadence code differs).
Imitative/CP-SAT genres out of scope for audition this pass (goldens
regenerated for guard consistency). runtests.cmd not run (flagged).

## 2026-06-30 (14:09) — Close-out: wire lawcheck hard tier + sync melody design docs

Two loose ends from the melody-core variety cycle (9c51b28), operator-directed.

1. LAWCHECK HARD TIER WIRED (commit 91bfcb0): A009/M008/M006/L018/A001 registered in
   lawcheck_run.py (M006 cross-file via check_paths), gitdate.py the shared
   not-retroactive gate, reject+pass fixtures in lawcheck_test.py (18/18 pass), suite
   self-clean, pre-commit hook installed (lints staged .py + validate.py). Lenient tier
   (L020/L002/M007) + L025/D008/A005-RNG still designed-not-built.

2. DOC DRIFT FIXED: the Tier3 melody_*.md design docs now match the landed code --
   born-in-compass single-exit assert (the _into_compass fold is gone), the planner
   global register trajectory (return-to-norm removed), the 5 seed-drawn knobs
   (contour/register/harmony/density/cadence) each with their falsifiable test, the
   binary key shift (development half in V), head pervasion + reach budget, and
   melody_checker_design.md's hard-tier build status. Verified against source; surgical
   edits. (An off-task cadences.md an agent spawned was discarded, not committed.)

No code changed in step 2 -> byte-identity/tests unaffected. runtests.cmd passed (operator).

## 2026-06-30 (13:51) — Melody core: seed-driven architecture (5 variety knobs + key shift), born-in-compass

Operator-approved by ear. The melody core's per-piece architecture is now genuinely
seed-driven, each axis making a real perceptual difference, and the line is born in
compass at source (no post-hoc fold).

BORN-IN-COMPASS (operator law): Instrument.in_range + common/range_guard.assert_in_range
single-exit guard on render_melody_core; the illegal _into_compass octave-fold is gone.
The line is seated in register by construction.

RETURN-TO-NORM REMOVED: build_frame no longer argmins each bar's base to a fixed G4
target. The PLANNER lays down per-bar register targets up front (plan_register_trajectory
-> GaitVariant.register_targets/bass_targets) tracing the piece's GLOBAL contour; the
executor seats each bar's chord root at its planned target.

FIVE SEED-DRAWN KNOBS, each with a falsifiable check (18/18 melody_core tests):
- contour  (GAIT_CONTOURS arch/rising/falling/valley)        check_contour_varies
- register (GAIT_REGISTER_OFFSETS shift the trajectory centre) check_register_varies
- harmony  (the 5 GAIT_PROGRESSION_CYCLES)                    check_harmony_varies
- density  (GaitVariant.density over GAIT_MELODY_CORE_COUNT_RANGE, sparse<->busy) check_density_varies
- cadence  (seeded medial type/tells per slot)               check_cadence_varies

BINARY KEY SHIFT: plan_spine (gated) gives the melody core the full I->V || V->I motion --
the development half OPENS in the dominant and returns to the tonic before the final, so
the 2nd half is genuinely in V (sounds F#) for every seed.

HEAD reach budget (_HEAD_REACH_CAP) excludes octave-lurch heads. The earlier head-
pervasion (head sequenced every bar) stands.

VERIFY: 18/18 melody_core tests; 0 hard faults on the 3 auditions; OFF corpus
BYTE-IDENTICAL (all melody-core paths gated by PERIODIC_USE_MELODY_CORE; the wider
density range/contour/key-journey are core-only); lawcheck clean; M008 holds.
TESTS NEED A FULL RUN (runtests.cmd). DOC DRIFT: the Tier3 melody_*.md design docs
still describe the pre-cycle per-bar register / dev-transpose -- a follow-up to update.
Auditions in D:/Downloads/serenda_audition; master NOT advanced (ear-gated work now
approved, but integration is the operator's call).

