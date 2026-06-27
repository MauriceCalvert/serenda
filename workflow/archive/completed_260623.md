# Completed

## 2026-06-23 (23:53) — Phase 3c scoped as #0080 — chordal needs the joint voice-leader

v1.7 Phase 3c assessment. The chordal homophony generator is filed as
#0080 rather than rushed: a correct chordal texture must voice-lead the
chord progression (a naive block-chord stamp makes parallel fifths the
piece_checker rejects), and that vertical-as-a-unit voice-leading is the
approach-A joint solve the plan deferred to Phase 5c ("chordal texture is
the case most likely to force approach A"). There is no reusable chord
voice-leader in src/ (the cadence renderer only voices templated cadence
chords), so 3c is a Phase-5-scale build, not a contained milestone.

All the scaffolding 3c needs is now in place and verified: the 3a
simultaneity knob, the 3b max-coincident-attacks guard, the 2b keyboard
vertical_veto, and the grid's chord_pcs. #0080 records the precise
remaining build (voice-led chords, the continuo-bass freeze per OD-1, the
3b rhythm, the 2b playability pass) and its acceptance (clean compose +
operator ear).

Bob: nothing new to hear â€” no chordal genre is realised yet; this is a
scoping decision, not a render. Bob abstains.

Chaz: the honest boundary. 3a/3b/2b are the falsifiable, corpus-safe
pieces and they shipped; 3c is the one that needs the joint voice-leader,
so it is filed where the queue can see it rather than papered over with a
parallel-fifth stamp (D008: no downstream fix; the voice-leader is the
fix-at-source). v1_7_plan.md Phase 2/3/4 status updated; doc and code now
agree.

validate.py OK. Filed #0080. Phase 2 DONE, Phase 3a/3b DONE + 3c filed,
Phase 4 machinery DONE (round_robin default, woven opt-in).

## 2026-06-23 (23:50) — Phase 4 — first-class seed-varied LeadSchedule

v1.7 Phase 4. Lift the lead rotation out of entry_planner's inline
`entry_voice_order[dev_index % voice_count]` into a first-class,
seed-varied LeadSchedule (Form axis).

- common/domain.py: LeadSchedule(strategy, order) with lead_for(index) â€”
  which voice leads each rotating (development/peroration) entry, indexed
  by the entry index (D009). The exposition still states each voice once
  in entry_voice_order; only the rotating entries are scheduled.
- entry_planner.plan_lead_schedule: round_robin reproduces the historical
  fixed alternation exactly; woven draws a seed-varied lead permutation
  from the planner's rng (A005). plan_entries builds it and both lead
  sites read schedule.lead_for(dev_index).
- imitative model passes brief.lead_strategy + Random(seed +
  SEED_FORM_LEAD_SALT). brief_resolver validates the lead_strategy knob;
  ResolvedBrief.lead_strategy defaults to round_robin.

Bob: on the default (round_robin) nothing changes â€” invention seed 42 is
byte-identical, so the corpus sounds exactly as before. woven sounds a
different order of who-takes-the-subject-next: the sinfonia at seed 42
composes a different piece (320->319 notes, the lead handoffs reshuffled).
Whether the woven conversation sounds better than the metronome is the
operator's ear (taste) â€” flagged for audition, not self-approved. Bob
confirms it composes and the lead order genuinely moves.

Chaz: the lead rotation is now a data object drawn once in the planner and
replayed deterministically (A005), not a modulo buried in two call sites.
round_robin is byte-identical by construction (order = entry_voice_order,
lead_for = order[i % n]) and PROVEN so by a compose-diff against the
pre-Phase-4 .note. woven is the seed-varied strategy, opt-in via the
lead_strategy knob so the corpus default is untouched until the operator
flips it; the object is the seam the plan's further strategies
(answer-driven, episodic) plug into. Seed-determinism and balance are
pinned by falsifiable unit tests (woven is always a permutation of the
voices, deterministic per seed, and demonstrably differs from the fixed
cycle for some seed).

validate.py OK (78). Touched tests green (106 in the slice; 5 new in
lead_schedule_test, 3 new in brief_resolver_test). round_robin invention
seed 42 byte-identical to pre-Phase-4; woven sinfonia seed 42 composes and
diverges. Full suite flagged (runtests.cmd).

## 2026-06-23 (23:39) — Phase 3a/3b — simultaneity knob + max-coincident-attacks rule

v1.7 Phase 3a + 3b. The Texture-axis simultaneity knob and the
"never all attack together" rule it governs.

3a â€” the knob:
- common/constants.py: VALID_SIMULTANEITIES {independent, chordal, mixed},
  SIMULTANEITY_DEFAULT = independent.
- ResolvedBrief.simultaneity (defaulted independent, so every genre is
  unchanged); brief_resolver validates it against the closed set.

3b â€” the max-coincident-attacks rule (at most voice_count-1 voices may
share an attack offset â€” never a full tutti attack):
- piece_checker._check_max_coincident_attacks: a D013 common-offset
  detector. Flags any offset where ALL voices attack, gated on
  simultaneity != independent and cadence-exempt (a cadential arrival
  SHOULD sound together â€” D012-style scoping). New error-tier fault kind
  coincident_attack.
- driver passes brief.simultaneity + plan.voice_count to check_piece.

Bob: nothing to hear â€” no genre selects chordal yet, so the corpus is
byte-identical (the guard never runs under independent texture). The knob
and the rule are the scaffolding the chordal generator (3c) will stand
on. Bob abstains.

Chaz: the Texture knob is declarative (A003), defaulted so the whole
corpus is untouched; the rule is a falsifiable common-offset guard (D013)
gated on the knob and cadence-scoped (the D012 precedent for "not Fux
everywhere"). It detects; the chordal generator will prevent at source
(D010) in 3c. Inert under independent simultaneity â€” invention seed 42 is
unchanged (1 error, 4 warnings). The detector ships with four fixtures: a
tutti block flagged under chordal, the same block silent under
independent, the block exempt inside a cadence, and a correct chordal
passage (one voice always held off) clean.

validate.py OK (78). Touched tests green (95 passed); 4 new in
piece_checker_test, 3 new in brief_resolver_test. Full suite flagged
(runtests.cmd). NOTE: 3c (the chordal generator that makes a genre
actually sound chordal) is not yet built â€” 3a/3b are the knob and the
detector it will answer to.

## 2026-06-23 (23:30) — Phase 2b — the Forces x Texture playability seam (#0075 partial)

v1.7 Phase 2b. Built the Forces-conditioned playability seam â€” the
cross-voice veto a single keyboard imposes that a consort dissolves â€” and
the falsifiable instrument-schema validator the library was owed.

New: src/forces/playability.py
- ActuatorReach / InstrumentReach: the reach model loaded from the
  instrument YAML (range, span, max_simultaneous, method).
- vertical_veto / body_can_hold: given a vertical grouped by physical
  body, brute-force whether the body's actuators can hold it â€” a
  keyboard's two hands within span+range+max_simultaneous, a monophonic
  instrument's single breath. For a consort it is vacuous (one line per
  instrument); for a keyboard it is the two-hands / hand-span veto. This
  is the hook Phase 3c's chordal solve calls.
- validate_instrument_data: the falsifiable schema validator â€” rejects a
  missing range, a span method with no span, a monophonic actuator
  claiming polyphony, a duplicate actuator name, a combinable pair naming
  an unknown string. Enumerates the whole shipped library in the test.

Bob: nothing to hear â€” the seam is inert in the live engine (one
monophonic line per voice, no chords), so no note moved. Its value is
that Phase 3 can now ask "can two hands hold this chord?" before
committing it. Bob abstains.

Chaz: the reach fields that were declared-but-inert since the library was
authored (playability.md Â§7) now have a consumer reached through the data
(A006, A003) â€” the body name is the file stem, so the keyboard's two
hands resolve to one harpsichord.yaml, and the same code path serves
consort and keyboard with no register-name branching (D011). The veto is
a pure feasibility predicate over the actuators, so it is testable in
isolation and ships with the fixtures it must reject (D010 + CLAUDE.md
testing rule): a wide chord no two hands can hold, a chord on a recorder,
five malformed files. It is built once, here, not threaded into the solve
yet â€” Phase 3c does that wiring, so 2b changes no pipeline output.

#0075 PARTIAL: the recorder/keyboard/malformed slice (what Phase 3 needs)
is delivered; the viol fret geometry and per-actuator max_leap are the
documented residual (low priority, no chordal string texture). Finding
kept open with the partial recorded. Doc drift fixed in playability.md
Â§7/Â§10. validate.py OK (78). Tests green (53 in the touched slice; 12 new
in forces_playability_test). Full suite flagged (runtests.cmd).

## 2026-06-23 (23:24) — Phase 2c — the static binding + forces validated against the registry

v1.7 Phase 2c. Formalise Scoring.assignments as the canonical STATIC
binding (voice -> Instrument) of the voice/instrument model, and make the
`forces:` genre surface validate against the instrument registry.

- common/constants.py: INSTRUMENTS_DIR centralised here (the registry,
  A003); driver.py drops its private copy and imports it (DRY, A007).
- brief/brief_resolver.py: the forces list is now validated name-by-name
  against data/instruments/ at resolve time â€” a name with no <name>.yaml
  raises at the declarative surface, not deep in the scoring pass.
- The binding object itself is documented in voice_instrument_model.md Â§3
  (static dict today; the time-varying `schedule` stays gated behind
  OD-2): 2a already delivered its machinery (Instrument.body,
  Scoring.voice_compass).

Bob: nothing to hear â€” a load-time validator and a constant move; no note
changes. Bob abstains.

Chaz: the binding is now validated where it is declared (fail-fast at the
brief, A003), and there is one INSTRUMENTS_DIR, not two. The deep
_monophonic_instrument assert stays as the last-line guard, but the
authoring error now surfaces with a clear message before any composition
work begins. No downstream fix; the registry is the single source.

Falsifiable fixtures (tests/brief_resolver_test.py): a valid sinfonia
consort resolves and carries forces through; a forces list naming a
non-existent instrument (tromba_marina) raises ValueError at resolve â€”
drop the registry check and it stops raising. validate.py OK (78). driver
+ brief_resolver tests green (38). Full suite flagged (runtests.cmd).

## 2026-06-23 (23:17) — Phase 2a — #0074 per-voice compass clamp + voice_instrument_model doc

v1.7 Phase 2a. The #0074 compass clamp: gate each voice on the range of
the instrument actually scored to it, not one piece-wide union over all
voices (the consort-collapse hole).

The scoring source and per-voice checker already existed (Phase 1). The
fix is at the model:
- Instrument.body (common/domain.py): physical-instrument identity. Two
  bindings with the same body are the same physical instrument. The
  harpsichord's two hands share body "harpsichord"; each consort voice's
  body is its own instrument name.
- Scoring.voice_compass(): group voices by body, union within each body,
  give each voice its body's compass (A006). The driver gate calls it
  instead of building the global union band.

Also wrote the missing Phase-1 normative deliverable
docs/Tier3_Design/voice_instrument_model.md â€” the canonical
Form x Texture x Forces x Idiom decomposition, the binding object, the
continuo-bass exception (OD-1), and the playability coupling. Its absence
was found while doing 2a.

Bob: nothing to hear. The clamp feeds only the fault dashboard, never the
.note â€” no note moved. The keyboard render is byte-identical; the consort
render is the same audio as before (a soft-synth plays the out-of-compass
recorder notes regardless). 2a is a truth-in-reporting change: the engine
now admits which consort notes a real recorder could not play. Bob
abstains on a silent change.

Chaz: the union-collapse hole is closed at the model, not patched at the
gate â€” voice_compass reaches the instrument through Scoring (A006), and
the body grouping is the one fact that distinguishes a keyboard's two
hands (one body, shared compass â€” the union is the correct degenerate
case) from a consort (N bodies, N tight gates). The keyboard stays
byte-identical by construction (one body -> the old union); proven both
ways by the fixture. The detector/prevent split is honoured: #0074 is the
driver gate (detector, D010); the 35 below-floor consort breaches it now
exposes are the generator-prevention side, filed as #0079 rather than
papered over with a downstream transpose (D008).

Falsifiable fixture tests/playability_compass_test.py (3 checks): a
soprano/bass recorder consort faults a bass-register pitch on the soprano
voice AND pins that the old union band leaves it silent; the keyboard
case asserts shared body + clean hand redistribution. Doc drift fixed in
playability.md sec7/sec10 (stale union code block; the "only harpsichord
loads" claim, stale since Phase 1).

#0074 implemented + Resolution. Filed #0079 (consort below-floor breaches,
generator prevent). validate.py OK (78 findings). Full tests/ suite green
(706 passed); operator runs runtests.cmd. Composed invention_C_42 (1
error, unchanged) and sinfonia_C_42 (35 range faults, all below-floor).

## 2026-06-23 (22:49) — Close #0076 — sinfonia cs2 reject-at-source

#0076 (HIGH), found by the joint-3 spike's multi-seed sweep: the sinfonia
three_part_exposition recipe states counter_subject_2, but pair generation
emitted pairs with cs2=None â€” 3/8 probed seeds aborted mid-compose.

Fixed at source in subject_generator/generate.py: when generate_countersubject
returns None for a voice_count>=3 candidate, REJECT the candidate (continue) â€”
mirroring the cs1-infeasible / hard-violation / too-few-cells skips already in
the loop â€” instead of falling through and returning an invalid pair. If no
candidate yields a cs2 the seed comes back cleanly infeasible (existing
MAX_PAIR_ATTEMPTS path), never a downstream assertion. Two-voice genres never
enter the cs2 block â†’ inert, byte-identical (D008/D010: prevent at source).

Verified: the three previously-aborting seeds now compose â€” 7->382, 2->403,
100->343 notes (residual range/middle errors are the deferred rough edges, not
aborts). Falsifiable fixture sg_generate_test.check_three_voice_pair_never_lacks_cs2
asserts a 3-voice pair is never returned with cs2 absent (seeds 42,7); fails
against the pre-fix fall-through. Disposition implemented + Resolution.

Full suite NOT run (flag runtests.cmd).

## 2026-06-23 (22:46) — Lab 'changed only' dead-end (#0078)

Reported: "lab is broken, only displays titles." Diagnosed it was not
broken code â€” the HTML served on the operator's port was byte-identical
to a working instance (only LF vs CRLF differed). The breakage was
persisted client state: the "changed only" filter chip with zero
overrides. In that state every knob panel rendered its title and no
rows, and the "show all" escape link is suppressed in changed mode, so
the page reopened (chip is persisted) as a wall of bare titles with no
way out.

Fix at source in renderGroups (tools/lab/static/index.html): in changed
mode, skip any group with no changed knob, and when none qualify render
one empty-state panel with a one-click "show all groups" link back to
the unfiltered view. Filed #0078, marked implemented.

Bob: nothing to hear â€” no notes, plan, or render changed; this is a
control-surface fix with no musical output. Bob abstains.

Chaz: the dead-end is removed at its source (D010 â€” generator prevents
the bad state rather than emitting it); no downstream patch, no guard
bolted on after the fact. The empty-state path reuses the existing
.showall affordance and flips the same chip state the chips already
own, so there is one code path for "return to all groups", not two.
Verified in the live preview by DOM assertion: changed+zero-overrides
yields 0 bare-title knob panels + the escape link; clicking it restores
all 11 panels (62 rows); a single override shows exactly its one panel.

NOTE: full pytest suite not run (operator runs runtests.cmd); change is
HTML/JS only, untouched by the python suite.

## 2026-06-23 (22:28) — Joint-3 tractability spike — Phase 1 gate

Closed the v1.7 Phase-1 question "estimate the combinations for approach A"
with a MEASURED spike, not algebra (operator: "phase 1 closes with listening
and estimating the number of combinations for approach a").

New: src/episode/joint_tractability.py (measure_joint_k â€” count-only forward
reachability over the production hard vetoes, generalised to K voices),
tools/tractability_spike.py (composes real sinfonia episodes, captures the
real outer-pair solver problems via a new inert PAIR_SPIKE_SINK in
episode_solver, builds a faithful inner voice, measures K=2/K=3), and
tests/joint_tractability_test.py (3 falsifiable checks incl. an
impossible-spacing fixture it must reject). The pair-solver instrumentation is
guarded by PAIR_SPIKE_SINK is None -> 2-voice corpus byte-identical.

Measured on 57 real sinfonia episodes:
- domain D = 7-13 diatonic pls/voice; per-transition wall = 4.61 us.
- KEY: the production solver is ALREADY a beam search (beam_width=500). So
  joint-K is never a compute question - per column it is beam_width * D^K.
- K=2 already prunes HARD and is operator-approved: up to 5501 legal
  states/col (mean ~640) vs the 500 beam - keeps ~9%.
- K=3: up to ~184k states/col (mean ~6k; count-only model under-reports the
  real solver ~2x). Compute feasible: ~1.6 s/episode, ~18 s/piece at beam=500.
- Verdict (inverts the plan's "lives or dies on compute"): joint-3 is
  compute-feasible; it lives or dies on whether a 500-wide (or modestly
  widened) beam still SINGS at the thinner coverage - an EAR question, with
  good prior since K=2 already runs at ~9% coverage and was accepted.

Doc drift fixed: v1_7_plan.md Phase 5 - corrected the cost model (state carries
a 2-pl memory per voice -> transitions are D^(3K) not D^(2K); D is diatonic
7-13 not chromatic ~30), recorded the measured numbers, marked 5c spike DONE.

Found + filed #0076 (HIGH): the sinfonia three_part_exposition recipe requires
cs2 but pair generation does not guarantee it - 3 of 8 probed seeds (7,2,100)
abort compose. Seed-dependent, so the single-seed (42) audition missed it.

Chaz: the spike reuses the production vetoes rather than reimplementing them;
the measurement is count-only because reachability is a function of the hard
vetoes alone. PAIR_SPIKE_SINK is a clean seam - inert by default, no A005
exposure. Full suite NOT run (flag runtests.cmd); targeted
joint_tractability_test green (3 passed), validate.py green (76 findings).

## 2026-06-23 (21:11) — Sinfonia: S-A-B exposition + alto/tenor/bass consort (audition steers)

Operator audition 2026-06-23 of the three-voice sinfonia flagged three things;
fixed two (the third is bigger, deferred):

1. Bars 7-9 were EMPTY: the standard_exposition recipe only states two voices
   (S in v0, A in v1, CS in v0), so the third voice never entered. Added a
   dedicated three_part_exposition recipe (S-A-B): the subject migrates down
   through all three voices â€” v2 states the subject at answer_end while v1
   carries cs1 and v0 carries cs2. New material counter_subject_2 -> the pair's
   second counter-subject (generated for voice_count >= 3). The two-voice
   genres keep standard_exposition, untouched and byte-identical. Bars 7-9 now
   carry all three voices.
3. The soprano recorder read squeaky: revoiced the consort down to
   alto/tenor/bass (forces [recorder_alto, recorder_tenor, recorder_bass]).

Still open (deferred, operator said "just want a feel, no need for 0 errors"):
2. The middle voice is silent ~bars 17-22 â€” those spans are a 2-voice cadence
   (T2 not done) and a 2-voice stretto entry (render_entry caps at one counter
   voice), plus a pedal-rep episode. Filling them needs the 3-voice cadence and
   3-voice development-entry work. The new low lines also breach the bass floor
   in places (range errors) â€” left for now per the steer.

Bob: warmer consort, and the exposition now reads as a real three-part entry
cascade instead of dropping a voice. Chaz: 2-voice genres byte-identical;
exordium/recipe tests green (21). Note count 234 -> 319 (third entry +
episode middle). Full suite not run (flag runtests.cmd).

## 2026-06-23 (20:59) — Per-voice GM programs — truthful consort audition

The shared .mid writer (exordium_writer._write_mid, used by the compose
pipeline) stamped the harpsichord GM program on every channel, so the SAT
recorder consort played back as a harpsichord. Made it per-voice: Instrument
gains gm_program (default harpsichord, so keyboard genres are unchanged); the
recorder YAMLs declare gm_program 74 (GM Recorder); the driver passes a
voice -> program map to _write_mid, which stamps each channel's own program
and falls back to harpsichord for any unmapped channel.

Bob: the sinfonia now auditions as three recorders, not a harpsichord trio.
Chaz: data-driven (A003) â€” the program rides the instrument YAML, no hard-coded
per-genre branching. .note is timbre-agnostic and byte-identical; keyboard
.mid unchanged (program 6); sinfonia .mid now program 74 on all three
channels. Falsifiable tests: per-channel programs are stamped; an unmapped
channel falls back to harpsichord (never silently program 0). 18 driver +
midi-writer tests green; validate.py green. Full suite not run (flag runtests).

## 2026-06-23 (20:50) — Three-voice T1b sub-step 3 — episode middle voice layered

Layered the interior voice against the frozen outer pair in render_episode
(_layer_middle_voice) and assembled it in _degrees_to_notes. The middle has
no skeleton (D005, computed); it rides the MERGED grid of the two outer
voices (sorted union of their attack onsets) so every realised vertical with
either outer voice is one of its grid positions â€” closing the #0023 realised-
parallel leak the per-voice grid left open (the same reason solve_episode_pair
merges).

Three solver additions, all gated so the two-voice path is byte-identical:
- ORIENTED interval classes (oriented_intervals). The legacy single-voice
  solve measured (this - neighbour) % 7, correct only for a neighbour BELOW.
  A middle has a neighbour ABOVE; a fifth up read as a fourth (class 3) and
  its parallel slipped the perfect-class veto. Oriented by is_above it reads
  as the fifth it is and is caught. This was THE bug behind the leaked
  parallels; the falsifiable fixture proves the unoriented path misses it.
- SOFT last knot (soft_last_window/pull), the single-voice analogue of
  solve_episode_pair's knot_soft_last: a free line's close deviates within a
  window (escalated 2->4->7) so the HARD solve closes cleanly instead of
  relaxing into a parallel.
- _pl_range_and_octave returns the re-anchored octave so the middle's base_pos
  and pl bounds share one frame (realising in a different octave than the
  bounds were measured against threw the voice an octave low, off-instrument).

The middle ALWAYS sounds: hard solve with soft-close escalation, then the
sanctioned D015 guaranteed-feasible relaxation as a never-yet-fired backstop.
NO rest and NO single-neighbour fallback â€” either reintroduces the dropped
voice's clash.

Bob (perceptual): the sinfonia's episodes now carry a third recorder line
instead of falling to a duet. It is a reactive inner voice (subordinate, not
co-equal â€” the named gap G1), but it sounds with the pair, not against it.
(Truthful consort timbres still pending: the .mid stamps harpsichord on every
channel â€” next.)

Chaz (architectural): +50 clean episode-middle notes (voice 1: 26 -> 76),
ZERO new errors. Outer pair byte-identical to before; the five two-voice
genres unchanged to the .note byte. The 12 remaining sinfonia errors are the
pre-existing ENTRY-placed middle's range breaches (bars 4-6), untouched â€” the
entry side, a separate fix. The +7 warnings are the reactive middle's soft
flaws (strong-beat dissonances priced-not-vetoed, an occasional crossing, an
exposed 2nd) â€” the T4 audition's B->A material. 99 solver+episode +
127 checker/driver/cadence/humanise tests green; validate.py green. Full
suite not run (standing convention) â€” flag runtests.cmd.

## 2026-06-23 (20:26) — Open v1.7 plan — Texture & Forces; archive v1.6

Opened v1.7 â€” the Texture & Forces cycle â€” superseding v1.6 (complete:
M0 ratified, Phase A bit-identical; its surface-variety levers #0061/#0058/
#0070 all closed wontfix, #0070 re-aimed: the blandness ceiling IS the
two-voice harpsichord duet, not its surface). v1.7 adopts the canonical
(Form x Texture x Forces x Idiom) decomposition normatively, converges the
two split lines (Forces/instruments on master; 3-voice Texture stranded on
cool-mccarthy, unmerged, 5 behind), and foresees four voices. Phases:
1 converge 3 voices on master (rebase + finish T1b layering/T2 cadence/
T3 checker via the A1 applicator/T4 gate); 2 Forces axis (#0074/#0075, the
Forces x Texture playability seam, the static binding object); 3 chordal
texture + never-all-attack rule; 4 first-class LeadSchedule (Form); 5 four
voices (C(4,2)=6 pairwise, approach-A/B becomes pressing). Carried debt:
humanisation validation/stochastic (v1.6 C2/C3) + Andante horizon (Phase D).
Archived v1_6_plan.md; updated CLAUDE.md to point at v1_7. validate.py green.

## 2026-06-23 (19:30) — Three-voice T1b sub-step 2 — frozen multi-voice solver context

Generalized episode_solver._find_path from a single existing_voice
(ExistingVoiceGrid) to a FROZEN MULTI-VOICE context: an ordered
tuple[FrozenNeighbour, ...]. Every hard veto (spacing ceiling, parallel-
perfect HC3, similar-leap HC6) and every soft pairwise term (motion, direct-
perfect, dissonance, spacing, interval-quality, voice-crossing) now folds
over all neighbours: a hard veto fires if ANY neighbour forbids the move;
soft costs sum each neighbour's contribution in tuple order. FrozenNeighbour
adds reg_off (neighbour.base_pos - solved.base_pos, #0059) so register costs
are measured in the solved voice's realised frame while pitch-class costs
stay anchor-independent. solve_episode_voice keeps existing_voice (lifted to
one reg_off==0 neighbour) and gains a mutually-exclusive frozen_neighbours.

Bob (perceptual): nothing to hear. Composition output is byte-identical
across all five two-voice genres AND the sinfonia (invention 32/314/1/4,
minuet 16/86/0, prelude 32/434/0/5, chaconne 32/161/0, sinfonia 32/234/12/3;
.note sha256 unchanged). Plumbing under the audible surface; the middle voice
is not layered until sub-step 3.

Chaz (architectural): the singular-context blind spot is closed at the DP
layer. The fold reduces to the exact legacy arithmetic, in the same float
order, for a one-neighbour reg_off==0 context, so two-voice is byte-identical
by construction, not by luck. Falsifiable fixture CheckFrozenMultiVoiceContext
rejects a middle line that parallels the NON-adjacent outer voice only when
both neighbours are in context; it caught a real parallel-check-previous
indexing slip (the #0023 pre-attack fallback) the solo-only suite could not
see. 59 solver + 96 episode unit tests green. No caller uses the multi-voice
path yet (sub-step 3 wires it), so the change is inert in composition.

Full pytest suite NOT run (standing convention); targeted episode + solver
suites green. Flagging it needs a runtests.cmd pass.

## 2026-06-23 (18:47) — Three-voice T1b step 1b: sinfonia composes end-to-end (3 voices)

T1b sub-step 1b (seam contract + outer-pair everywhere) DONE â€” the sinfonia
now COMPOSES END-TO-END as a three-voice piece (32 bars, 234 notes across
voices 0/1/2, playable .note/.mid).

The #0008 seam contract carries every present voice: driver._seam_vertical_at
(replaces _split_pair) anchors the common offset on the outer pair and samples
all voices sounding there. The renderer seam vetoes (_start_seam_for, end-seam
PairBoundary, pedal seam, follower end-seam, free-tail seam) are now defensive:
a veto needing a voice the adjacent section did not sound is skipped (no
vertical to parallel against). Two stray 2-voice idioms generalized:
_degrees_to_notes follower_v (derives the pair from spec.opening_octave) and
entry_planner development-entry cs_voice (opposite outer voice, guarded so an
interior lead never collides â€” was producing channel -1 when the tenor led).

All five 2-voice genres byte-identical: invention 32/314/1/4, minuet 16/86/0,
prelude 32/434/0, chaconne 32/161/0. validate.py green (73 findings).

The 12 remaining sinfonia errors are the UN-LAYERED middle voice clashing with
the outer pair (parallel_perfect/unprepared_dissonance/exposed_second/spacing/
voice_crossing) â€” episodes still render only the outer pair and the middle is
present only where entries placed it. Sub-step 3 (layer the middle voice
against the frozen pair) is the fix and the audible payoff. NOT yet auditioned
(premature until the middle is a proper continuous line).

## 2026-06-23 (18:24) — Three-voice T1b step 1: episode outer-pair generalization

T1b sub-step 1 (episode structural-pair generalization) DONE.

render_episode + episode_planner now agree the episode skeleton rides the
OUTER voice pair (top + bottom), with any interior voice layered separately
(not yet built). A _pair_other(v) = top+bottom-v abstraction replaces every
1 - leader_voice / != 1 / 1 - leader_voices[-1]; _figure_targets takes a
bass_voice param instead of testing voice==1; the planner alternates
lead_voice over {voice_count-1, 0} and assigns the two skeleton lines to
{lead, (voice_count-1)-lead}.

Byte-identical for the five two-voice genres BY CONSTRUCTION (every form
reduces to the old literal when voice_count==2). Verified: invention exact
at 32/314/1/4; minuet 16/86/0, prelude 32/434/0, chaconne 32/161/0 all
unchanged. The sinfonia now renders the outer pair and the break has moved
deeper, into the #0008 pairwise seam contract (driver _last_vertical_before
returns {0,1}); that and the middle-voice layer (sub-steps 1b/2/3) remain.

## 2026-06-23 (18:10) — Three-voice texture: T0+T1a (Forces axis + consort scoring)

Three-voice texture milestone opened (Texture axis, chosen over M4 sectional).
Operator rulings TV-1/TV-2/TV-3 (docs/Tier3_Design/three_voice_texture.md):
3 voices via sequential layering (approach B), voiced as a SAT recorder
consort â€” TV-3 amends charter GP-3 to reopen the Forces axis.

T0 (plumbing) DONE: new sinfonia genre + brief; voice_count threaded through
the imitative knob schema (inversion_distances per-additional-voice) and the
three genre-keyed bar tables in formal_planner. Cheap-reveal validated the
predicted break order exactly.

T1a (consort scoring) DONE: declarative Forces axis (A003) â€” genre `forces:`
list -> ResolvedBrief.forces (validated in brief_resolver) -> driver
scoring_from_forces() loads one monophonic instrument per voice, replacing
hard-coded harpsichord_scoring when forces is set. 2-voice genres (forces
absent) keep the harpsichord path byte-identical (invention smoke: 32 bars,
314 notes, 1 error â€” baseline unchanged). validate.py green.

T1b STARTED: entry-planner 2-voice gate relaxed to {2,3}; the exposition/
development/peroration layout is already N-voice-shaped. Traced to the real
critical path â€” render_episode renders a 2-line PairedSkeleton; the third
voice must be layered against the frozen pair (design recorded). NOT yet
built. Savepoint commit before the shared-renderer surgery.
## 2026-06-23 (15:52) — M3 chaconne — occasional ground-bass walk (operator steer)

Operator auditioned the M3 chaconnes (2026-06-23): "all good, the ground bass
is appropriate but a little occasional surprise would add life." Answered with
a sparse, computed ground-bass WALK in ground_renderer.py.

WHAT CHANGED
- The plain held-root ground stays the default. On a sparse subset of later
  full cycles (_bass_surprise_bars: first two cycles plain so the ear learns
  the ground, then every other full cycle decorates ONE bar, rotating which
  root-move it walks), the bass strikes a chord tone on beat 3 that leans
  toward the next bar's root.
- The DOWNBEAT stays the ground root, so harmony + recurrence are untouched
  (the ground still recurs intact -- verified: A3-D3-E3-A3 every cycle, walks
  only fill the bar's second half).
- The walk tone is rendered AFTER the melody and CHECKED against it (consonant,
  parallel-clean both sides of the beat, D013); falls back to the plain held
  root whenever nothing is safe -> can never add a fault (D008 + clean
  fallback). It is a rhythmic-architecture change to the bass voice, not a
  contour costume (the "surface variety is not real variety" steer).

All three keys re-render with ZERO hard faults (Am/Cm/Em). Am walks: bar 10
F3 (iv->V), bar 19 B3 (V->i), bar 25 C3 (i->iv) -- three connecting tones on
three different root-moves. 15 variation tests pass (added a falsifiable
surprise test: a static ground has one bass note/body bar; a walk-every-bar
bass is not "occasional"). gait/periodic suites green; validate.py OK.

BOB: after a couple of plain turns that fix the ground in the ear, the bass
now occasionally steps off the downbeat and leans into the next chord -- a
small forward tug that breaks the tread without unsettling it. Sparse enough
to stay a surprise, not a new ostinato. Whether 2-3 events per piece is the
right dose is the operator's ear to judge on the re-render.
CHAZ: the surprise is contained entirely in the bass pass of ground_renderer;
the model, the grid, the invariants and the melody are untouched. Safety comes
from ordering (melody first, bass checked against it) + a fallback to the held
root, so the walk is strictly additive and fault-free by construction. The
schedule is deterministic (A005), so the .note stays byte-reproducible.

## 2026-06-23 (15:30) — M3 — the variation/ground model (a minor chaconne)

M3 BUILT (genre_pluralism.md GP-2, the third model: figuration -> periodic ->
**variation/ground** -> sectional). genre `chaconne` -> composition_model
`variation`. Three files to audition: output/m3/chaconne_{Am,Cm,Em}_42.mid
(seed 42, humanised default render, one chaconne per key -- the minuet's
deterministic-from-context pattern). Design: docs/Tier3_Design/variation_probe.md.

WHAT WAS BUILT
- VariationModel (src/composition_model/variation.py), registered in the
  registry -- no orchestrator edits (the Â§11 promise holds for the 4th model).
- A closed four-bar ground i-iv-V-i (GROUND_DEGREES), tiled as whole cycles;
  the final cycle hands its closing V->i to the one structural PAC. Single-key
  spine (a ground is tonic-anchored); a chaconne is continuous, so exactly one
  cadence.
- ground_renderer.py: the bass STATES the ground (chord root, one note/bar,
  held -- bit-identical every cycle, the recurring substrate); the melody is
  the VARIATION (the gait's chord-tone walk reused, A002/A007) whose note
  budget per bar BUILDS across cycles (2->6), COMPUTED from the cycle index
  (D005), genre-owned. The ground is sacred, so the melody yields at parallels
  (threaded across cycle seams) and is register-capped to the spacing ceiling.
- validate_variation_invariants: ground-recurrence + continuity; ships 4
  falsifiable fixtures it rejects. 14 variation tests pass; periodic/figuration/
  gait/driver tests (48) still green; validate.py OK.

All three render with ZERO hard faults, zero warnings (Am/Cm/Em).

BOB (perceptual)
The ear should lock onto a slow minor tread that comes round again and again
-- the same four-bar bass (A-D-E-A in the Am take), seven times -- while the
right hand grows over it: first a bare two-note-per-bar outline, then three,
four, by the sixth turn a running line. That cumulative animation over a fixed
bass is the chaconne gesture, and it is here by construction, not by accident.
The close is satisfying on paper: the only chromatic colour in the piece, a
V-of-V, leans into the final dominant, and the leading tone resolves up to the
tonic in a full perfect cadence. The open question is purely a matter of
listening, and only the operator can answer it: under a stately one-note-
per-bar bass, does the two-voice texture sing, or does it sound thin -- a tune
and a plod rather than a duet? If thin, the fix is a more active ground bass
(a moving line inside the same fixed harmony), a surface lift, not a form
change. NEEDS THE OPERATOR'S EARS -- I judge structure, not taste.

CHAZ (architectural)
The model is the cleanest instance of the Â§11 registry promise so far: a new
subclass + one MODELS entry + one genre YAML + three GENRE_BARS dict rows, and
nothing in the resolver/planner/driver was touched. The Â§9 claim that
variation/ground is the most engine-native model is borne out -- the ground
needed no new harmonic machinery: it IS a FigurationSpec progression, and
plan_harmonic_grid lays the recurring substrate for free through the existing
figuration path. The one genuine new capability is the inverted voice-leading
discipline: the gait lets the bass adapt to the melody, but a ground bass
cannot move, so the melody carries the parallel-avoidance (D013, threaded
across cycle seams to survive the dominant-prep override) and the spacing
guard (the melody is capped under PIECE_MAX_SPACING_SEMITONES because the bass
cannot rise). Both are prevention at source (D008), no downstream repair.
Determinism holds (A005): density is a pure function of the cycle index, the
.note is byte-reproducible (deterministic test passes). DEBT: the closed
i-iv-V-i ground and the linear density ramp are the simplest credible choices;
seed-driven ground/contour variety is the analogue of the minuet's named
follow-up, deferred until the ear rules on the single deterministic instance.
## 2026-06-23 (15:58) — Minuet variety deepened to structure: harmony + rhythmic architecture

Operator verdict on the first variety cut: "technically different but all cut
from exactly the same harmonic and rhythmical model." Deepened the seed variety
from surface to STRUCTURE, two new per-piece axes on GaitVariant (planner-drawn
from content_rng, A005; stamped on every span):

HARMONY: one root-degree progression cycle drawn from GAIT_PROGRESSION_CYCLES
(descending fifths / galant I-V-vi / ascending step / plagal rocking /
submediant), fitted to span length and tonic-resolved at the close by
plan_figuration_progression(cycle=...). Two minuets in the same key now differ
in phrase harmony, still handing cleanly to the structural cadences. Prelude
keeps the default cycle (figuration model untouched).

RHYTHMIC ARCHITECTURE: the phrase is no longer one repeated cell â€” a PRIMARY and
a contrasting SECONDARY statement cell are arranged across the bars by a drawn
plan (GAIT_RHYTHM_PLANS: AAAA / AABA / ABAB / ABAA), last bar the cadence cell.
Both cells attack every strong beat, so the bass-consonance invariant holds.

THIRD LATENT DEFECT fixed at source: the within-gait parallel check compared the
new bass to the melody at the PREVIOUS bass's onset; once bars carry different
cells a weak melody note moves under the held bass between two bass attacks. The
check now uses the melody sounding just before the bass change (mel_just_before),
which also subsumes the earlier span-seam guard.

EVIDENCE: 12-key x 50-seed sweep (600 minuets) all hard-fault clean; gait
10 / periodic / figuration tests 44 passed; new falsifiable tests (harmony
varies by seed; phrase rhythm has internal contrast vs the all-primary plan).
Audition: output/minuet_variety/minuet_C_{1,2,3,5,7,11}.mid â€” distinct
progression AND rhythmic plan per seed.

NOTE: full pytest not run here (runtests.cmd) â€” flagged for the operator.

## 2026-06-23 (15:27) — Minuet seed-driven melodic variety + #0071 closed

Closed finding #0071 (cadence variety) â€” operator approved by ear; flipped
disposition to implemented with a Resolution section.

Built the M2 follow-up: seed-driven melodic variety for the minuet. The tune
was deterministic-from-context (one minuet per key); it now varies by seed.

WHAT: a per-piece GaitVariant (common/domain.py) â€” statement-motif rank,
cadence-cell rank, arch peak fraction + height. Drawn in the planner
(PeriodicModel.build_sections, content_rng salted by SEED_CONTENT_VARIANT_SALT;
A005 RNG-in-planner) and stamped on every span (a minuet keeps one recurring
motif). render_gait consumes it deterministically: ranks index modulo the live
candidate count (no illegal draw); the arch peak/height come from
GAIT_PEAK_FRACTION_CHOICES / GAIT_PEAK_STEPS_CHOICES. build_sections gained a
content_rng seam param across all three models (imitative/figuration ignore it).

TWO LATENT SEAM DEFECTS the variety sweep exposed and fixed at source:
1. The gait melody now follows the harmonic grid's PER-BAR local key, not the
   span's nominal key. A cadence's dominant-prep re-keys the span's final bar
   (grid tonicises the dominant a bar before the stamp); the melody used to
   sound the span key's degree there (F-natural under a tonicised G ->
   unwarranted_chromatic). D008/D013.
2. The gait bass is forced imperfect at BOTH span<->cadence seams against the
   melody pitch SOUNDING at the seam (the span's last note can be a weak note
   over the held last bass â€” a strong-beat-only guard missed it), so neither
   seam can complete a parallel perfect into the fixed cadence stamp.

EVIDENCE: 8-key x 40-seed sweep (320 minuets) all hard-fault clean; ratified
corpus (full.yaml seeds 42/3331) still clean; gait/periodic/figuration tests
43 passed. New falsifiable tests: melody varies by seed, seed-stable,
clean-across-seeds (the sweep), motif rank selects distinct cells.

AUDITION: output/minuet_variety/minuet_C_{1,3,5,10,14}.mid â€” same key, five
distinct motif cells + varying contour, for the operator's ear.

NOTE: full pytest suite not run here (runtests.cmd) â€” flagged for the operator.

## 2026-06-23 (14:34) — Canonical cadence engine (slot/strength/type/tells) — #0071

Goal (operator /goal): "in all generated pieces I hear the same cadences every
time ... devise and implement a canonical, universal, elegant cadence solution."
Implements the operator's design note docs/Tier3_Design/cadence_notes.md.

WHAT CHANGED (selection only; the renderer still stamps spec.template):
- New canonical policy: data/cadences/policy.yaml + src/cadence/cadence_policy.py
  (A003). Three axes: structure->slot (assign_slot), slot->(strength,type) by a
  seeded variant (cadence_for_slot), type+strength+metre->tells (cadence_tells)
  which select the realisation template (realise) from a per-type menu.
- cadence_planner: cadence_type_for + template_for REMOVED; plan_cadences and a
  shared build_cadence_spec drive every cadence through the policy. Seeded
  cadence_rng = Random(seed + SEED_CADENCE_VARIANT_SALT), threaded via
  formal_planner -> model.plan_spine (A005: RNG in planner, deterministic
  replay). periodic medial is now the DOUBLE-BAR slot (IAC/PAC by draw).
- New renderable PHRYGIAN type (minor iv6->V, 1 bar, bass (b)6->5 semitone):
  template, harmonic proto, invariant; renders checker-clean.
- Deferred (wired+traced): HEMIOLA tell metric reshape (grid-seam risk) and
  PLAGAL coda (piece-length change). EVADED/ELIDED = passing-mod demotion.
- Falsifiable validator: load_policy rejects 4 malformed-policy fixtures.
- Docs updated (cadence_planner.md, cadence_renderer.md, cadence_notes.md);
  finding #0071 documented, kept OPEN pending the ear.

VERIFICATION: targeted suites green (cadence_policy 12, cadence_renderer 18,
formal_planner, periodic, harmonic_planner); validate.py OK; Full/{13,42,3331}
fault-clean; cross-run deterministic per seed. Full pytest NOT run here â€” needs
runtests.cmd.

BOB (perceptual): The monotony is broken at the level that matters most â€” the
KIND of cadence now changes within a piece and between pieces. full/13 reads
IAC@17 -> deceptive@26 -> PAC@33; full/42 withholds twice (DC, DC) before the
close; Am/99 closes a major section authentically, evades at the Em peak, then
lands the home PAC. The deceptive at the tension peak is a real "refusal to
settle" the old all-PAC surface never gave. The minuet's double bar is no
longer a carbon copy of its final: seed 13 closes both perfectly but seed 3331
makes the double bar imperfect (IAC) against a brilliant trillata finish. The
final close itself varies â€” plain composta, doubled doppia, or trilled.
Caveats I can hear coming: in a 2-cadence piece the variant can still draw the
same realisation template twice (full/13 is composta+composta), so the type
contrast carries the variety, not the gesture; the suspension colour is a flat
7-6 everywhere because this corpus is Jv=-7 (PR-021, pre-existing, not this
change); and the hemiola I see flagged on the minuet is NOT yet audible (its
reshape is deferred). This needs a real audition of the humanised render before
I'll sign it off â€” I'm reading structure, not hearing timbre and feel.

CHAZ (architectural): Selection collapsed to one data-driven authority
(A002/A003): a single policy file and one pure-function module, consumed
identically by every composition_model through one build_cadence_spec. The
tension type-table and tension template-table are gone (D005: the cadence is
computed from slot/strength/tells + a budgeted seeded draw, not predefined per
genre). RNG sits in the planner and replays deterministically (A005);
engraving stays byte-reproducible per seed (verified). Blast radius was
contained â€” 8 files touched, the renderer untouched in its note-synthesis path
(it stamps whatever template the policy names). PHRYGIAN is wired end to end
(type set, proto, invariant, self-prepared guard, template) rather than
half-supported. The validator is falsifiable (4 rejected fixtures), satisfying
the finding's bar. Residual debts, all documented: the suspension VALUE still
flows from the legacy suspension_for(tension, Jv) rather than a policy-driven
tell value, so the tells model and the suspension field coexist at one seam;
hemiola realisation and the plagal coda are carried but not placed. None block
the variety win; all are named in cadence_notes.md and #0071.

## 2026-06-23 (13:30) — M2 Probe 2b -- the minuet gait + a de-plodded performance (successful)

The periodic model now ships a real minuet. Probe 2 (the gait) built and
ACCEPTED by ear ("a successful minuet"; le mieux est l'ennemi du bien).

THE GAIT (composition). New figuration/gait_renderer.py realises each
non-cadence span as a SINGABLE MELODY over a light bass, in 3/4, replacing
the prelude's figure-over-bass. The melody is a motif-rhythm walk arched
across the phrase: one recurring asymmetric cell (the tune, not a figure)
that attacks every strong beat, chord tones on the strong beats, steps
between, a peak near the phrase middle. The bass takes a chord tone on each
strong beat chosen CONSONANT below the melody and parallel-clean against it
(the figuration "bass adapts to the lead" idea, with consonance added so the
exposed two-part texture is fault-free where the first cut had strong-beat
4ths/tritones). Motif rhythm COMPUTED from the partition engine, not a table
(#0073). PeriodicModel.render_body calls it instead of render_figuration --
registry dispatch, no orchestrator edits. Minuet genre flips to 3/4.
Deterministic (A005). v1 tune is deterministic-from-context; seed-driven
melodic variety is a deliberate follow-up.

GENRE TEMPO (new feature). Tempo is now a genre-owned knob (like
humanisation_intensity): brief_resolver reads `tempo`, ResolvedBrief carries
tempo_bpm, compose() uses it unless the CLI overrides (--tempo). DEFAULT_TEMPO_BPM
moved to constants.py. The minuet carries 159 BPM.

THE PERFORMANCE (humanisation), de-plodded by operator ear over several rounds.
The bare minuet exposed that the performance layer plodded: expression was
invested in velocity (near-inaudible on a harpsichord) while timing/articulation
were uniform and too subtle to hear. What landed (global to harpsichord/baroque):
- Phrase tempo ARCH: timing._tempo_multiplier now eases to rubato_peak_position
  then relaxes (the breath the doc always described but the code did not do --
  it only had a late ritardando). The warmth knob.
- METRIC articulation: a new ArticulationProfile.metric_articulation -- weak
  beats lift, strong beats land (the dance bounce, not uniform detachment).
- SINGING melody: ArticulationProfile.melody_legato -- the melody voice connects
  (warmth) while the light default_gate keeps the bass crisp.
- Velocity: this soundfont DOES render velocity as dynamics, so the window was
  widened and the base (VOICE_VELOCITIES) lowered into the mid-range so quiet-
  vs-loud is apparent and the soft end opens; shaping coefficients raised.
- Shorter default gate (lighter touch); bigger agogic peak lean.

Tests: new gait_test.py (clean render = the consonance invariant; determinism;
the strong-beat-pulse motif, with a falsifier). humanisation merge test made
robust to coefficient tuning. periodic reprise test made metre-agnostic (it had
a 4/4 assumption the 3/4 flip exposed). 107 touched-area tests green; validate.py
OK. Full suite (runtests.cmd) NOT run -- flagged.

Bob (perceptual): a real minuet now -- a triple-time tune you can hum, a neighbour
motif arching to a peak and returning, the first half cadencing to the dominant
and the second restating then closing home. The performance dances: it breathes
(phrase arch), the melody sings over a light buoyant bass, strong beats land and
weak beats lift, and there is light and shade. No longer a beginner sight-reading.
Caveat: the tune is one minuet per key until seed-variety lands.

Chaz (architectural): the gait is a true surface peer -- render_body dispatches
to it with zero orchestrator edits, reusing the figuration octave/parallel/spelling
core. The performance work is the v1.6 C2/C3 territory reached early by ear, not
measurement -- the arch/articulation/legato are now real models, not near-zero
coefficients; the velocity finding (a wide, mid-anchored window) corrects the
"dynamics are wasted on harpsichord" assumption. The one debt: these were tuned
blind against one ear on one piece; a validation corpus (C2) would anchor them.

## 2026-06-23 (11:24) — M2 Probe 2a -- 3/4 cadence templates; Probe 1 ruled by ear

Re-auditioned M2 Probe 1 (binary form) per operator request, then opened
Probe 2 (the gait) staged 2a/2b.

PROBE 1 RULED BY EAR (operator, 2026-06-23). Re-rendered output/m2_probe1/
(minuet vs prelude vs full, seed 3331, C, binary form with the A A B B
repeats) to harpsichord WAV. Operator verdict: minuet and prelude use
"identical material, just shuffled differently -- close to identical"; only
full (imitative) is "completely different"; and the minuet is (correctly
noticed) still 4/4. So binary form ALONE, under an identical surface and
metre, does NOT read as a distinct genre -- the staging's flagged risk,
confirmed. Not a defect: the binary spine is correct and stays. The genre
lives in the gait, not the cadential skeleton (m2-periodic-state note).
Probe 1's question is answered "no"; work moves to the gait.

PROBE 2 STAGING. The gait bundles two new variables (triple metre + the
melody+accompaniment surface). To keep one coherent change at a time and
avoid throwaway work, staged:
- 2a (this commit): the 3/4 cadence templates the gait needs. cadenza_doppia
  and cadenza_trillata (the two a PAC selects by tension) plus cadenza_grande
  now carry 3/4 variants, re-barred from the 4/4 originals and the proven 3/4
  cadenza_composta. Verified parallel-clean (D013) across major/minor and
  with/without suspension, with a falsifying bad-3/4 fixture (bass doubles the
  soprano line) the same walk rejects.
- 2b (next): the metric-gait surface -- a phrased melody + accompaniment in
  3/4, COMPUTED not predefined (the #0073 lesson: reuse the singing-subject +
  rhythm-budget machinery; no bass_pattern table). The metre flips to 3/4
  THERE, with the surface.

WHY THE METRE FLIP IS HELD FOR 2b. Flipping the minuet to 3/4 now showed the
figure-over-bass surface does not transplant: its #0073 rhythm budget stalls
the bass in triple time (figuration_checker rejects it). Fixing a surface 2b
deletes is throwaway, so the minuet genre stays 4/4 until 2b swaps surface and
metre together. The minuet remains renderable (4/4) at this commit.

Chaz (architectural): 2a is pure cadence-library infra -- adds 3/4 keys to
three templates, no selection-logic change, 4/4 paths byte-unaffected. The
load+sum validation and the D013 parallel sweep both now cover 3/4. Bob: no
new audible artifact this commit (2a is infra; the minuet stays 4/4) -- the
audition comes with 2b's gait.

Tests: cadence_renderer_test 17 pass (incl. the 3/4 sweep + falsifier);
formal_planner/harmonic_planner/periodic/figuration 102 pass; validate.py OK
(73 findings). Full suite (runtests.cmd) NOT run -- flagged.

New: briefs/minuet_probe.yaml (audition brief). Touched: templates.yaml,
minuet.genre.yaml (comment only), periodic_probe.md, cadence_renderer_test.py.

