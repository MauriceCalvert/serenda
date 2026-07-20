# TODO

Loose work items without a single repro. Concrete defects go to
`workflow/findings/` (run `todo.cmd` at the repo root for the queue).

## Shelved (tried hard, failed)

Directions the operator abandoned by ear. Recorded so they are not re-proposed
as ready work; revive only on a fresh, sharper goal.

- **Chromatic idiom** — shelved 2026-07-12 ("tried hard but failed"). The
  chromatic figuration idiom never reached the ear bar: a free chromatic melodic
  line just clashes, and the harmonised descending-chromatic-bass (passus
  duriusculus) was analysed but never landed as a distinct, approved idiom. Kept
  in the taxonomy as a figure family; not pursued.
- **Ricercar** — shelved 2026-07-12 ("tried hard but failed"). See findings
  #0159 / #0160 (both wontfix): the episode rep-seam reseat shipped, but the
  deeper voice-0 register bug and the genre as a whole are off the publish path.

## Operator decisions needed

(none — all previously listed decisions were ruled 2026-06-11 and
live in v1_3_plan.md: D013 pair gate -> item 11 (option B, freeze
amendment signed off); criterion-2 gate -> item 10 (D012 severity
tiers, gate = zero ERRORS, pedal exemption amending R015).)

## Architectural-hygiene cycle (opened 2026-06-24)

Module-split / interface / purity work with no single defect repro (the
forked-logic, constant-drift and dead-code *defects* are findings
#0087–#0089). Rulings and the wave plan live in `v1_7_plan.md`
("Architectural-hygiene cycle"). All gated by the engraved-score
byte-identity guard; each item owns disjoint files and preserves its
public import surface. Waves 0–2 landed 2026-06-24, byte-identical
throughout (guard 6/1; full suite 762).

- **DONE — Split `episode/episode_solver.py`** — 3053→163-line facade +
  `solver_types/costs/constraints/path/pair`. Melodic terms single-sourced in
  `solver_costs`; `_voice_melodic_cost`/`transition_cost` call them; `_find_path`
  keeps its inlined hot loop (perf contract) with an equivalence test proving
  inline == function. Pairwise/hard fork left intact.
- **DONE — `figuration/` shared skeleton** — Wave 1 extracted the emit-tail
  (`_emit.py`); Wave 2 extracted the base-position setup (`_skeleton.py`).
  `__all__` on all three renderers.
- **DONE — `subject_generator/` interface + purity** — `__all__` on 22
  modules; purity audited (already compliant). Coupling investigation
  delivered as `docs/Tier3_Design/subject_generator_decomposition.md` (the
  solver↔countersubject / kopfmotiv↔objective restructure is future work,
  NOT to be split blind — see the note).
- **DONE — `episode/episode_renderer.py`** — the `render_episode` god-function
  decomposed (1213→~80 statement lines; pure-core accumulators via frozen
  `_EpisodeContext`/`_RepetitionOutput`), THEN physically split: 3410→302-line
  facade + `render_solve/types/grids/knots/seams/middle/repetition/free_tail`
  (clean import DAG, no forced cycles). Facade re-exports the full public +
  test-reached surface.
- **DONE — #0090** (renderer/solver crossing + dissonance taxonomy fork) —
  unified into leaf module `episode/voice_leading.py` (`is_crossed`,
  `dissonance_class`, rehomed `TRITONE_PAIRS_*`); byte-equivalent (the forks
  had not drifted).
- **DONE — `subject_generator` decomposition (§7 Waves 1-4)** — investigated
  (`docs/Tier3_Design/subject_generator_decomposition.md`) THEN built, all
  byte-identical @ea13555: generate.py god-function split; kopfmotiv scoring
  viewpoint registry; SolverContext/ObjectiveWeights decomposed; solver↔CS
  inverted via a `ModelContribution` protocol (CS theory in `cs_contributions`
  behind `solver_seam`, `solve_pitch_sequence` CS-agnostic). Wave 4 designed by
  an adversarial design workflow. Open follow-ups: #0092 (restore the dead
  suspension/SBD blocks — output-changing, ear-gated), #0093 (Tier4 doc),
  #0094 (model-snapshot opt-in gate). Optional remaining: a
  `nearest_pos_in_register(...)` util (~9 octave-search loops; register-clamp
  edge cases differ per site — byte-identity gates it).

