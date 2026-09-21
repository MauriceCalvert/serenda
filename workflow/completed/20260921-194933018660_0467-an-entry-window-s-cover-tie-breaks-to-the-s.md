## 2026-09-21 (19:49) — #0467: an entry window's cover tie breaks to the sounding bass

The operator ruled PREFER THE SOUNDING BASS on #0467 and it is built.
`planner.harmonic_planner_windows._chosen` ranks each admitted candidate by
`_fit` = (cover, root-is-the-bass), so cover still decides first and alone and the
bass breaks a TIE and nothing else. The bass is `harmonic_planner_sounding.bass_pc`
-- the lowest note sounding as the window opens, or the lowest of its first onset
group when it opens in a rest, which is the rule the corpus interpreter already
reads Bach's bass by (`interpret_windows.bass_at`). The two layers share the
definition, not the code.

BACH FIRST, and it is not circular. Labels from `tHarmony`, the T2 beat-window
identifier, which names a root from pitch-class MASS alone and WITHHOLDS on an
exact root tie -- so an ambiguous window's root comes from its flanking context and
never from its bass. Over the 15 two-part inventions, running THIS chooser's own
windows, candidates, warrant and cover on his notes: 102 windows tie; 44 carry a
label that is one of the tied roots; in 43 of those 44 that root SOUNDS. The fixed
`_ROOT_PREFERENCE` order agrees with him in 16/44. A tied candidate is rooted in
the bass in 54/102, is already the order's pick in 29, and MOVES the label in 25 --
and in those 25 Bach backs the bass 10 and the order 0.

THE FINDING'S REPRO IS STALE. On master `invention Dm 1000` has one
`chord_not_stated`, at bar 2, not the four at 9/18/24/27 the finding names: it was
filed on another branch and #0463 changed the countersubject since. Bar 2 is not a
tie -- the G# leaves `force_dominant` V the only candidate the warrant admits, so
no tie-break reaches it. That piece is byte-identical under the change.

CENSUS, 282 pieces composed before and after (invention x 8 keys x 5 seeds, duetto
x 8 keys x 29 seeds, plus sinfonia/prelude/minuet controls): 51 move -- 39 in the
LABEL alone (an entry's notes come from the subject pair, not its chord, so a
re-label changes the checker's verdict without changing a note) and 12 in the
notes. chord_not_stated 740 -> 709 bars, warnings 1371 -> 1324, error-clean
203 -> 203, and NOT ONE piece worse on any count. Every control byte-identical.
All 12 note-level moves are one event: a minor duetto's bar 2, label VI -> V/iv
over an A bass, and the subject's own composed C# then sounds instead of being
flattened by a label that never held it.

BOB, blind, on `duetto Am 1021`: asked what chord bar 2 is, he answers "I hear A
major ... that is the dominant of the subdominant" -- exactly the label this change
now writes. He refuses the piece, and every fault he names is pre-existing and
byte-identical on both sides: the countersubject's raised 6th against the subject's
natural one (the #0462/#0463 spelling thread), a subject of seven leaps and no
steps that can only be stamped (#0496), local density inversions (#0498), parallel
octaves, and a close whose bass drops out of the piece's range (#0417).
Fault-scoped, a pass.

ALSO SURFACED, not mine and not touched:
`tests/formal_planner_test.py::check_irreducible_stretto_parallel_redelays_or_surfaces`
is RED at master -- the gate keeps the paralleling canonical delay (7/8) instead of
re-delaying. It belongs to the stretto-certifier thread whose gate relaxation just
landed (W7), not to the harmonic planner.
