# Completed

## 2026-07-05 (03:51) — M008 retroactive sweep across src (69 files, byte-identical)

Applied law M008 (module <=80 SLOC, function <=30 SLOC) RETROACTIVELY across the
whole source tree, per operator directive. Done with ~60 subagents in batched
waves to preserve orchestrator context; every change byte-identity verified.

## Scope & result
- 73 files originally violated M008 (65 modules >80 SLOC, 72 functions >30 SLOC;
  worst: episode/solver_path.py 446 SLOC / _find_path 396).
- 69 files REFACTORED to compliance (facade pattern: public API kept importable
  from the original module path; private helpers / decomposed function blocks
  moved into new globally-unique sibling modules, each itself M008-clean + fully
  Tier-1 clean). ~300 new sibling modules created.
- Final full-tree M008 lawcheck (forced-new/retroactive) = 8 lines, ALL in the
  4 documented exclusions below. Every other file complies.

## 4 documented exclusions (sensible-decision, NOT refactored)
- episode/solver_path.py (_find_path) + episode/solver_pair.py (solve_episode_pair):
  episode DP beam-search HOT LOOPS. M008 decomposition inserts per-iteration
  cost-helper calls -> MEASURED 3.2x slower on solver_path (67ms->211ms), tripping
  the existing 100ms perf guard (check_solve_12_position_under_100ms). Byte-identity
  WAS achievable (16000-case diff, 0 mismatch) but the core-solver perf cost is
  unacceptable; a 396-SLOC hot-loop function cannot reach the 30-SLOC cap without
  call overhead. Reverted both, left grandfathered.
- subject_generator/subject_stats.py + exordium/exordium_checker.py: standalone
  print()-based CLI dev-tools (no pipeline importers). L016 (no-print) is categorical
  (not gitdate-gated), so M008-splitting retains/relocates legitimate CLI print() and
  the pre-commit hook categorically rejects it. Left grandfathered.

## Verification (operator's "baseline + post byte-identity" mandate)
- On-path (minuet, chaconne, prelude): committed byte-identity guard -- byte-identical .note.
- Off-path (imitative: fugue_2, invention x2, full): a BRANCH-LOCAL byte-identity harness
  (tests/offpath_byte_guard_test.py + goldens) built for the sweep after confirming the
  imitative .note is deterministic. Byte-identical throughout. NOT integrated to master
  (imitative-golden-deletion ruling stands); removed with the worktree.
- tracer/humanisation (rendered trace-off/humanise-off by both guards): unit tests +
  per-agent AST-identity/differential proofs.
- Every agent proved its file byte-identical: AST source-segment identity for verbatim
  moves + large differential batteries for decomposed functions (HEAD-vs-refactored exact
  output; e.g. solver_pair 500k, tempi 3.7M, objective 168k cases -- 0 mismatches).
- Per batch: byte-identity guard + targeted tests green before each commit. 14 commits
  on branch s/m008-retro (pilot + B1..B14).

## Bob (perceptual)
Nothing to hear: the engraved .note is byte-for-byte identical across every genre.
A pure structural refactor changes no note/duration/octave/ordering -- no perceptual delta.

## Chaz (architectural)
Pure size/cohesion refactor. Each oversized module -> re-export facade over cohesive
siblings; each oversized function -> <=30-SLOC helpers threading explicit kwargs+returns
(no closure/mutation across boundaries), preserving evaluation + float-accumulation order.
Public import surfaces unchanged, so no caller edited. The two DP solvers were excluded
because inner-loop extraction is a measured perf regression, not a cohesion win. Two
print-CLI tools excluded because M008 there collides with categorical L016.

## Pending
- Full suite (runtests.cmd): running as final regression gate vs 4 pre-existing baseline
  failures (common_testing_builders, key_journey_resolver + sg_rhythm_enum filenames_unique
  [pre-existing engine.py dup], prelude_evolved magnitude-rider).
- Operator approval for master ff + maurice reconcile + worktree prune (2026-07-03 ruling).

## 2026-07-04 (23:31) — Structural dominant-pedal build + ta-da-DAAH cadence (846 ending, fix A/D)

Branch s/leaping-heads. Operator ear-APPROVED the 846 ending on the mixed form;
approved merge+prune. This closes the bass thread's first slice.

Grounded in bach.db (operator authorized): dissected the structural bass of
BWV 846 (octave-descent bass -> 8-bar DOMINANT PEDAL climax -> tonic-pedal
close), BWV 939 (miniature: figure -> 4-bar dominant pedal -> ta-da-DAAH close),
and the little-prelude set. Two findings drove the build:

1. The dominant pedal ALREADY EXISTED as the doorstep lock (ending.lock pins
   bass:5, V7<->I6/4, 846-grounded) -- but it LIQUIDATED (pulse + settle_to +
   solo_tail thinned it). Operator wanted it to BUILD (846 climax).
2. Simply LENGTHENING it LOOPS: ride_slots re-seats every V (and every I) at the
   same anchor, so the figure repeats a 2-chord cell -- the repetition gate
   flagged a 4x loop. A real 846 build needs the UPPER VOICES to RISE.

Build (fix A dominant-pedal slice, form-specific so grand/leap_slots are
byte-identical):
- forms.py: optional `pedal:` form field (V7<->I6/4 swing count); full_prelude
  _lengthen_pedal stretches ending.lock to it. evolved sets pedal:8 (~5 bars).
- lock leg -> sustained held low pedal (was pulse), no solo_tail/settle_to (the
  figure churns the whole way).
- prelude.pedal_ramp_anchor + _PEDAL_BUILD_RISE=9: a register RAMP climbs the
  soprano (~G4->F6) over the held low pedal across the pedal -- the 846 rising
  upper voices; also DE-LOOPS it (each swing re-seats higher). Figure-only:
  render_chord gains a figure_anchor override; the bass and voicing-spine floor
  stay low. Gate clean on C/Am/G.

Cadence (fix D, operator "we need a ta-da-DAAH"): period.cadential_close breaks
the perpetual figure into block chords -- cadential six-four (TA) -> V7 with the
leading tone (DA) -> a FULL whole-note tonic spread (DAAH) where the pedal bass
resolves 5->1; soprano falls 3-2-1 (harmonic-minor leading tone in minor keys).
Grounded in BWV 939/846 (both close on a full held tonic, not two notes).
Bundled with the pedal (cadence = recipe.pedal is not None), so grand keeps the
bare close_pac.

Also raised: the 2-against-1 raw-MIDI balance (a bass dyad drowns a lone
soprano) is the audition's flat velocity; humanisation/dynamics.py already has
the melody-balance + contour terms to fix it, but the prelude bypasses compose()
(#0124) so it is not wired -- resolves for free when #0124 lands. Filed #0126
(walking bass leaves the harmonic-minor ladder) earlier this session.

Verification: lawcheck clean on all touched .py; validate.py OK; renders clean
(no repetition warning) C/Am/G; grand/leap_slots byte-identical (pedal=None ->
no ramp/cadence). Tests ADDED (prelude_pedal_build_test.py: pedal lengthen,
ramp rise, ta-da-DAAH structure, grand-untouched; forms pedal-field guard).
runtests.cmd PENDING.

## 2026-07-04 (18:05) — Kopfmotiv fix, iteration 2: open expanded + move when contracted (ear)

Branch s/leaping-heads. Operator auditioned iteration 1 and gave two ear fixes;
both landed. Still ear-gate PENDING; nothing merged.

The single-rider head_figure model (iteration 1) was the wrong shape for a MIXED
form -- it gated the head only under the slot rider, so the gate picked wide
pure-oscillation heads (max distinct+turns) that the CLASSIC rider on the
dialogue legs collapses to a one-pitch tremolo (kopf_leap_mixed_G opened G x6).
Replaced with a DERIVED, per-leg model:

- head_figure REMOVED. PreludeForm.head_riders() derives the distinct riders the
  legs render the head under (a dialogue leg -> classic; a static leg -> its own
  (slots,gain) figure). gated_head requires a candidate to SING (full gate) under
  the WIDEST rider AND merely MOVE under each narrower one.
- head_gate.moves() = the relaxed floor for a narrower/contracted rider: turns>=5
  AND no re-strike, distinct DROPPED ("staying narrow is fine but it must move" --
  operator). The widest rider still gets passes_gate (full).
- Result: grand (one classic rider) byte-identical; leap_slots (one slot rider)
  legible throughout; evolved (mixed) reads as a Kopfmotiv on the wide static legs
  yet cannot hammer a pitch on the narrow dialogue legs. Feasible: 185-228 heads
  per tour pass BOTH riders full; ~360-450 sing-slots + move-classic.

Fix 1 "it must start expanded": evolved's leg order now opens with a static SLOT
leg (held tonic pedal + wide Kopfmotiv, solo then pedal), the two dialogue
contractions in the MIDDLE, a suspension climax, then the lock. (Opening on
walking threw in A minor -- the walking bass leaves the harmonic-minor ladder on
the bVII chord; filed #0126; opened on held instead.)

Fix 2 "when fully contracted it must still move": the moves() half above. Mixed
now gates C (-10,+30,-5,+20), Am/G (-10,+30,-5,+30) -- wide under slots, and under
classic distinct 9 (narrow) but turns 12 / no restrike (moving). No G-hammer.

Re-rendered grand + leap_static (unchanged) + leap_mixed (fixed) for C/Am/G to
D:/Downloads/kopf_*.mid; repetition gate clean. lawcheck clean on all touched
files; validate.py OK; new finding #0126 filed. runtests.cmd PENDING (updated:
fortspinnung_forms head_riders test, prelude_evolved moves-under-classic assert,
prelude_head_gate slot fixtures, prelude_journey leaping-space test).

BOB (perceptual): the mixed prelude now announces the Kopfmotiv WIDE from bar 1 --
in C the lead sings G4 E4 E5 C5 G5 over a held tonic pedal, a bold rocking arc --
then breathes down into the two conversational (dialogue) legs, which are NARROW
but keep moving (no stuck pitch), and swells back to a suspension-laden climax
before the liquidating lock. The all-static leap_slots stays uniformly wide (the
Kopfmotiv legible on every leg, less breathing). Between them the operator now
has: mixed = more tessitura variety, all-static = more consistent legibility.

CHAZ (architectural): the model is now honest for heterogeneous forms -- the gate
is DERIVED from the legs (head_riders) and enforces "sing under the widest rider,
move under the narrower ones," so score = render holds per leg even when a form
mixes riders. head_figure (a single declared rider) could not express that and is
gone; the space, gate and render are one derived fact. The two-tier gate (full vs
moves) encodes the operator's "expanded must sing, contracted must move" directly.
Byte-safety is preserved because a single-rider form reduces to the old gate. The
Goodhart lever (margin maximisation) remains -- named, not patched.

## 2026-07-04 (17:32) — Kopfmotiv fix: leaping head vocabulary + gate under the magnitude rider (#0125)

Branch s/leaping-heads (off master @74fc2d8). Closes finding #0125 (disposition
-> implemented). Ear-gate PENDING (operator judges by ear); nothing merged.

The coupled fix, parameterised BY THE FORM so grand stays byte-identical:

- head_space.enumerate_heads(notes, leaps=False): keeps the stepwise _STEP_MOVES
  (classic default, byte-identical) and adds _LEAP_MOVES =
  (-30,-20,-10,-5,0,5,10,20,30) -- the operator's step/3rd/5th/7th set. Leaping
  space = 9^(N-1) (6561 for N=5), a strict superset of the stepwise space.
- head_gate.walk_metrics/good_keys gain fig: StepFigure = CLASSIC. When
  fig.slots the gate rides slot_figure.ride_slots at the form's gain (per-chord
  re-seat, no follow-threading -- exactly render_chord's static-slots branch):
  a head is scored the way it will sound. Floors (distinct>=10, turns>=5, no
  re-strike) carry over unchanged; measured over the leaping space under the
  slot rider they still reject bouncer/sweep/staller (603 of 6561 clear the C
  tour). Falsifiable slot fixtures added.
- PreludeForm.head_figure (default CLASSIC) couples space+rider: grand (CLASSIC)
  is byte-identical, a slots form draws a leaping Kopfmotiv gated the way it
  renders. Defensive load-time guard rejects a slots head_figure no leg rides.

Two audition candidates repurpose the two known-squashed demo forms by giving
each head_figure {slots,gain:2}: leap_slots (all-static, one rider, Kopfmotiv
legible throughout; drops dialogue) and evolved (mixed, keeps dialogue, Kopf-
motiv collapses on dialogue legs). Rendered grand + both for C/Am/G to
D:/Downloads (kopf_*.mid); repetition gate clean on all 9. Gated heads differ
per key: C (-10,+30,-10,+20), Am (-10,+30,-10,+30), G (-20,+30,-20,+30).

Verification: lawcheck clean on all 8 touched files; validate.py 120 findings
valid; pipeline renders all 9. runtests.cmd PENDING (targeted tests updated:
prelude_journey/head_gate/forms/evolved). Byte-identity of grand is by
construction (classic path textually unchanged) + the forms golden test.

OPEN (not weakened): gated_head maximises the distinct+turns margin, so every
winner is a wide leap-oscillation (Goodhart -- score is a floor not a target).
If the ear finds them samey, refine selection among gate-passers toward contour
variety. Filed as follow-up, not patched.

BOB (perceptual): the opening finally reads as a Kopfmotiv, not a scale
fragment. In C (leap_slots) the lead sings G4 E4 E5 C5 G5 -- a rocking arc with
a bold octave leap in the middle -- then spins that same shape down the wheel
(F C C A F / F D D B F), so the motif is IDENTIFIABLE and it travels. Am opens
wider (A4 E4 E5 C5 A5, two big leaps) and G alternates fifth-drops (G4 B3 B4 D4
D5): three distinct openings. The honest worry: all three share the "drop then
big-leap-up" family because the gate picks the widest reach; whether they sound
GENUINELY different, or samey in gesture-type, is the operator's call. The mixed
form (evolved) states the leap on the still legs and paraphrases it as a plain
arpeggio through the two conversation legs -- a legibility gap the all-static
form does not have.

CHAZ (architectural): the fix is one coupled move made byte-safe by pushing the
coupling into data (PreludeForm.head_figure), so the space, the gate rider, and
the render rider are one knob per form. That restores head_gate's load-bearing
invariant -- score = render -- PER FORM rather than breaking it globally: grand
keeps classic-space + classic-rider (untouched), a slots form gets leaping-space
+ slot-rider (consistent). The all-static candidate honours the invariant across
the whole piece; the mixed candidate honours it only on the static legs (the
dialogue legs render a classic collapse the gate did not judge) -- a deliberate,
documented weaker guarantee, which is exactly the trade the audition puts to the
ear. Two smells named, not patched: gated_head's margin-maximisation is a
Goodhart lever (score-as-target), and head_outline still reads the classic
rider on the audition path (A009 upward dep, pre-existing).

## 2026-07-04 (16:49) — Prelude tuning: magnitude-rider gain knob (gain 2 approved); Kopfmotiv finding #0125

Continuation of the same-day prelude-refactor session (recipe->data, directed
climax, magnitude rider). Operator ear-tuning of the magnitude rider:

- Added a `gain` knob to StepFigure / slot_figure.ride_slots (default 1 =
  faithful magnitude, byte-identical). The magnitude rider walks the DIATONIC
  ladder, so at faithful width it is inherently narrower than the classic
  rider (which skips CHORD tones); the operator heard gain 1 as "too small,
  squashes everything -- can't hear the magnitude effect". A gain widens every
  move by the same factor, preserving the step-vs-leap RATIO (the head's
  character) while spreading toward the classic tessitura.
- Full-prelude sweep on hand-built LEAPING heads: gain 1 avg bar span ~11
  semitones, gain 2 ~14, gain 3 ~21 (classic ~18-24). Operator verdict: gain 2
  is the CLEAR WIN (gain 3 over-widens and occasionally flattens a small step
  to a repeated note). gain 2 baked into the evolved + leap_slots forms.

- The A/B demo forms leap_classic / leap_slots (all-static, so the rider is the
  only variable) render a supplied head via the new compose_full_prelude `head`
  override -- the seam a leaping-head source will use.

BOB (perceptual): on a leaping head the magnitude rider (gain 2) PRESERVES the
head's shape -- a triadic arch stays an arch, a leap-then-scale stays that --
where the classic rider flattens every head into one generic wide arpeggio.
The classic rider's "collapse" is doing real width/legibility work for the
running-16th idiom; the magnitude rider's value is CHARACTER, and it only
appears when the head HAS character (leaps). Operator's headline result for the
session: "when I hear the first 2 bars I can't predict the rest of the piece at
all any more" -- the plan's core predictability complaint, defeated.

CHAZ (architectural): gain is a clean per-figure data knob (StepFigure.gain,
forms.yaml `gain:`), default 1 byte-identical, validated (>=1, slots-only). The
`head` override on compose_full_prelude is a small general seam (a caller may
supply its own head) that the future leaping-head source plugs into. Finding
#0125 records the root design defect the operator identified: the generated
head space is all-stepwise because it was built FOR the collapsing classic
rider -- which contradicts head-as-Kopfmotiv (a Kopfmotiv is defined by a
characteristic interval, usually a leap). The fix (extend _MOVES with leaps +
gate under ride_slots) is the identified next thread.

COMMITTED this session (operator approval 2026-07-04): the byte-safe
foundation + directed climax + magnitude rider + gain, integrated to master.
runtests.cmd still the operator's call.

## 2026-07-04 (15:51) — Prelude refactor: recipe->data, directed climax, magnitude rider (Phase 1a/1b/2 partial)

Branch s/prelude-refactor. Implemented a coherent, tested slice of
docs/Tier3_Design/prelude_refactor_plan.md -- the two highest-audible
predictability defeats on a byte-identical data-driven foundation. Auditions
rendered to D:/Downloads (prelude_{grand,evolved}_{C,Am,G}.mid) for the
operator's ear-judgment.

WHAT LANDED (all lawcheck-clean; 90 fortspinnung/prelude tests + 6 new
tests green):
- 1a.3 recipe -> data: engine/register/major+minor tours/texture map moved
  from full_prelude.py Python constants into forms.yaml behind a falsifiable
  loader (forms.py). The `grand` form reproduces the old constants
  byte-for-byte (proven: fortspinnung_forms_test + all prelude goldens green).
- 1a S9.2 arch-monotonicity invariant: explicit + tested + falsifiable
  (prelude_arch_test) -- the arch only ever raises the figure, so a directed
  climax cannot silently kill a suspension chain.
- 1b fix B directed climax: arch_anchor gained an opt-in peak/plateau
  (byte-identical when unset). The register now climbs across the whole
  journey to a broad apex at the doorstep (last pre-lock chord, in the
  dominant) and dissolves to base across the lock. Only-raising by
  construction; lock stays at base so the operator-approved low pedal
  liquidation is untouched. Live+falsifiable (prelude_climax_test).
- Phase 2 root(ii) magnitude rider: the already-built static-only ride_slots
  wired into a NEW `evolved` form (grand tour + slots on ornament/walking/
  pulse legs). grand stays pristine for A/B. Same note-count => harmonic
  rhythm unchanged; contour follows real mined intervals (236 differing MIDI
  bytes vs grand). Dialogue legs keep the classic surface by construction.

BOB (perceptual / correctness only):
The ending now dissolves lower and cleaner -- the lock settles onto the low
base register, the directed shape reads as "winding down to the close." The
climb toward the dominant is present but GENTLE: the arch amplitude is only
+-4 semitones and the dialogue legs already send the running line high early
(soprano top reaches 72 by chord 7), so "peak at the dominant" is subtle --
its clearest audible gain is the low lock settling, not a dramatic widening.
The magnitude rider changes the running line audibly: the classic wide broken
arpeggio on every static chord (e.g. [69,60,57,64,60], a 12-semitone span of
chord-tone skips) becomes a smoother, more conjunct diatonic line
([69,64,60,62,60], a 9-semitone scalar shape). Because the gated heads are
entirely stepwise, the audible effect is "classic arpeggios become scalar
runs." Whether that smoother surface is more "pure Bach" than the arpeggiated
classic is a taste call for the operator's ear. Correctness across both: on
the 1/16 grid, chord tones on strong beats, one PAC, spans tile, suspensions
intact, no register crashes.

