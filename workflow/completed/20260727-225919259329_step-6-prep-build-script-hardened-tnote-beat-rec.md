## 2026-07-27 (22:59) — Step 6 prep: build script hardened + tNote.beat recomputed (#0194)

Step 6 preparation. Not committed -- awaiting operator approval. The rebuild itself is the
OPERATOR's to run (his call, 2026-07-27); this session makes the chain correct and stops.

## build_bach_clean.cmd -- two fixes, one of them not in the spec

Spec 6.4 called out the hardcoded `--run-date 2026-07-23`, which mis-stamps the E008 dated
snapshot on every re-run. Now a parameter: bare invocation stamps today, or pass an explicit
date.

The larger problem was NOT in the spec: the script had **no error checking at all**. Any step
failing mid-chain would have run on through the remaining builds and into `certify_build`
against a half-rebuilt corpus. Every step now aborts and says so in as many words -- the
corpus is partially rebuilt and must not be trusted or benchmarked. Also documented at the
head of the file: run from the main checkout, there is no partial rebuild, certify is
mandatory, and tCell.id is not stable across rebuilds.

Verified with stubbed dry-runs (python replaced by echo, and a forced exit 3 mid-chain): the
happy path emits exactly the 5.6 sequence and exits 0; the failure path stops AT the failing
step and exits 1. The real chain was not run and the corpus was not written.

## #0194 -- tNote.beat now recomputed alongside bar

`_bar_at` became `_bar_beat_at`, returning both off the same segment arithmetic, so the two
columns cannot disagree for a note.

**The convention was measured, not assumed.** No phase has ever written `beat`, so the only
record of its meaning was the data. Probed on a scratchpad COPY over 120 pieces, deliberately
without reading tTimeSignature -- the on-disk artefact predates 67a01a3 and its table has no
`onset` column, which is the spec 3.6 warning about not benchmarking against that file, met in
practice. Result: beat is 1-BASED (minimum exactly 1.0 in all 120 pieces) and in DENOMINATOR
units (d(beat)/d(Offset) within a bar was exactly 2/4/8/16 for 98.6% of bars, i.e. the metre's
denominator, not a fixed quarter). So `beat = 1 + offset_in_bar * denominator`. Predicted
before running; confirmed.

The 1.4% residue was the defect itself, and it is worth recording as the bug's shape: piece 45
has notes at Offset 0.25 and Offset 1.125 both carrying beat 1.0 inside the same RECOMPUTED
bar. Bar had been rebarred against the MIDI-authoritative metre; beat still described the old
whole-piece one.

`_bar_beat_at` asserts the beat lands in 1..1+numerator. That is falsifiable rather than
decorative: it fires exactly when a metre change did not fall on a bar boundary, which is the
one assumption rebar has always made and never checked.

Tests are built so a bar-only implementation FAILS them: every fixture note carries a bogus
stored beat of 7.0 that no correct arithmetic produces (so `beats_fixed == 8` proves the column
is genuinely rewritten), and a 3/4 fixture ends on the downbeat of bar 2 and an off-beat eighth
at beat 2.5 -- every row starts at 1.0, which is exactly what a bar-only rebar leaves behind,
so only those last two rows separate the implementations.

Takes effect only at the next rebuild: the phase is fixed, the stored column stays stale until
the corpus is rebuilt.

## Not done, deliberately

#0192's remaining half is NOT batched in (operator ruling). Its naming half landed at 67a01a3
(51 of 113 relabelled); the rest needs either a movement-boundary split of 8000-note containers
-- which the finding itself declines as a correctness risk -- or a `container=1` flag plus
exclusion from per-movement occasion stats and T6 form-type. That is a schema-and-semantics
change of its own, not a line in someone else's commit. It stays open.

## Checks

gestures 75 passed (3 rebar checks, 2 of them new); analysis 118 passed / 17 skipped; lawcheck
clean over the changed files; validate 191 valid. Probe copy deleted; source bach_clean.db
verified intact afterwards -- quick_check ok, 882 pieces, size and mtime unchanged.
