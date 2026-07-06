# Completed

## 2026-07-06 (14:02) — Publisher built: --publish bundles, Werckmeister/415 FLAC, LilyPond PDF

Built a **publisher** for the engine (operator request). New top-level
`publisher/` package + a `--publish` flag on `compose.py` (tools/compose_cli.py).
Each `--publish` emits `publish/NNN_Title_Key_Mode/` (monotonic index) holding
the full generator output (`.note/.mid/.human.mid/.humanise.json/.trace`), the
resolved `.brief` (net-new ResolvedBrief -> YAML dumper), a Werckmeister-III /
A4=415 `.flac` render (0.35 humanisation, Zell harpsichord), the engraved
`.musicxml`, and a LilyPond `.pdf` (composer "SÃ©renda" + Roman-month date; the
`.ly` is compiled but not kept).

Decisions (operator-approved this session): (a) `publisher/` is a NEW package
that IMPORTS the engine -- nothing relocated (the render/notation/compose code
IS the engine; moving it would break every import + the byte-guard). (b) FLAC
instead of MP3 -- fluidsynth emits FLAC natively (lossless, no new dependency);
there is no ffmpeg/lame on the box and fluidsynth's libsndfile cannot do mp3.
The requested `.mp3` is therefore `.flac`.

Tuning built from scratch (memory's `tuned_render.py` does not exist in-tree):
parse `werck3.scl` -> per-key FluidSynth `tune` cents with A4=415 baked in,
issued via a `-f` command file during fast-render; sub-audible MIDI 0-1 clamp to
>=0 (fluidsynth rejects negative pitch). FFT-verified on isolated tones: A4
415.00, A3 207.5 (-1c), C4 248.44 (Werckmeister's non-equal value, -0.05c), E4
311.25 (-2.6c) -- the temperament genuinely reaches the audio, not just A=415.

Engine seams (3 files, all backward-compatible optional params, corpus path
byte-identical): `ComposeResult` now surfaces `brief/scoring/tempo`;
`engrave_score`/`build_score_source` accept `composer`/`composed_on` (None keeps
the "AMC yy/mm/dd" default -- 71 notation/brief/render tests green).

--- BOB (perceptual) ---
The music is the engine's existing output, untouched -- the prelude is the
familiar running-16ths-over-walking-bass figuration (BWV 846 idiom), the minuet
its periodic dance, the chaconne its ground. What is NEW to the ear is the
listening CONDITION: Werckmeister III at A4=415 on the Zell harpsichord. That
temperament is historically apt for this repertoire -- the near-pure thirds in
the home keys (C-E at 390c, not equal's 400c) should give the tonic regions a
sweeter, more "settled" colour than equal temperament, with the remoter keys
tenser. Whether that colour is *right* for each piece is a taste call only the
operator can make on audition; I can only certify the tuning is correct and the
render clean. Fault counts are the engine's own, unchanged (prelude 5 R015
warnings, minuet 0, chaconne 3) -- no new musical regression, because
composition did not change.

--- CHAZ (architectural) ---
Clean edge/core split: the publisher is pure infrastructure (A006/A008) that
composes through `driver.compose` and does every render/encode/engrave/write at
the edge; the engine never imports it. The only core changes are three additive
optional-parameter seams, so the domain stays independent and the corpus surface
is byte-identical. Determinism boundary respected: the publish date and the
tuning both sit PAST the engraving boundary (A005 does not reach them), so the
`.note`/`.mid` stay reproducible while the `.pdf`/`.flac` may legitimately carry
the day's date. Modules are small and single-purpose (scala/tuning/render/
score_pdf/brief_dump/naming/publish), lawcheck-clean (L001/L016/L018/L019/M008).
One structural note: the publisher reads FluidSynth via the same
`SERENDA_FLUIDSYNTH_DIR` env contract the lab uses rather than importing
lab_core -- a deliberate decoupling (two peer edge tools, one env knob), not a
duplicated constant. The resolved-brief dumper is the canonical fill of a real
gap (ResolvedBrief had no serializer anywhere).

Status: on `s/publisher`, NOT committed (awaiting operator approval per 2026-07-03
ruling). Pre-existing `tools/compose_cli.py` L001/L016 (batch try/except +
dashboard print) left untouched -- not mine, load-bearing. `publish/` gitignored
(large FLAC/PDF binaries, like `/output/`); fluidsynth junction created in the
worktree (remove link-only before any prune).

## 2026-07-05 (18:44) — fix C + interior variety + operator's target-register/seed workflow (all ear-approved)

Audition-shaped iteration on the FortspinnungModel prelude (all operator-approved by ear).

fix C (applied dominants, S13): each interior ii->V is chromaticised to V7/V via a
length-preserving _BEND re-key in compile_prelude (plan._weave_applied) -- locally
diatonic, warranted, no period.py/scale.py touch.

WORKFLOW RULING (operator, emphatic): NO byte-identical tests; register/tessitura are
adjustable SOFT TARGETS that guide the engine (it re-gates the head and re-composes),
never clamps or byte-shifted copies; he judges each audition subjectively. Removed the
byte-identity test; saved the ruling to memory (tessitura-targets-not-byte-identity).

Register: new `concert` register profile (engines.yaml) -- soprano ~ C4-C6 (arch=9 so the
climax reaches C6), bass ~ E2-B3 -- reached via a `register`/`form` engine rewrite, not a
shifted copy. Tempo set to 112 (the genre defaulted to a slower 96).

Seed variety: gated_head now picks among ALL gate-passing heads (52 sing across the C tour)
by the seed -- a different seed is a genuinely different (still gate-clean) prelude, and it
breaks the best-margin Goodhart family (#0125). A005-clean (seeded, deterministic per seed).

Carrier-swap: accelerating + jittered (textures._swap_leads) -- long lead stretches at the
opening shrinking toward the climax, seeded jitter, so the trade quickens into the arrival
instead of "every N chords". Operator: "gives the impression the piece speeds up, neat."

Climax approach: the dominant leg turned from a static verbatim walking spin into a
TIGHTENING carrier-swap (sparse dialogue) + shortened (final_repeats=1) -- fixes the
bars-16-19 repetition (finding 0123). The wrapper now has its OWN `concert` form.

Verification: functional tests pass (byte-identity dropped per ruling); lawcheck clean;
existing forms/goldens untouched (all new work is gated default-off / new profiles). NOT a
byte guard run -- runtests.cmd + the byte-identity corpus guard PENDING (flagged, not run).
Ready to integrate (operator approved merge/prune/ff).

## 2026-07-05 (16:15) — fix A v1 — the widening-climax bass descent (ear-approved)

Built + operator-approved the interior widening-climax bass (prelude_refactor_plan.md
fix A, S12). Grounded in BWV 939 (the real structural bass descends in register and
parks on the dominant pedal while the upper voice climbs = the widening climax).

Implementation (executor-level, byte-breaking, gated): across the climax build the
interior bass transfers DOWN an octave (arch.bass_widen_drop -> prelude._widen_bass),
widening the span toward the dominant -- the soprano climbs (fix B), the bass sinks
to meet the doorstep pedal. Range-CLAMPED to the register bass floor: the boxed 'low'
profile (figure floor 52, bass already at 31) has no room for a full drop, so only the
higher climax-region bass sinks (mean 42.7 -> 38.9, no subcontra). bass_climax default
False = byte-identical (tower goldens 24 passed/1 skipped); the fortspinnung genre
wrapper enables it.

Chose the executor level (prelude.py) over threading through render_chord, which
SIDESTEPS the period.py M008 debt #0127 AND the pedal-octave-rock coupling entirely.

Operator ear-verdict: "subtle, but yes, the bass widens, approved." The subtlety is
the register constraint; a bolder widening (wider register profile / soprano arch
amplitude) + multi-bar interior pedals + the fuller per-step trajectory are deferred.

Rendered A/B to D:/Downloads (fixA_audition/{base,fixA}_{C,Am}.mid) + the full
humanised pipeline (fortspinnung_{C,Am}_42.human.mid). Repetition gate clean.
Lawcheck clean on all touched files. NOT merged to master. runtests.cmd PENDING.

## 2026-07-05 (15:18) — 1a.1 FortspinnungModel registry wrapper (2-voice, byte-identical)

Built the FortspinnungModel behind a new `fortspinnung` genre, wrapping the
self-contained fortspinnung tower through compose() (prelude_refactor_plan.md
item 1a.1, finding 0124). The prelude now gains dynamics, `.note` engraving and
`.human.mid` humanisation for the first time.

Tower edited ZERO. Glue: composition_model/fortspinnung_{plan,sections,grid,
render,model}.py + data/genres/fortspinnung.genre.yaml + registry/formal_planner
entries + src/fortspinnung_compose.py + tools/fortspinnung_audition.py.

- render_body emits the tower's exact events as Notes -> byte-identical composed
  pitches (fortspinnung_model_test pins them vs compose_full_prelude).
- Modulating HarmonicGrid: one slot per PlanStep (chord pcs from step_chord so the
  chromatic warrant matches the sounded harmony) + a padded close slot; per-event
  degree derived from the slot local key.
- plan_spine returns ZERO shared cadences (the tour's own close is the single PAC)
  via a fortspinnung coverage invariant (falsifiable: a gap raises).
- Emergent tour length reconciled by pre-computing total_bars.

Scope: wraps voiced=False (strict 2-voice). voiced=True packs a sustained dyad
into the bass -> a latent 3rd voice the shared monophonic-voice checker (D008)
rejects -> filed finding 0128 (operator ear-call: 2-voice-clean vs 3-voice).

Verification: 4 new tests pass; tower goldens 41 passed/1 skipped (untouched);
lawcheck clean on all new/edited files. Rendered fortspinnung_{C,Am}_42.human.mid
to D:/Downloads. NOT committed (awaiting operator approval). runtests.cmd PENDING.

Bob (perceptual): unheard by me this pass -- rendered to Downloads for the
operator's ear; 1a.1 changes no pitch, only adds the performance layer.
Chaz (architectural): the tower stays a pure self-contained core; the wrapper is
a thin adapter in the model layer speaking common.domain currency, so the genre
seam and the shared pipeline arrive without perturbing the tower or the corpus.

## 2026-07-05 (14:23) — Fix batch: forms-delete + #117/#126/#127-gitdate; #122/#123 left open

Batch of items in worktree s/fixbatch-jul05, off master @c3b0ac8.

DONE (byte-safe, merged to master):
- forms.py facade DELETED (operator request "refactor the forms.py mess and
  delete it"): the M008-sweep 30-line re-export shim is gone; its 5 importers
  now import directly from forms_recipe (PreludeForm/Station), forms_parse
  (parsers), forms_load (load_form/form_names). Two doc-drift mentions fixed.
- #0117 IMPLEMENTED: the dead PAIR_SPIKE_SINK tractability instrumentation
  removed from solver_pair.solve_episode_pair and the episode_solver forwarding
  facade (PEP-562 __getattr__, _FacadeModule, now-unused imports). Byte-identical:
  corpus byte-identity guard 4/4, 62 episode-solver tests green.
- #0126 IMPLEMENTED: the walking bass no longer asserts when an engine chord
  root leaves the harmonic-minor ladder (natural-minor bVII, G in Am). The ladder
  admits the chord tones it must seat; the seat sounds the REAL root, not a
  substituted scale tone. Byte-identical for the diatonic default forms (any input
  that would change the ladder is exactly one the old code asserted on). Falsifiable
  fixtures added (bVII walk renders + seat sounds pc 7; _seat rejects an off-ladder pc).
- #0127 secondary sub-item IMPLEMENTED: gitdate.add_date passes the file's ABSOLUTE
  path as the pathspec (git anchored in the file's own dir), so a repo-root-relative
  path resolves regardless of cwd -- no more silent fail-open grandfathering a manual
  lawcheck_run.py pre-check. Two falsifiable fixtures exercise the real git query.
- episode_solver.py em-dashes -> ASCII (L019 touched-file compliance).

LEFT OPEN (operator ruling this session): #0122 (seam parallel veto) and #0123
(verbatim interior laps) -- both low-severity, output-changing, ear-gated design
forks (#0122 carries a documented hazard: dodging a seam parallel can force a
worse octave leap). Best decided at the console with the ear.

Bob (perceptual): nothing to audition -- every merged change is byte-identical for
the default/corpus output or lives outside the render path (dead code, a facade
delete, a lint-tool fix). No musical delta.

Chaz (architectural): net -152 LOC. Removes a dead instrumentation path woven
through the 2-voice hot loop, an M008 re-export facade, and a lawcheck fail-open
that masked manual size pre-checks. The #0126 ladder gains a principled seam
(extra_pcs) preserving R015 and the byte-identity of diatonic forms. An adversarial
3-dimension review returned zero confirmed findings.

runtests.cmd PENDING (full suite not run this session).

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

## 2026-07-05 (03:51) — M008 retroactive sweep across src (69 files, byte-identical)

Applied law M008 (module <=80 SLOC, function <=30 SLOC) RETROACTIVELY across the
whole source tree, per operator directive. Done with ~60 subagents in batched
waves to preserve orchestrator context; every change byte-identity verified.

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