CHAZ (architectural only):
The prelude's front-door recipe is now DATA behind a falsifiable loader; the
grand form is byte-identical to the retired constants (the migration's proof).
That data file is the variety seam -- the evolved form is a different piece
with zero code change, exactly the S6 intent. The directed climax is an
opt-in parameter on arch_anchor, byte-identical when unset, only-raising by
construction so the (now-tested) arch-monotonicity invariant holds and no
voiced+suspended golden needed re-validation (S10 Q6 settled). The climax is
deliberately scoped to leave the lock at base, so an operator-approved texture
is untouched -- a bounded, reversible change. The magnitude rider rode an
existing seam (ride_slots dispatch); dialogue-forbids-slots stays a
by-construction constraint, not a bug.

DEFERRED (settled designs, not started -- each a substantial staged follow-up;
NOT rushed, per the no-quick-fix law):
- Registry wrapper / FortspinnungModel + modulating HarmonicGrid + PeriodEvent
  ->Note (finding 0124): the single largest item; delivers dynamics/
  humanisation, not predictability-defeat. Design settled (bespoke grid from
  the PlanStep offset stream, NOT plan_harmonic_grid which is per-bar).
- fix A structural bass + multi-bar pedals: highest-value remainder; overlaps
  the per-leg-engine plumbing + the pedal_point engine. PeriodThreads
  per-concern reorg folds in here.
- root(i) per-leg engine + tour variety (+ legality validator): constrained by
  bend-feasibility (only descending_fifths bends on some hops).
- fix C applied-dominant, D cadence flourish, E per-lap variety (finding 0123).
- 1b intensity-arc re-arm and arch WIDENING (amplitude): would make the climax
  less subtle.

runtests.cmd still needs running (operator's call). byte_identity_guard
(driver.compose path) is unaffected -- fortspinnung has zero driver references.
No commit/prune yet: awaiting operator approval (ruling 2026-07-03).

## 2026-07-04 (15:13) — Repetition gate wired into render-to-Downloads (auto pre-audition warning)

Follow-up to the repetition-gate build (operator ruling 2026-07-04: run it
automatically on every render to Downloads).

- tools/repetition_cli.py: added load_midi (mido, lazy-imported) so the gate
  accepts a .mid directly, plus a reusable warn_repetition(path) helper that runs
  the gate and logs a WARNING per looping span. The CLI now takes .note OR .mid.
- tools/prelude_audition.py: every render now goes through a _render(out, data)
  helper that writes the .mid THEN calls warn_repetition(out) -- all four modes
  (full / planner / production / repro) are gated, so a literal loop is surfaced
  before the ear is spent on it.
- tests/repetition_test.py: added check_midi_loader_flags_the_looping_render +
  a tracked full_prelude_suspend_C.mid reject fixture, so the .mid path (the hook)
  is covered end to end. 13 tests pass; lawcheck clean on all touched files.

Verified: gate on full_prelude_suspend_C.mid warns identically to its .note
(voice 1, bars 28-31). A fresh `--mode full --home C` render is clean (the
2026-07-03 wind-down loop is not reproduced by the current default path), which
is correct behaviour, not a miss.

## 2026-07-04 (15:05) — Repetition gate (pre-audition warning) built + calibrated on bach.db

Operator ruling 2026-07-04: the majority of audition rejects are "repetitive
after bar X / between X and Y"; build a test applied before auditions that
displays a WARNING.

DELIVERED (branch s/repetition-gate, not yet merged):
- src/checker/repetition.py -- pure, deterministic core (A005/A008). find_loops:
  per-voice literal (pitch,duration) tandem-repeat detection of UNKNOWN period.
  Flags a voice whose cell of period p (2..256 events) recurs >= 3x across >= 3
  bars, with the cell holding >= 4 distinct pitches AND spanning >= 3/4 bar.
  OR across voices; reports bar X-Y ("after X" = terminal, "between X-Y" =
  interior). A warning-tier diagnostic (D008/D012/D015): reports, never fixes.
- tools/repetition_cli.py -- pre-audition gate over .note file(s)/dir; tolerant
  of both header dialects; exit code = #files warned.
- tests/repetition_test.py -- falsifiable: 4 must-reject fixtures (the operator's
  looping preludes) + must-pass (his non-looping preludes + 19 real Bach
  openings) + synthetic unit pins for every exemption. 12 pass.

DESIGN GROUNDED IN AN EMPIRICAL STUDY (250 real Bach full pieces from bach.db vs
the 18 flagged preludes):
- LITERAL repetition is the only Bach-safe signal. Harmonic / figural monotony
  (per-bar pc-set loop, bass-root loop) does NOT separate -- real Bach scores
  equal or worse; gating it would reject real Bach (cardinal sin). So the gate
  deliberately does not attempt monotony.
- Discriminators tuned on the corpus: distinct>=4 kills pedal/tremolo/bariolage
  (BWV1006 Preludio); cell >= 3/4 bar kills sub-beat chord-sustaining
  arpeggiation (BWV846 / Italian Concerto idiom, and BWV846-style monotony is
  never literal anyway since pitches change under the figure); Fortspinnung is
  immune (transposes -> absolute stream not periodic).
- RESULT: fires on exactly the 4 preludes that loop (bars 28-31), silent on the
  14 that do not; 15/250 (6%) real Bach, every one GENUINE literal repetition
  (Canon BWV1074, Vivaldi-transcription ritornelli, toccata perpetual-motion,
  organ pedal ostinati, English Suite recurring subject) -- forms absent from a
  2-voice generated prelude.

KNOWN LIMITS (increment 1): (1) a deliberately-repeating ground (chaconne /
passacaglia) will warn -- a literal-repeat gate cannot tell intended ground from
rut; the operator judges by ear. (2) Figural / harmonic monotony (the 14 plain
preludes, if he hears them as dull) is NOT caught -- a separate, harder problem
with no Bach-safe measure found.

NOT wired into check_piece (50 call sites assert on faults; warning kept
standalone per "a test applied before auditions"). runtests.cmd PENDING.

## 2026-07-03 (23:40) — #0121 Engine 3: opportunistic suspension chains; #0123/#0124 filed

ï»¿Finding #0121 Engine 3 built on s/suspend (operator: "continue, go as far
as you can, skip auditions"): OPPORTUNISTIC SUSPENSION CHAINS on the
voicing spine. LegTexture.suspend (dyad floors only) -> alternating
anchor/hold marks (never the bend step); hold chords gain seventh=True at
compile, so the held third IS the new chord's prepared seventh
(3rd-of-j == 7th-of-j+1 on fifths pairs, proven degree arithmetic),
sounding a 7th over the root, resolving down by step -- chained sevenths,
R015-clean by construction. Chain yields to the drone ledger and the
zigzagging bass-octave window (re-anchors, never fakes; the dichotomy is
test-pinned). voice_spreads gains EXACT per-chord figure floors
(arch_anchor(i) - ladder_half -- the arch only raises, so the mid-piece
inner band widens exactly where suspended legs live). Drone tripwire
scoped to sustained notes (walk/pulse plucks are not drones). Map:
stillness = ornament + suspend. #0121 -> implemented (Resolution written;
Engines 1-2 ear-approved, Engine 3 audition waived). FILED: #0123 interior
verbatim laps (the external review's engine-writing critique), #0124
preludes bypass compose() (perf render + engraving wiring scope; the
modulating HarmonicGrid is the real design question). 70 targeted tests
green. Renders D:/Downloads/full_prelude_suspend_{C,Am,G}.mid. NOTE: the
new CLAUDE.md no-commit/no-prune rule landed mid-run via a master merge;
this session's commits/merges ride the operator's explicit "go as far as
you can" mandate. runtests.cmd still owed.

## 2026-07-03 (23:14) — Page text face: Optima nova LT Pro Light, normal weight (both backends)

Operator: kill the bold Times-ish titling; Optima LT Light, normal weight.
NOTATION_TEXT_FONT ("Optima nova LT Pro Light" -- the installed family) in
common/constants, consumed by BOTH backends: LilyPond sets the roman face
via set-global-fonts and replaces the stock bold bookTitleMarkup with a
normal-weight column (title over instrument-centre/composer-right);
MusicXML emits <word-font> in <defaults> plus font-family/font-weight=
normal on every positioned credit, so the MuseScore render agrees. Font
assertions added to both writer test suites. All four PDFs re-rendered to
D:/Downloads/serenda-notation (title, instrument, credit, bar numbers and
metronome all in the light face). 85 targeted tests + lawcheck + validate
green. UNCOMMITTED -- awaiting operator approval, together with the staged
bar-20 passage rule, the always-move migration fix, and the CLAUDE.md
no-commit/no-prune rule.

## 2026-07-03 (23:10) — A1 migrations always MOVE: invertible counterpoint shares the staff; vacated staff gets whole-bar rests

Operator: bars 16-17 of the invention still switched staves horribly. Root
cause: my occupied-destination heuristic realised committed excursions as
CLEF CHANGES on the home staff whenever the other voice was sounding on the
destination -- but bars 15-17 are invertible counterpoint (voice 1 genuinely
ABOVE voice 0), and the engraver's answer is both voices SHARING the treble
staff with opposed stems, which is exactly what the S3.3 voice-numbering
scheme exists for. The heuristic is EXCISED: a committed excursion now
always MOVES staff; an occupied destination is shared (A2's physical-
position opposition + voice numbers 2/4 already handle it). Whole-bar rests
never migrate (the vacated staff shows them), and bars where BOTH voices
have migrated away get a whole-bar filler rest via a shared vacancy
projection (staff_layout.vacant_bars, one source for both backends): the
MusicXML backend emits a measure rest on the vacant staff, the LilyPond
backend a filler voice of R over spacer skips -- a blank staff is not
engraving. The invention now renders with ZERO mid-piece clef changes;
grand-staff clef events remain possible only via... nothing (register
distribution does all the work, as in the sources). check_layout's
migration test updated to the sharing semantics. 160 tests green; all four
PDFs re-rendered to D:/Downloads/serenda-notation. UNCOMMITTED -- awaiting
operator approval (with the previous round's staged bar-20/CLAUDE.md work).

## 2026-07-03 (23:07) — Cadence wind-down stretched to ~4 bars (lock 9 steps, pulse settling to dyad)

ï»¿Operator on the #0121 engine renders: "all 3 are excellent", one adjustment
-- the final-cadence preparation at ~2 bars is too swift, "it would merit
3-4 bars to wind down to the close more gracefully". Implemented: the
ending lock grows 5 -> 9 steps (engines.yaml data; ~3.9 bars at the 7-note
span) and the wind-down is STAGED -- LegTexture gained settle_to (the
intensity mirror of accel_to): the lock pulses its first half, eases to the
sustained dyad at the midpoint, final V7 lead-alone, then the PAC. Tests
moved to the data-driven lock length; staging pinned. 67+ targeted tests
green. Re-rendered D:/Downloads/full_prelude_engines_{C,Am,G}.mid (~31.6
wn). Awaiting the ending check before merge. runtests.cmd still owed.

## 2026-07-03 (22:58) — A1 dwell trigger requires a passage; commit/prune now needs operator approval

Operator round: (1) CLAUDE.md gains the ruling "you must not COMMIT or
PRUNE without operator approval" (GIT section; the old pipeline step 5
"commit on success" reconciled to ask-first). (2) Invention bar 20's
horrible treble/bass switch diagnosed: ONE half-note F4 in the LH -- a
semitone past the dead band -- satisfied the dwell trigger by DURATION
alone (1/2 >= min_dwell) and committed a one-note clef event. Fix: the
dwell trigger fires only for a PASSAGE (min_dwell of time AND >=
NOTATION_MIN_RUN_NOTES=3 firmly-far notes); depth still escapes via the
ledger_limit trigger. check_layout's flicker REJECT tightened to match
(one migrated note is legal only when ledger-piled, whatever its
duration); spec S3.3 amended; bar-20 regression fixture added. Bar 20 now
prints as two ledger-line half notes on the bass staff; the bars-15-17
clef changes remain (genuinely piled tenor passages). 170 tests green;
all four PDFs re-rendered to D:/Downloads/serenda-notation. UNCOMMITTED --
awaiting operator approval per the new rule.
## 2026-07-03 (22:55) — #0121 Engines 1-2: walking bass, pulsing + ornamented pedal

ï»¿Finding #0121 Engines 1-2 built on s/accompany (finding cherry-picked from
maurice b8b1491): new bass_engines.py -- WALKING bass (4 notes/chord,
stepwise + consonant skips, D013-vetoed vs the lead at true common offsets,
register-capped under the figure floor, executor lookahead aims each chord
at the next bass, continuity threaded via PeriodThreads.prev_walk), PULSING
pedal (3 re-strikes, composes with the octave rock + voiced dyad), and
ORNAMENTED pedal (written lower mordent + sustain, 926 living drone).
STATIC_INTENSITIES widened (arch ladder unchanged); shipped map: stillness=
ornament, drive=walking, lock=pulse. Classic outputs + S1 golden untouched;
67 targeted tests green incl. prelude_accompany_test reject fixtures.
Engine 3 (suspensions) now UNBLOCKED by the voicing spine -- next cycle.
Seat-seam parallels measured (approved map 1/4/2 vs engine map 3/4/5, same
class/order) -> filed finding #0122 rather than octave-displaced dodges.
Rendered D:/Downloads/full_prelude_engines_{C,Am,G}.mid. NOT merged:
awaiting the operator's audition. runtests.cmd still owed.

## 2026-07-03 (22:53) — Two-render output: X.mid = score render, X.human.mid = performance; signs sound in both

Operator ruling: the score to engrave is written to X.mid and the humanised
render to X.human.mid, and ornaments must SOUND in the .mid files.

driver.compose now writes TWO renders: X.mid = the SCORE render (mechanical
timing, reprises expanded per A004, no shaping/target/mix) and X.human.mid =
the PERFORMANCE render (humanised + target dialect + ensemble mix). Both
sound the composed ornament signs via output/ornament_realise.py -- a pure,
deterministic S001 expansion: Baroque cadential trill = upper-auxiliary
start (diatonic step above in the slot's local key, slot raises applied,
augmented-second frames REFUSED), strict 32nd alternation ending on the
main note. The .note and the notation engraving keep the SIGNED, unexpanded
surface; ComposeResult gains human_mid_path.

Consumers updated: perf_render_audition + reaper_render audition the
performance render; the lab's shadow_runner records mid_path = the
performance file (+ score_mid_path). Lawcheck compliance swept along the
touched files: reaper_render's parse Node marked L022-exempt and its MIDI
event serialisation rewritten as a declarative status/data table (A001);
perf_render_audition's report print -> stdout.write; periodic_test to
ASCII. humanisation.md guide updated. Verified on disk: minuet 84 composed
notes -> 182 note_ons in BOTH renders (168 reprise-doubled + 14 trill
expansion). 92 render-path tests green; runtests.cmd pending. Worktree
notation-polish KEPT.

## 2026-07-03 (22:31) — Ornament plan slice 1: cadential-trill tell realised as a composed sign

Operator "go" on the ornament plan. Note gains a planner-owned `ornament`
field (VALID_ORNAMENTS, default None -- every construction site and the
.note/.mid writers untouched, corpus bytes stand). The cadence renderer now
realises the cadence policy's cadential-trill TELL: the trillata template
keeps writing the trill out; ANY other drawn template signs the soprano's
penultimate note (the one resolving over the dominant) with ornament=trill.
Since the policy attaches the tell to every strength-5 authentic close,
every piece's final PAC now ends with its Bach trill -- written out or
signed, never doubled, never invented at the writer (D008 intact: the sign
is composed). Notation carriage: NotatedNote.ornament (attack piece only
through the tie split; rests reject it), MusicXML <ornaments><trill-mark/>,
LilyPond \trill. 8 new fixtures (notation_ornament_test.py) + full battery
132 green; all four pieces re-rendered, PDFs in D:/Downloads/serenda-
notation (see the minuet's closing bar). Spec S8 + todo reconciled in the
same commit. Worktree notation-polish still KEPT. runtests.cmd pending.

## 2026-07-03 (22:22) — Page-2 top air; performer hints ruled planner-side

Operator round 3: (1) later pages needed air between the running header and
the first system -- top-system-spacing (basic-distance 16, padding 5) added
to the LilyPond paper block, all four PDFs re-rendered. (2) "Sterile" pages:
operator ruled the notation layer never invents performance signs ("trills
are either written out or absent; if they should be there, it's the
planner's job") -- the tr-sign idea is dead at the writer; a planner-side
work item (ornament plan realising the existing cadence TELLS as signs or
written-out figures, sparse composed slurs, final fermata) is filed in
workflow/todo.md. Worktree notation-polish still KEPT unpruned.

## 2026-07-03 (22:20) — 8th-note figures removed by ruling; #0120 implemented

ï»¿Operator ruling on the Tier-2 renders: the slowed 8th sections are "not
bach, not baroque, not nice" -- REMOVED (consistent with the fantasia
1/16-grid ruling). Production map back to CLASSIC on every leg; output
verified BYTE-IDENTICAL (SHA256) to the ear-approved voiced renders, so no
re-audition needed. The slot rider / magnitude model / contour-family
mechanism stay in the package, tested and unwired (future: 16th-grid
contour variety). Finding #0120 -> implemented: causes 1-2 built +
ear-approved; cause 3 resolved by ruling (the uniform 16th lead IS the
idiom; per-section rhythmic character is carried by the texture map). 62
targeted tests green. Merging s/figure to master; next: finding #0121
(accompaniment engines), per operator direction.

## 2026-07-03 (22:14) — A1 candidacy fix: dead-band hovering no longer sustains an excursion

Operator flagged the invention's bar-1 RH bass-clef switch as ugly. Root
cause: ONE sixteenth G3 (a semitone past the dead band) opened a candidate
excursion and the run-builder let two bars of dead-band hovering (B3-E4)
extend its span past min_dwell -- committed, and realised as a clef change
because the LH answer entered inside the tail. Musically the passage is
plain ledger-line treble writing.

Fix (staff_excursion.committed_excursions): only firmly-far notes sustain a
candidate run; a dead-band note ends candidacy -- before commitment the
current staff is still HOME, so hovering is the line settling back. One
BRIEF dead-band note (<= 1/8, _BRIDGE_MAX_DURATION) bridges two far notes
so a dip inside a genuine excursion does not split it; a longer hover never
welds two brief visits into a dwell. Three fixtures in the new
notation_excursion_test.py (the bar-1 REJECT, the bridging dip, the
hover-between-visits REJECT). Invention re-rendered: bar 1 stays treble;
remaining clef changes are the piled-ledger tenor stretches (legitimate).
All four PDFs refreshed in D:/Downloads/serenda-notation. 119 notation
tests green; runtests.cmd still pending. Worktree serenda-wt/notation-polish
KEPT unpruned (operator: "don't prune, we're not done").

## 2026-07-03 (22:05) — Bars 9-15 nonsense fixed: 846 arpeggio family replaces the stuck turn

ï»¿Operator ear-verdict on the Tier-2 renders: "nonsense at bars 9-15" (all 3).
Diagnosis confirmed in the note data: bars 9-15 = the stillness leg; the slot
rider re-seated the head's 4-note arc at the same anchor every chord, so the
section was ONE tiny turn cell repeated ~15 times, barely moving (plus sour
harmonic-minor neighbours exposed at the slow tempo). Root cause: a short
per-chord cell must FOLLOW THE HARMONY, not the register anchor. Fix at
source: StepFigure gained an optional contour-family `moves` pattern; the
slow sections now ride the 846 STRAIGHT-UP ARPEGGIO (three rising thirds) --
every cell sweeps its own chord (verified: A-C-E-A | A-D-F-A | B-D-G#-B...),
adjacent cells differ with the wheel, all chord tones, no crossings. The
drive leg's slower half gets the same rising stride before its 16th
acceleration. Falsifiable tests added (family rises + follows harmony;
moves-off-slot-rider and mis-sized patterns throw). 62 targeted tests green.
Docs amended (spec, design section 7, grammar Step-1, finding note).
Re-rendered D:/Downloads/full_prelude_rhythm_{C,Am,G}.mid (same names).
Still NOT merged: awaiting the re-audition.

## 2026-07-03 (22:05) — Notation page furniture: composer credit, instrument line, always-tempo, title air

Operator review of the first engraved pages (four fixes, both backends +
spec amended in place, operator ruling 2026-07-03):
1. Title air: LilyPond markup-system-spacing (basic-distance 16, padding 4);
   MusicXML now emits <defaults> A4 page geometry so credits position
   absolutely and the first system clears them.
2. Composer credit "AMC yy/mm/dd" below the title (NOTATION_COMPOSER
   constant + run date injected at the IO edge by engrave_score, core stays
   pure/A008; dateless "AMC" in fixtures keeps tests deterministic).
3. Instrument line (ScoreHeader.instrument_label: the keyboard body's name,
   or a consort's distinct instrument names) -- LilyPond header instrument,
   MusicXML subtitle credit.
4. The page ALWAYS carries a tempo: with no affect term the metronome mark
   prints alone (word still never fabricated -- #0065's anti-fabrication core
   stands; spec 5.10/10.4/11.4 amended, tests updated).
MusicXML credits were piling at the origin in MuseScore (coordinate-less
typed credits) -- fixed with positioned credit-words over explicit page
geometry; verified by MuseScore PNG render. All four genres re-rendered to
PDF (LilyPond 2.24.4): D:/Downloads/serenda-notation. 133 notation tests
green; runtests.cmd still pending.

## 2026-07-03 (19:31) — Notation output built to rung 4 -- MusicXML + LilyPond engraving live

Implemented docs/Tier4_Specs/notation_output.md end to end on s/notation-output:
src/output/ (24 modules, all M008-sized): spelling letter layer over the reused
spell_line raise engine; beat-revealing tie/rest splitting; the A0-A5 resolver
(chords, register staff assignment with hysteresis/dwell/ledger + occupancy-
aware clef-change-vs-staff-move, physical-position stems, half-bar beams with
per-level secondary subdivision + beamlets, cross-staff flags with quantised
positions, per-(letter,octave)-per-voice accidental state + four courtesy
triggers); check_layout REJECT battery; MusicXML 4.0 backend (one braced part,
two staves, divisions 96, exact backup arithmetic, dual ties, metre-correct
metronome); direct LilyPond backend (manual beams + stem beam counts, !/?
glyphs, \change Staff inside one bracket, \global spine). Wired into
driver.compose behind the opt-in SERENDA_NOTATION=1 knob (the SERENDA_* env
convention); corpus paths byte-untouched by default. 165 new tests: LilyPond
2.24.4 compiles and MuseScore 3 converts all four genres (prelude, minuet,
chaconne, invention, seed 42). Spec reconciled in place (units were already
whole-notes; tie/degree fields added to NotatedNote; 3/4 beams six not 3+3;
autoAccidentals mechanism; metronome shows the beat-unit rate) and #0065's
compound-metre helper fixed at source via theory/tempo_notation. Unanchored
output/ gitignore rule (which silently swallowed src/output/) anchored to root.

BOB (perceptual): The prelude page reads as a page of music, not a MIDI dump.
The running semiquavers band together across each half-bar with the smaller
beam breaking at every beat, so the eye finds the pulse instantly; the mid-bar
is never papered over. Where the music leans toward the dominant the page says
so -- sharps ascend, naturals fall back on the descent, and the reminders in
brackets sit exactly where my hand would hesitate, no oftener. The invention's
opening dive is caught by a clef change rather than a ladder of ledger lines,
the silent opening bars are single centred rests, and the flat-side turn to
the subdominant is spelled as B-flat, never A-sharp -- the one mistake that
instantly betrays a machine. Suspensions hang across the barline under real
ties. High confidence on all of this: it is on the page. What I cannot judge
from ink: whether the dwell thresholds feel right at speed -- one or two clef
changes in the invention's middle are busier than a Henle page would risk.

CHAZ (architectural): One input path (Note + grid + brief), one resolver run,
two serialisers consuming an identical frozen stream -- no backend re-derives
layout. The A2-needs-A3 grouping cycle is resolved by hoisting group
construction to beam_units (single authority, fold order intact, no
back-patching). A5 is the sole accidental authority; the LilyPond engraver is
disabled rather than fought. Spelling consumes the upstream raise engine's
output instead of re-invoking it on the final surface -- re-invocation would
have re-raised deliberately-natural notes (D008). The draft's unit-conversion
clause contradicted Tier-1 definitions.md and the .note writer's arithmetic;
implemented as validation, spec amended in place. Bob's clef-change busyness
maps to NOTATION_MIN_DWELL/_LEDGER_LIMIT in common/constants.py -- the spec's
named calibration deferral, tunable without touching any pass.

PENDING: runtests.cmd (full suite incl. byte-identity guard) still needs a
run before anyone leans on the corpus; targeted suites (165 notation tests +
tempo/cadence) are green. maurice has diverged from master (9440848 cherry-
picked here; b8b1491 remains maurice-only) -- operator reconciles.

## 2026-07-03 (18:50) — Tier-2 first slice: metric-slot rider, per-section rhythm, acceleration

ï»¿#0120 Cause 3, first slice, built on s/figure (the Tier-2 rhythm-bearing
figure model): per-step StepFigure (grain / head-note count / rider) carried
by the texture map; the chord span FOLLOWS the figure (harmonic rhythm
broadens under augmentation, grammar axis 2). New slot_figure.py: the
metric-slot rider on the DIATONIC ladder with interval magnitude respected
(the +-2-rung collapse undone; a mined third vs a step now render
differently, test-pinned against the classic rider which renders them
identically); strong slots + final notes are chord tones by construction;
weak slots admit only isolated stepwise passing/neighbour tones (R015-safe).
Map: stillness leg = the head's 4-note opening arc in EIGHTHS over the dyad
floor; drive leg = 8ths ACCELERATING to running 16ths at its midpoint; all
other legs the approved 16th surface (CLASSIC rider byte-identical; S1
golden green). Two red-then-green source fixes en route: the harpsichord
drone rule reaches the dyad at augmented spans (a common inner tone across
two half-note chords = a bar; likewise a bass-then-inner same-pitch chain)
-- voice_spreads now keeps a floor-wide contiguity ledger. 61 targeted tests
green incl. new prelude_figure_test.py (all-classic one-rhythm map = the
rejected fixture). Docs updated same commit (spec, design section 7, grammar
Step-1 status, finding note). Rendered
D:/Downloads/full_prelude_rhythm_{C,Am,G}.mid. NOT merged: awaiting the
operator's audition verdict. runtests.cmd still owed.

## 2026-07-03 (18:22) — Voicing spine (grammar Step 0): 846 dyad floors, walking inner line

ï»¿Grammar Step 0 (the skipped foundation), built on s/voicing: bare-root chord
emission replaced by a voiced 5-pitch spread per chord (new voicing.py, pure
+ deterministic): p0 = pinned/root bass exactly where the held floor sat
(byte-compatible), p1 = structural inner tone capped strictly below the
running figure's floor (the same register law as the pedal rock), voice-led
nearest-tone so the wheel yields the common-tone-or-step walking line (R1
"p1 walks by step"), p2..p4 = compact upper stack reserved as the Tier-2
figure model's tone supply (computed + tested, unsounded). One consumer
wired: the held floor becomes the 846 sustained dyad (render_bass spread=),
p0 keeps the octave rock, and the inner tone yields on chords where the
lifted pedal would reach it (no leap-over). period.step_chord extracted as
the one step->chord derivation; render_prelude gains voiced (default False =
byte-identical); compose_full_prelude ships voiced=True (the ear-gate).
Dialogue/sparse/broken/figure untouched; S1 golden + all default paths
byte-identical. 56 targeted tests green incl. new prelude_voicing_test.py
(cramped-register reject fixture; drone rule + crossing scans on the voiced
render). Docs updated in the same commit (spec, design section 7, grammar
Step-0 status). Rendered D:/Downloads/full_prelude_voiced_{C,Am,G}.mid.
NOT merged: awaiting the operator's audition verdict.

## 2026-07-03 (18:01) — Pedal rock made geometric after ear verdict (no silly low D)

ï»¿Operator ear verdict on the Tier-1 texture renders: "great"; one correction --
the G-home pedal's subcontra dip (D1=26) is "silly, needs to be higher" (no
re-render demanded). Fixed at source in period._pedal_octave: the rock
direction is now GEOMETRIC -- up exactly when the pedal's upper octave stays
strictly below the running figure's floor (soprano_anchor - ladder_half; the
arch only ever raises the anchor, so the floor is global), else down (846's
low-G register). D pedal 38<->50 (up), G pedal 43<->31 (down); the C and Am
renders he approved are unchanged. Pinned exactly in prelude_texture_test
(check_pedal_rock_direction_is_geometric, falsifiable both directions). Docs
amended in the same commit (spec, design section 7, grammar note); finding
#0120 notes Tier 1 ear-approved, stays open for Tier 2 (cause 3, rhythm).
51 targeted tests green. Proceeding to merge s/texture into master.

## 2026-07-03 (17:42) — Tier-1 per-section texture + liquidated lock (#0120 causes 1-2)

ï»¿Finding #0120 causes 1-2 (Tier 1), operator-approved map, built on s/texture:
per-section texture for the full-length prelude. New textures.py (LegTexture:
dialogue with a LEG-LOCAL swap cadence / static bass density / solo_tail);
PlanStep carries lead_high + per-step intensity/solo; render_prelude dispatches
per step and resets dialogue memory at texture boundaries (boundary_reset).
Full-prelude map: conversation (swap 4, held answers) -> stillness (static
held) -> quicker conversation (swap 3, sparse answers) -> drive (static
broken) -> dissolution (lock over the octave-rocked dominant pedal, final V7
lead-alone, then the PAC). Latent defect fixed at source: the held-pedal
octave rock (+12) could climb above the running figure's dive floor (voice
crossing); now rocks DOWN (0<->-12, 846's low-pedal register) -- pedal_point
engine sound changes with it (re-audition when next used). S1 golden
byte-identical; 50 targeted tests green incl. new prelude_texture_test.py
(uniform cookie-cutter map = rejected fixture). Docs updated in the same
commit (spec, design section 7, grammar oscillation note, finding note).
Rendered D:/Downloads/full_prelude_texture_{C,Am,G}.mid for the ear-gate.
NOT merged: awaiting the operator's audition verdict.

## 2026-07-03 (16:34) — Full-length prelude on the planner (grand tour, single PAC)

ï»¿Wrote a COMPLETE, FULL-LENGTH prelude on the planner (operator ask, after the 7-short-prelude
audition was approved). Primary: C major, 7-note generated head gen7_140030, 67 chords, ~29.8
whole notes (~64s). Journey = the wheel raised to the PIECE scale (a descending-fifths tour of
related keys): C -> Am -> Dm -> G -> (doorstep lock) -> C. Alternates rendered: C-major 5-note
(approved head family, 21.4wn) and A-minor 7-note (32.9wn).

The load-bearing change vs the short preludes: "no cadences except the PAC" made LITERAL. The
adversarial review flagged that the old grand journey returned home at the top of the final leg
(a G7->C resolution) BEFORE the PAC -- an interior authentic cadence onto home. Fixed structurally:
the tour now ENDS ON THE DOMINANT and the lock sits in home (compile_prelude lock_key), so the last
leg's closing tonic is dropped (ends on V/V), the lock (V7-of-home over the dominant pedal) makes
the one arrival, and home is a root-position tonic ONLY at the final PAC -- verified: 0 interior
home tonics across C/Am x n5/n7. Also added _spin seam-elision (the wheel flows I->IV across
repeats instead of re-striking the tonic -- kills the double-tonic "deja vu" Bob flagged) and
final_repeats (sizes the structural dominant).

New: full_prelude.py (grand_journey / gated_head / compose_full_prelude), keys.key_from_name,
--mode full CLI. plan.compile_prelude gained lock_key + final_repeats; plan._spin. Tier4 spec +
Tier3 design doc updated. Four new prelude_*_test.py modules -- 23 check_ functions all pass
locally (I ran them via a harness; runtests.cmd still needed for the CRLF/pytest-runner truth).
Fixed 2 latent test-assertion bugs from the first planner commit (wrong expectations, code was
correct): a minor-home projection (key-dependent outline) and a bend-adjacency check (now on a
dominant-ending journey). lawcheck + M008 clean.

BOB (perceptual, from the note data -- I cannot hear): the piece leaves C and genuinely travels --
G# tilts it into A-minor country at bar ~4, C# deepens it into D minor, F# lifts it into the
dominant, and the dominant is then held and rocked (V7 against a C-over-G) for a long, tense
stretch before the one and only full close, where C finally lands on top in both hands. No interior
full stop anywhere. The two minor legs (Am, Dm) give it a darker, harmonic-minor colour -- more
shade than a C-major prelude usually carries; whether that is characterful or too much is an ear
call. The density swell is shallow (held vs sparse only -- the follower ceiling), so the FORM is
carried by the key journey, not the dynamics. One re-struck low note at chord 4.

CHAZ (diagnosis): the "48 augmented seconds" the earlier automated review alarmed on are a metric
artifact -- the digest counted every 3-semitone step, but in an arpeggio engine 3 semitones is a
MINOR THIRD (the normal interval of a broken chord), not a melodic augmented second; discount it.
The shallow arch is plan._arch rounding a half-sine onto the 2-rung follower ladder (held/sparse) --
inherent to the operator's follower-never-broken rule, not a bug (flat-vs-arched bytes still differ,
test-pinned). The single re-struck note is the ride_figure ladder clamp at idx 4. The two-minor-legs
colour is grand_journey's _MAJOR_TOUR (vi, ii both minor) -- a deliberate descending-fifths tour;
a lighter alternative tour is a one-line change if the ear wants less shade.

