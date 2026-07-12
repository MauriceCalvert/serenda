---
id: 118
slug: gesture-stream-2voice-composer
severity: medium
scope: src/subject_generator, src/composition_model (2-voice), gestures/, tools (ruler)
rules: [A003, A005, D004, V001]
blocked_by: []
disposition: wontfix
---

# Build the validated gesture-stream layer into serenda's 2-voice composer

## Thesis

A session (2026-06-28) validated, end to end, that a **gesture-stream** —
decoupled tonal + rhythmic verbs deployed as per-voice phrase streams — captures
a composer's 2-voice *texture and voice-relationship*, and produced the
**discriminator/ruler** that proves it. Full write-up:
`docs/Tier3_Design/gesture_stream_method.md`. The throwaway generators reached
their ceiling (they reinvent serenda's machinery, badly); the work now is to
realise the validated layers inside serenda, where the concrete-subject,
cadence, and voice-leading machinery already lives.

## Repro (the measurable defect — the blandness ceiling, made measurable)

serenda's 2-voice output cannot yet be shown to carry composer-distinct,
order-borne character: there was **no automated oracle** (cf. the seven-path
failure). The ruler now supplies one. Acceptance is no longer ear-only.

## Deliverables

1. **Promote the ruler to a repo tool** (the acceptance gate; do this FIRST).
   From `gestures/research/validate_method2.py` → a maintained tool that scores
   any 2-voice piece-set against `all.db` composer regions. Ship it as a
   **falsifiable validator** with its fixtures (workflow/README discipline):
   - must-flag: Bach vs Telemann reads *different* (p < ~0.05);
   - must-not-flag: Bach vs Bach (random split) reads *same* (null ≈ chance);
   - order invariant: contour-scrambled Bach-vs-Telemann loses significance.
   A validator that cannot fail proves nothing — these are the rejection cases.

2. **Author the gesture alphabet + deployment grammar** (corpus-as-data +
   authored; NOT a runtime Markov surface — see doctrine in §0 of the design
   note and `acceptance_instrument.md`). Alphabet: 7 tonal verbs (scale_up/down,
   skip_up/down, neighbour, leap, repeat) + 6 rhythmic (run, sustain, dotted,
   syncope, plain, other). Mined transitions/coordinations are **curated into
   authored grammar rules**, not sampled at runtime.

3. **The four generative layers** (A005-deterministic re-realiser):
   - DIRECTION — authored phrase goal/arc biases selection (reuse arc_planner;
     cf. the latent `contour_apex` hooks noted in [[0113-development-noodles-needs-direction-and-conversation]]);
   - SUCCESSION — curated per-composer gesture order;
   - CONVERSATION — joint two-voice coordination (melody runs / bass holds;
     bass speaks at the cadence);
   - MOTIVIC IDENTITY + IMITATION — a recurring **subject from serenda's
     existing `subject_generator`** (the boundary, §4 of the design note:
     gestures own texture, NOT melodic identity), answered by the other voice
     for contrapuntal composers (imitation degree is mined, per composer).

## Progress

- **D1 (ruler) — IMPLEMENTED** (2026-07-11, s/gesture-stream). Promoted to
  `analysis/gesture_{verbs,features,regions,stats,ruler}.py` + the falsifiable
  validator `tests/gesture_ruler_test.py` (unit tier + corpus battery: must-flag
  Bach vs Telemann, must-not-flag Bach vs Bach, order-scramble collapse — all
  green). Deltas from the deliverable-1 text, per operator rulings 2026-07-11
  (gesture_stream_method.md §8, [[character-ruler-exempt-from-ear-oracle]]): regions
  score against the sanctioned per-composer `gestures/corpus/*.db` (NOT `all.db`);
  the tonic is the INFERRED key (`InferPitch`), not `keypitch`; the 6-verb ruler
  alphabet is frozen (the "7 tonal verbs" above is the finer GENERATOR vocab). The
  ruler is a CHARACTER floor, exempt from "ear is the only oracle," never a taste
  score. (Region loading is bulk-queried — the per-piece corpus_reader path is ~7s
  each on these unindexed DBs.)
- **D2 (mining + authored grammar) — IMPLEMENTED** (2026-07-11). `analysis/
  gesture_grammar_verbs.py` (bar-level 7-tonal + 6-rhythm classifiers),
  `gesture_grammar.py` (frozen `GestureGrammar` YAML + falsifiable loader +
  deterministic `ordered_preference` curation — no sampling, V001), `gesture_mine.py`
  (mine a corpus DB → grammar). Mined `data/gesture_grammar/{bach,telemann}.yaml`.
  Tests `tests/gesture_grammar_test.py` (bar classifiers, curation determinism, 5
  loader-rejection fixtures, corpus mining smoke). **DATA CAVEAT:** on the sanctioned
  corpus DBs the Bach-vs-Telemann IMITATION contrast is muted (Bach 0.59 vs Telemann
  0.51) vs the all.db proof (0.59 vs 0.11) — `telemann.db` has only 49 two-voice
  pieces, skewing contrapuntal; the ruler still separates them on the full 29-d
  vector. Bears on D3's galant-vs-contrapuntal expressivity.
- **D3** (the four layers as a GestureStreamModel) remains OPEN; design in
  `docs/Tier3_Design/gesture_stream_method.md` (revived, closing the doc-drift).

## Acceptance

Ruler: serenda's 2-voice output lands in a real composer's region (not generic
limbo) with order-borne character. Ear: operator audition (ruler detects
*character*, not *taste* — the ear stays final). Keyboard byte-identity guard
respected for anything not intentionally changed; ear-gate any corpus regen.

## Relation

Attacks the blandness ceiling [[0070]] with a measurable acceptance. Sits
*above* `GestureSeed` (`subject_gestures.md`), realises the ruler of
`acceptance_instrument.md`, extends the altitude of `gesture_extraction.md`.
Design: `docs/Tier3_Design/gesture_stream_method.md`. Reference impls:
`gestures/research/{validate_method,validate_method2,prove_gestures,prove_v2,prove_v3}.py`.

## Wontfix (2026-07-12, operator ruling)

D3 — the note-MAKING layer (`GestureStreamModel`, the composer knob) — was
**ear-REJECTED**: `gesture_stream` Bach vs Telemann produced nearly identical
pieces (see [[gesture-stream-118-state]], [[wtc-prelude-hybrid-c-state]]), and the
prelude was ultimately routed through the existing arpeggio family instead. The
deliverable-3 direction is not being pursued.

What SURVIVES and stays in the tree (not reverted by this wontfix): D1 the
character ruler (`analysis/gesture_*`, exempt from the ear-oracle per
[[character-ruler-exempt-from-ear-oracle]]) and D2 the mining + authored grammar
(`gesture_grammar*`, `data/gesture_grammar/`). The deploy defect inside the
rejected layer is #0157, also wontfix. Reviving the gesture-stream generator would
be a fresh finding predicated on a clean single-composer grammar (WTC-mined J.S.),
not a resumption of this one.

## Removal (2026-07-12, s/rm-gesture-stream)

The D3 code was subsequently **removed** (operator: "remove the gesture stream
entirely (keep the ruler)") — updating the "not reverted" note above for D3 only.
Deleted: `src/gesture_stream/`, `composition_model/gesture_stream{,_direction}.py`,
`common/domain_gesture_stream.py`, `figuration/figuration_gesture{,_figures}.py`,
the `gesture_stream{,_telemann}` genres + Form/occasion (`legality.yaml`), the
`gesture_composer` brief knob, the 3 wiring hooks, and the deploy/realize tests.
**Unchanged:** D1 ruler (`analysis/gesture_{ruler,regions,features,stats,verbs}.py`)
and D2 grammar mining (`analysis/gesture_{grammar_verbs,mine}.py` +
`data/gesture_grammar/*.yaml`) stay in-tree as standalone analysis tooling. Prelude
output byte-identical vs the pre-removal master tip; the runtime grammar loader
(`gesture_stream.grammar`) went with the removed layer.
