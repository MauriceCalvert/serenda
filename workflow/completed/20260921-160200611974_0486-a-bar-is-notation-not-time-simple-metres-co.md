## 2026-09-21 (16:02) — 0486: a bar is notation, not time -- simple metres count per quarter, compound untouched

Operator ruling, narrowed mid-build after a measurement refuted the first reading of it.

THE DEFECT. Tempo is pulled by how busy the surface is, and busy-ness was counted PER BAR. A bar
is a unit of notation, not of time, so the same running-sixteenth music counted 16 in 4/4, 12 in
3/4 and 8 in 2/4 -- and the engine read a LONG bar as a DENSE one and slowed it. Identical music
played up to 41% apart purely by where the barlines fell. He heard it unprompted on three cello
preludes: 3/4 at 59 "tempo is perfect", 4/4 at 51 "awfully plodding ... simply because the tempo
is slower".

WHAT LANDED. planner.tempo._counted_density returns (notes counted, its own reference) for the
metre's own span. SIMPLE metres count per QUARTER against reference_notes_per_quarter: 2; COMPOUND
/8 metres keep their dotted-quarter beat against reference_notes_per_compound_beat: 6, unchanged.
Two references, because a density is meaningless apart from the span it was counted in.
  4/4  16ths 51 -> 59      2/2 64 -> 64 (its floor already held it)
  3/4  16ths 59 -> 59      3/8, 6/8, 9/8, 12/8: 84 -> 84
  2/4  16ths 73 -> 59

THE NARROWING, and it is the substance of this entry. I recommended counting per QUARTER
EVERYWHERE and he chose it. Building it, I found two of HIS OWN EAR RULINGS in tempo.py's comments
that I had not read when I framed the options: he rejected 6/8 at dotted-quarter 40 as "half speed"
(2026-09-17) and approved 3/8 at 56 as "brisk" (2026-08-25). Per-quarter-everywhere derives 39 for
a 6/8 Andante of sixteenths -- one notch from the value he refused. Counting per BEAT is no better:
it slows compound 84 -> 48 and leaves 3/8 at 84 beside 6/8 at 48, the same barline artefact one
level down, because beats are not the same length either. Stopped, put the numbers to him, and he
ruled the narrow version. Compound was already fixed by his ear before this finding existed; the
bug was only ever in the simple metres.

THE METHOD FAILURE WORTH KEEPING: I built a comparison table from arithmetic and recommended on it,
while the ear history that refuted my recommendation sat in comments in the very file I was editing.
Read the file's own record before recommending against it.

TWO SELF-INFLICTED LOSSES, both caught by checking the tree, neither shipped. My falsification
scripts mutated data files and crashed before restoring, leaving bad values in place; then my
cleanup used `git checkout --`, which discards UNCOMMITTED WORK, not just the mutation -- it
reverted tempo.py and the yaml to master and I had to rewrite both. The order is: commit first,
THEN falsify. Never `git checkout --` a file carrying work that is not committed.

FALSIFIABLE HALF. Three fixtures in tests/tempo_term_test.py, each run against its own regression
and each REJECTING it: count per bar again; move the simple anchor off 59; unify the two references
(the tidy-up that would undo the September ruling). tests/metre_seed_test.py had two stale
expectations (4/4 = 51, 2/4 = 73) and they are updated to the ruling -- its COMPOUND assertions are
untouched and still pass, which is independent proof this change left compound alone.

GATES: 52 targeted tests, lawcheck exit 0, validate 489. Pipeline run and read: prelude Bb/1,
29 bars, 252 notes, 0 errors, 2 warnings.

OWED: THE EAR. This moves the playback speed of every simple-metre piece in the engine.
