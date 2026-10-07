## 2026-10-07 (18:11) — toccata T2: S6j walkers + S6k body as a chain of short ideas (kinds x speeds x rhythmic devices); D/1004 _t2k approved by his ear

Toccata T2 (docs/Tier3_Design/toccata.md S6j, S6k), worktree serenda-wt\toccata-t2.

His ear on the S6i `_t2i` renders: "nice dirges but poor toccatas, plodding after the intro. toccatas are for showing
off ... rhythm should speed up and slow down at each idea"; then "the most important thing is variety", "anything
goes, let rip", "some sections should be ferociously difficult to play"; his devices (cross-rhythm, metric
displacement, written-out broadening, extension/elision, dotted/inegales, Lombard, "1/16,1/32,1/32,1/16"); rulings:
no tempo change (shorter notes, as Bach writes), no 64ths, hold off on 3/32; next "faster tempo and play the intro with
longer notes".

S6j (built, kept): the inner line mined per cell (`inner_steps`), one inner part WALKS it (walker a ranked choice), the
other holds; prepared suspensions only; crossings read note by note. S6j's own compose was stopped by his ear.

S6k: study `toccata_t2_study.py textures` -- Bach changes speed between stretches in 0.80-0.93 (910/911/915/916
Adagios, 903), stretches 1-2 bars, 4-5 speeds. The span-chain design took one FATAL (mid-body sprints cannot land) and
was replaced: every kind lives inside the one chordal plan. The body is a CHAIN of 1-3-bar ideas, each a KIND (slow
1/8, figure 1/16, run 1/32 from Bach's 910/911 cells, race = both hands 32nds in contrary motion, heavy = struck
chords) at another speed than the one before, none of the last two kinds, a kind's return replaying its first cell,
each under a rhythmic DEVICE (planner/rhythm_devices.py: plain, dotted, lombard, split, displaced, crossed,
broadened). Cells re-mined on the 32nd grid, no dotted 16th (79 cells). HEAVY made DETACHED (upper parts an eighth,
the bass sustaining, one bar) on his "lighter, less plodding".

Composes (E012, output/toccata/t2s6k*): rate changes 0.88-1.00 (S6i 0.50-0.75), 0 errors, warnings 30-51; Bob no
BLOCKER on D/1004 and Dm/1002 (twice) -- recurring FLAW: inner parts striking held keys / crossing (S6i.6 cause 3).
His ear: "toccata_D_1004_t2k approved" -- the taste baseline. Gate: toccata_* + cell_derivations 109 green; lawcheck
clean; M008 measured; validate OK.