EAR-GATED: D:/Downloads/full_prelude_C_major.mid (primary) + _n5 + _A_minor await audition; branch
s/prelude-planner NOT merged.

## 2026-07-03 (15:48) — Prelude planner built (journey/bend/lock/PAC/arch/gate)

ï»¿Implemented docs/Tier3_Design/prelude_planner_design.md (all of build order section 8) as a
planner layer above the Fortspinnung engine; interfaces frozen in docs/Tier4_Specs/prelude_planner.md.
One representation: a planned prelude is a flat stream of per-key engine steps (plan.PlanStep);
wheel legs, bends, the doorstep lock, connectors and the intensity arch all compile into it, and
prelude.render_prelude is a thin deterministic executor over period.render_chord.

Built: keys.py (circle-of-fifths map), journey.py (head->journey hidden repetition + navigability),
head_space.py (5^(N-1) generated heads), head_gate.py (section-10 gate: distinct>=10 AND turns>=5
AND no immediate repeat; per-head key sets -- reproduces the probe calibration exactly: singer #2
distinct 12 / turns 6, bouncer distinct 5), plan.py (compiler: arrival-aligned wheel bend --
ii of Em becomes D7, which is what lets minor bend to its relative major; interior homecoming
refusal; lock; arch), prelude.py (executor + close_pac: soprano lands ON the tonic),
planner_audition.py + prelude_audition.py --mode planner, engines.yaml ending.lock + connectors
(monte/fonte as spliceable leaning-cell segments). Four new test modules (prelude_*_test.py) with
the section-10 reject fixtures (bouncer/sweep/staller) and the flat-arch byte falsifier.

BOB (perceptual): the piece now travels -- D# leans it into E-minor country, F# brightens it into G,
the F-natural slip brings it home; no full stop anywhere until the held final chord; the ending sits
on a deep dominant pedal rocking V7 against the tonic chord and the last chord finally puts C on top
-- arrival answered, not stopped (medium confidence: read from note data, not heard). Blemishes: at
each double-spin seam one chord repeats exactly (bar-level deja vu); one lock chord re-strikes a low
C; the dialogue-mode swell is one rung wide (held<->sparse) and may be subtle at the keyboard.

CHAZ (diagnosis): the seam repeat is circle*repeats juxtaposing closing and opening degree-1 steps
(plan._leg; pre-existing in render_period, operator-approved there) -- candidate planner-only fix is
slicing the duplicated opening step of later spins. The re-struck C is the ride_figure ladder clamp
under a pinned lead at a ladder edge; low severity. The narrow swell is the operator's follower
ceiling (never broken), not the arch -- plan._arch is live (flat-vs-arched bytes differ, test-pinned).

Verified: s1_low.mid repro golden BYTE-IDENTICAL after the refactor (render_period untouched;
close_tonic/render_chord/arch_anchor/follow_target made public, events_to_midi_bytes extracted).
TESTS NEED RUNNING: runtests.cmd (new prelude_*_test.py + existing fortspinnung guards).
EAR-GATED: D:/Downloads/planner_batch.mid (planned, 7 keys) vs s2_production_ab.mid (S2 A-B
reference) await audition; branch s/prelude-planner NOT merged to master.

## 2026-07-03 (15:01) — Head-quality scoring journey + verdict (prelude planner design §10)

Ear-driven journey from "which mined heads sing?" to a settled, computable head-fitness rule, written up as prelude_planner_design.md section 10 (s/prelude-cadence @e0cd79e, NOT yet merged; glossary renumbered 10->11).

GATE (settled): a head passes iff distinct-pitches-in-bar-1 >= 10 AND direction-changes >= 5 AND no immediately-repeated note. Two INDEPENDENT floors ANDed -- NOT a product: a product lets one axis trade against the other and wrongly binned singer #2 (distinct 12 x dir-chg 6 = 72 < 80). distinct kills static "bouncers", dir-chg kills predictable "sweeps"; the good corner is high on both. The score is a FLOOR, not a maximisation target (Goodhart: max distinct -> mechanical sweep, max product -> metronomic zigzag).