## Lab UI improvements (operator notes, 2026-06-24)

Merged from the operator's `lab_improvements` scratch. Scope: `tools/lab`
(`manifest.yaml`, `static/index.html`, `lab_core.py`).

1. Top-bar **pieces | subjects** toggle: when *pieces* is selected, hide all
   subject widgets; when *subjects* is selected, hide all non-subject widgets.
2. Hide any widget that is empty for the current selection (e.g. genre
   chaconne).
3. Tension-curve points show a hand cursor on rollover but cannot be changed —
   make them draggable/editable.
4. The message window under the piano roll must be vertically resizeable
   together with the piano roll.
5. Countersubject widget: the strong-beat-dissonance control still defaults to
   0 — that was an acceptance-testing affordance, intended to be hardwired
   afterwards. See **#0092** (Bob ruled the SBD penalty should come off 0;
   restoration is output-changing and operator-auditioned).

## subject_generator parameter rework (operator notes, 2026-06-24)

Merged from the operator's `subject_generator_rework` scratch. These are
musical parameter-tuning intentions — they change output, so they are
**ear-gated (not byte-identity-gated)** and distinct from the structural
decomposition tracked in `docs/Tier3_Design/subject_generator_decomposition.md`.
Audition before any default moves.

- **kopfmotiv (km):** gesture pool = 0.5; min leaps = 1; min pool = 10;
  top-k = 5; quality-min = 0.9; leap floor = 4. Unify the per-genre span
  (fugue 5 / invention 9) into a single **span 5–12**. Remove `tonic_max`
  (the tonic-saturation cap).
- **subject line:** the ascending-bonus range 0..50 should **center at 25**;
  **delete** figure-regularity.

## Three-voice texture (Texture axis, milestone)

