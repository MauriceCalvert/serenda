## 2026-08-02 (15:53) — Analysis-pipeline stock-take: eight harness findings and a staged completion plan

Audited the analysis engine against Bach's preludes, then filed what the audit found.

**The engine is not broken.** Three prelude slices ran end to end today -- `--genre prelude`
(16 movements, 13.3s), `--work-genre prelude` (29), `--work-genre prelude-and-fugue
--ordinals 1` (77, 36.6s) -- all eight phases GREEN, zero unbarred drops, `tests/analysis/`
248 passed. #0227, #0228 and #0239 are all implemented and none of them bites a prelude.

**What it does instead of reading the corpus.** Wrapping `sqlite3.connect` with a trace
callback over the 77-movement run: 5,119 SQL statements execute, ten touch a Tier-1/Tier-2
layer, and nine of those ten are phase 1's own `COUNT(*)` gate. The corpus holds 359,829 rows
of decoration and interpretation about those 77 movements. The engine reads one -- a single
`tKeyArea` row, for the one movement whose catalogue key is ambiguous.

In their place the harness hands the interpreting agent heuristics it never calibrated, as
fact. The measurements:

- 1,178 of 1,230 prepared movements carry a key the corpus states (77/77 with catalogue
  authority on the prelude slice) and every one reaches the agent as `?`, under the sentence
  "the inferred key is NOISE -- read the tonic from the bass path". The anchor built to carry
  the catalogue key has been dead since 2026-07-11.
- The RH/LH split ranks actuators by note count, so the bass -- the sparsest stream by
  construction -- is discarded from 33 of 77 preludes (13 of 48 in the WTC). On BWV 852 the
  emitted bass profile is step 0.81 / leap 0.14 and the real lowest stream is 0.00 / 1.00.
- The CADENCE/ARREST flag is an absolute whole-note test with no notion of bar length: it
  fires on 55.6% of windows, 88.6% where the bar is >= 1.5 whole notes against 3.5% where it
  is <= 0.5, and misses the final cadence of 16 of 77 movements.
- The `~bX` return marker reports a da-capo/ritornello return in 21 of 77 preludes.
- Phase 7 mines a six-key grammar and writes two of its numbers -- 2 of 236 leaf scalars -- to
  a file named `gesture_grammar.yaml`. 25 of the 68 addressable single-genre slices write a
  byte-identical empty that cannot be distinguished from a measurement.

**Filed: #0255-#0262.** Each verified with a runnable repro, a root cause at file:line, a
measured blast radius and reject fixtures stated in both directions. Three claims that had
been circulating were REFUTED while filing and are recorded in #0262 so they are not repeated:
`analysis_harness.md` §15 and `banalyser/SKILL.md` do NOT list #0227/#0228 as open (commit
58beda9a fixed both), and SKILL.md's coverage figures are correct.

**Plan: `docs/Tier3_Design/analysis_pipeline_completion.md`**, seven stages -- settle the
corpus and rebuild once (#0261 must precede #0252's rule 2, or 88 silent mislabels become a
`--genre prelude` slice containing fugues); read what the corpus states; stop asserting what
was never measured; ship the vocabulary tier; the interpretation leg (there is no prelude
lens, and `args.json` carries no catalogue address so the prelude-to-fugue relation is
inexpressible); close the round trip in `src/analysis/proof/`; and E2, which is still
outstanding -- no `get_grammar` registry, no `grammar` field on `ResolvedBrief` -- so an
analysis result still cannot become a genre the composer runs.

Seven operator decisions are collected in one table at the end of the plan. Nothing was
composed and no corpus was rebuilt; the engine runs wrote only to the gitignored
`src/analysis/runs/`.
