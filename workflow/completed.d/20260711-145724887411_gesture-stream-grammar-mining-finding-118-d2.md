## 2026-07-11 (14:57) — Gesture-stream grammar + mining (finding #118 D2)

Built the per-composer gesture GRAMMAR + mining pass (finding #118 Deliverable 2).
On s/gesture-stream (D1 ruler already on master @b80e959).

WHAT: analysis/gesture_{grammar_verbs,grammar,mine}.py + data/gesture_grammar/{bach,
telemann}.yaml + tests/gesture_grammar_test.py; gesture_regions bulk loaders made public.
- gesture_grammar_verbs: bar-level GENERATOR alphabet (7 tonal + 6 rhythm) + early-return
  classifiers (A001) from prove_v2; bar_verbs keys per-bar verbs by bar number.
- gesture_grammar: the frozen GestureGrammar A003 YAML (marginals + succession bigrams +
  conversation P(bass_rhythm|mel_rhythm) + imitation) + a FALSIFIABLE loader (rejects
  unknown verb, negative count, out-of-range imitation, missing voice) + the deterministic
  ordered_preference curation (count-desc, alphabet tiebreak -- freeze-not-sample, no RNG).
- gesture_mine: mine a corpus DB -> GestureGrammar (reuses the P1 bulk loader).

MINED: bach.yaml (445 pieces, imit 0.59 -- matches the all.db proof exactly) + telemann.yaml
(49 pieces, imit 0.51). DATA CAVEAT: the Bach-vs-Telemann IMITATION contrast is muted on the
corpus DBs (0.59 vs 0.51) vs the all.db proof (0.59 vs 0.11) -- telemann.db has only 49
two-voice pieces, skewing contrapuntal. Ruler still separates them on the full vector.
Recorded in #118 + design S9; bears on D3's galant-vs-contrapuntal reach.

VERIFY: lawcheck clean; 10 tests (9 unit always-run + 1 corpus mining smoke Bach>Telemann);
validate.py OK.

BOB: nothing to hear yet -- mined data + a loader, no generation.
CHAZ: the corpus is now DATA (frozen validated YAML) with a deterministic curation function,
NOT the runtime rng.choices Markov surface prove_v2 used -- "corpus = data, never architect"
made concrete; D3 selects by position (V001), never samples.
