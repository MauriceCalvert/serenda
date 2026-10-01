## 2026-10-01 (19:58) — BR.0: phrase-breath placement planned and traced, every .note byte-identical

BR.0 (N-voice parts lane, stage BR -- breath pauses, his 2026-10-01 rulings): the phrase-breath PLACEMENT is planned,
asserted and traced; no note moves. Design `output/nvoice_parts/br/design.md` revision 3 (critiqued twice, folded
twice; session 9fce1201 under his /goal).

- New: PhraseBreath / BreathSite (`common/domain_breath.py`, `domain_breath_plan.py`), the breath constants
  (`common/constants_breath.py`: 30 s, the 10 s comma preference, the 65 s report ceiling, the exemplar's lengths), the
  ONE L028 site `theory/tempo_seconds.seconds_of`, `theory.tempo_notation.felt_beat_length`, the placement
  (`planner/phrase_breath_ends|suit|geometry|plan|trace`): phrase ends per genre (device schedule closes, key/runner
  block seams, owner-turn hand-overs; the arch's circle seams at STATIONS_SPIN[-1] and spin end), suitability, the
  three tiers (full comma <= 2 felt beats, thinning comma, plain), the 30 s walk with exact Fractions and the comma
  preference. The plan rides on FormalPlan.breath_plan; `stamp_spans` returns (spans, breath_plan); the device walk's
  tree prints an L2br line and a BREATH node per breath; the arch prints flat L2br lines.
- Laws: L028 gains the second sanctioned crossing (the breath clock), in the design's S12 wording ADOPTED by the
  session under his /goal -- his veto stands. HARMONIC_FUNCTION_TONIC given one home (three copies removed).
- Gate: Q1 `D:\q1\br0_after` vs `D:\q1\br_before` (master 03bf9722f, fresh): 2197 files identical, 106 .trace differ
  by 261 ADDED lines, every one an L2br / BREATH line, 0 removed; D/23 organ .note identical. Proof
  `output/nvoice_parts/br/gate/br0_placement.py`: 56/56 composes match prediction.json field for field (2 skipped = the
  predicted refusals). Targeted tests green (builder 1340 + fix pass 378), lawcheck clean (new-only; the pre-existing
  M009 on prelude_arch.py), M008 within the S9 budgets, validate.py OK.
- Next: BR.1 (the notes: fill 1 builds the approach / landing / release at source, fill 2's breath adapter, the fixed
  families, the asserts, the report), its gate with Bob and the renders.