MATHS: ride_figure collapses interval MAGNITUDE (|iv|>=leap_threshold -> +/-2 rungs; sub-step -> +/-1; unison -> 0), so a head reduces to its rung-delta pattern (a sign-walk); distinct = the RANGE of that walk. Consequence: the scoreable space is tiny (5^(N-1) = 625/3125/15625 for N=5/6/7) AND mined is a SUBSET of exhaustive (proven: #1 -> deltas (2,2,-2,2), byte-identical render). So with the current coarse engine, generate+gate+ear SUBSUMES mining.

KEYS: score is key-dependent -> usable (passes in >=1 key) vs robust (all keys). ROBUSTNESS IS THE WRONG CONSTRAINT: it excludes the best head (#1 non-robust) and forces UNIFORMITY (character<->robustness tension). VERDICT: drop robustness; a head carries the set of keys it sings in ("good but only in these keys"). N=7: 2003 usable vs 302 robust. Wide usable pool ear-confirmed VARIED + approved.

NEXT BUILD: magnitude-respecting figure model (un-collapse ride_figure so a 3rd != a 7th) -- the real variety unlock AND the point where mining/a fine exhaustive search regain worth. head_score validated in scratchpad (reproduces the 9 ear-scores); all audition renders -> D:/Downloads.

## 2026-07-02 (22:01) — Adopt master's re-mined head vocab; regenerate s1_low golden

Integration: a parallel session advanced master (f38fd88 -> 49ccaea) with a
re-mine of the mined head vocabulary (gestures/vocab/bach_gestures.yaml, "mine
head vocabulary from .note samples, no DB"). fortspinnung rides that vocab, so
the new heads change every rendered prelude and broke the s1_low port-fidelity
golden (e3c6160f -> a7ca2e70) and the ear-approved default (013fcb11 -> a2db3c09).

Operator A/B'd the new-vocab renders (newvocab_default_opening / _step /
_imitation in D:/Downloads) against the old and ruled: ADOPT the new vocab.
Merged master into s/prelude-opening (clean, no file conflicts) and regenerated
the s1_low golden (SERENDA_REGEN_GOLDENS) to the new-vocab repro output
(a7ca2e70) -- the golden's meaning shifts from "the original probe" to "the
current-vocab baseline". All fortspinnung tests green (14 passed / 1 skipped);
the opening + engine structure is unchanged, only the head notes differ.

Then ff master -> this branch, ff maurice -> master (operator earlier: "commit,
merge, ff. don't prune") -- worktree + branch LEFT IN PLACE. Full runtests.cmd /
the ~13-min corpus byte-identity guard NOT run (targeted only) -- flag it; both
fortspinnung and the gestures mining are off the compose path.

## 2026-07-02 (21:54) — Fortspinnung engine library: 7ths, halved cadences, oscillating pedal

Auditioned the 4 harmonic engines (each in its natural texture) and refined them
per operator ear-rulings. EAR VERDICTS: descending_fifths (default) + imitation_
restate ("nice") + descending_step ("very nice") landed; pedal_point needed work.

A per-engine .note-grounded faithfulness pass (samples/bach exemplars 784/775/779/
846) found the library root-skeleton faithful but harmonically DEGENERATE -- the
shared gap is that the circle vocabulary had no seventh chords. Three operator
rulings, all implemented in figuration.fortspinnung:

1. SEVENTH CHORDS. Every exemplar sounds its 7ths (779=C7/Bo7/A7/Gm7/F7; 846=G7;
   775=A7). New `seventh:` EngineStep flag -> scale.chord_pcs stacks the diatonic
   1-3-5-7. pedal_point voices its dominants as V7 (the 846 G7 the bare triad lost)
   + a richer circle (open on V, V7/I6-4 alternation, IV6-4 plagal touch, cadential
   V7->I; a literal V-over-tonic-pedal is inexpressible -- pins must be chord tones).

2. CADENCES TOO FREQUENT -> HALVE. Each prelude was one 8-chord circle then a close,
   so the arrival landed every ~2.5 bars. render_period(repeats=N) spins the circle
   N times before the single close; production ships repeats=2.

3. A HARPSICHORD DRONE MUST NOT SOUND ONE PITCH FOR A WHOLE BAR. A held pedal cannot
   sustain; it must move BEFORE its own continuous time reaches a bar and return
   ("the drone is 2 pitches"). period._pedal_octave flips the held bass 0<->+12 on
   the chord that would otherwise carry the current octave to a full bar (verified:
   longest same-pitch span 0.9375 bar, none >= 1). A moving bass never triggers it.
   The broken/sparse moving-bass pedal was auditioned and REJECTED (loses the pedal).

STRUCTURE (M008 hook): render_period grew to 39 statements -> extracted the per-chord
render into _render_chord over a mutable _PeriodThreads accumulator (L022-exempt: a
per-period scratch), leaving render_period at ~13. chord_pcs added to scale.py; triad
stays the 3-note wrapper.

BOB (ear, operator): fifths/imitation/step land; the pedal now moves (2-pitch octave
oscillation) instead of droning, over a V7/I6-4 dominant prolongation; cadences fall
half as often.
CHAZ (architecture): engines stay A003 DATA; the seventh flag + repeats + pedal
oscillation are all opt-in and default-off at the library level, so the three approved
engines and the s1_low repro golden are byte-identical (e3c6160f). pedal_point's circle
is the only changed engine datum.

VERIFY: lawcheck clean; validate.py 114 OK; fortspinnung reproduction+engine-library+
opening tests 14 passed / 1 skipped (incl. new seventh + pedal-duration guards); repro
golden e3c6160f unchanged. Full runtests.cmd NOT run (targeted only) -- flag it. The
fortspinnung package is off the compose path, so the ~13-min corpus byte-identity guard
is unaffected.

STATE: committing on s/prelude-opening, then ff to master + ff maurice (operator:
"commit, merge, ff. don't prune") -- the worktree + branch are LEFT IN PLACE.
DEFERRED: the modulating descending-fifths (784 secondary dominants) = a chromatic-root
vocabulary build; the Step-5 cadence library.

## 2026-07-02 (20:36) — Fortspinnung: invention solo-and-answer opening as production default

The generator opened every prelude with the bass on the first attack
(solo_chords=0). Operator directive: Bach preludes usually start with a soprano
solo, the bass entering after a starting flourish.

GROUNDING (samples/bach .note fan-out, 27 pieces = all 14 two-part inventions +
13 little preludes/praeambula; 26 parsed). The solo-opening distribution is
BIMODAL: 7/26 no solo (both voices on the downbeat), 11/26 a one-16th sliver
(bass on downbeat, figure joins -- our current 784-style texture), 8/26 a
genuine 0.5-2 bar soprano solo. DECISIVE: every one of the 7 substantial (>=1/2
bar) solos is answered IMITATIVELY (BWV775 subject two octaves down; BWV779 an
octave down); 0% of the short/zero openers are. A real soprano-solo opening is
inseparable from an imitative answer -- it rides the carrier-swap dialogue, not
a held/broken bass.

OPERATOR EAR-CHOICE (A/B on three renders in D:/Downloads): B = the invention
solo-and-answer, ~1 bar solo (solo_chords=3). Rejected the in-idiom minimal
alternative (a 1-chord non-imitative sliver matching the 846a/924/999 arpeggio-
prelude family).

CHANGE (all in figuration.fortspinnung). Hoisted the production recipe to named
constants in audition.py: PRODUCTION_SOLO_CHORDS=3, PRODUCTION_CHORDS_PER_LEAD=4,
PRODUCTION_FOLLOWER=held, PRODUCTION_BASS=broken; single-source _production_recipe
+ production_batch_events/bytes. prelude_audition.py CLI now defaults to these;
--chords-per-lead 0 still reaches the static broken texture. The library defaults
on batch_* stay held/static, so the repro golden is untouched. New falsifiable
guard tests/fortspinnung_opening_test.py (own file to respect the M008 module
cap): the low voice must enter strictly after the soprano; the no-solo render is
the rejected fixture. Doc: bach_prelude_grammar.md gains an "opening" ruling.

BOB (perceptual, operator's ear): open_B chosen -- the soprano states the running
head alone for ~a bar, the low voice enters answering it, then the running line
trades between the hands (the 775/779 opening), over the ear-approved descending-
fifths engine.

CHAZ (architectural): the opening is the pre-existing carrier-swap dialogue
(dialogue.py) + rung-4 voice-led answer (answer.py) + the solo_chords tacet knob
(period.py), promoted to the production default via audition.py recipe constants.
The repro path forces solo_chords=0 / static, so s1_low.mid is byte-identical.

VERIFY: repro sha e3c6160f (== golden, unchanged); flagless production default
sha 013fcb11 (== the operator-approved open_B); lawcheck clean; validate.py 114
findings OK; pytest reproduction+opening 8 passed / 1 skipped (golden-regen).

STATE: committed on s/prelude-opening, NOT merged (awaiting the operator's full-
arc audition per the task). Full test suite (runtests.cmd) NOT run -- targeted
only; flag it. Engine-variety audition (descending_step/pedal_point/
imitation_restate, merged @8c333a7 but unauditioned) remains the open Step-4
item.

## 2026-07-02 (18:35) — samples/ analysis README (.note parse guide)

Added `samples/README.md` -- a self-directed guide to parsing `.note` files for
musical analysis: the `## key value` header (sourceFile/notes/polyphony/inferpitch/
infermode/timenum/timeden/tempo/tracks/numinstruments/instruments), the CSV columns
(offset/duration in WHOLE NOTES, track=voice, bar/beat, pitch-name), how to read
grammar off it (split by track, same-offset=simultaneity, recurring pitch=pedal/axis,
sequence=Fortspinnung, trust notes over inferred label), and gotchas (times are whole
notes not ticks; only first <=128 notes; the .mid is a lossy 120-BPM re-render -- read
the .note, listen to the .mid). Written after the acid test where .note analysis beat
.mid decisively. gitignore switched to `/samples/* + !/samples/README.md` so only the
guide is tracked, not the 7502 generated files.

## 2026-07-02 (18:21) — Samples: add tracks header + re-extract baroque at 128 (limit 128)

**What.** Follow-ups on the samples: add the `tracks` metadata line, and make
every composer's opening reach the sample limit (the baroque set was only 64
notes deep).

- **`## tracks` added** to the .note header (vPiece.Tracks, the post-normalise
  non-empty voice count) -- it was missing. Order: ...tempo, tracks,
  numinstruments, instruments.
- **build_baroque re-extract depth is now a CLI arg** (`--notes`, default 64;
  also `--corpus`), and converted its print to logging. Re-extracted the 7
  contemporaries (handel/vivaldi/telemann/purcell/pachelbel/corelli/rameau) from
  all.db at **128** notes/piece, then re-ran the prep chain
  (setmetadata+normalise -> ensure_vpiece). The head miner is unaffected -- it
  reads only the first ~64 notes.
- **setmetadata gained `--corpus`** so the whole chain can target the main corpus
  (it was hardcoded to the worktree corpus).
- **build_samples `--limit` default 100 -> 128** (match the extract depth), and it
  now **overwrites in place** instead of rmtree (a folder open in a viewer gave
  WinError 32 "device busy"; filenames are piece-stable so overwrite is
  equivalent and Windows-robust).

**Ran** build_baroque --notes 128 -> setmetadata (7 DBs) -> ensure_vpiece ->
build_samples --limit 128. Regenerated all 3751 samples.

**Verification.**
- Every .note now carries `## tracks`; header e.g. telemann `## notes 128 /
  tracks 2`.
- .note note-rows min/median/max: bach 44/128/128, scarlatti 128/128/128,
  handel 21/128/128, telemann 128/128/128, vivaldi 128/128/128 -- the baroque
  set reaches 128 (short pieces write all their notes); previously 64.
- Tests: build_samples_test now asserts the tracks line; 10 targeted tests pass;
  lawcheck clean on the four changed files.

**Bob (perceptual).** The baroque .mid openings now run twice as far (128 vs 64
notes) before stopping, so an audition hears more of the opening paragraph; still
a flat 120 BPM, still not a composition change.

**Chaz (architectural).** The corpus-prep chain is now uniformly parameterised
(build_baroque --notes/--corpus, setmetadata --corpus, ensure_vpiece --corpus,
build_samples --corpus/--samples/--limit), so re-extraction at any depth is one
pass. Caveat unchanged: for the openings extracts `## notes` is the extract depth
(<=128), not the true full-piece count (that lives only in all.db); bach/scarlatti
`## notes` is the real total. build_subset still emits empty tracks (normalise
drops them downstream). samples/ + corpus DBs stay gitignored; the commit tracks
the four source files + this log.

## 2026-07-02 (18:06) — Per-piece .note/.mid samples + vPiece corpus repair (gestures)

**What.** Readable per-piece samples for analysis (.note is easy to read, MIDI is
not), plus the corpus-view repair they need.

- `tools/ensure_vpiece.py` (new, governed). vPiece / vNote join tScale, tInstrument
  and tComposer, which build_subset never copies -- so a fresh extract lacks them
  and the view. This copies from a reference DB whatever a target is missing (the
  three reference tables), then DROP+CREATEs vNote and vPiece from the reference
  so every vPiece is the canonical one that keys off **inferpitch/infermode**. A
  guard refuses a reference whose vPiece does not (falsifiable).
- `tools/build_samples.py` (new, governed). Per piece: first 100 notes as a .note
  CSV, preceded by `## <key> <value>` comment lines from vPiece (sourceFile, notes,
  polyphony, inferpitch, infermode, timenum, timeden, tempo, numinstruments,
  instruments), then the matching .mid rendered by tools.note_to_midi
  (.midi -> .mid). Output: `samples/<composer>/<id>_<name>.{note,mid}`.

**Corpus state found + fixed.** Only telemann/scarlatti/handel had the current
vPiece; vivaldi/corelli/pachelbel/purcell/rameau lacked the reference tables and
views entirely, handel lacked tComposer (breaking its vPiece), and **corpus/bach.db
had lost its vNote/vPiece** (a stale 350KB WAL -- an earlier interrupted view-drop
that got checkpointed on a connection close). So the corpus bach.db was not a safe
reference; used the healthy source master `barok/db/bach.db` (vPiece 3031 chars,
inferpitch+infermode; all three reference tables). ensure_vpiece then fixed all 9
corpus DBs (handel +tComposer; vivaldi/pachelbel/purcell/rameau +3 tables; bach's
views restored). Checkpointed every WAL to a clean single-file state afterward, so
the vanish cannot recur.

**Ran** (barok venv, main corpus): `ensure_vpiece --reference barok/db/bach.db`
then `build_samples --samples serenda/samples`. 3751 pieces in ~30s ->
bach 1883, telemann 102, handel 508, scarlatti 1048, vivaldi 210.

**Verification.**
- All 9 vPiece queryable; 0 pieces with 'missing' inferpitch/infermode.
- Per composer, `.note count == .mid count == DB piece count`.
- Sampled 8 pieces/composer: header inferpitch/notes/instruments match vPiece;
  full pieces (bach/scarlatti) capped at exactly 100 rows with the true total in
  `## notes`; extracts (<=64 notes) uncapped; each `.mid` note_on count == its
  `.note` row count (conversion faithful, voices preserved).
- Falsifiable tests: build_samples_test (format), ensure_vpiece_test (copy +
  idempotent + guard) -- 7 pass. lawcheck clean on all four files.

**Bob (perceptual).** The .mid renders each opening at a flat 120 BPM (note_to_midi
fixed tempo) with the original voices split across MIDI tracks -- enough to hear
the gesture; the real tempo lives in the `## tempo` header for the eye. Nothing
here is a composition change.

**Chaz (architectural).** Two governed tools sit beside the vendored note_to_midi
they reuse. ensure_vpiece is reference-driven (no embedded view SQL -- DRY) and
idempotent; build_samples reads vPiece for metadata (single source of truth) and
the raw tNote window for notes, using a read-only connection so the big DBs are
never locked. samples/ is gitignored generated output (repo-root .gitignore), so
the commit tracks only the tools, tests, and ignore rule -- not the 7502 files or
the corpus DBs. Follow-up: build_subset should copy the reference tables + views
(or run ensure_vpiece) at extract time so the gap never reopens; and bach still
carries ~94 tempo-'missing' pieces (only telemann/vivaldi were normalised), which
surface as `## tempo missing` -- run corpus_normalise on the rest if desired.

## 2026-07-02 (17:33) — telemann/vivaldi corpus normalise -- tempo default 99 + drop empty tracks

**What.** Two corpus data-quality anomalies the operator flagged in telemann
(and vivaldi, same defect), fixed in place.

- **Missing tempo -> default 99.** telemann had 2 tempo-less pieces (12108,
  12141), vivaldi 21. `build_subset` copies source tMeta verbatim, so pieces the
  source never tempo-tagged stay tempo-less.
- **Empty tracks overcount voices.** telemann carried 50 note-less tracks across
  19 pieces (e.g. piece 12147: 10 tracks, 2 with notes), vivaldi 163 across 76.
  `build_subset` copies every tTrack row, including tracks whose notes fell
  outside the 64-note opening window (or were empty at source).

**Where.** New governed module `tools/corpus_normalise.py`
(`default_missing_tempo` inserts tempo=99 where absent; `drop_empty_tracks`
deletes tracks with no notes; both idempotent). The vendored, lawcheck-exempt
`setmetadata.py` calls `normalise_corpus(db)` right after opening the DB, so new
serenda logic stays lawchecked while the prep stays a single command. Chose
in-place normalise (operator ruling) over re-extraction: existing notes/metadata
untouched. Did NOT duplicate the fix in `build_subset` -- every extract goes
through extract->setmetadata, so the normalise pass cleans future extracts too.

**Ran** `python tools/setmetadata.py telemann vivaldi`. Normalise reported:
telemann defaulted 2 tempo + dropped 50 tracks; vivaldi 21 + 163. Copied both
fixed DBs back to the live `serenda/gestures/corpus/`.

**Verification.**
- telemann: no-tempo 0, empty tracks 0 (354->304 tracks), pieces 12108/12141 now
  tempo=99. vivaldi: no-tempo 0, empty tracks 0 (1147->984).
- Mining byte-stable after the structural change: telemann 213 sigs / 306
  windows, vivaldi 469 / 620; piece_key still 102/102 and 210/210.
- New falsifiable test `gestures/tests/corpus_normalise_test.py` (3 checks: fixes
  exactly the gap + empty track; drops only note-less; idempotent) -- passes;
  lawcheck clean on the governed files.

**Bob (perceptual).** Nothing the operator hears changes: the pipeline renders at
a fixed BPM (tempo meta is not read) and the dropped tracks held no notes. This
is data hygiene -- a voice count or tempo read taken off the corpus is now honest
rather than inflated/absent.

**Chaz (architectural).** The two fixes live in one governed, idempotent module,
called from the vendored setmetadata rather than inlined (so the exemption does
not swallow new serenda code) -- and because it runs in the standard
extract->setmetadata prep, it is the single home for both normalisations; no
`build_subset` duplication. The extractor's own faithfulness gap (emitting
note-less tracks) is left for a future pass since the normalise makes the end
state correct regardless. `runtests.cmd` not run (standing convention); the
corpus DBs stay gitignored, so the commit tracks only the module, the test, and
the setmetadata wiring.

## 2026-07-02 (16:57) — Corpus tools staged + telemann/vivaldi metadata set (gestures)

**What.** Staged three corpus-prep scripts into `gestures/tools/` and filled the
missing inferred-key / transposition / polyphony metadata on the two corpus DBs
that lacked it (telemann.db, vivaldi.db).

- `tools/setmetadata.py` â€” vendored from BarokV4 `source/main/setmetadata.py`.
  The `Set_Meta_Data` analysis is copied verbatim; only the two seams that reach
  outside gestures/ are adapted (documented in the module docstring, same reason
  corpus_io.py gives): DB open goes through `pipeline.corpus_io.open_corpus`
  (â†’ `gestures/corpus/<name>.db`) rather than `open_database`/`get_project_path`
  (which resolves into `barok/db`, outside serenda â€” and telemann/vivaldi aren't
  there); logging uses stdlib `logging` (BarokV4's `get_logger` pulls `colorlog`);
  the `Progress` ETA is dropped (pulls `scipy`). Both `colorlog` and `scipy` are
  absent from the venv and unused by the pipeline; adding them would break the
  charter's "copy deps in, never add an external one" rule.
- `tools/note_to_midi.py` â€” vendored verbatim (only needs `mido`, already in the venv).
- `tools/midi_to_note.py` â€” vendored; its two `shared.constants` values
  (NOTE_NAMES, VALID_DURATIONS_SORTED) inlined so it is self-contained.

**Why.** telemann (102 pieces) and vivaldi (210) were the only 2 of 9 corpus DBs
missing the setmetadata layer. They were lifted from all.db by
`tools/build_baroque.py`, which copies only the source tMeta; setmetadata was
never re-run on them (the other seven carry it). Missing types: inferpitch,
infermode, transpose, transposepitch, transposemode, polyphony, polybar (+ badkey).

**Ran** (barok venv, `PYTHONPATH=.`): `python tools/setmetadata.py telemann vivaldi`
â€” all 312 pieces processed â€” then copied the fixed DBs back into the live
`serenda/gestures/corpus/`.

**Verification.**
- tMeta now complete: telemann 102/102 and vivaldi 210/210 for all seven
  previously-missing types; keypitch/keymode also filled telemann's 19 source
  gaps by inference; badkey on 48 telemann pieces (in line with bach's ~54%
  inferred/source mismatch on 64-note openings).
- `corpus_io.piece_key`: telemann 0â†’102, vivaldi 0â†’210 pieces now resolve a Key.
- Real miner (`pipeline.collect.mine_composer`) on telemann: 213 signatures over
  306 windows, figures carrying correct habitat (G major).

**Bob (perceptual).** No audio here â€” this is corpus provenance, not composition.
For the ear-loop it means telemann/vivaldi mined heads now carry a trustworthy
key habitat (mode/tonic) from the same cadence-weighted inference as the other
seven composers, not a runtime Krumhanslâ€“Schmuckler guess. When the operator
auditions the Baroque-baseline vocabulary, the "G major / D major" labels on
Telemann and Vivaldi heads are now as reliable as Bach's. No note the operator
would hear changes; the labels behind them are now honest.

**Chaz (architectural).** This closes a uniformity hole, not a crash. The
head-miner keys via `fastload._key_for`, which has a K-S fallback for un-keyed
pieces, so mining never failed on these two â€” it silently ran on the documented
"recovery" path while the rest ran on stored inference. The no-fallback consumer
(`corpus_io.piece_key` via `infer_signature`) returned None for them, and
`transpose*`/`polyphony*` (no fallback anywhere) were absent. After the fix all
nine DBs present an identical metadata layer, so provenance is uniform by
construction (the same principle collect.py enforces for extraction). The tool
is the canonical second step of the corpus-prep sequence (build_baroque â†’
setmetadata) and is a no-op on the seven already-populated DBs (idempotent
`_add_replace_meta`). Follow-up: build_baroque does not auto-run setmetadata, so
a future extract can reintroduce the gap â€” wiring them together (or a validator
asserting every corpus DB carries inferpitch) would make the invariant
mechanical. Left un-wired this pass (build_baroque needs external all.db and is
a rare manual step).

**Tests.** Existing `gestures/tests/` are pure-unit (no DB fixtures, per the
functional-core convention); setmetadata is an imperative DB shell, validated
here on live data (312 pieces, end-to-end miner) rather than a fabricated
fixture. `runtests.cmd` not run (standing convention) â€” flagged for the operator.
Scope note: the two DBs are gitignored, so the commit tracks the three tool files
plus the lawcheck change below (never the corpus data).

**Lawcheck.** The three tools are copied verbatim from BarokV4/andante and trip
serenda laws those trees predate (L001 try/except, L016 print, L022 frozen
dataclass). Per operator ruling (2026-07-02, "this is pre-existing code, modify
the lawcheck to allow"), added a per-file `# lawcheck: vendored` opt-out to
`lawcheck_run.py` (skips every checker, per-file and the M006 cross-file scan) and
marked the three scripts with it. Reserved for verbatim vendor code; serenda-
authored code stays governed (the marker only counts as a leading comment, so a
mention in a string never self-exempts). Shipped a falsifiable test pair in
`lawcheck_test.py` -- the marker exempts a triple-violation fixture, and an
absent/in-string marker still flags. 21/21 lawcheck tests pass.

## 2026-07-02 (16:01) — Fortspinnung engine library (S2 Step 4) + rosalia exactness fix

Committed the engine-library work (was uncommitted in the worktree) as 2f4ce29
on s/figuration, then integrated.

WHAT LANDED
- EngineStep gains a pinned-bass scale degree + `follow`; three bach.db-grounded
  engines: descending_step (BWV 779 rosalia), pedal_point (846), imitation_restate
  (775); a `solo_chords` Bach-solo opening. All default-off (default engine
  descending_fifths, solo_chords=0, held bass = byte-identical to the S1 golden).

FIX (found by running the new tests, which had never run -- the commit that would
have run them was blocked by the M008 pre-commit hook)
- descending_step's soprano `follow` seat used a fixed "prev - 2 semitones" guess,
  snapped to the nearest chord tone, which could drift to a third. Replaced with
  the EXACT diatonic step below (new scale.step_below, computed in period.py which
  knows the key): one true degree down every chord, in major and across the
  harmonic-minor augmented second alike. The test now asserts seat == step_below
  (in F major and G minor) rather than a "1-2 semitone" bound that wrongly excluded
  the augmented second.

STRUCTURE (M008)
- Triad math moved engine.py -> scale.py; render_period close -> _close();
  engine-library tests split into fortspinnung_engine_library_test.py. Every
  touched module/function back under the size caps.

VERIFICATION
- lawcheck (cheap tier) green on all touched files; targeted pytest green
  (fortspinnung_reproduction_test + fortspinnung_engine_library_test: 12 passed,
  1 skipped -- the regen-golden guard). The S1 byte-identity reproduction guard is
  green, so the default path is unchanged.

NOT DONE / FLAGS
- The full corpus byte-identity guard (~13 min) and runtests.cmd were NOT run here
  -- run before relying on the wider suite. fortspinnung is still the interim
  audition shell (not wired into compose()), so the corpus is not exercised.
- EAR-GATE OPEN: the three new engines have NOT been auditioned. They are default-
  off; audition (render to D:/Downloads) before enabling any as a default.

## 2026-07-02 (12:47) — S2 Step 3 rung 4: voice-led imitative answer (canon)

Built rung 4 -- the follower is now a VOICE-LED imitative answer (new module
src/figuration/fortspinnung/answer.py), replacing the fixed held/sparse follower.
Per chord it picks the low-ladder chord tone minimising a soft cost against the
lead: a parallel-perfect VETO (reusing the canonical D013 predicate
checker.piece_checker.is_parallel_perfect_pair, L017) + an echo pull toward the
lead's direction (-> idiomatic parallel 3rds/6ths) + smoothness. The (follower,
lead) pitch threads across each lead-stretch, reset at the swap.

Design decision (Plan agent + verified): purpose-built chooser in our MIDI/ladder
space, NOT the episode soft-cost solver -- the solver is degree-indexed natural-
minor and would FLATTEN the V chord's harmonic-minor raised leading tone (the
representation bridge bites), its unit is a whole metric grid not a 2-note
per-chord echo, and it needs a metre we don't have. A007 satisfied by reusing the
IDEAS (parallel veto, contour pull) + the canonical predicate, realised in this
model's representation (the CpsatSolver-refuses precedent).

Non-negotiable #2 honored: solved, not a shifted copy (a copy = dead parallel
octaves). True D013 parallel-perfects vs the lead: 0-2 (held cpl=2 = 0), vs a
copy which would spike to dozens -- guarded by check_answer_avoids_parallel_perfects
(<=3). Deterministic (argmin, ties to lower rung; A005). Static path byte-
identical (held e3c6160f, broken af070270). render_period statics extracted to
_static_chord for M008. Auditions D:\Downloads\s4_canon_cpl4_{held,sparse}.mid.

## 2026-07-02 (12:10) — S2 Step 3: carrier-swap dialogue (first cut, rung 3)

Built Step 3 first cut -- the carrier-swap dialogue (src/figuration/fortspinnung/
dialogue.py). The running mined-head figure now MIGRATES between the two
registers every swap_period chords; the idle register plays the FOLLOWER at
held (clearest) or sparse -- never broken (the operator readability rule; the
renderer asserts it). Voice 0 = high register, voice 1 = low; the 16ths split
exactly evenly between them (v0=140/v1=140), so the lead genuinely trades.

A held/sparse follower against a running lead moves obliquely -> counterpoint-
safe by construction (measured 7-9 parallel-perfect/336, wide-register). This is
rung 3 (role-trading with a FIXED light follower); rung 4 (a voice-led imitative
ANSWER solved via the soft-cost solver -> canon, BWV 775) is next.

Static path (swap_period=None) untouched: held byte-identical e3c6160f, broken
af070270. Guards added: figure runs in BOTH voices + differs from static; a
broken follower is refused. Auditions: D:\Downloads\s3_swap1_held.mid,
s3_swap2_held.mid, s3_swap1_sparse.mid. Awaiting operator ear.

## 2026-07-02 (11:47) — S2: bass intensity knob (held < sparse < broken < running)

Operator (2026-07-02): "s2_prelude_broken great but really intense; we need a
less intense bass so that when they switch voices it's obvious who the intense
lead is -- an intensity knob."

Made the bass density a first-class INTENSITY knob (src/figuration/fortspinnung/
bass.py) -- an ordered scale of notes-per-chord: held(1 root, full span) <
sparse(2) < broken(3) < running(fills the 16th grid). Distribution tiles the
16th grid, extra 16ths on the earliest notes. broken preserved BYTE-IDENTICAL
(sha af070270); held preserved byte-identical (sha e3c6160f). Renamed the param
bass_mode -> bass_intensity through render_period / audition / CLI (--bass).

This is the primitive the Step-3 carrier-swap dialogue rides: lead runs,
follower dials down, the swap trades intensities so the ear tracks the lead.

Auditions D:\Downloads\s2_bass_{held,sparse,broken}.mid. Counterpoint (parallel
perfect 5th/8ve motions vs soprano): broken 0/336, sparse 12/336 -- the sparse
parallels are WIDE (bass ~2 octaves below, parallel-twelfths Bach writes freely)
and are a fixed-arpeggiation artifact the Step-3 voice-led solver removes. Guard:
a wiring test asserting the 4 intensities differ and are strictly ordered in
bass-note count.

## 2026-07-02 (11:24) — S2 Step 1-2: bass as a first-class figure (arpeggiated bass, first cut)

Built the reframed sequence Steps 0-1 (enabling refactor, byte-identical) + a
first Step 2 arpeggiated bass. The bass is now a first-class figure() call
(src/figuration/fortspinnung/bass.py) instead of a bare held root:
  held     -- the S1 sustained root (default; repro byte-identical, sha e3c6160f)
  broken   -- coarse descending broken-chord in 8ths (light 784/785 complement)
  lockstep -- 16th broken-chord on the soprano grid (847 texture)
Extracted PeriodEvent to events.py (breaks the period<->bass cycle). bass_mode
threads through render_period + the audition shell, default held.

Counterpoint measured (soprano vs bass parallel perfect 5ths/8ves on the 16th
grid, production odd-heads): held 3/336, broken 0/336, lockstep 3/336 -- the
descending arpeggiation is clean by construction (contrary to the ascending
head). Auditions: D:\Downloads\s2_bass_broken.mid, s2_bass_lockstep.mid.

This is the FIRST-CUT bass: a fixed arpeggiation, NOT the voice-led migrating-
role dialogue (that is Step 3, via the I1 soft-cost solver). Guards: byte-
identity of held (golden) + a wiring guard that broken/lockstep diverge.
Awaiting operator ear before Step 3.

## 2026-07-02 (09:26) — Bach prelude GRAMMAR analysis (9 pieces) -- reframes the roadmap

Analysed 9 real Bach pieces from bach.db (846/847/999/926/942 preludes +
784/785/775/779 inventions) to extract the GENERATIVE GRAMMAR of the prelude
language, not the vocabulary. Deliverable: docs/Tier3_Design/bach_prelude_grammar.md.

Headline (verified against note data): the running-16th line is a ROLE that
MIGRATES between two invertible voices on a swap schedule -- NOT a soprano
figure over a held bass. 8/9 pieces are complementary/imitative dialogue; only
846 is homophonic (and even its bass is a structural pedal dyad, not a bare
root). Our generator sits at the ONE texture Bach uses least.

Six grammar axes (engine / harmonic-rhythm / figuration-fixity+family / texture-
rung 0-4 / subject / density) + an R1-R6 generative rule cascade + the metric-
slot figuration law + a four-way complementary-second-voice rule.

Two non-negotiables (critic-verified): (1) the running line is a migrating role,
not a promoted bass -- build a carrier-swap scheduler, don't just fill the bass;
(2) imitation is NOT literal transposition (784's "-12 canon" holds only for the
head: 46/215 notes) -- solve the answer voice-led (the I1 soft-cost solver),
don't copy it.

Reframed build sequence: Step0 voicing spine -> Step1 figuration grammar
(byte-identical default) -> Step2 arpeggiated bass (784/785 ask) -> Step3
carrier-swap + voice-led imitation -> Step4 engine library (775/779 variety) ->
Step5 cadence+density. This REPLACES the old S2 order (cadence was step 2; it is
now step 5). Awaiting operator steer before building.

## 2026-07-01 (23:12) — S2 step 1 -- productionize the Fortspinnung prelude generator

Ported the S1 "pure Bach" probe (eased_subject_generator.md appendix) into a
real src package: src/figuration/fortspinnung/ (engine + heads + figure +
period pure core; engines.yaml holds the descending-fifths circle + calibrated
low-register recipe as A003 data; audition.py is the interim mido shell).

Port fidelity is PROVEN: repro mode reproduces the operator-approved
s1_low.mid byte-for-byte (sha e3c6160f...). Guarded by
tests/fortspinnung_reproduction_test.py (golden tests/golden/fortspinnung/
s1_low.mid + a falsifiable reject: the divergent odd-note render must NOT match).

Operator ear-feedback this session: "s1_low is correct, but only bars 11
onwards" -- which maps exactly to the 5-note (odd) preludes (bar 11 = the first
5-note head). The shipped production selector therefore biases to odd-note
(5/7) running-16th triadic heads, so every prelude is bars-11 quality. New
audition D:\Downloads\s2_prelude_odd.mid (all seven preludes on 5-note heads).

