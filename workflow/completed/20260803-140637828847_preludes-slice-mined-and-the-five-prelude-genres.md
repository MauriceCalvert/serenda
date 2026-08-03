## 2026-08-03 (14:06) — preludes slice mined and the five prelude genres repointed -- HELD, two tests red

**NOT COMMITTED — two tests are RED and they are telling the truth. See §5.**

## 0. A caller I broke and did not grep for

`ea245e6c` added two required arguments to `build_grammar` and updated `extract_type_grammars_cli`.
`tools/analysis/analysis_engine.py` phase 10 calls it too. Every full analysis run died there.
Mine, shipped, and found by running the very next thing.

The fix is not "add them at the second site". Two entry points each spelling out what the mine
needs from the composer is the drift itself, so there is now ONE map — `mine_inputs()` in
`device_schedule_geometry` — that both splat. `mining_phases_test` gains
`check_every_composer_side_mine_argument_comes_from_mine_inputs`: any required parameter of
`build_grammar` that is neither an IO argument nor supplied by `mine_inputs()` fails, whichever
entry point its author remembered. Same lesson as the second-voice contract, one layer up: I
applied "find every caller" to the code I was fixing and not to the signature I was changing.

## 1. The preludes slice, mined

`tools/analysis/analysis_engine.py --genre prelude --name preludes` — ENGINE GREEN, 11 phases,
125 of 126 movements (one carries no bar numbers). `data/mined/preludes/`, stamped.

The span mine on 125 movements REPLICATES the inventions' episode lengths on eight times the
sample, which is the strongest thing to come out of this run:

    device            inventions (n)    preludes (n)
    D.sequence.down     3 (n=21)          3 (n=252)
    D.sequence.up       3 (n=12)          3 (n=133)
    D.solo              1 (n=9)           1 (n=124)
    D.modulate          2 (n=3)           2 (n=95)
    D.pedal             4 (n=1)           2 (n=113)   <- the inventions' n=1 was not a number
    D.trade            19 (GROUND)       33 (GROUND, residual 2..202)

Four of the five episode lengths are identical across two independent slices. The one that moved
is the one the inventions measured once.

## 2. The five prelude genres were the classifier, one layer up

Diffed field by field, the five `prelude_*` genre files differ in **`schedule_type`,
`default_affect`, and nothing else** (fortspinnung additionally pins `tempo_term` and `consort`).
Same form, same idiom, same voice_count, metre, harmonic_rhythm, scope, opening_octave, journey,
continuous_flow, humanisation. They were five names for one genre parameterised by five buckets of
a deleted if-chain.

So the repoint is not five slices, it is one: all five now carry `schedule_type: preludes`. The
five type files are DELETED — no slice stamp, no corpus stamp, member ids addressing the retired
`bach.db`, and their producer gone since 3f775799. `prelude_cadential` keeps its miniature by
carrying `schedule_r: 0.30` on the GENRE: R was the one thing its type file said that the slice
does not, so it moves to the genre that wants it rather than dying with the bucket.

Composed, C/1000, all five: 42 bars (corpus preludes: median 43, range 10-213) against ~17-23
before; `prelude_cadential` 9 bars. Zero gate errors on all five. **`prelude_fortspinnung` and
`prelude_solo` are now byte-identical** (729 notes, 0 differing) — same grammar, same seed, and
Stolz and Zorn evidently derive the same content parameters. `imitative` vs `figural` differ in 574
of 730 notes, so affect does move the notes; it just does not move those two apart.

## 3. Doc drift closed in the same change

`grammar_yaml_schema.md` §schedule stated the rule this reverses ("One grammar.yaml per prelude
TYPE") — rewritten to per-SLICE, quoting the old rule and saying why it fell, plus the `span_bars`
key documented. `device_schedule_executor.md` §1/§2 and its diagram; `src/analysis/docs/README.md`
§schedule model; `domain_brief.schedule_type`; the composition guide (`digests.json` 6 sites +
`frag/12_devices.html` 2, rebuilt — `composition_guide_paths_test` green again, it had gone red on
the two deleted grammar paths).

NOT fixed, and pre-existing: `digests.json`'s device-schedule overview still describes the shared
`_FIFTHS_CYCLE` cursor as live. 47446dec deleted it. That drift is older than this change.

## 4. Checks

lawcheck clean. 365 passed / 42 skipped across analysis, device_schedule, spun, brief_resolver,
composition_guide_paths. Two renames fixed honestly (the trace root line now reads `PIECE
preludes`; the length-target fixture loads `preludes.yaml` and derives its overshoot bound from
the data instead of the literal 6 that used to equal the largest authored span).

## 5. THE STOP — two tests are RED, and they are right

    tests/device_schedule_model_test.py::check_repeated_spins_differ
    tests/device_schedule_model_test.py::check_successive_spans_get_different_harmony

Both come from ONE fact: the mined `D.trade` is 33 bars, and `swap_period_bars: 2` slices it into
**seventeen consecutive two-bar spans**. The old authored 4-bar trade block produced a handful.

  * `check_repeated_spins_differ` asserts every spin has a unique (progression, develop). With 20
    spans of 2 roots each over 7 degrees that is near-unsatisfiable by pigeonhole; 14 of 20 are
    distinct.
  * `check_successive_spans_get_different_harmony` asserts ADJACENT spans differ, and finds
    b25-26 and b27-28 both on `(6, 7)`. The piece-level root plan really does emit `6, 7, 6, 7`.

The notes are not a literal repeat — the carrier swaps between those two spans, so the hands are
exchanged (the corpus's own invertible exchange) and the piece checker reports zero faults. But I
am not going to relax either test to say so while the change that made them fire is mine to
justify, and the underlying shape is the same thing the inventions showed at 19 bars: **a long
ground block with a FIXED swap period is a metronomic relay.** The opening dossier is explicit
that the swap period is the escalation lever — "halving that period is the standard, and often the
only, structural escalation" — and ours never changes it. Patching `swap_period_bars` to make a
test pass is a knob-tweak on a reported fault, which is way_of_working's hard stop.

So the repoint sits uncommitted, and the question is the operator's:

  (a) land it as-is and take the two reds as a named, tracked consequence;
  (b) build the swap-period escalation FIRST (ear-gated) and land them together;
  (c) hold the repoint, keep the five type files deleted or restored.

Nothing here touches `master`, which is green at ea245e6c.
