## 2026-07-11 (18:06) — Gesture-stream composer knob + Bach/Telemann A/B diagnostic (finding #118)

Operator: "do bach/telemann". Wired the composer KNOB and A/B'd the two grammars.

WHAT: `gesture_composer:` genre-YAML field -> ResolvedBrief.gesture_composer (default "bach",
inert for other models) -> the gesture_stream model resolves data/gesture_grammar/<composer>.yaml.
New genre `gesture_stream_telemann` (identical to gesture_stream except the grammar) for a
controlled A/B (same key/seed, only the mined character differs). lawcheck clean; prelude/invention
no regression.

A/B RESULT (operator ear): the four renders sound ~IDENTICAL. Diagnosis (finding #0155):
- The GRAMMARS differ a lot (TVD 0.20-0.29; Bach repeat 0.36 / sustain 0.33 vs Telemann repeat 0.11 /
  run 0.69) -- so there IS signal.
- But the DEPLOYMENT washes it out: the direction bias ranks tiny matching SCALAR verbs first regardless
  of count and cycles only top-3, so Bach's #1 verb `repeat` NEVER deploys; both composers deploy nearly
  identical tonal sequences (19/30 melody bars byte-identical).
- Data caveat (operator-owned): bach.db is a "Bach"-family pile (mostly J.S. but contaminated with
  galant C.P.E. Wq.63 / W.F. Polonaises; the 2-voice filter over-weights the galant), and the grammar
  was a naive gesture_mine, NOT banalyser (no work-set dedup / coherence). Operator is running banalyser
  on WTC for a clean J.S. grammar.

The knob is a correct standalone capability (a clean WTC grammar plugs straight in). The deployment fix
(soft-weight + deterministic PROPORTIONAL selection, restoring the character in the grammar) is filed as
#0155 -- a clean grammar is necessary but NOT sufficient. Committing the knob; deployment fix is future.