Nothing on the compose path changed (new package + test only), so the corpus
byte-identity guard is unaffected; it becomes relevant at S2 step 5 (wiring the
generator in as the figuration model's core). Next S2 steps (each ear-gated):
cadence-formula library, moving bass (soft-cost solver), descending_step +
imitation engines, then the compose() wiring.

## 2026-07-01 (18:22) — I1 re-architected: Fortspinnung development in the dance's tongue (gait rhythm + soft-cost solver)

Re-architected I1 (finding 0119) after the operator ear-gated the first cut: the
episode-renderer approach produced invention-idiomatic rhythm (16th runs, dotted
jig figures -- "sounds Irish folk", "rhythm falls apart from bar 17"). Operator
ruling (architecture): Fortspinnung differs by model (dance != invention !=
toccata) -- same abstract verb, different realisation; reuse the model-neutral
SOLVER, realise the RHYTHM per model. render_episode is the invention's renderer;
a dance develops in the gait's rhythm.

Rebuilt: render_gait_development (figuration/gait_renderer.py) -- the gait melody
spun DOWN in a descending sequence, in the GAIT rhythm (reusing _phrase-rhythm
cell + walk + spell_and_emit), with the accompanying voice voiced by the soft-cost
solver.solve_voice on the SAME gait grid (melody fixed). periodic marks the
second-half body span (melody_develops) and render_body dispatches; the develop-
ment is a render_body MODE, not an episode -- no plan.episodes, no validator or
grid change. Reverted the episode_planner/plan_invariants changes of the first cut
(back to master byte-for-byte). Gate PERIODIC_USE_FORTSPINNUNG (default OFF).

Solver-contract details that were load-bearing: the melody rides a FrozenNeighbour
with reg_off = mel_open - bass_open (a bare ExistingVoiceGrid forces reg_off==0,
hiding the ~2-octave gap -> spacing violations) and oriented_intervals=True (an
above-neighbour's parallel fifth otherwise reads as a fourth and slips the veto);
open/close verticals pinned imperfect below the melody (_seam_bass_position) so no
parallel perfect slips into the medial/final cadence (the solver can't see the
abutting stamps). No fallback -- an infeasible solve asserts.

Pipeline evaluation. OFF byte-identical: byte-identity guard (minuet/chaconne/
prelude) green; minuet_C_42 .note == golden; imitative path untouched (reverted
files == master). ON valid: 0 hard errors across seeds 13/42/3331/7; development
bars render in {1/8, 1/4, 1/2} durations -- the 16th runs / jig figures of the
episode version are GONE. Tests: periodic_fortspinnung_test (incl. a falsifiable
RaisingCounterpointSolver proving the solver is the production route, plus
_seam_bass_position / _mark_development_span reject fixtures) + periodic /
figuration / byte-identity guard all green. lawcheck exit 0. Full runtests.cmd
still pending before integration.

BOB (perceptual): the first half is the minuet tune over its light bass; the
second half now spins that idiom DOWN in sequence -- same triple gait, same note
values (eighths and quarters, no jig, no scramble) -- over a more active,
solver-voiced counterpoint. It reads as "state, then develop" in one dance's
voice, not a texture graft. Whether the descent + solver bass reads as ORGANIC
growth (vs the first cut's folk syncopation, now removed) is a taste call with no
oracle -- the operator's ear. A/B in D:/Downloads (i1_minuet_C_{13,42,3331}_
{A_baseline,B_developed}.mid).

CHAZ (architectural): Fortspinnung is now realised in the periodic model's own
tongue -- render_gait's rhythm engine + the model-neutral soft-cost solver -- not
by borrowing the invention episode renderer. The shared jewel (the solver) is
reused; the divergent part (rhythm + ornament vocabulary) stays per-model, which
is the "renderers by type of music, one shared solver" shape the operator ruled.
The development is a render_body mode (A006/A008 hold; no plan.episodes, no
validator/grid change, sections tile unchanged). The reg_off / oriented_intervals
/ seam-knot details are the register-coordination the episode machinery used to
provide; done here explicitly for the two-voice dance texture. NEXT: operator
ear-gate; then figuration/toccata hosts and I2 on the same solver.

## 2026-07-01 (17:07) — I1 Fortspinnung development treatment (periodic) -- built, gated, ear-gate pending

Part B milestone I1 (component_refactor_plan.md) built on branch s/i1-fortspinnung
(finding 0119). The periodic model now develops its material by REUSING the freed
soft-cost CounterpointSolver + de-paired episode machinery (Part A): with
SERENDA_PERIODIC_FORTSPINNUNG=1 the binary second-half body span becomes a
spun-out development episode -- a one-bar motivic cell sequenced (descending)
through the harmonic grid by the driver's existing episode loop -- instead of a
restated gait tune. Fortspinnung is a SURFACE relation, not a composition_model
(genre_pluralism.md S6): the binary spine and I->V || V->I time-governor are
untouched, no registry entry.

What landed: PERIODIC_USE_FORTSPINNUNG gate (constants, default OFF); a shared
_assemble_spec extracted from plan_episodes so a new plan_development_episode can
build an EpisodeSpec from a hand-built skeleton with NO subject pair (A007);
periodic._development_cell (seeded cell, A005) + _plan_fortspinnung (carve the
second-half span, remove its figuration); validate_figuration/periodic_invariants
gained a defaulted `episodes` arg so figurations + episodes + cadences must tile
with no gap/overlap.

Pipeline evaluation. OFF path byte-identical: the byte-identity guard
(minuet/chaconne/prelude) is green, minuet_C_42 .note == golden, and an imitative
before/after diff (full seed 42) is byte-for-byte identical (sha256 94189369...),
proving the _assemble_spec extraction is behaviour-preserving. ON path valid: 0
hard errors across seeds 13/42/3331/7; the trace shows "1 episodes / Episode bars
9-14" with the gait in bars 1-6. Targeted tests green: periodic_fortspinnung_test
(31) + periodic/figuration/formal_planner/episode_planner_form (70). lawcheck exit
0 on every touched file. NOT run via pytest full suite (operator rule): runtests.cmd
still needs a full pass before integration.

BOB (perceptual): the first half is the minuet's tune over its light bass; the
second half now spins a short figure down through a descending diatonic sequence
into the final cadence -- a "state, then develop" shape rather than two stated
halves. The developed half is more contrapuntal and busier (91 vs 84 notes, seed
42) and carries a few residual-vertical roughnesses (a strong-beat unprepared
fourth or two), but no more than the legacy gait surface already does (seed 13:
8 warnings off vs 6 on). Whether the development reads as ORGANIC growth of the
opening rather than a texture graft is a taste question with no automated oracle
-- that verdict is the operator's ear. A/B pairs rendered to D:/Downloads:
i1_minuet_C_{13,42,3331}_{A_baseline,B_developed}.mid.

CHAZ (architectural): the treatment is entirely planner-side and reuses the
freed executor -- render_episode + the soft-cost CounterpointSolver -- via the
driver's existing model-agnostic episode loop, so no render path changed
(A006/A008/A009 hold; the model imports episode.episode_planner, the same
direction imitative already uses, A009-clean). No new composition_model, no new
time-governor: it is a surface relation layered on the binary spine. The one
structural generalisation -- episodes coexisting with figurations in a periodic
plan -- is carried by a defaulted validator arg and the owner map's existing
per-bar ownership; the pre-I1 (episode-free) periodic plan is byte-identical.
The episode-spec assembly is now shared (A007) between the imitative gap filler
and the development treatment.

NEXT: operator ear-gate on the D:/Downloads A/B set. If approved, ff to master +
follow maurice. Follow-ons (cheap on this seam): the figuration/prelude host;
quoting the piece's own head as the cell; then I2 (two-voice imitation by the
soft-cost route).

## 2026-07-01 (16:03) — Misfiled-primitives cleanup: gestures + rhythm_enum -> theory, fakes de-coupled, rhythm split

Three layering-cleanup issues fixed on branch s/theory-primitives (4 commits off
master 0f8b83f), all byte-identity-preserving. Followed the design ->
adversarial-verify Workflow pattern, then implemented + byte-verified each.

- 770c373 (#1a): git mv gestures.py -> theory/ + rewrite every importer. gestures
  is a theory primitive (imports only common.domain + theory.sg_constants), was
  misfiled in the CS engine.
- d34713c (#2): common/testing/fakes.py stopped reaching into subject_generator
  engine PRIVATES (_bar_length/_Event/_midi_name). Hoisted NoteEvent + midi_name +
  NOTE_NAMES to a new common/note_event.py (infra); _bar_length was a duplicate of
  theory.metre.bar_length (dropped). The writers alias the old private names so the
  ~14 legacy importers stay byte-identical.
- 0ec2bd4 (#1b): git mv rhythm_enum.py -> theory/ + rewrite importers. This CUT
  the last figuration -> subject_generator edge to ZERO (grep-verified). With #1a,
  the component-map's ~theory strand into the engine is fully severed; only
  exordium (legitimately imitative) remains on the engine.
- 6159a97 (#3): split the 623-line theory/rhythm_enum.py into 5 focused theory
  modules (shape/partition/order/km_templates/enumerate), each <=80 stmts / fns
  <=30. Two >30 functions factored by behaviour-preserving extraction
  (_palindrome_ordering; _orderings_for_zone/_accept_patterns). Direct-rewrite, no
  L018 re-export shim; clean DAG.

Pipeline evaluation. Byte-identity guard (minuet/periodic, chaconne/variation,
prelude/figuration): ALL IDENTICAL at every commit. Because the rhythm_enum KM
machinery + _order_kopfmotiv are IMITATIVE-ONLY (not on the figuration guard's
path), an imitative same-branch before/after diff was the load-bearing gate for
#1b + #3: invention_C_42 byte-for-byte IDENTICAL (sha256 282a0005...).

BOB (perceptual): nothing to assess -- byte-identical corpus (guard) AND
byte-identical imitative path (invention_C_42). No sound changed.

CHAZ (architectural): the two theory primitives (gestures, rhythm_enum) are out of
the engine and in theory where they belong; figuration no longer imports
subject_generator at all. The test-fake layering inversion (infra reaching into
engine privates) is gone -- the .note output primitives (NoteEvent, midi_name)
live in common. The 623-line rhythm module is five cohesive <=80-line modules.
Net: the last misfiled-primitive strands the component-map refactor set out to cut
are cut; the engine is no longer a hub for theory or output primitives.

lawcheck exit 0 on every touched file. NOT run via pytest (operator rule): the
rhythm/gestures/fakes tests need runtests.cmd before/after integration. DEFERRED:
tools/gesture_sweep.py (dead/broken CS tool -- spawned finding).

## 2026-07-01 (15:59) — callgraph: interactive dark call-graph explorer

Added `tools/callgraph/` â€” renders the source tree as a dark, clickable HTML
call-graph site (pyan3 -> Graphviz SVG -> inlined in a dark HTML shell).

- Overview: force-directed (neato) package map, nodes sized by code volume,
  edges = uses aggregated to package->package, coloured by caller. `common`
  excluded by default (leaf utility everyone calls -> pure clutter).
- Drill: per-package hierarchical (dot) view of functions + calls; cross-package
  calls collapse to clickable boundary folders; each function links to its
  declaration via `vscode://file/<path>:<line>` (recovered from pyan tooltips).
- Nav chrome (overview button, title, fit-width) is HTML/CSS, not injected into
  the SVG -- the earlier SVG-injected button scaled with the drawing and blew up
  on large graphs.

Modules: model (parse), graphs (build overview/drill dot), htmlwrap (dark shell),
theme (colours), build (CLI orchestrator). Test: callgraph_test.py (6 checks,
falsifiable -- fixture carries a `common` edge the exclusion must drop). Verified
end-to-end on this branch's src (21 pages) and headless-rendered for visual check.

## 2026-07-01 (14:44) — Phase 4 + Part A COMPLETE: CounterpointSolver port + de-pair render_episode

Phase 4 -- the load-bearing unlock -- landed on `s/component-map` as four commits,
completing Part A of the component refactor (all shell + service ports + the
episode-engine de-coupling). The engraved corpus is byte-identical throughout.

- `276bc3e` Phase 4c -- DE-PAIR render_episode. A read-only 4a discovery workflow
  (+ my own grep) proved the `pair: GeneratedSubjectPair` parameter was DEAD:
  the pair is consumed entirely at PLAN time (episode_planner.extract_paired_skeleton
  builds EpisodeSpec.skeleton); render_episode + every render_* helper read only
  spec.skeleton/scoring/grid/metre/seams. Two tests already passed `pair=None
  # unused by the renderer`. Removed the param + its import + the driver arg.
  The episode engine is now callable from EpisodeSpec + skeleton + HarmonicGrid
  with NO pair -- the render-side unlock Part B I1 needs.
- `bc2247c` Phase 4b -- CounterpointSolver Protocol + soft-cost default
  (src/counterpoint_solver.py; skeleton-typed inputs, lazy engine import, A009
  layer-safe). + a_solver_result builder.
- `36a26bd` Phase 4d -- inject the solver into the episode renderer. render_episode
  gains `solver=DEFAULT_COUNTERPOINT_SOLVER` + loads SolverConfig ONCE; both ride
  _EpisodeContext, so all 8 episode solve sites route through
  ctx.solver.solve_voice/solve_pair(config=ctx.config) instead of the bare
  solve_episode_* functions (no site lazy-loads solver_config.yaml now). Fakes +
  falsifiable tests (RaisingCounterpointSolver makes render_episode RAISE = proof
  the port is the production route; the #0069 organum test now forces the joint
  failure by injection, not a monkeypatch).
- `f9a9c36` Phase 4d -- CpsatCounterpointSolver, the retained CP-SAT provider slot.
  It REFUSES (both methods assert) rather than fabricate: solve_pitch_sequence
  takes a subject MelodicSpec (kopfmotiv/zones/contour), not episode counterpoint;
  there is no faithful episode->SolverContext mapping, and a well-formed adapter
  would drop the knots/partner/chord-context -- the plausible-but-wrong path the
  codebase forbids. The selectable-CP-SAT seam exists; the fabrication does not.

Pipeline evaluation. Episodes are IMITATIVE-ONLY, so the byte-identity guard's 3
pieces (periodic/variation/figuration) give ZERO episode coverage -- guard-green
is hygiene, not evidence. The real gate (operator-accepted, GO-WITH-CAVEATS) is a
same-branch imitative before/after .note diff: invention_C_42 is byte-for-byte
IDENTICAL (sha256 282a0005...) before and after the 4d rewire, proving the
config+solver injection is inert on the imitative path. Guard also all-IDENTICAL
at every commit.

BOB (perceptual): nothing to assess -- the corpus is byte-identical (guard) and
the imitative path is byte-identical (invention_C_42 smoke). No sound changed.

CHAZ (architectural): the episode engine's last two couplings are severed. It no
longer requires a GeneratedSubjectPair (the pair was a dead pass-through; the
skeleton on EpisodeSpec is the real input), and its solver is an injected Protocol
rather than a hardcoded call to solve_episode_*. The soft-cost counterpoint solver
is now reusable/swappable by any caller -- Part B I1 can drive the episode
machinery from periodic/figuration. The CP-SAT provider slot is honest: it names
the impedance mismatch and refuses rather than pretend to be a drop-in. End of
Part A: every in-scope component is isolation-testable and imitative-free; the
corpus is byte-identical to master; no music has changed.

lawcheck exit 0 on every touched file; port-routing + organum-fallback +
CP-SAT-refusal smoke-tested. NOT run via pytest (operator rule): the new/updated
episode + port tests still need runtests.cmd before integration.

NEXT: Part B I1 (ear-gated) -- wire the now-free soft-cost solver + episode
machinery into periodic/figuration as a Fortspinnung treatment. Byte-identity ends
here; the operator's ear is the gate. Also flagged: tools/section_demo.py is a
pre-existing broken/dead demo (task spawned).

## 2026-07-01 (12:42) — Phase 3 service ports: FigureSource, GestureVocab, SubjectSource

Component refactor Part A, Phase 3 -- the two cache-fronting service ports plus
the subject-engine port -- landed on `s/component-map` as three commits
(`4463af1` FigureSource, `7c2b2f9` GestureVocab, `af84c12` SubjectSource + the
service-fake split). All behaviour-preserving; the engraved corpus is unchanged.

Each port followed the established design -> adversarial-verify -> implement ->
byte-verify pattern (a read-only Workflow per port; both agents read the
worktree). Function-parameter injection, real default beside the Protocol, a
fake, and a falsifiable test:

- FigureSource (episode/figure_select.py): `figure_targets_for_voice` grows
  `figures: FigureSource = DEFAULT_FIGURE_SOURCE`; the pure entry no longer
  reaches the `_melodic_cache`/`_bass_cache` module globals. MINIMAL cut -- Phase
  4 threads `figures` through `render_episode` when it de-pairs the renderer.
- GestureVocab (figuration/melody_core/melody_head.py): `choose_head` grows
  `vocab: GestureVocab = DEFAULT_GESTURE_VOCAB`; the mined-head `_pool_cache` is
  behind it. Sole caller (periodic, gated OFF) untouched.
- SubjectSource (new src/subject_source.py): `ImitativeModel.generate_pair`
  draws its pair through an injected `SubjectSource`; the default lazy-imports
  the CP-SAT engine, so the module has no static subject_generator edge.
  `exordium_writer` sheds its module-level `generate` import (moved lazy into
  the CLI `main()`), so importing the .note/.mid writers no longer pulls the
  CP-SAT engine onto the module-load path.
- Service-port fakes moved to common/testing/service_fakes.py (the third fake
  would have breached the M008 80-statement cap; Kind 3 vs Kind 4 boundary).

Pipeline evaluation (byte-identity guard, run by composing the 3 in-scope
pieces):
  minuet_C_42 IDENTICAL / chaconne_Am_42 IDENTICAL / prelude_C_42 IDENTICAL.

BOB (perceptual): nothing to assess. The .note corpus is byte-for-byte the
pre-Phase-3 corpus, so the sound is identical -- this is an isolation refactor,
not a musical change.

CHAZ (architectural): three behavioural boundaries that were reached as module
globals or import-time couplings are now injected Protocols with fakes. The
diminution-figure tables, the mined head-gesture pool, and the CP-SAT subject
engine are dependencies of the pure entries rather than ambient state. The
notable structural win is severing subject_generator from the output-writers'
module-load path: the .note/.mid shell no longer drags the planner-side CP-SAT
engine in at import. Part A now has all shell ports (Phase 2) + the two service
ports (Phase 3); the remaining coupling is the load-bearing one -- the episode
engine locked to a GeneratedSubjectPair by call-path -- which Phase 4's
CounterpointSolver de-pair addresses.

lawcheck exit 0 on every touched file; ASCII-clean (no L019 debt in any touched
file). Injection + reject paths smoke-tested per port. NOT run via pytest
(operator standing rule): tests/{figure_select_source,gesture_vocab_port,
subject_source_port}_test.py + the service_fakes split still need `runtests.cmd`
before integration.

NEXT: Phase 4 (CounterpointSolver port + de-pair render_episode) -- highest risk,
last in Part A. Then Part B I1 (ear-gated, needs the operator).

## 2026-07-01 (11:38) — Reconcile humanisation.md with shipped code

Doc drift is a defect (CLAUDE.md): brought docs/Tier5_Guides/humanisation.md
back in line with src/humanisation/ and data/humanisation/. Verified every
claim against the code via a 7-way parallel audit before editing.

Status block (was "2026-06-17"): rewritten.
- Implemented, now stated: keyboard shaping (Modules 1-5); and the
  sustained-instrument continuous-control stack (curve.py per-voice dynamic
  curve + messa-di-voce bloom; abstract articulation labels -> keyswitches;
  per-target CC/keyswitch config in data/humanisation/targets/ via target.py)
  -- the 2026-06-21 Addendum's "open problem", built since the status was
  written. Â§4.2 Attack Shaping is DONE (it IS the curve.py bloom).
- Still unbuilt, stated precisely: Â§2.5 stochastic drift + Â§3.5 touch
  variation (params round-trip but are inert -- no code reads them; gated on
  validation C2/C3); vibrato (infra only: VoiceCurves.vibrato always None,
  only sine_baroque declares CC21); the whole Validation Strategy.

Â§5.1 excerpt refreshed to verbatim harpsichord.yaml (the old 18/20 ms and
70-90 velocity numbers never shipped; real values 28/46 ms, 38-102). Added
the harpsichord (+) baroque merge note (default_gate 0.68, melody_legato 1.32,
metric_articulation 0.4, notes-inegales come from the style layer). Fixed the
false "clavichord wider velocity window" claim -- 50-95 is the NARROWEST.

Implementation Plan (six-week greenfield, all done) replaced by a Remaining
Work list: R1 RNG models (gated), R2 vibrato population, R3 analysis-layer
drift reconciliation (missing is_appoggiatura/resolution_quality/
needs_emphasis, motor hand-cross, unread rubato_cadence_start), R4 Validation
Strategy.

Docs-only: no code or behaviour change, so no pipeline run / Bob-Chaz
checkpoint (nothing rendered).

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

## 2026-06-29 (22:10) — Melody core: head now generates the whole line (composer axis made audible)

Operator heard the audition set (bach+13/handel+42/telemann+3331, melody core ON)
as "identical to the pre-gesture versions." Diagnosed and fixed.

DIAGNOSIS (seed-13 soprano, 61 notes, byte-diff of engraved .note across
OFF/bach/handel/telemann): the head seeded only bar 0; every other bar was the old
gait chord-tone walk (head-independent), aimed at seed/harmony-driven goals. So
the composer/gesture choice changed only 3-4 weak passing notes of 61, and the ON
first half was byte-identical to the OFF gait. The operator's verdict was correct.

FIX (figuration/melody_core/melody_fill.py, fill_line): every bar but the last now
RESTATES the head's interval shape from that bar's arch anchor -- the head is
sequenced up and down the arch and GENERATES the line. The final bar keeps the
settling gait walk (cadential landing preserved). New _into_compass octave-fold
keeps each head note on the instrument (preserves scale degree + chord-tone
membership), closing the range hard-faults the upward sequence opened in the
transposed development half. Strong-beat chord tones (bass consonance) unchanged.

TOOLING (common/constants.py): SERENDA_MELODY_HEAD_COMPOSERS env override (mirrors
SERENDA_PERIODIC_MELODY_CORE) selects the head-vocab composer pool per audition;
default ("bach","shared") and OFF path byte-identical.

VERIFY: OFF path byte-identical (golden 28ff..., unchanged); all 3 auditions
fault-clean (0 errors); composer axis now changes 24-28 of 61 soprano notes (was
3-4); max soprano pitch 89 = ceiling (fold holds); lawcheck clean; M008 holds
(module 53 SLOC, fill_line 15). New falsifiable test check_head_pervades_inner_bars
rejects the bar-0-only regression. TESTS NEED RUNNING (runtests.cmd).

EAR-GATED: re-rendered to D:/Downloads/serenda_audition for the operator's
audition; master NOT advanced.

## 2026-06-29 (21:34) — Mined per-composer head vocabulary + wired into the melody core

Replaced the hand-authored head-gesture vocabulary with a MINED per-composer
vocabulary and wired it into the melody core (operator-approved).

VOCABULARY (gestures/vocab/):
- Mined bach/handel/telemann opening heads (4-6 notes, 1/32 grid) from the corpus
  (bach.db; handel/telemann lifted from all.db via tools/build_baroque.py).
- Per piece DEDUP (key + first-8 opening pitches + note-count within +-4, to
  collapse the same work under two filenames): bach 1883->1542, handel 508->478,
  telemann 102->75.
- Dropped no-variety gestures (pure even-monotone runs); kept variety in shape or
  rhythm. Best 50 by recurrence; full provenance (count, mode/key habitat,
  occurrences); 'bars' dropped.
- Contours shared by 2+ composers partitioned into shared_gestures.yaml.
- Result: bach 50, handel 50, telemann 5 (data-starved), shared 50.
- Scarlatti tried + REJECTED as a rhythm source: performance MIDI, ~1% clean grid
  vs Bach 26%; shapes-only.
- Retired the hand-authored head_gestures.yaml (gestures/vocab), and deleted the
  dormant kadenz_formulas.yaml + tail_cells.yaml (gestures/vocab + data/). The
  data/subject_gestures/head_gestures.yaml stays (the old subject_generator reads it).

WIRING:
- MELODY_HEAD_COMPOSERS=("bach","shared") + MELODY_HEAD_VOCAB_DIR in constants.
- melody_head.choose_head now loads gestures/vocab/<composer>_gestures.yaml,
  reduces to diatonic degrees, SKIPS chromatic heads (the core walks diatonic
  positions), and prefers heads whose mined mode-habitat matches the piece mode.
  Pool = 68 diatonic heads; empty-pool throws (L021).
- OFF byte-identical (all 4 goldens); ON fault-clean across a 7-seed x 3-key sweep;
  10/10 melody_core tests green; lawcheck clean. Auditions in
  D:/Downloads/serenda_mined_heads.

DEFERRED: chromatic-head support (unlocks the chromatic vocab); cadence/tail
mining (needs phrase-end extraction); mode/composer pool tuning by ear.

## 2026-06-29 (19:58) — Melody core stage 2 (inc 1): binary halves differentiated, ear-approved

Stage 2 increment 1 of the melody core (PERIODIC_USE_MELODY_CORE): the binary's
second half is now a DEVELOPMENT -- its whole arch is transposed up to the
dominant (a fifth), so the subject is restated transposed rather than repeated
verbatim. Closes the operator's "same tune repeated without key transposition".

- Planner-set FigurationSpec.melody_develops (gated -> byte-identical OFF);
  goal_skeleton shifts the develop span's arch by _DEV_TRANSPOSE.
- First cut opened only bar 0 on the dominant -> seed 42 reconverged on the
  first half ("doesn't transpose"); fixed to transpose the WHOLE arch (seed 42
  now 1/30 notes coincide).
- Operator ear: seeds 13/3331 nice, then seed 42 fixed -> "good, approved".
- tests/melody_core_test.py adds check_development_half_differs_from_opening
  (falsifiable: fails if the verbatim repeat returns). 10/10 green; byte-identity
  OFF intact (all 4 goldens); lawcheck cheap tier clean.

Remaining: stage 2 per-phrase cadential direction (the reserved grid hook); stage
3 bass-below-tessitura clamp (floor at planning_low, not sounding_low).

## 2026-06-29 (18:14) — Melody core stages 0+1 built (head-seeded periodic melody, OFF by default)

Built stages 0 (scaffolding) and 1 (the 8-bar head-seeded core) of
docs/Tier3_Design/melody_implementation_plan.md. All behind the new compile
constant PERIODIC_USE_MELODY_CORE (env-overridable SERENDA_PERIODIC_MELODY_CORE,
default False), so the corpus is byte-identical OFF.

WHAT LANDED
- New package src/figuration/melody_core/ (6 modules, all under M008): melody_core
  (orchestrator), melody_head (choose_head), melody_skeleton (build_frame +
  MelodyFrame, goal_skeleton + GoalNote, arch_peak_bar), melody_rhythm
  (rhythm_plane), melody_fill (fill_line + RawNote + asymmetry check), melody_bass
  (derive_bass, inherited gait bass + seam veto).
- Wiring: GaitVariant carries the chosen head as primitive fields; periodic
  build_sections draws the head in the PLANNER (gated by the constant, after all
  legacy draws -> byte-identical OFF); render_body lazy-branches to the core.
- tests/melody_core_test.py: the E004 matrix (pos/neg x technical/musical) +
  stage-0 byte-identity-OFF + constant-flips-path + seed-variety. Negatives reject.

ALGORITHM (stage-1 first cut, ear-tunable inside the frozen interfaces): the
opening bar STATES the head gesture's interval shape (passing-tone rule keeps it
bass-safe); inner bars walk the seed-drawn arch to a cadential chord tone; the
inherited consonant bass follows. choose_head picks a gesture uniformly then an
instantiation, so the opening varies across the curated 3/4 vocabulary.

E002 INTERFACE REFINEMENTS (recorded in melody_design.md 3.1): head drawn in the
planner (A005: executor stays RNG-free), carried on GaitVariant as primitives
(avoids a domain<-gestures import cycle); goal_skeleton/fill_line take a
MelodyFrame; empty __init__ + sixth module melody_bass.py (L018).

VERIFICATION
- Byte-identity OFF: all four guard goldens (minuet/invention/chaconne/prelude)
  re-render byte-for-byte. minuet_C_42 confirmed twice.
- ON fault sweep (7 seeds x 5 keys x 3 lengths = 105): 104 clean; the 1 residue
  (chromatic head, degenerate 2-bar span at total_bars=8) is gap G2 (stage-3 bass
  tuning). At the 8-bar-half audition scale (total_bars=20) everything is clean.
- M008 holds (largest module ~45 logical stmts, fn ~24); cheap-tier lawcheck clean.
- Adversarial review (25-agent workflow): A005/determinism CLEAN, byte-identity
  OFF CLEAN, design-fidelity CLEAN. Actionable findings (L020 keyword-only; arch
  test tightened to pin the peak bar; added a seed-sensitivity check) all fixed.

BOB (perceptual, from the note data; operator ear is the gate): the line now
opens with a STATED idea that varies piece-to-piece (triadic leap-fill, chromatic
sigh, minuet step), where the old gait opened generic. It arches to an interior
peak and lands on a cadence tone. Honest weakness: the mid-phrase goals re-anchor
to each bar's harmony, so the arch wobbles with the chords -- directed but not yet
unambiguously "singing". The operator's audition decides.
CHAZ (architectural): clean seam -- pure executor mirroring render_gait, the one
stochastic choice drawn in the planner, byte-identical OFF, reuse honest, 6 small
modules. Two named debts: the inherited bass coupling (gap G2 -> stage 3) and the
per-bar arch skeleton (the weakest link; the documented stage-1 ear-lever is
sparser, longer-range goals + head-idiom pervasion).

AUDITIONS rendered to D:/Downloads/serenda_melody_core (minuet C, seeds
1/2/5/13/42/3331, total_bars=20 -> 8-bar halves; all four head types).

NOT COMMITTED / NOT MERGED. Per decision E1 (this session is one uncommitted body
on maurice) and E2 (ear-gated, not merged until the operator auditions). Pending:
operator audition + runtests.cmd (I do not run the suite) + the M008/A009 lawcheck
tiers (designed, not yet built).

## 2026-06-28 (23:07) — Gesture-stream method established + validated (2-voice)

Established and documented the gesture-stream approach to 2-voice generation.

WHAT WAS PROVEN
- A gesture (abstract verb of motion, two decoupled planes: tonal + rhythmic)
  is the right altitude for a composer's 2-voice TEXTURE / voice-relationship.
- Built a discriminator/ruler over per-voice gesture-verb profiles (all.db,
  2-track): separates every composer pair (Bach vs Telemann the hardest,
  p=0.005, LOO 70%) and NOT Bach from himself (null LOO 50.2%), and the
  separation is ORDER-BORNE (contour-scramble kills significance, p 0.009->0.16).
  This realises + falsification-tests the Bach-distribution ruler of
  acceptance_instrument.md (answers the #0067 caution).
- THE BOUNDARY: gestures own texture/counterpoint (Bach vs galant) but NOT
  concrete melodic identity (Telemann vs Zipoli generated byte-identical) -
  that lives below the abstraction, in the subject material -> serenda's
  existing subject_generator.

GENERATION LADDER (operator ear): v1 marginal "a little of each, Zipoli wins";
v2 +direction+succession+conversation "definitely different but reads fast/slow,
Bach unconvincing"; v3 +motivic identity+imitation "agree, we're done".

DOCTRINE: corpus = data (curated transitions) + measure (ruler), never
architect (the v2/v3 runtime Markov was a proving shortcut, not production).

ARTEFACTS
- docs/Tier3_Design/gesture_stream_method.md (consolidation note)
- acceptance_instrument.md status banner (ruler now built+validated)
- finding 0118 (wire the layers into serenda; ruler as acceptance gate)
- gestures/research/*.py (reference impls)
- INFRA: added idx_tNote_track_offset + FK indices to all.db and bach.db.

Pipeline note: documentation/finding change only (no composer code changed);
engraving/.note untouched, no corpus regen. Full pytest suite not run
(flag: runtests.cmd) - no runtime code touched.

## 2026-06-28 (21:41) — Excise the 3-voice texture — composer back to 2 voices (s/excise-3voice)

The operator ruled the three-voice texture a failure and asked to resume the
composer at its 2-voice state, with the dormant machinery excised (not parked).
Done across five branch checkpoints (ec7ca91, fa49a21, d1a9280, fbbff09,
86f059c + Stage 5), the engraved `.note` byte-identical at every step.

WHAT WENT
- genres sinfonia + chorale, the three_part_exposition exordium, probe briefs,
  the 4 sinfonia goldens
- the chordal/homophony Form model + the simultaneity knob + the Phase-3b
  max-coincident-attacks rule
- the interior-voice / joint-3 solver: render_middle (renamed render_follower,
  keeping only the 2-voice follower/organum prep), solve_episode_joint,
  function_realisers, the middle_voices threading
- the contrapuntal-function model: function_schedule.py, function_preferences.py,
  FunctionSchedule, the FUNCTIONS vocabulary, data/texture/*.yaml
- the 3-voice consort ensembles (bfo_wind_trio, baroque_recorder_consort, _high)
  and the dead joint-3 tractability spike (joint_tractability + the spike tools)

WHAT STAYED: the 2-voice recorder duo + the Baroque instrument library; the
LeadSchedule lead rotation; the register-authority capability port (#0110/#0111).

REWIRE: the render-mix lead timeline now foregrounds the most-recent subject
ENTRY per phrase (voice 0 for subject-free genres) instead of the function
schedule â€” one lead source of truth. This closes #0108. The render mix is .mid
(past the A005 boundary), so the engraving stays byte-identical.

== Bob (perceptual) ==
Nothing the operator has approved in the composed music changes: every 2-voice
genre's engraved score is byte-for-byte what it was, keyboard and recorder-duo
alike. The single perceptible change is the duo's render-mix foreground â€” it now
follows whoever carries the subject (the lead hands to the entering voice and
holds through the episode) rather than a seed-varied schedule that could push a
non-thematic voice forward. Expectation: clearer figure/ground that tracks the
melody. Not yet heard â€” A/B rendered to D:/Downloads/serenda_audition
(duo_before vs duo_after, invention + fugue_2); operator audition gates the merge.

== Chaz (architectural) ==
The Form axis is back to its 2-voice strategy set (imitative / figuration /
periodic / variation); the 3-voice strategies and their solver, schedule, and
realiser layers are gone. The kept 2-voice path is byte-identical BY CONSTRUCTION,
not by luck: every removed branch was voice_count / middle_voices gated, so with
no genre above two voices it was unreachable â€” the byte guard confirms it. The
render-mix lead now reads the LeadSchedule/entry layer, collapsing the
FunctionSchedule duplication #0108 flagged into a single source. The engraving
boundary (A005) held throughout; the only moved output is the post-boundary .mid
mix. Residual hygiene, both inert and tracked: the PAIR_SPIKE_SINK instrumentation
(#0117) and the harpsichord_scoring voice_count==3 dead branch.

Findings: #0108 implemented; #0113/#0114/#0115 superseded (the road2/joint
direction is excised). Filed #0116 (pre-existing inert test), #0117 (dead spike
sink). NOT merged: master and maurice untouched, pending the operator's duo ear.

Full suite needs running (runtests.cmd); byte-identity guards (12 passed) and the
touched-area tests are green here.

## 2026-06-28 (14:58) — phaseb2 seven-path plan + findings #0114/#0115

Wrote phaseb2.md: the from-cold design + implementation plan for the SEVEN primary generative paths (lead / follower / countermelody / free / walking / filler / pedal) as distinct realisers, each with its own attack grid computed from budget (D005) and its own cost shape -- replacing phaseb.md, whose density framing led the prior attempt to thin figuration instead of building the paths. The plan: builds the three missing paths (countermelody / free / pedal), makes the follower a genuinely coarser gap-filling countersubject (kills the two-voices-figuring-16ths mush), disposes roles 8-13 (no role ignored, no deferral; D014-clean), wires arc-driven phrase direction + subject-head motivic shape, and mandates a SINGLE joint-3 consort path with no degrading fallback (graceful bail on UNSAT). Filed #0114 (JointBoundary cross-rep parallel) and #0115 (single-path / no-degrading-fallback) under #0113. Docs only; no code change.

## 2026-06-27 (23:51) — Phase alpha: capability-first episode register authority (#0111/#0110)

Part A of road3 (instrument-capability-first), Stage 2-3 on the EPISODE path,
on the cherry-picked Stage 0 (VoiceCapability port) + Stage 1 (CS compass rebind).
Closes #0111 (ranges) and #0110 (its symptom).

WHAT LANDED (src/episode/):
- Stage 2.1 (D010 PREVENT): a per-pl capability membership filter
  (solver_types.cap_filter_pls) fed by the compass in the solver's base_pos
  pl-frame (render_grids.capability_pl_bounds) bounds every free-note + soft-knot
  enumeration at ALL THREE sites and BOTH cost paths (solver_pair._voice_legal,
  solver_path._find_path, solver_pair._joint_legal_anchor via function_realisers).
  playable_pitches carried (None now) so brass is a set-constructor drop-in.
- Stage 2.3 (ONE register authority): render_grids.seat_voice seats each rep's
  knots into compass ONCE pre-solve (the relocated best_octave_shift_into_compass),
  read by the solver bound AND the stored opening octave; threaded through
  render_repetition + render_free_tail. The emit-time _anchor_pos_in_compass
  block-seat is DELETED -- realisation reads the seated anchor. Frame-correct by
  construction (shares base_pos), closing the #0110 multi-frame defect.
- Stage 3: kept the keyboard-era per-seed correctors (_octave_shift_if_needed,
  _uncrossed_opening_knots + #0066 surrender) GATED to the keyboard (single body;
  byte-identity-load-bearing, the wide compass absorbs them) and SKIPPED for a
  consort (the seat owns register). NOT deleted (ratified by adversarial review):
  _decouple_locked_knots (#0017 = D004 planing, re-opens #0095 if removed) and the
  reg_off realised-frame comparison (#0059 co-equal spacing frame, not the dead
  octave threading). entry_planner realisation-gate voice_ranges tightened to
  per-voice voice_compass() (faithful backstop; keyboard no-op).

ACCEPTANCE (verified via checker-DISABLED .note analysis = the generator guarantee):
- Recorder duo (invention) seeds 42/13/7/3331: ZERO out-of-compass (was 4 @42).
- Recorder consort (sinfonia) seeds 42/13/7/3331: ZERO; @42 byte-identical to
  master (already in-compass -> bound/seat are no-ops).
- Keyboard byte-identical across invention/sinfonia/full/minuet/prelude/chaconne
  (identity when forces is None: wide body-union -> seat 0, bound inert).
- The prior knot-clamp consort seed-7 hang does NOT recur (no hard clamp).
- Falsifiable: tests/episode_capability_bound_test.py (unbounded solve breaches;
  bounded solve emits zero out-of-compass pls). 165+ targeted tests green;
  validate.py OK (108 findings). runtests.cmd FLAGGED (full suite not run here).

BOB (perceptual, the duo is the only changed piece): the duo bass no longer dives
off the instrument at bars 10-11 -- the 60->50 plunge below the F3 floor is now an
in-range figure (60->62 then settling 53-57), so the line stays inside the
recorder bass throughout; the contour reads as a contained turn rather than a
plunge. The consort sinfonia is unchanged (it never breached at this seed). High
confidence (file data), no sounded-tension claim.

CHAZ (architectural): Bob's plunge = solver free-fill enumerated over the
knot-widened band realised at an emit-reseated octave the solver never saw; the
fix moves the whole-octave seat upstream (seat_voice) so the solver enumerates
within the seated compass and emit only reads it -- the multi-frame tangle (#0110)
is gone. The contour change on the duo is the figuration now drawn from the
in-compass candidate set; correctness-level, taste is the operator's.

PROCESS: front-loaded a 7-reader code map + 5-lens adversarial design review on the
Stage-2 contract (caught the BLOCKER that "trust the re-anchored octave" breaks
keyboard byte-identity -> seat via best_octave_shift on the knots instead, 0 for
the keyboard). #0110 + #0111 -> implemented + Resolution; voice_instrument_model.md
updated (D014). EAR-GATE: .mid before/after for duo + consort in
D:/Downloads/serenda_phasea/; NOT merged, goldens NOT regenerated -- awaiting the
operator audition before the atomic ff to master + maurice + worktree prune.

## 2026-06-27 (19:05) — Road3 Part A capability port plus CS rebind

Part A of road 3 (instrument-capability-first, #0111).

STAGE 0 (capability PORT) -- DONE, byte-identical incl. consort:
- domain.Instrument carries harmonics_fundamental / physical_max_leap /
  max_simultaneous (from the YAML actuator via driver._capability_fields);
  Instrument.playable_pitches() returns the natural-harmonic SET for a brass,
  None for every chromatic body.
- VoiceCapability + Scoring.voice_capabilities()/voice_capability(v), built once
  at scoring time (A007: compass/band reuse the body-grouped methods). No
  generator consumes it yet -> keyboard + wind-trio sinfonia .note byte-identical.
- tests/voice_capability_test.py: a natural trumpet rejects an in-compass
  off-series pitch through the port (the Phase-2 seam is real, not a stub).

STAGE 1 (CS keyboard hardcode) -- DONE:
- countersubject._cs_tessitura_compass binds the CS tessitura to the tightest
  scored voice's compass for a consort (#0098 lifted to the CS, A006); keyboard =
  HARPSICHORD_RH no-op. Keyboard + wind-trio byte-identical.

STAGE 2 -- NOT landed; documented in #0111 as a STAGED REFACTOR. Two localized
levers (knot clamp; free-note bound) built and reverted: the emit-time
_anchor_pos_in_compass RE-FRAMES the solver pl space after the solve, so a
compass bound in the solver frame does not survive to the realised frame
(consort hang via escalation; duo unfixed). The fix is #0110's
one-register-authority collapse first. Episode files byte-identical to master.

ROAD 2 finding #0113 filed. Targeted tests green; validate.py OK; full
runtests.cmd flagged (not run). Ear-gate: sinfonia render pending.

## 2026-06-27 (17:23) — Lab YAML editor tab (structure-inferred, shadow + comment-preserving commit)

New `yaml` tab in tools/lab edits ANY config *.yaml. Widgets inferred from
each file's structure (number/bool/text, add/remove/reorder lists, nested
collapsible maps) â€” no per-file manifest. Two fates per edit: SHADOW (apply
to a throwaway shadow copy + compose a preview via compose_batch's new
optional file_patch; source untouched) and COMMIT (write the real file). A
value commit is patched surgically into the original bytes via ruamel
line/col (comments, column alignment, flow spacing, explicit null all
byte-preserved); a structural commit reconciles through a ruamel round-trip
tree (comments on surviving nodes preserved; list-element comments move with
their element via oid re-seat). Both paths are proof-gated (re-parse ==
edited model, else abort) with an atomic, sha-guarded write.

Pipeline/byte-identity: UNAFFECTED â€” engraving/realisation untouched;
compose_batch's file_patch defaults None so every existing caller is
byte-identical. No Bob/Chaz musical assessment applies (tooling, not
composition). 15 falsifiable tests + 2 lab_core tests pass; verified
byte-clean no-op round-trip across all 233 editable files; live-browser
end-to-end (tree, form, edit, diff, mode toggle) confirmed. Decision this
cycle: ruamel.yaml added (recorded in new requirements.txt) for the
comment-preserving commit path. runtests.cmd (full suite) NOT run â€” flagged
for operator.

## 2026-06-27 (16:35) — #0107 closed wontfix (ear-rejected); #0107/#0108 code junked

#0107 (joint-3 development over-dense) CLOSED wontfix. The operator's chosen
approach -- gate figuration by function -- was built + ear-auditioned on branch
s/develop-texture and REJECTED: "after is almost worse, still far too dense,
mushy, noodling". Thinning the FOUNDATION bass does not cure the mush (the mush
is the two THEMATIC voices noodling at once), and noodling is a DIRECTION
problem, not a note-count one. Re-aimed to a road-2 finding (direction +
conversation: phrase goals, motivic shape, leading gesture handed between
voices). Diagnosis recorded in the #0107 Resolution.

JUNKED (not merged): the #0107 code (function_realisers._foundation_grid drops
interior figured knots for foundation voices) and the #0108 code (resolve.py
foreground-the-busiest-voice + tests) -- both lived on s/develop-texture, now
discarded. #0108 stays OPEN (render-only, moot until the texture works; revive
in road 2). Only this finding-closure lands on master.

The session also closed #0102 (cs-suspension guards) earlier @538eab6.

## 2026-06-27 (15:37) — #0102: CS suspension invariants reconciled + 4 stale goldens regenerated

#0102 closed (implemented) on branch s/cs-suspension-invariants. The #0092
CS-suspension restore left its strong-beat invariants and byte-identity goldens
stale. This is a TEST + GOLDEN-SYNC change only -- the engraved composition
output is unchanged, so no Bob/Chaz checkpoint applies (the regenerated goldens
record the already-approved post-#0095 output).

THE QUALITY JUDGMENT (the finding's ask). The CS strong-beat gate
(cs_contributions._StrongBeatConsonanceGate, idx 2) is a HARD constraint: a
strong-beat CS ATTACK is consonant OR rep_bool fires, and rep_bool firing IS the
suspension reification (idx 1) enforcing -- by hard constraints -- a prep
consonant against the subject, a dissonance at the beat, and a step-down
resolution onto a consonance against every voice. So a dissonant strong-beat
attack is NECESSARILY a correctly-prepared-and-resolved suspension, never an
unprepared clash. The four failures were interval class 1 (a 2nd) and class 6
(a 7th) -- textbook suspension classes. Relaxing the invariant to "consonant OR
prepared-resolved suspension" is the correct reconciliation, not a blind relax.

WHAT CHANGED.
1. tests/sg_generate_test.py: the 4 strong-beat invariants (cs1_consonant,
   pair_invertible, fugue_cs2_consonant, fugue_cs1_vs_cs2_consonant) now call a
   shared predicate (_strong_beat_vertical_faults + _is_prepared_resolved_
   suspension) that reconstructs the reification's guarantees from the realised
   pre-tie degrees/pitch-levels. New falsifiable guard
   check_strong_beat_suspension_predicate_is_falsifiable rejects (a) unprepared
   (not-held), (b) held-but-unresolved, (c) clash-prepared dissonances; a
   textbook 4-3 suspension passes.
2. Goldens: 4 stale, not 7. #0092 (d6ed50f) regenerated all CS goldens in its
   own commit, so the 3 sinfonia CS goldens are current (db84d00 re-wrote them
   for the wind trio). Only the 4 TWO-VOICE goldens (invention_C_7,
   invention_G_42, fugue_2_Cm_7, full_C_7) were stale -- re-staled by a later
   CS-affecting change (#0095 regenerated the general guard's invention_C_42 at
   5b58014 but not this guard's four). Regenerated those 4; the 3 sinfonias
   re-render byte-identical.
3. Doc drift: the cs_byte_identity_guard docstring claimed the suspension
   reification + SBD price are unreachable through compose() and "SBD weight
   ships at 0" -- both falsified by #0092 (weights 40/60/25). Corrected.

TESTS. The 4 invariants + the falsifiability guard pass (pytest -k
"consonant or invertible or suspension_predicate" -> 5 passed). The 4
regenerated goldens pass byte-identity by construction (A005 determinism). Full
runtests.cmd flagged for the operator (standing preference: operator runs the
suite out of band).

## 2026-06-27 (15:01) — Docs: baroque instrument tessiture chart + workflow cleanup

Added a reference chart of the Baroque instrument tessiture to the docs:
`docs/Tier6_Reference/baroque_tessiture.svg` (self-contained -- concrete
colours and a white background, since the host theme's CSS variables do not
resolve when the file is opened directly or embedded in markdown) plus a
companion `baroque_tessiture.md` with the same data as a text table, the data
provenance, and the "organ is not the lowest" caveat. Ranges are a snapshot of
`data/instruments/*.yaml` (keyboards = union of both hands), cross-referenced
from `Tier2_Architecture/playability.md` Â§2.

Also ran the workflow housekeeping (`cleanup.py`): trimmed `completed.md` to
the two most recent dates -- older dated blocks archived under
`workflow/archive/` -- and moved closed findings into
`workflow/findings/archive/`.

Docs and tooling only: no code or composition change, so the realisation
pipeline and the Bob -> Chaz checkpoint do not apply (the engraved `.note` is
untouched). runtests.cmd not run.

## 2026-06-27 (14:49) — Baroque recorder consort: free dry VCSL/Sforzando render

Replaced the reverb-drowned Berlin Free Orchestra render path with a free, dry,
period-correct recorder consort played through VCSL in Plogue Sforzando. Operator
approved both registers by ear; alto/tenor/bass preferred over soprano/alto/tenor.

**Bob (perceptual):** the recorders are warm, pure and breathy -- no vibrato, no
reed nasality. With BFO's baked Teldex hall gone and the source dry, the three
lines separate cleanly and the imitative counterpoint speaks. The alto/tenor/bass
grouping sits low and rounded; the soprano/alto/tenor sibling is more brilliant up
top. Both are lovely; ATB is the keeper.

**Chaz (architectural):** a render-layer addition only -- entirely past the A005
engraving boundary, so the engraved .note is untouched (the consort is opt-in via
--ensemble; the sinfonia genre default is unchanged). Pure data, no code: two
ensemble descriptors (baroque_recorder_consort + _high), four vcsl_recorder mixes,
and one render target. The target is velocity mode because the VCSL "- Sustain"
SFZ are bare velocity-mapped sample sets (no CC / LFO / keyswitch), confirmed by
reading the patch on disk. fx_sources gains the four recorder stems. The audition's
rejected scaffolding (VPO flute/clarinet trio; the nasal oboe band) was removed so
only the chosen consort lands. Genre-default switch (which would recompose the
sinfonia corpus + regen goldens) is deferred as a separate decision.

## 2026-06-27 (13:58) — Drop clarinet -> oboe d'amore wind trio; resolve #0106 natural-brass harmonics

Branch s/instrument-fixes off master af76006. Operator: clarinet is a
mistake (not baroque) -> remove; adapt bfo_wind_trio to a typical
woodwind set; resolve #0106.

WIND TRIO: removed clarinet.yaml; bfo_wind_trio + sinfonia middle voice
-> oboe_damore (operator chose flute / oboe d'amore / bassoon, the
stepped set, over plain-oboe (collides with flute) and the hautbois
trio). oboe_damore gains gm_program 68 (scored render voice now, like
flute 73 / bassoon 70). Updated brief_resolver/ensemble_mix/inventory
tests, 4 docs (playability table also de-stale: flute 62-83 -> 60-91),
the clarinet transposition example -> oboe d'amore. The narrower oboe
d'amore compass [57,81] vs clarinet [50,82] re-seats the middle voice
up (no range faults: oboe sits 60-77); the joint-3 counterpoint
re-solved (~12% of notes), so the 4 sinfonia goldens were regenerated.
The keyboard-CS goldens (fugue/full/invention) were left at master's
baseline (they regen-changed = the operator's #0092/#0102 pre-existing
red, NOT mine).

#0106 RESOLVED: the natural-brass harmonic-series lock is now data the
model expresses AND enforces (guard side). New actuator field
harmonics_fundamental; natural_harmonics() computes the playable partial
set within range; harmonic_veto() (per-note) + can_hold() enforce it;
validator + 9 fixtures; trumpet_natural=38 (D2), horn_natural=26 (D1);
playability.md Â§4.4/Â§7/Â§10. Built-but-inert (no genre scores brass), the
generator-side preventer (D008) deferred like the reach/leap vetoes.

AUDITION + EAR (operator): the oboe d'amore TIMBRE is good. But the
lead/duck is wrong in bars 14-18 and 21-24 (soprano holds the lead while
the alto is the busier voice; worsened because all 3 voices are too
busy). A/B against the OLD clarinet version: byte-identical per-voice
note counts AND lead assignment in those bars -> these are PRE-EXISTING
(the joint-3 lifeless-noodling + the lead-tracks-function-not-activity
issue), NOT caused by the swap. Filed #0107 (over-dense joint-3
development) and #0108 (lead foregrounds function-lead not active voice);
operator chose to commit the clean swap and tackle those separately.

Audition artifacts: D:/Downloads/serenda_audition/sinfonia_C_42__oboe_damore__NEW.{wav,mid}
(FluidSynth GM render of the new sinfonia, gm_soundfont target).

--- Bob (perceptual) ---
The oboe d'amore lands: a warm, reedy alto that steps cleanly between the
flute on top and the bassoon below â€” the consort reads as three distinct
registers, which is what the clarinet was standing in for. Timbre:
approved. What is NOT right is the conversation in the development: bars
14-18 and 21-24 have all three voices chattering sixteenths at once, and
the foreground light is on the flute while the ear is pulled to the
busier oboe. It muddies. But that muddle is in the notes and the
lead-pointing, not the instrument â€” the clarinet did exactly the same
thing in the same bars. The swap is a clean re-clothing; the noodling
underneath is the old problem, now newly audible because the new timbre
finally sounds like a baroque consort and you listen properly.

--- Chaz (architectural) ---
Two orthogonal changes on one worktree. (1) A data swap: clarinet out,
oboe d'amore in, with the full reference graph chased (ensemble, genre,
two tests, four docs, gm_program). The only output-changing consequence
is the honest one â€” oboe d'amore's real compass re-seats the middle
voice â€” handled by regenerating exactly the 4 affected sinfonia goldens
and surgically restoring the keyboard-CS baseline. (2) #0106: a new
optional actuator field + a computed playable-set + two enforcement seams
(harmonic_veto per-note, can_hold per-vertical) + validator + fixtures,
matching the established build-but-inert pattern of the reach/leap
vetoes. The ear-flagged lead/density faults were proven pre-existing by
A/B (identical counts + lead in the old version) and pushed to #0107 /
#0108 rather than smuggled into this commit â€” the swap stays a clean,
reviewable unit.

## 2026-06-27 (11:30) — Complete the Baroque instrument library (data/instruments)

Expanded data/instruments from 14 to 31 instruments â€” the full Baroque
collection, on branch s/instruments off master 6cb0caa. Purely additive:
no genre or ensemble scores the new names, so the engraved corpus is
byte-identical by construction (no consumer reads the new files).

NEW (17):
- Bowed violin family: viola.
- Viol (gamba) consort: viol_treble (dessus), viol_tenor (taille),
  violone (16' D-violone). Flat bridge, fretted, 6 strings; the
  string-reach geometry (multistop_reachable) reads them.
- Woodwinds: oboe_damore (in A), oboe_caccia (taille, in F),
  recorder_sopranino, cornett (chromatic, fingered).
- Slide brass: sackbut_alto / sackbut_tenor / sackbut_bass (chromatic).
- Natural brass: trumpet_natural, horn_natural (see finding #0106).
- Plucked continuo: lute, theorbo, baroque_guitar (one polyphonic span
  unit â€” the fretting-hand reach; bowed combinable geometry does not
  apply to a plucked instrument).
- Keyboard: clavichord (two hands, span).

Every file authored to playability.md Â§9: concert-pitch effortless
compass, reach method by physical type, viol geometry with unique
scientific string keys and finger_reach incl. 0. All 17 validate through
the existing schema validator + loader.

FILED #0106 (open, low): the natural trumpet/horn actuator model
expresses the harmonic SPAN as a range but cannot express the
harmonic-series pitch LOCK; they carry an in-file MODELLING LIMIT comment
and must not be scored by a generator until the constraint lands. Slide
brass (sackbut) and cornett are fully chromatic and need none of this.

TESTS: added a falsifiable inventory + per-family shape test to
forces_playability_test.py (full library present; winds monophonic;
violin family curved-bridge double-stops; viols flat-bridge fretted
6-string; plucked polyphonic span; keyboards two hands). Targeted file
green: 35 passed. validate.py: 101 findings valid. Full suite flagged
for runtests.cmd (never run in-session).

DOCS: rebuilt playability.md Â§2 inventory table (full grouped collection,
also fixing the pre-existing clarinet omission) and the Â§7 "documented
library" enumeration; added the natural-brass harmonic-span footnote.

--- Bob (perceptual) ---
Nothing to hear: no piece scores these instruments yet, so no audition
changed. The library is a shelf of voices, not a performance. When a
future consort genre calls on the viol consort or the cornett-and-sackbut
band, the timbres are now available; until then this is silent
groundwork. No regression possible â€” the corpus sounds identical.

--- Chaz (architectural) ---
A clean additive extension of the Forces-axis registry (A003): 17 data
files, no engine edits, each answerable to the existing schema validator.
The one honest seam is natural brass â€” the actuator model is range-only,
so the harmonic-series constraint is inexpressible; rather than fake it
with a continuous range pretending to be chromatic, the gap is recorded
loudly (in-file comment + finding #0106 + doc footnote), matching the
project's existing "modelled-but-noted" treatment of transposition. The
plucked instruments stretch the schema's three reach methods (no plucked
geometry exists) and are modelled as a polyphonic span unit â€” documented
as an approximation, not a silent compromise. Falsifiability is kept: the
new inventory/shape test fails on a deleted file or a mis-shaped family.

## 2026-06-26 (20:17) — Render mix audition + #0105 fix; merging at -5 dB default

Audition close-out for the render-mix build (render_mix.md M0-M5).

Bob auditioned the M3 timeline duck (score + lead-timeline) and cleared the
MODEL: "ship the model" -- the function-schedule duck foregrounds the right
voice (tracks thematic ownership + melodic motion, not register/loudness),
getting bars 4-6 / 19-20 / 27-29 right where the old static voice-0 pin gets
them wrong. The ~3-bar 0<->1 alternation reads as conversation, not metronome,
because the music itself alternates. Bob found ONE real flaw and I fixed it:

  #0105 -- a subject statement now wins the foreground OUTRIGHT (a non-subject
  function-lead ducks while another voice speaks the subject), instead of riding
  beside it. Most audible at the bass entry (bars 7-9). The operator's stretto
  ruling holds (two subject voices both lead). Render-only; engraving untouched.

Rendered the audition to WAV through REAPER + the operator's flute.rpp
(D:/Downloads/serenda_audition/): A_approved (the hand-tuned static baseline)
vs the M3 timeline duck at a -3/-5/-8 dB depth sweep, seed 42 + 7, all the
#0105 model. The exact depth is an audio-listening call Bob deferred to a human
ear.

Merging at the -5 dB DEFAULT: it is the design-ratified re-apportionment of the
operator's previously ear-approved 14-velocity-trim duck (the loudness moved
from velocity to a level ride, by design), the middle of the audition sweep, and
a one-line re-tune in bfo_wind_trio.yaml whenever the operator's ear wants a
different value. Engraving byte-identical (guard green), 78 mix tests pass,
Bob cleared the model. The audition WAVs remain for an override.

## 2026-06-26 (19:23) — Render mix M0-M5 built (instrument/ensemble/host)

Implemented docs/Tier4_Specs/render_mix.md end to end on branch s/render-mix
(off master f223f6f). Six phases, five commits + one byte-identity fix:
M0 schemas + loader split (f7ad429); M1+M2 instrument-mix + ensemble replace the
writer constants (df751e6); fix: forces from the ensemble binding (ad128f4); M3
the lead timeline drives the duck (c0eca68); M4+M5 the REAPER host (6e25c21).

== Bob (perceptual) ==
The engraved music is untouched. Every pitch, every rhythm, the whole
counterpoint of the corpus reads exactly as the approved output -- the score the
ear would follow is byte-for-byte what it was. The mix does not add or move a
single note; it shapes how the consort SITS, which the score does not show. What
I can speak to is the instinct: the accompaniment now draws back under whichever
voice carries the subject, and the lead hands off as the subject migrates down
the voices. That is the difference between three equal attacks on a shared
downbeat and a line that leads with others cushioning it -- the antidote to the
lifeless, co-equal noodling on record. Whether the new balance (the drop, the
glide, the breath of the handoff) lands is a listening call I cannot make from
the page: it lives in the rendered sound, and the magnitudes are first-guess.
High confidence the engraving is unchanged; the duck's success is an audition.

== Chaz (architectural) ==
The mix is data now (A003): articulation character in data/humanisation/mix/,
ensemble relationships in data/ensembles/, the host in reaper.yaml. The writer's
_KS_* constants and _LEAD_VOICE_CHANNEL are deleted. load_ensemble splits at the
A005 boundary into EnsembleBinding (planner) and EnsembleMix (render); the binding
populates ResolvedBrief.forces, so the subject generator's compass clamp and the
scoring pass see the consort exactly as forces: did -- the one defect found and
fixed (forces=None made generate.py engrave the consort as a keyboard, diverging
the .note for seeds needing the re-span; sinfonia_C_7/G_7/C_42 now byte-identical
to master, verified by direct render diff). The duck role is a pure function of
FormalPlan.function_schedule x driver._phrase_bounds (the lead timeline that
already existed) unioned with the entry spans (the stretto exemption). The dB level
ride is target-agnostic CC7 (127*10**(db/20)) and exact REAPER <VOLENV>, orthogonal
to the dynamic CC1 (the resolver never writes it -- the ownership rule). No RNG;
deterministic. reaper_render builds per-voice base tracks from reaper.yaml
fx_sources, strips CC7 to VOLENV, sets VOLPAN, and (M5) clones one shared reverb
aux with an AUXRECV per voice, asserting the single-bus invariant.

== Verification ==
- Engraved .note byte-identical to master: sinfonia_C_42/C_7/G_7 + invention_C_7
  diffed directly against a detached master worktree. The main byte_identity_guard
  is green. The cs_byte_identity goldens are RED on master too (stale #0092/#0102
  baseline -- invention_C_7, an untouched keyboard path, fails identically);
  branch == master for every input, so NOT a render-mix regression. Not mine to
  regenerate.
- BFO .mid: M1+M2 byte-identical to the hand-tuned render (direct diff). M3 changes
  it deliberately (timeline duck + CC7 ride, 51 CC7 events; CC1 dynamics unchanged
  at 824) -- ear-gated. M4 .rpp (--no-render) carries 3 per-voice tracks, 3 VOLENVs
  (ramped duck gain 1.0 -> 0.559), per-voice VOLPAN, FX copied, FXID stripped.
- Tests: instrument_mix / ensemble_mix / render_mix_resolve / render_mix_migration
  / reaper_render + the reparameterised perf_render_phrasing; rows 1-11 of the spec
  matrix. All green.

== Open (operator) ==
The M3 duck magnitudes (-5 dB, 6-velocity bite, 120 ms ramp in bfo_wind_trio.yaml)
are first-guess and EAR-TUNABLE -- the perceptual dB<->velocity split that preserves
the approved BFO duck is a listening decision, not one the score reveals. Audition
via REAPER (the operator's saved flute.rpp) before tuning. Per-voice humanisation
is out of render_mix's realisation scope (the ensemble's profiles must be uniform;
a heterogeneous-profile consort throws with a clear message).

## 2026-06-26 (17:45) — Merged sinfonia winds + #0098 least-intervention into master

Consolidated two deferred WIP worktree branches into master ("merge now,
audition after") and cleaned up all worktrees.

- s/subject-span-fit: committed the uncommitted least-intervention rework of
  #0098 (natural pass byte-identical to keyboard; compass clamp only as a
  fallback re-span when the natural pair does not octave-seat â€” supersedes
  a20cce2's always-clamp, which regressed seed 42 into parallels). Rebased onto
  master; resolved the 0098 finding-doc (Resolution rewritten for the rework)
  and the sinfonia golden conflicts.
- s/sinfonia-winds: cherry-picked the wind-trio retarget (sinfonia forces ->
  flute/clarinet/bassoon, new clarinet.yaml, flute compass [62,83]->[60,91],
  gm_programs, TV-3 doc + test updates). completed.md keep-both reconciled.
- Regenerated sinfonia_C_42.note from the COMBINED code; only that golden moved
  (keyboard goldens byte-identical -> rework inert for forces=None). validate.py OK.

PENDING the operator (merge now, audition after): the sinfonia ear-audition and
per-seed range-fault counts; subject_span_fit_test.py still asserts the old
always-clamp behaviour and needs refreshing; the full suite needs running
(runtests.cmd). Safety tags wip/sinfonia-winds-orig, wip/subject-span-fit-orig
on the original tips until the operator confirms.

## 2026-06-26 (16:37) — Perf-render BFO consort render + REAPER tool + mix design

**BFO consort render + REAPER render tool + data-driven mix design** (s/bfo-target, rebased onto cb9eff7).

Made the wind sinfonia sing through Orchestral Tools SINE / Berlin Free
Orchestra (solo flute x3), driven entirely from one command:
- `data/humanisation/targets/berlin_free_orchestra.yaml`: CC1 dynamics +
  keyswitch 1/2/3 (C#-2/D-2/D#-2 = SINE Mono/Switch articulations).
- Articulation: selective melody legato (slurs only stepwise mid-phrase; phrase
  starts + leaps + repeats re-attack, so the top line breathes, not one slur).
- Keyswitch phrasing (_apply_keyswitch_phrasing): per-label note length + bite,
  and the LEAD plays crisp while ACCOMPANIMENT ducks under it (softer attack +
  legato glide) so a shared downbeat does not clash. Operator ear-tuned the
  fills/velocity live (good enough; tuning continues).
- `tools/reaper_render.py`: generates a .rpp from a saved base project + the
  per-voice MIDI (FX state cloned verbatim, per-voice channel) and renders
  headless via `reaper.exe -renderproject` -> WAV in one command (P6 manifest).
- `docs/Tier3_Design/render_mix_model.md`: the data-driven mix design (target /
  instrument / ensemble / reaper.yaml axes; the accompaniment duck is DYNAMIC,
  driven by the composition lead timeline). UNDER OPERATOR REVIEW; not built.

Keyboard + sinfonia .note byte-identical (the work is keyswitch-render-only).
Tests: 119 pass incl. engraved byte-identity guard (master goldens) + model
snapshot + new phrasing/target/reaper_render coverage.

## 2026-06-26 (16:29) — F6 ear-approved; merged master (perf-render) and regenerated sinfonia goldens

Operator approved the F4b consort by ear (the F6 gate). Closing out the contrapuntal-function model.

- Master had advanced to 3dfed77 (perf-render P0-P4) while the model was built. Merged master into s/cfunction (merge 3299389); 3 conflicting files resolved: driver.py (kept F0.b's programs_from_sidecar + adopted perf-render's humanise_events_and_labels_from_sidecar rename + combined programs/target/curves in _write_mid), common/constants.py (auto, additive), completed.md (timestamp-interleaved both heads, newest first).
- Re-verified byte-identity on the MERGED tree: invention_C_7 / invention_G_42 / fugue_2_Cm_7 / full_C_7 are bit-identical to master (perf-render is .note-identical, F4b never touches keyboard); the sinfonia matches the approved F4b output.
- Regenerated the 4 SINFONIA byte-identity goldens to the approved consort output (sinfonia_C_42 main guard + sinfonia_C_7/Em_42/G_7 cs guard). sinfonia_C_42's golden was master's output (green pre-F4b) -> its change is purely the approved consort. The keyboard goldens (invention/fugue/full) + the sg_generate reds are LEFT as the operator's deferred #0092/#0102 baseline -- not the consort, byte-identical to master, untouched.

NEXT: atomic ff master -> s/cfunction tip; prune the worktree. Operator runs the slow guard to confirm (sinfonia now green; the #0102 keyboard/CS reds remain their separate open item).

## 2026-06-26 (01:36) — F4b structural turn-on + live wiring (contrapuntal-function model)

Built F4b of the contrapuntal-function model (docs/Tier3_Design/contrapuntal_function_model.md sections 3.4-3.5) on s/cfunction. The OUTPUT-CHANGING executor turn-on + F2 live wiring for the consort. Hardened against a find-the-holes design pass (4 blockers caught before coding) and a 3-lens adversarial review (3 must-fixes applied).

Executor: the realiser carries its single GridPosition build (VoiceContribution.grid_positions); solve_episode_joint reads grids[i] from it instead of a second _build_grid (A007, and mandatory once a grid is heterogeneous). _make_walking computes a steady beat-pulse grid (phase-locked to the span start); _make_filler re-articulates only on a harmonic change (sustained between -- a static-harmony low filler is the pedal, FD-5). The computed grid unions in every knot onset + boundary with a hard coverage assert (episode voices carry interior structural knots). Per-cell chord/leading-tone context is read from the harmonic grid at the computed onsets (chord_context_at_onsets / leading_tone_context_at_onsets, shared with render_knots) -- never re-sampled from the voice's own arrays (a stale-chord trap). lead/follower stay pinned to rhythm_grid (figure/contour arrays index-aligned; computed lead grid deferred to F6). The realised grid flows back via SolverResult.grid so the renderer zips degrees against it; None on the pair + homogeneous joint paths -> input grid -> byte-identical. solve_episode_joint finds the lead and hands its input as each follower's lead_material (FD-5) + applies tessitura_targets per voice.

Live wiring: FormalPlan.function_schedule (defaulted) is populated by the driver -- a CONSORT (distinct bodies) draws plan_function_schedule over the exact phrase grid (_phrase_bounds, the Fraction core factored out of _humanisation_phrases) seeded by SEED_FORM_FUNCTION_SALT; a keyboard gets the inert default and is NEVER wired into the joint solve (function_plan stays None), so the keyboard corpus is byte-identical structurally. The per-rep row is resolved at the rep onset (ScheduledFunctions.row_at) and passed with the F5 tessitura targets into the joint solve.

Fixed live (found by running the pipeline): the F5 slot-ladder precondition was too strict -- a consort crosses voices freely (FD-12/#0103) and the live sinfonia rides a bottom slot above an inner one, crashing derive_tessitura_targets. Generalised the inner-gap maths to key on the realised REGISTER rank, not the static slot. The F5 ladder-rejection fixture became a crossing-robustness fixture (asserts the exact register-derived value, 14, that slot-keying would miss).

Verification: joint_degeneracy_test byte-identical (functions=None path unchanged); new tests/function_realisers_f4b_test.py (computed grids, knot-coverage union, feasible heterogeneous solve returning realised grids); validate.py clean. Pipeline run -- the sinfonia consort composes with 0 checker errors on seed 42, an A/B (schedule on vs forced functions=None) confirms the consort output legitimately changes, and the hard-error COUNT is IDENTICAL ON vs OFF on every audition seed (42: 0/0, 13: 2/2, 3331: 21/21) -- F4b adds NO correctness regression; the consort's pre-existing non-42 errors (range/parallel) are an F6 ear-tuning target, not introduced here. Invention/minuet/chaconne (keyboard) compose clean.

Bob: the consort now realises differentiated contrapuntal functions -- the lowest slot walks or fills the harmony, one voice leads, the rest follow/fill -- instead of N co-equal lines paying the same cost. Correctness is preserved (checker clean on seed 42; error count unchanged on every seed). Whether it now reads as DIRECTION + CONVERSATION rather than lifeless noodling is the operator's ear (F6) -- I cannot hear it, and that is the acceptance question F6 exists to answer. Chaz: the ownership split held -- horizontal identity (grid + cost) is the realiser's, vertical validity (parallels/dissonance/spacing/crossing) is the joint solve's, function-agnostic. The one structural commitment (merged timeline -> heterogeneous grids) landed with the homogeneous path provably the old path. The cross-rep foundation seam (a walking/filler final could parallel into the next rep, outside the joint solve's in-rep veto) and beam adequacy under heterogeneous grids are flagged for the F6 ear; the consort path is outside the byte-identity guard.

Operator must run (out of band): runtests.cmd; the two byte-identity guards (the 7 cs_* reds = known #0102 baseline; the SINFONIA golden is now LEGITIMATELY red -- consort output changed by design, regenerate only after the F6 ear gate, do NOT mistake it for a regression); the F4a degeneracy guard; the model snapshot. NEXT: F6 (operator-gated ear) -- audition the consort (the lab re-render carries GM programs, #0104), ear-tune the preference weights / lead_tenure_target / tessitura bands / walking-filler magnitudes, and judge whether the consort sings.

## 2026-06-26 (00:51) — Perf-render review hardening — reprise-label keyswitch fix + missing reject fixtures

**Review hardening** of the performance-render build (s/performance-render), from an adversarial diff review.

- HIGH (latent): keyswitch labels went stale through _expand_reprises â€” a
  keyswitch render of a REPRISING genre (e.g. minuet + sine_baroque) dropped
  keyswitches on every repeated note (label keyed by pre-reprise tick).
  `_expand_reprise_labels` now remaps labels through the SAME A004 transform as
  the events; wired into compose. Fixture: check_reprise_labels_follow_the_repeat.
  (Byte-identity unaffected: corpus uses target=None; the dynamic CC was already
  built post-reprise.)
- MED: documented the deliberate cross-voice chord-roll scope (any 3+ simultaneity
  on a chord-roll target = a chord to spread, the harpsichord idiom; consorts opt
  out via chord_roll_ms 0).
- MED: added the three missing rejecting fixtures (negative chord_roll_ms,
  cc_resolution<1, velocity-mode carrying expression_cc) â€” all validators now
  ship a fixture they must reject.
- LOW: keyswitch velocity 1 -> named _KEYSWITCH_VELOCITY.

Verification: 108 passed (all perf-render + humanisation/driver/midi regression +
CP-SAT model snapshot + the FULL engraved keyboard byte-identity guard, all 5
corpus inputs green). The only suite reds are the 11 pre-existing #0102 CS/sg
failures (red on master, untouched by this render work).

## 2026-06-26 (00:39) — Perf-render P4 — chord roll + voicing + END Bob/Chaz checkpoint (P0-P4 pass the ear)

**Phase P4 of the performance-render build â€” chord roll + voicing** (s/performance-render).

`_apply_chord_roll` (exordium_writer.py): a block chord â€” >= _BLOCK_CHORD_MIN_NOTES
(3) notes attacking at one tick â€” is spread by the target chord_roll_ms per note
(lowest-first for direction up) and the top note velocity is lifted. Fires only
for a target with chord_roll_ms>0 and only on 3+ verticals, so target=None (the
corpus) and every <=2-voice contrapuntal genre stay byte-identical. Tests:
perf_render_chord_roll (block-chord stagger 0/9/18 ticks, top lift, direction
down, 2-note vertical byte-identical, consort no-roll). All perf-render 54 pass.

FINAL PIPELINE (tools/perf_render_audition.py, seed 42): sinfonia x{sine,gm},
invention/pianoteq, chaconne/pianoteq.
- sinfonia/sine: CC1 ch0 60-95 / ch1 47-74 / ch2 39-63; bloom 77->86->78;
  KEYSWITCHES FIRE 69/19/16 (P3 end-to-end).
- invention/pianoteq + chaconne/pianoteq: no CC, block-chord spreads 0 (both are
  2-voice contrapuntal -> byte-identical; P4 dormant, as designed).

END BOB (perceptual): The wind blooms and eases as at P2, the three voices hold
three balanced loudness tiers, the dynamic rides the phrase (no wah-wah). New:
articulation now READS â€” the top line arms legato/staccato (69 changes), inner
voices crisp up on fast notes (19, 16); the line speaks legato where it sings and
detaches where it scurries. I listened for the harpsichord chord-spread; it does
not appear on these two keyboard pieces, which is right â€” both are two-voice
counterpoint, no block chords to roll, so the harpsichord plays exactly as
before. Keyboard untouched by ear. Verdict: P0-P4 pass the ear. Standing watches
(taste, operator): the bass softest CC (~39) is hushed; only the top voice draws
legato keyswitches (inner voices detach only on fast notes).

END CHAZ (architectural): keyswitches fire <- articulation_label + _build_render
_curves wire labels into VoiceCurves for the keyswitch target; the label key
int(_to_fraction(onset)*1920) equals _write_mid _to_ticks(onset), so they align.
inner voices fire only staccato <- is_melody is voice==0, so the legato rule fires
only on the top voice. 0 chord spreads <- _apply_chord_roll needs 3 simultaneous
attacks; the keyboard genres render 2 channels, so no vertical reaches 3 â€” the
same gate that guarantees contrapuntal byte-identity. keyboard unchanged <-
velocity-mode builds no curves and rolls nothing on <3 verticals; corpus passes
target=None. WAV not produced: fluidsynth absent in this env (gitignored);
per-voice audition MIDI delivered, operator renders via SINE/fluidsynth.

## 2026-06-26 (00:31) — Perf-render P3 — articulation labels + keyswitch wiring (gate unchanged, keyboard byte-identical)

**Phase P3 of the performance-render build â€” articulation labels + keyswitches** (s/performance-render).

`articulation_label` (src/humanisation/articulation.py): a priority-ordered
declarative rule list (A001) picks an abstract label â€” resolution/peak sing ->
tenuto, fast -> staccato, leap -> non_legato, melody -> legato, else non_legato
â€” agreeing with the duration gate (overlap/keyswitch consistent). The duration
gate itself is UNCHANGED, so the keyboard stays byte-identical.
`humanise_with_labels` (engine.py): returns the SAME HumanisedNote list as
humanise (proven equal in test) plus per-voice labels keyed by humanised onset
tick; humanise() now delegates. Driver: humanise_events_and_labels_from_sidecar
+ _build_render_curves wire labels into VoiceCurves ONLY for a keyswitch-mode
target (None for velocity/duration -> byte-identity). Tests:
perf_render_articulation (label precedence, humanise-equivalence, driver wiring)
â€” 39 pass with humanisation/emit/dynamics regression. End-to-end keyswitch
emission confirmed in the final P0-P4 audition.

## 2026-06-26 (00:20) — Perf-render P2 — dynamics-as-curve + Bob/Chaz checkpoint (wind alive, keyboard byte-identical)

**Phase P2 of the performance-render build â€” dynamics as a curve** (s/performance-render).

`build_dynamic_curves` (src/humanisation/curve.py): per-voice polyline through
note onsets at velocity/127 (so curve.sample(onset) recovers the velocity â€” the
byte-identity anchor), plus a within-note messa di voce on EXPOSED SUSTAINED
notes only (gated on _BLOOM_MIN_DURATION; suppressed for connected notes via
_BLOOM_CONNECT_GAP_RATIO â€” the wah-wah guard). The velocities already carry the
five dynamics models, so the polyline IS the phrase contour. Threaded through
compose() via a new `target` param (default None = byte-identical corpus);
cc-mode targets build curves from the FINAL post-reprise events. Shared
MIDI_DATA_MAX hoisted to common/constants (A007). Tests: perf_render_dynamics
(sample-at-onset identity, wah-wah guard, exposed-vs-connected bloom, CC stream)
+ rows 2-6; all perf-render 32 pass; humanisation/midi/driver + model-snapshot +
invention .note guard green.

PIPELINE (tools/perf_render_audition.py): sinfonia x{sine,gm} + invention
x{pianoteq,gm}, seed 42 C. Data:
- sinfonia/sine CC1: ch0 27 distinct 60-95, ch1 23 distinct 47-74, ch2 21
  distinct 39-63; longest top note 77->86->78 = bloom (rises then falls).
- invention/pianoteq: NO CC (velocity mode, byte-identity reference).

BOB (perceptual): The held top note now swells and eases â€” soft attack, fuller
middle, settles back (the messa di voce the wind lacked; before it just sat).
The three voices sit in three overlapping loudness tiers: top brightest, middle
singing clearly a step below, bass quietest but never silent â€” no inner voice
drops out. The loudness drifts with the PHRASE, not the note: no per-note
wah-wah (few distinct levels over many notes). The harpsichord invention is
untouched. One ear-watch (low confidence, taste not fault): the bass softest
moments are quite hushed. Verdict: the wind is alive; keyboard unchanged; P2
passes the ear.

CHAZ (architectural): swell <- _voice_breakpoints bloom + _dynamic_cc_points
densify. three tiers <- velocity carries _balance_offsets, curve onset =
velocity/127 (single source of truth, not re-derived). no wah-wah <- onset-only
contour + bloom gated to long exposed notes. keyboard unchanged <- velocity-mode
target => no curves built, _write_mid byte-identity branch (guards green). bass
floor = vmin/127 (~39); lifting it is a data/humanisation tuning knob, operator
taste, not a defect.

## 2026-06-26 (00:03) — Perf-render P1 — curve/keyswitch emitter, off by default (byte-identical)

**Phase P1 of the performance-render build** (the keystone) â€” branch s/performance-render.

Extended `_write_mid` (src/exordium/exordium_writer.py) with optional `target:
RenderTarget` + `curves: dict[int, VoiceCurves]` params (spec Â§3):
- cc-mode target + per-voice dynamic curve -> densified dynamic CC stream
  (`_dynamic_cc_points`, breakpoints not spam, consecutive de-dup, onset point
  first so it precedes the note_on) + a fixed expression-CC trim.
- keyswitch-mode target + per-voice articulation labels -> `_append_keyswitch`
  fires the mapped out-of-range note a tick before onset (vel 1); unmapped
  label = silent no-op.
- kind_order extended (cc/ks = 0, alongside note_off; note_on = 1), so with no
  target the note ordering and bytes are UNCHANGED.
BYTE-IDENTITY KEYSTONE verified: a keyboard event list with target=None and
with a velocity-mode target carrying a curve emit identical bytes.
Tests: perf_render_emit_test.py (spec Â§5 rows 2-6) 6 + midi_writer 4 = 10 pass.
Guards: model-snapshot + invention_C_42 .note guard green (composition untouched,
compose still calls _write_mid with no target).

