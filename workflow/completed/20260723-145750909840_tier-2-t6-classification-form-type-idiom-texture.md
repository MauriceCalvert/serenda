## 2026-07-23 (14:57) — Tier-2 T6: classification (form-type / idiom / texture)

Built Tier-2 layer 6 (spec bach_clean_decoration_interpretive.md T6): tPieceClass -- the
classifying triple beyond occasion. Designed via a 3-agent workflow (one per axis) grounded
on nct_scratch.db, validated against occasion. Dated-snapshot parallel table keyed to
tPiece.ID; per-axis confidences + a mean overall. analysis/interpret/.

- piececlass.py (pure): classify_texture (imitative if voice-activity BALANCED + theme in
  >=2 voices + an answer; fortspinnung if a running non-cadencing surface; homophonic
  residual -- imitation gated on BALANCE not answer-presence, since the T5 answer detector
  over-fires); classify_form (occasion-prior + structural corroboration -- every structural
  signal is too weak alone, so occasion leads and structure adjusts confidence; deep scans
  deferred, finding 0191); classify_idiom (soprano tFigureShape profile -> arpeggiated /
  scalar / walking / running_figuration / cantabile_melodic, else mixed/low_data tail).
- piececlass_features.py: the read edge -- assembles the Features record (bal_act, bal_v,
  ans_v, dur_dom, ndens, icad, home_return, entries_all, has_answer, figure shares) from
  Tier-1..T5, all offset/count-based (no tNote.bar).
- piececlass_schema.py / piececlass_build.py: tPieceClass(form_type/form_conf, idiom/
  idiom_conf, texture/texture_conf, confidence=mean) + driver.

Full corpus (882 pieces): texture imitative 355 / homophonic 350 / fortspinnung 177;
form_type through_composed 530 / fugue 132 / binary 121 / ritornello 99; idiom
cantabile_melodic 346 / mixed 210 / running_figuration 161 / arpeggiated 84 / walking 55 /
scalar 13 / low_data 13. Occasion agreement: fugue->imitative 56/81, chorale->homophonic
18/26, gigue->binary 10/10. High-conf rows read true (BWV0975 Gigue -> binary/imitative =
the fugal-gigue confound handled: binary FORM, imitative TEXTURE). Per-axis verify tail:
texture 154, idiom 580, form 629 (< 0.6); overall < 0.6 = 376/882 -- honest for the spec's
subjective agent-verified-sample tier.

Falsifiable validators (E007), 5 tests each with reject fixtures: imitative needs balance
(reject unbalanced-with-answer -> homophonic); fortspinnung positive test (reject chorale ->
homophonic); occasion-prior form (reject fugal-gigue -> binary not fugue); idiom geometry-
before-running + scale-not-arpeggio + small-sample guard.

FINDINGS: 0191 (form-type deep scans -- bass-ostinato/onset-bipartite/head-recurrence --
to reach the ambiguous 71%); 0192 (occasion='suite' is an assembly not a movement, 113
pieces, a clean-time bug). NOT committed. Run order now: decorate -> build -> harmony_build
-> nct_build -> cadence_build -> cells_build -> theme_build -> piececlass_build. REMAINING:
T7 certify. T5 (theme+vocab) and T6 stacked on s/bach-deco-theme, both awaiting approval.
