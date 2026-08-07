## 2026-08-02 (19:08) — The analysis-pipeline completion -- stages 0-6, one rebuild, eleven findings closed

Executed `docs/Tier3_Design/analysis_pipeline_completion.md` end to end on
`s/analysis-pipeline`. Five commits, one corpus rebuild, eleven findings closed
(#0252-#0262), three new ones filed (#0267-#0269).

## The shape of it

The plan's governing finding was that the harness **re-derives by heuristic the facts
the corpus already states, then presents the derivation to the interpreting agent as
ground truth**. Every stage is a consequence of that, and the measured result is: over
a prelude slice the corpus holds 359,829 rows of Tier-1/Tier-2 fact and the engine read
ONE. It now reads five layers, with `method` and `confidence` on every value, and the
two heuristics that contradicted them are gone rather than shown alongside.

## Stage 0 -- the corpus, settled and rebuilt once

`is_complete` requires n > 1. That one predicate was the root cause of two OPPOSITE
failures on the same work: read as a complete list, a lone `ordinal: 1` made the
agreement gate report BWV 988's ordinals 2..47 as 46 false errors, and would have made
the count oracle refuse the Goldberg's own 47-window file and collapse the work to one
movement. Measured: of 160 completely enumerated works exactly two enumerate with one
record.

The count oracle is wired (its `expected` parameter had one caller passing None, so
`movement_rules.yaml` documented a check that did not exist). A `substantial` selection
rule refuses a candidate holding under a tenth of its set's largest -- identity before
quality, the second half of #0239's principle, because a five-note marker window
quantises PERFECTLY and so the smaller the fragment the better it scored. A
transcriber's email is not a movement label. A filename naming several movements is
refused rather than dumped at ordinal 1.

Certify invariant 15 gates all four over the built DB, PROVEN to reject on the pre-fix
corpus. Its section 15a is exact over the note stream rather than the count-and-span the
finding sketched, which false-positives on BWV 142's two arias.

**Measured, before -> after the rebuild:** movement genre 523 -> **715 of 1,313**
(39.6% -> 54.5%); vocabulary 35 -> 39; `prelude` 100 -> 126, `fugue` 101 -> 126,
`invention` 0 -> 15, `sinfonia` 0 -> 17. vMovement 1,322 -> 1,313 (the over-split
windows gone); rejects 94 -> 104. Certify GREEN, invariant 15 zero violations,
catalogue_agreement AGREEMENT GREEN.

## Stages 1-2 -- the harness reads, and stops asserting what it has not measured

The key: 1,178 of 1,230 movements reached the agent as `?` beneath "the inferred key is
NOISE", because `features.py` read a LEGACY vPiece column the canonical path can never
carry -- the default was the only branch that ever ran. Now 76 of 76 on the prelude
slice carry a key AND an authority. The anchor socket in form.js/opening.js, built in
July 2026 and fed exactly once, is rewritten and fed.

Phase 1's gate said the engine READS the layers while ten of 5,119 statements touched
one. It now says what it is, gates all eighteen phase-8/9 tables from the writers' own
schema (it named nine and passed a corpus whose tSection was empty), and `TABLE_READS`
declares per table what is read and why not.

The bass fields were measured on the wrong stream in 33 of 77 preludes because the split
ranked by BUSYNESS -- and on a keyboard texture the bass is the sparsest stream by
construction. They are `treble_*`/`bass_*` by mean pitch now, the hand metaphor dropped
(the corpus gives ACTUATORS; on three streams the left hand plays alto+bass), and a
single-stream window is REFUSED rather than served 0.0/0.0/0.0.

The cadence flag (55.56% of windows, a 25.4x spread driven by the metre alone) and the
`~bX` return marker (a da capo in 21 of 77 preludes, BWV 846 among them) are DELETED --
possible only because the same commit wired the corpus layers that answer them, so the
deletion leaves an answer rather than a silence.

## Stages 3-5 -- vocabulary, lenses, and the round trip

Phase 7 wrote 2 of the mined grammar's 236 numbers under the grammar's own filename;
it now writes all six keys through the module's own writer (74 -> 3,909 bytes).
`gesture_mine_cli` takes the slice flags. Every run dir holds a `run.json`. The lens
catalogue is form-typed and there is a PRELUDE lens. `args.json` carries the catalogue
address, so the prelude-to-fugue relation is expressible. The round trip is a GATE with
reject fixtures that close its degenerate directions.

## Stage 6 -- E2

`bar_length` threaded through the metre asserts (they were `denominator == 1`, whole
bars only in 4/4). `ProgramTable` generalised from the A/B da-capo pair to N named parts
plus a `performance` block. `grammar:` on `ResolvedBrief` with ONE dispatch point in
`base.render_body`. Every step gated on `bwv1054` seeds 13/3331 -- sha1 dcae3baf... and
5ea53b9c... before and after each, RNG salts and draw order untouched.

## What did not land

E2's fourth item (lifting the E1 residual genre-couplings). The distinctiveness label
(#0268). The SQL-trace measurement of TABLE_READS (#0267). The 34 deleted-dossier
citations (#0269). The mining legs stay unwired -- the freeze's ORIGINAL reason is
spent, but the artefacts carry a post-regeneration hand-edit (#0165) that a blind
regeneration would silently revert, and they record no slice, so a diff conflates the
corpus generation with the slice mined. Measured (all five files differ, 8-57 lines),
reported, not overwritten.

## Owed

The operator's ear on `bwv1054` -- the sha1 gate proves determinism, not that nothing
sounds different for another reason. And the WTC prelude grammar this run emitted has
been mined but not auditioned.
