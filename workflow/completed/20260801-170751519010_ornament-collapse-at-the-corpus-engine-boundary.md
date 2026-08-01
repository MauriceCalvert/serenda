## 2026-08-01 (17:07) — Ornament collapse at the corpus/engine boundary (#0235): 26 errors to 10

R6 over the 15 two-part Inventions goes **26 errors -> 10**, error-free movements 6 -> 10 of
14. The pass is `analysis.io.ornament_collapse`; `analysis.io.canonical_stream` is the ONE
place the corpus becomes engine-shaped notes, so it runs once and every consumer reads
through it (A007). `corpus_check.movement_notes` now takes signed streams.

THE DISCRIMINATOR IS CATEGORICAL. A note below `VALID_DURATIONS`'s 1/16 floor is one the
engine cannot compose (L006), which by S001 is performance and not score. Measured: 1,260
sub-floor notes across the slice, in `{1/32, 1/48, 1/24, 1/64, 3/64, 1/96}`, and NOT ONE
on-grid two-pitch alternation of six notes or more. The engine's own rhythmic vocabulary
separates the populations, so no threshold had to be chosen -- which is what kept this off
the tuning path. It also explains the residue exactly: BWV 774's octave drums and BWV 783's
arpeggios are written ON the grid, so a correct pass cannot see them.

`VALID_ORNAMENTS` was measured rather than assumed (the finding's own open question) and was
too short at one token. `mordent` added, split from `trill` by whether the group fills a
BEAT -- a metrical fact the movement states, never a note count.

THE FINDING WAS WRONG ON THREE POINTS, corrected in its Resolution. (1) "Every one of the 26
sits on an ornament" is false: four are on-grid Bach figuration -- filed as #0236, whose own
docstring already names bariolage as the thing to exempt while the code exempts only
period-1 pedals. (2) BWV 772 holds 32 sub-semiquaver notes, not 18; the finding omits
`1/24 x12` and its own list sums to 20. (3) `_grid_fits` rejects the COUNTERSUBJECT, not the
subject: BWV 772's head `60 62 64 65 62 64 60 67` is already on-grid.

I PREDICTED 4 SURVIVORS AND GOT 10. That is a failed prediction and I stopped on it rather
than widening `_REACH`. The cause is a real gap in the shape model, not a threshold: the
corpus holds COMPOUND ornaments -- an approach figure running into an alternation
(`[73, 71, 69, 71, 73, 71, 73, 71, 73]`) -- whose main note is arrived at, not started from.
Naming it is a musicological judgement, so the pass REFUSES each one and the driver prints
it (`UNCOLLAPSED ...`), rather than a movement being half-spoken-for behind a total that
looks complete. Six parallels survive because of it: #0237, with the resolution path and
with both rejected shortcuts recorded.

Criterion 2 (`mine_pair` accepts BWV 772) is NOT delivered and the finding says so. The miner
reads three committed `.note` fixtures, never the DB, BWV 772 is not among them, and A009
forbids `subject_mining` from importing `analysis` -- so the collapse can only reach it
through a written `.note`. Operator chose a `tools/` collapsed-`.note` writer; not built.

Criterion 5 is partial BY CONSTRUCTION: `ornament_realise` re-expands from the upper
auxiliary in 1/32s while the corpus wrote the main note in 1/24+1/48, and a sign does not
record how many alternations were played. Pitch, onset and span round-trip; the notes cannot.

10 new checks, 5 of them reject fixtures the detector must refuse (on-grid thematic
alternation, BWV 774's octave drum, BWV 783's arpeggio, transposed repetition, and a
sub-floor run that leaps). All pure -- no corpus, so they run in a worktree.

Separately: `piece_digest_test` is 5-red on `master` itself after the #0225 rebuild, verified
on a clean main checkout with no changes of mine. Filed as #0238; #0226 fixed the same class
and has regressed.

lawcheck clean; validate.py 230 findings; 276 passed in the targeted analysis/checker run
beside those 5 pre-existing reds.
