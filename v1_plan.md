# v1 Plan — operator rulings 2026-06-10

Status: ratified in chat 2026-06-10. Governs the first end-to-end build
(brief in, complete piece out). Supersedes nothing; fills the gap the
retired conductor/player workflow left for cross-session direction.

## Rulings

1. **Episode architecture canon (ruling A).** Skeleton sequencing with
   the native diatonic second-order solver is canonical (see status
   headers in docs/Tier3_Design/viterbi_design.md,
   docs/Tier4_Specs/episode_solver.md). Cell assembly is superseded
   for episodes. Remaining Andante imports tracked in
   workflow/todo.md (28K diminution table; cost-term audit).

2. **v1 scope.** One 2-voice invention, C major, Freude, ~30-40 bars,
   `arch` tension curve, fixed seed. Fugue a 2 is v1.1 — the only new
   machinery it may exercise is the answer generator and stretto.

3. **Subject generator frozen** at v8 behaviour (bug fixes only).
   Dead expressive knobs are findings #0003-#0005. Eventual wiring is
   *wire-but-zeroed*: objective terms implemented, weights loaded from
   YAML, defaults 0 — byte-identical v8 output until a weight moves.
   `oscillation_penalty` is the exception: proposed deletion (the hard
   ban at solver.py:472 is the D010-correct resolution).

4. **Tension curve policy.** Brief field `tension_curve`, optional;
   default comes from the affect via `default_tension_curve` in each
   data/rhetoric/affects/*.yaml. Mapping: freude=arch, zorn=dramatic,
   stolz=dramatic, sehnsucht=cumulative, klage=episodic,
   seufzer=episodic, zaertlichkeit=calm, majestaet=arch. `dance` is
   reserved for dance genres, not an affect default.

5. **Harmony depth.** v1 is diatonic: key journey + harmony emergent
   from sequential transposition + cadence templates. No secondary
   dominants, no chromatic enrichment, no deceptive cadences. The
   HarmonicGrid (docs/Tier5_Guides/harmony_design.md) is the headline
   post-v1 feature, prioritised by what the calibration listening
   reveals about the diatonic ceiling.

6. **Acceptance criteria.**
   1. Deterministic: same brief + seed gives byte-identical .note/.mid.
   2. Fault-free: a *piece-level* checker reports zero hard faults —
      parallel perfects at common offsets (D013), unprepared
      strong-beat dissonance (R015), range/spacing violations,
      section-boundary violations (R016). The checker ships with
      mutation fixtures proving it can reject (obligation migrated
      from finding #0002).
   3. Traceable (D003): FormalPlan dump + per-bar decision log
      sufficient to explain any bar without reading source.
   4. Evaluated: Bob -> Chaz checkpoint written for a 5-seed batch.
   5. Gate: the operator listens to the batch and does not dislike it.
   Criteria 1-4 exist to make criterion 5 cheap to iterate.

7. **Evaluation scorer (dashboard, not gate).** Per piece, emitted in
   the trace: hard-fault count, voice-leading smoothness (Huron pitch
   proximity), harmonic-interval quality weighted by metric position,
   Krumhansl key-profile correlation. Nothing fails on a score; the
   scorer exists so tuning shows its effects batch-wide. Tension-arc
   conformance joins in v1.1 (needs arc planner per-bar targets);
   Temperley expectation modelling is post-v1.

## Order of work

1. File findings #0003-#0005; re-scope #0002. (Done with this commit.)
2. Piece-level checker + mutation fixtures (acceptance criterion 2).
3. Cadence renderer (spec exists: docs/Tier4_Specs/cadence_renderer.md).
4. FormalPlan assembler v1: arc_planner -> entry_planner ->
   cadence_planner from the Tier4 specs, consuming tension curves,
   emitting the domain types episode_planner already consumes; runtime
   invariant checks mirroring validation/formal_plan.als; trace from
   day one (tracer.md spec exists).
5. Driver + assembly: brief -> plan -> exordium -> entries/episodes/
   cadences -> final cadence -> .note/.mid, R016 asserted at every
   renderer boundary.
6. Scorer; 5-seed batch; Bob -> Chaz; operator listening. Calibration
   findings from that session drive everything after (dead-knob
   wiring, parallel-6ths texture, HarmonicGrid, figuration), ordered
   by ears, not by architectural temptation.

## Open rulings

- Cell-table residue: subject stats still compute vertical/chaining
  tables episodes no longer consume. Keep as diagnostics or stop
  computing. (Noted in pair_design.md status.)