Add a third voice — see `docs/Tier3_Design/three_voice_texture.md`
(operator rulings TV-1 ADOPTED, TV-2 = sequential layering, 2026-06-23).
Chosen over M4 sectional because the blandness ceiling (#0070) is a
texture symptom, not a form one. Staged T0→T4 in the design doc:

- **T0** — `sinfonia.yaml` (`voice_count: 3`) + thread voice_count
  through brief_resolver→formal_planner→scoring; observe the first hard
  break and confirm it matches the predicted seam order. (cheap reveal)
- **T1** — generalize episode context `ExistingVoiceGrid`→ a frozen
  multi-voice frame; fold `_find_path` cost terms over all frozen
  neighbours (DP state stays single-voice). Includes G2 (3rd exposition
  entry) and G3 (per-voice register budget).
- **T2** — cadence renderer N voices (drop `assert len==2`, indexed-voice
  template).
- **T3** — checker 3-voice rules over `_all_voice_pairs`.
- **T4** — integration + Bob→Chaz audition + the B→A escalation gate
  (does the reactive middle (G1) sound subordinate?).

Named gaps the operator has accepted up front: G1 middle voice reactive
not co-equal; G2 3-voice exposition unscoped; G3 register budget. A
joint N-voice DP (approach A) is the deferred purity upgrade, gated on
T4's ear verdict.

**Parked Rameau clavecin forms gated on capability (2026-07-11).** The
`rameau_clavecin` analysis (`docs/Tier3_Design/rameau_clavecin_analysis`) found
four textural poles; two are built and live (`rameau_moto` = figuration/carrier-swap,
`rameau_musette` = pastoral drone), two are PARKED on capability that is not yet here:

- **La Gracieuse (menuet, homophonic pole) — gated on THIS 3-voice milestone.**
  Its faithful Rameau texture (exemplar 9475) is an RH tune DOUBLED in parallel
  SIXTHS over a held tonic pedal — three simultaneous strands, which the committed
  2-voice periodic model cannot voice (a bare re-key just duplicates the house
  minuet). Build it once a third/fill voice lands: the 6th-doubling line over the
  pedal on the `render_gait` path. A clean concrete T4-audition use case — a galant
  parallel-6th menuet.
- **L'Écho (rigaudon, imitative pole) — gated on IMITATIVE-MODEL development, not
  voices.** Built then parked by ear (memory `rameau-rigaudon-parked-imitative-spins`;
  `invention` re-key, octave answer, Em): the ImitativeModel SPINS — ~3 subject
  entries in 35 bars, long episodes looping one neighbour cell, static-reading rhythm
  (the "engine spins, Bach travels" wall). Re-attempt a standalone imitative Rameau
  dance only after the imitative episodes RE-ENTER / DEVELOP the subject in the tour
  keys instead of looping (the same block that parked imitative/CS genres). Note: the
  verbatim octave answer (`answer_interval: 8`) also parallel-octaves the two hands
  where they track — a tonal 5th avoids that.

check_piece should DETECT a crossed minor 2nd (the lower-role voice a
semitone above the upper at a common offset), so composed PIECES are
guarded for it, not just subject generation. #0067 prevents it at the
subject-pair gate (`generate._crossed_minor_seconds`), but the piece
checker still misses it (D010: guards detect, generators prevent). No
current piece repro — file a finding if one surfaces in a composed
episode/entry; until then this is hardening.

#0066 watch item: when the ceiling-aware uncross (`episode_renderer.
_uncrossed_opening_knots`) declines a tessitura-breaching shift and accepts
the soft crossing, the re-pitched joint solve can expose a parallel-perfect
elsewhere on an already-marginal piece. Repro: the `invention`/Freude brief
at seed 18 (`output ... invention_G_18`) gains a parallel at bar ~16 (1 → 2
hard errors) while its range error is removed. Likely a [[0058]]-class
seam parallel surfaced by the register change, not the uncross logic
itself. Promote to a finding (or fold into #0058) if it recurs on a
shipping-corpus piece; the Full/{13,42,3331} corpus is unaffected.

Add Andante's full 28K diminution table to episode_solver.

Audit Andante's 30+ Viterbi cost terms (docs/Tier4_Specs/viterbi_specs.md)
against episode_solver's implemented set; port the terms that matter.
Follows from the 2026-06-10 episode-canon ruling (option A).

In prose for humans, write the project name "sérenda" (front-stressed,
SÉ-ren-da) so it does not read as rhyming with "surrender". Plain
"serenda" is the fallback for URLs, code, file paths, and identifiers
where the accent gets dropped.

## Humanisation layer (ported 2026-06-17; docs/Tier5_Guides/humanisation.md)

Build the validation corpus the design's §"Validation Strategy" calls
for: compare humanised output against transcribed performances (the Bach
samples in docs/Tier6_Reference/andante/viterbi/bachsamples/ are the raw
material). Until then the profiles are unvalidated hand-tuning.

Declarative-rules pass (A001) over the humanisation models — DELIVERED
2026-06-20 (v1.6 Phase A2, narrow scope). The additive boolean-flag
contributions (agogic, voice balance, the flag arms of harmonic tension)
now share one `sum_flag_contributions` applicator over a `FlagContribution`
tuple (`humanisation/analysis.py`). The continuous / non-commutative
formulas (rubato, envelope, motor, contour, metric, the articulation gate
chain) stay as local formulas by operator ruling — forcing them into a
data DSL would worsen the tuning surface. Byte-identical render.

Decide whether to reinstate the stochastic-drift and touch-variation
models as a true render-time RNG draw (fresh seed per render, logged so a
take can be replayed; pinning opt-in). Per the 2026-06-22 operator ruling,
A005 bounds the engraved music, not the performance pass, so live RNG is
legal here -- no planner-seeded replay required. Gated on C2 (add only if
the deterministic layer reads as mechanically regular). Omitted in the port.

## Future: corpus gesture extraction (BLOCKED — defer until SATB is nailed down)

Mine Bach's distinctive recurring figures from the SQLite corpus
(`D:\projects\Barok\barok\db\bach.db`, 1,883 pieces) and curate them into
the hand-authored gesture vocabulary (`data/subject_gestures/`). This is
the one corpus use consistent with the figure-driven architecture: it
outputs DATA for the generate side, never a learned solver objective or
structure learning (both proven dead ends across ~2 years of prior work).

The whole pipeline already exists across the codebase (datalayer, ILP
melody extraction, BarokV4 SIATEC/vocabulary); the only new component is a
cross-composer distinctiveness score ("frequent in Bach AND rare in
Haydn/Mozart/Scarlatti" = recognisably Bach). Acceptance is by ear +
provenance, not score reading (operator cannot read notation).

Full prototype-from-cold spec: `docs/Tier3_Design/gesture_extraction.md`.
Sibling survey notes (Strasheela applicator, CHORAL rule-taxonomy, and the
RULED-OUT Markov-constraints) are in the same Tier3_Design folder.

DO NOT START until SATB / four-part writing is nailed down (operator,
2026-06-20). This is fruit for a future version.

## Performer hints are COMPOSED, not engraved (operator ruling 2026-07-03)

The engraved pages read sterile next to a real Bach urtext because the
composed surface carries no performance speech. Operator ruling: "trills are
either written out or absent; if they should be there, it's the planner's
job" — the notation layer stays faithful to the surface (D008) and never
invents signs. The gap is therefore PLANNER work, in taste order:

1. **Ornament plan — FIRST SLICE BUILT (2026-07-03).** `Note.ornament`
   (planner-owned, VALID_ORNAMENTS) + the cadence renderer realises the
   `cadential-trill` tell as a sign on the soprano's penultimate note when
   the drawn template does not write it out — every final PAC now closes
   with its trill, written out or signed. REMAINING: mordents on long
   opening notes (same mechanism, needs a planner rule for WHERE).
2. **Sparse articulation slurs.** Bach autographs slur paired sigh figures
   and some triplet groups — a voice-leading statement, so composed, not
   editorial carpet. Needs a slur field on the surface + planner rules.
3. **Final fermata.** Bach closes nearly every piece with one; the planner
   marks the final chord, the writers engrave the sign.
4. Dynamics: NONE for harpsichord (authentic); revisit only for consort.

The writers already engrave any of these the moment the surface carries
them (S5.7/S8 element contracts are specced and the sign vocabulary is in
place in the spec; per-note fields + planner rules are the missing half).

## Notation output — MusicXML / LilyPond (BUILT 2026-07-03)

Built to rung 4 of `docs/Tier4_Specs/notation_output.md` (which supersedes
the old `musicxml_writer.md` and reactivates #0064's resolver design,
consuming #0065's tempo helpers): `src/output/` — spelling letter layer over
`spell_line`, beat-revealing tie/rest splitting, the A0–A5 staff-layout
resolver with `check_layout` REJECT battery, MusicXML 4.0 backend (one
braced part / two staves / divisions 96 / exact backup arithmetic) and the
direct LilyPond backend (manual beams + stem beam counts, `!`/`?` glyphs,
`\change Staff` cross-staff). Wired into `driver.compose` behind the opt-in
`notation` flag (`compose.py --notation`); corpus paths byte-untouched by
default. Both external oracles pass on all four in-scope genres (LilyPond
2.24.4 compile, MuseScore 3 PDF export). Remaining named deferrals live in
the spec's sections 12/14: reference-image diff battery, contracted-engraver
sign-off, constant calibration by eye, phrase/cadence lyric lines.

## YAML editor commit-path defects (parked 2026-07-05, was finding #0109)

Parked from the findings queue by operator ruling 2026-07-05. The
structure-inferred YAML editor (tools/lab/yaml_editor.py + tools/lab/serve.py
/api/yaml/* routes) is byte-clean on today's corpus, but an adversarial review
found defects on valid YAML scalars the corpus does not yet contain, plus a
Windows scope bypass (rule D010). Deferred, not scheduled. Severity was HIGH.

Root cause of most: a dialect split -- build_model resolves scalars with ruamel
round-trip (YAML 1.2) while the proof gate and the real consumer
(lab_core.load_yaml = yaml.safe_load) use PyYAML (YAML 1.1).

- **A. Silent source corruption** -- _coerce_scalar re-synthesises a plain
  int/float for every surviving scalar, dropping ruamel's Hex/Octal/Binary/
  underscored subtype (0xFF->255, 0o17->15, 1_000_000->1000000) on an unrelated
  structural edit; the proof gate agrees on the wrong bytes and does not abort.
- **B. Spurious abort** -- same split, opposite direction: values PyYAML reads as
  bool/int/float but ruamel reads as string (country: no; ratio: 3:2; exponent
  floats 1e-05) make the gate reject a clean edit with a misleading 500.
- **C. Case-insensitive scope bypass** -- is_editable_rel lower-cases only the
  .yaml suffix test; EXCLUDE_SEGMENTS/PREFIXES stay case-sensitive, so on NTFS
  'Output/secret.yaml' / '.GIT/evil.yaml' resolve into the real excluded trees
  and commit_to_source writes there (reachable over /api/yaml/*).
- **D. .inf/.nan break file load** (read path only; json.dumps emits bare
  Infinity/NaN which the browser's Response.json() rejects).

Canonical fix set: align the model's scalar VALUES to yaml.safe_load (the
consumer) while keeping ruamel's round-trip tree for structure; preserve
representation of unchanged survivors in _coerce_scalar; dot-inject exponent
mantissas + map inf/nan in _fmt_float; casefold the scope predicate (re-derive
the ROOT-relative path from the resolved on-disk Path); assert math.isfinite in
to_widget_model. Each fix ships a falsifiable rejecting fixture. Full write-up
was finding #0109 (recover from git history if reactivated).

## Analysis harness build (docs/Tier3_Design/analysis_harness.md, opened 2026-07-10)

The A-E harness + `banalyser` skill (operator: "build it", S10 ratified 2026-07-10:
`analysis/` package home; `src/grammar/` engine built now, proven by re-homing
ritornello; one superset feature table with work-set-declared voice roles). **A-D + banalyser DONE & integrated @507b2d2** (state + resume pointer in memory
`analysis-harness-build-state`). Phase E (`src/ritornello` -> `src/grammar` re-home of
ritornello; byte-identical E1 then generalise E2) is the only remainder -- the full
map-derived plan, the two RNG salts (1054 / 10541) + draw order, the 4/4 metre asserts,
the bridge, and the byte-equivalence baseline (bwv1054 seeds 13/3331) live in
**analysis_harness.md §13**.

- **DRY debt (Phase A).** `analysis/corpus_reader.py` duplicates the note/meta SQL of
  `gestures/tools/build_samples.py` (`_load_notes`/`_load_meta`) -- the `.note` read
  convention. Converge both onto ONE reader that lives in `gestures/` (so `gestures/`
  -> it and `analysis/` -> `gestures/` -> it both hold, respecting A009), once the
  harness is proven. Until then the two MUST NOT diverge the ORDER BY
  `(rawOffset, -midiNote, rawDuration)` or the values (quantised Offset/Duration).

## WTC prelude thread — parked 2026-07-11 (operator "hold, file as todo")

All three items below live on branch `s/gesture-stream-wtc`, a LARGE unaudited,
uncommitted pile: the WTC-prelude arpeggio routing + harmony arc (`plan_prelude_arc`,
the 846 tonic-arch) + the `<=2 bars/chord` cap + the `literal_repeat` HARD checker
(3 identical in a row = error, DONE + verified) + the checker spacing-ceiling removal
+ a half-built 3-voice held-inner fill + the voice-layout design (#0156). Consolidate
first: audition the wtc_prelude, then land the keepers (harmony arc, literal-repeat
checker, spacing removal are independently good) or pare back. See memory
`wtc-prelude-hybrid-c-state`.

- **Junk the gesture_stream COMPOSER (keep the ruler). — DONE 2026-07-12**
  (branch `s/rm-gesture-stream`). Removed the note-making layer (`GestureStreamModel`,
  `src/gesture_stream/`, `composition_model/gesture_stream{,_direction}.py`,
  `figuration/figuration_gesture{,_figures}.py`, `common/domain_gesture_stream.py`,
  the `gesture_stream{,_telemann}` genres + Form/occasion, the `gesture_composer` knob,
  and the deploy/realize tests). KEPT the ruler (`analysis/gesture_{ruler,regions,
  features,stats,verbs}.py`) and the grammar mining (`analysis/gesture_{grammar_verbs,
  mine}.py` + `data/gesture_grammar/*.yaml`) as standalone corpus tooling (operator
  ruling: keep D2). DEVIATION from this item's junk-list: `sg_gestures_test.py` and
  `gesture_vocab_port_test.py` were NOT deleted — they test the older `theory.gestures`
  /kopfmotiv/melody_head machinery (unrelated to the stream, still live). Findings #118
  and #157 → wontfix.

- **Voice-layout full-unify (finding #0156; design in
  docs/Tier3_Design/voice_layout_unify.md).** Canonical `common/voice_layout.py`
  (VoiceLayout) + `SpanRoles` + one `inner_fill_core`; 19-step migration, mostly
  byte-identical. Operator chose FULL scope (all modules: figuration/periodic/episode/
  cadence/fortspinnung/scoring). Step 6 (the checker fix) is the one behavioural change and
  the UNBLOCK for the held-inner arpeggio.

- **846 held-inner-voice on the arpeggio prelude (blocked_by #0156).** Half-built: the
  2.5-voice inner fill (`figuration_inner_fill.arpeggio_inner_fill`), the
  `FigurationSpec.held_inner` flag, and `wtc_prelude.yaml voice_count: 3` are in place, but
  it crashes on the false bass-rhythm stall until the voice-layout step-6 checker fix lands.
  After it works: audition (D major, fresh seed), then the harmony richness (7ths / applied
  dominants so a full-length prelude fills with FRESH chords instead of a long tonic-
  prolongation head). This is the naive->Bach "cell + harmony" enrichment the operator asked
  for; ear-gated.

## Replace `harpsichord_scoring` with `keyboard_scoring` (2026-07-12)

`driver_scoring.py` was generalised this session: `keyboard_scoring(instrument,
voice_count)` scores any two-hand keyboard (harpsichord/clavichord/organ/piano),
and `harpsichord_scoring(voice_count)` is now a thin backward-compat alias
(`return keyboard_scoring("harpsichord", voice_count)`) kept only so the existing
call sites keep working. Finish the rename: replace every `harpsichord_scoring(...)`
call with `keyboard_scoring("harpsichord", ...)` and delete the alias. Call sites:
`src/driver.py` (re-export, line ~54), `src/driver_pipeline.py:62` (the no-ensemble
keyboard default), and the tests `driver_test.py`, `episode_infeasible_fallback_test.py`,
`episode_renderer_solo_test.py`, `melody_core_test.py`, `playability_compass_test.py`,
`voice_capability_test.py`. Pure rename, no behaviour change (the alias already
delegates) -- byte-identical render; run the touched tests + lawcheck after.


## Continue the elaboration-rhetoric redesign (2026-07-20) — applied dominants + tail

The perpetual-motion fortspinnung was "terribly predictable" (operator). Three elaboration levers
(docs/Tier5_Guides/elaboration_rhetoric.md) LANDED this session on the device_schedule spun texture,
all cell-preserving, 2-voice, deterministic, over the shared render_spun_span second_voice hook:
  L1 rhythmic developing-variation (figuration/spun_elaboration.bar_rhythm_cell: every 3rd bar the
     figure AUGMENTS to an 8th-note relief bar; gated by FigurationSpec.elaborate);
  L2 textural contrast (data-authored DeviceRecipe.figure_family in base_recipes.yaml: trade->
     spun_dialogue, sequence->spun_parallel [parallel 6ths on the 8th grid], modulate->spun_suspension);
  L3 harmonic enrichment via spun_suspension (held support leans prev pitch into a downbeat dissonance,
     resolves down a step -- a re-struck 4-3/7-6 the dissonance checker credits).
Two parallel investigations are cached in the session's workflow transcripts (textural-contrast +
harmonic-enrichment); their corpus findings are summarised in the workflow/completed/ lever entries.

REMAINING, in priority order:

1. APPLIED DOMINANTS (corpus #1, the biggest missing colour). The corpus is decisive: a perpetual-
   motion 2-voice fortspinnung enriches primarily by APPLIED (secondary) DOMINANTS -- sharpen the
   approach into each descending-fifths target (raised 4th -> leading tone of the next chord, esp. the
   dominant; plus a flat-7 V7-of-IV). The existing plan_harmonic_grid `tonicise_key_seams` /
   _apply_seam_tonicisation machinery does NOT fit: it was built for the GAIT renderer (keys every
   BAR to its slot's local_key) whereas the spun figure keys per-SPAN (spec.from_key); enabling it
   threw a spelling clash ("note sits 5 semitones off"). NEEDED: a spun-texture-aware chromaticisation
   of the descending-fifths SEQUENCE slots -- make each sequence chord an applied dominant of the next
   (raise its third to a major/dominant quality via HarmonicSlot.raised_natural_pcs), threaded so the
   spun figure spins the raised leading tone, the seat (_root_degree_in_frame uses root_pc, unchanged)
   is unaffected, and spell_and_emit + the checker accept the chromatic chord tone. Read: planner/
   harmonic_planner.py (plan_harmonic_grid), planner/harmonic_planner_dominant.py, theory/grid_harmony.py
   (raised_natural_pcs consumption), common/domain_harmony.py (HarmonicSlot). Ground the exact
   chromaticisation in bach.db BWV925/928/860 (the #4 and b7 accidentals). Ear-gated; blast radius =
   figure spinning + speller + checker, so predict-then-one-compose per way_of_working.

2. HELD-SUPPORT DISSONANT-FALLBACK WARNINGS (pre-existing quality item; candidate finding). The held
   support (_ranked_support_positions in figuration_spun_cell) falls back to a DISSONANT chord tone
   (rank 2) when no consonant one fits on its side of the figure -> the checker emits
   unprepared_dissonance WARNINGS (wtc_prelude/spun_gesture has ~2/10 seeds; more via the spun_gesture/
   spun_suspension modulate spans). "Fallback is a sin": widen the support seat or the figure rotation
   so a consonant support always exists, or let the support move off the strong beat -- don't ship the
   dissonant fallback. File a finding with a repro seed.

3. SUSPENSIONS are currently MODEST -- they only fire in the sparse modulate (spun_suspension) spans and
   only when the held tone happens to be dissonant + resolvable. Options: extend spun_suspension to the
   descending-fifths SEQUENCE (the corpus's home for 4-3/7-6 chains) with a genuinely sustaining lower
   voice; or make a real PREPARED chain (each resolution prepares the next). Ear-gated.

4. Finding 0175 (spun figure seam register-leap, class 3) is still OPEN + operator-deferred; it is more
   audible now that --bars makes long pieces routine.

Audition reference: prelude_fortspinnung seed 1007 --bars 30 (C) is the running example; deliver the
full bundle incl .brief per [[audition-presentation-rules-2026-07-15]]. Everything above is on the spun
texture only -- wtc_prelude/prelude_arch is byte-unchanged (gated).
