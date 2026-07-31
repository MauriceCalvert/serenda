## 2026-07-31 (23:29) — Analysis harness: unbarred movements, slice-blind gesture mining, pinned digest oracle

Three HIGH analysis-harness findings closed, confirmed by one green engine run over the
allemande genre slice.

#0227 -- canonical_reader died with a bare TypeError on the 116 movements the corpus
DELIBERATELY left unbarred (quantise_rebar withholds a metre rather than defaulting to
4/4, the S0 sin the corpus exists to retire). New src/analysis/io/barring.py serves that
absence as a QUERY, the way vNoteStrict serves duration refusal: is_barrable /
assert_barrable / metre_authority / partition_barrable / barring_note. The reader now
refuses with a diagnosis naming the movement, the cause and the fix; phase 2 partitions
the slice and REPORTS the loss (17 of 21 allemandes, the four ids named); a slice with
nothing barrable refuses rather than reporting success on zero. Built as
exclude-and-report -- refusing the whole slice would make --genre chorale unanalysable
for the sake of 8 movements in 25 -- and that choice is flagged for the operator.
A fourth site turned up in the repro: analysis.run.prepare ran its OWN select_movements
off the slice, so phase 8 reached round the partition and so did the standalone run_cli.
Filtered inside prepare, which is where the read is.

#0228 -- phase 7 mined the WHOLE corpus and wrote it into the slice's run directory
under the slice's own name, because the slice reached mine_composer as its 'composer'
argument, a naming label. Label and filter are now separate parameters; the restriction
goes into the SQL rather than a post-fetch filter (3.5M rows is the wrong thing to pull
for a four-movement slice). Allemande slice now mines 7 of its 17, not 247.

#0226 -- piece_digest_test pinned BWV 855 to movement id 500, which a rebuild
invalidated; 9 of 11 checks were red and would stay red for any rebuild. The oracle is
resolved by CATALOGUE now (BWV 855 ordinal 2 -> 1111 today). 13 checks pass. A stale bar
convention fell out with it: E2 numbers bars from the MOVEMENT's start, so the combined
file's empty leading bar is gone, tNote.bar runs 1-42 and the digest's bars EQUAL the
score's -- every affected number moved by exactly one 3/4 bar. Three further sites
carried the pin or the stale convention (the bwv855 write-up, analysis_harness.md,
piece_digest.py) and all now address the music by catalogue.

Falsifiability: 20 new hermetic checks over a real canonical schema built in memory, so
they run in a worktree instead of skipping. The #0227 reject fixture was PROVEN to
reject -- replaying the pre-fix coercion reproduces the finding's own TypeError, which
pytest.raises(AssertionError) does not catch.
