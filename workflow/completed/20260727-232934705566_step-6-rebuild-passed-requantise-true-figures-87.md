## 2026-07-27 (23:29) — Step 6 rebuild PASSED -- requantise true figures (871/686)

The operator ran the full rebuild. It PASSED -- all 7 HARD certify gates at 0. The
requantisation project's last open measurement is now taken. Spec updated; not committed.

## The prediction landed

Step 4's counts were measured against an artefact carrying 113 stale `bar_unreliable`
pieces from before 67a01a3, where a current build has 5, so ~110 more pieces were
predicted eligible. Measured: 764 -> 871 requantised, **+107**.

| phase | Step 4 (stale) | Step 6 (true) |
|---|---|---|
| provenance | 869 coarse / 7 fine / 6 flagged | IDENTICAL |
| requantise | 764 pieces, 642,130 offsets | 871 pieces, 713,691 offsets |
| durations | 599 rewritten, 165 over budget | 686 rewritten, 185 over budget |
| doubtful notes | 4,634 | 5,470 (0.53% of corpus) |
| bar_unreliable | 113 | 5 |

Duration-rewrite rate held at 686/871 = 78.8% (was 78.4%), so the F1/F2 final-note rules
scale as designed. `requantise_skipped` = 11 = the 6 timing_unreliable plus the 5
fallback_meter, exactly the skip set S5.4 specifies.

**The provenance figures reproduce EXACTLY** -- 869 coarse-exact, 7 fine-rescued, 6
flagged, on a completely fresh build. That is the strongest evidence yet that the
two-stage grid is a property of the corpus and not of one artefact.

`rebar` fixed **488,026 beats** -- 46.9% of all notes had a stale `beat`. #0194 was not
cosmetic housekeeping; nearly half the column was wrong.

## Acceptance criterion 1 met

Dotted values recovered where previously there were ZERO: 3/16 -> 14,259, 3/8 -> 9,957,
3/4 -> 2,955. Tuplets 1/24 -> 3,404, 1/12 -> 3,151. The vocabulary now reads
1/16 (40.8%), 1/8 (30.2%), 1/4 (9.0%), 1/32 (8.6%), 1/2 (2.0%), 3/16 (1.4%), 1/64 (1.0%),
3/8 (1.0%) -- every one a notated value, where §3.6's naive read had `11/192` second.

## One alarm investigated and stood down

The rebuilt column holds 524 DISTINCT Duration values, which looks like §3.6 repeating
itself. Classified rather than assumed: 33 distinct single-notehead values cover 99.14% of
notes, and every note in an untouched piece is notatable. The 0.86% remainder (8,945
notes, all in rewritten pieces) is two populations -- the larger is TIED durations (5/16,
5/8, 9/16, 5/32, 5/4: a quarter tied to a sixteenth and friends), perfectly notatable and
merely not single noteheads; the smaller carries sequencer-tick denominators (5/192,
7/384, 1/60) and arises where D8's rest branch hits its IOI cap. That residue is precisely
what durationDoubt exists to mark, it sits far inside D9's 2% budget, and it is declared
rather than hidden.

My first pass reported the tuplet counts as 3 and 2. That was my probe's bug, not the
data's: float duration values that reduce to the same Fraction collided in a dict and only
the last bucket survived. The dotted values were unaffected (3/8, 3/16, 3/4 are exact
binary fractions, one bucket each). Corrected above.

## Also confirmed by this run

- Corpus membership unchanged: 882 pieces, 1,040,073 notes.
- `occasion='suite'` is 62 -- exactly the "remaining 62" #0192 documents as unfixable from
  MIDI. That finding is still open at precisely the size recorded.
- The #0200 clone fix held: no malformed image, Phase 0 clean.

## Spec updated

Step 6 marked DONE with the true figures, the #0200 detour, and the 524-value analysis.
Step 4's "these counts understate the real build" note now points at the confirmed result.
Section 11 carries a status line: criteria 1, 2, 2a, 3, 5, 6, 7, 8 met by this run;
criterion 4 (byte-identical re-run) rests on Step 4's source-build evidence and was NOT
re-demonstrated across the full seventeen-table chain -- that would cost a second
multi-hour rebuild. Stated rather than glossed.

## Housekeeping in the same session

Cleared `analysis/runs/` (54 files, 356 KB, untracked, no consumers, regenerable via
`python -m analysis.run --workset <name>` and `python -m analysis.device.mine_verb_recipes`)
at the operator's instruction. KEPT the four `docs/Tier3_Design/*_analysis` dossier sets --
32 tracked files that six live design docs link into, derived from bach.db/telemann.db/
rameau.db, none of which this project changed. Also established and reported that the
corpus DBs must NOT be deleted: bach.db is the rebuild's INPUT, and the eight other
composer DBs come from all.db outside serenda and are untouched by this work.
