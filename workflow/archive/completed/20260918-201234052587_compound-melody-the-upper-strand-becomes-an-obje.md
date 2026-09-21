## 2026-09-18 (20:12) — Compound melody: the upper strand becomes an object (S3e)

The operator asked "bach's cello suites demonstrated compound melody. are we doing this?" and chose it
over R9 and S4b. The answer was no: the bass half only, by an explicit design decision (S8.1, "a
constraint on the line, never an object"), with the measurement for the other half sitting unread in
data/mined/cello_preludes/strands.yaml since M3.

DIAGNOSIS (cello_prelude.md S13.1). Per bar, the lowest note is the strand the plan draws and the highest
is the one it does not, and they behave accordingly. Against BWV 1007: our bass leapt 0.512 to his 0.390;
our top leapt 0.634 to his 0.341, stepped 0.220 to his 0.463, and moved four semitones at the median to
his one. The lower strand is an object and matches; the upper strand is not and does not. That single
asymmetry is Bob's "corrugation, not an arch" and his "register thrown about".

MEASUREMENT (M-K). Two joint tables the chain needs exist in no mined file, so the census gained a
top_anchors statistic mirroring its bass_anchors (one per bar, same hand roots, R1 family): into_free by
the member reached, the sizes, the band, the GAP between the strands, and by_bass_move -- the top's class
given the bass's at the same bar line. That last cannot be pooled: 1008/1009/1010/1012 leap both strands
together (0.56-0.62 given a bass leap) and BWV 1007 INVERTS it (0.136) -- its bass leaps while its top
steps. Promoted verbatim into walk_top.yaml and a `top` block per model file; R7's two tests re-derive
every number. census.yaml diff: 96 lines added, 0 removed.

BUILT (S3e). A TopAnchor per bar drawn after the bass and conditioned on it, so S3d is untouched; the
apex bars are fixed at the seat the architecture names, which wires S4b as a consequence rather than a
stage. The line reads the roof as its ceiling and must REACH it, so the cell machinery now carries a
two-bit mask (floor touched, roof touched) where it carried one bit.

THREE THINGS THE GATE FOUND, each a share applied at the wrong grain: a class's share must go to the
CLASS and not to each of its pitches (a repeat offers one pitch, a step four, so filtering was choosing
the class -- the roof repeated 0.389 against Bach's 0.195, now 0.204); the gap is a HISTOGRAM and not a
range (uniform admission crowded the line into registers Bach barely used and 12 seeds of 200 had no line
at all; the census had promoted gap.sizes and nothing read it); a member's weight spreads over the
pitches that sound it.

OUTCOME. S13.5's prediction met on the model it was measured against. BWV 1007 / S4d / S3e -- step
0.463 / 0.220 / 0.464; leap 0.341 / 0.634 / 0.333; median move 1 / 4 / 2; bar span p10-median-p90
8-16-22 / 12-18-26 / 8-16-22; bars touching the piece's ceiling 8 of 42 / 3 of 42. The 1009 model keeps
its class shares but leaps 0.537 to Bach's 0.448 -- and the cause is upstream, because the top is drawn
conditioned on a bass that itself leaps 0.460 to his 0.322. A finding about S3d that could not be seen
until the top was an object.

Five composes in C, seeds 1000-1004: 1001, 1002 and 1004 error- and warning-clean; 1000 one
literal_repeat, 1003 four -- every error of the five that one kind, which S2.13 measures on Bach's own
1009 and S8.6 assigns to S5. Gate 65 checks x 200 draws per model plus the habit sweep, including the new
check that every bar REACHES its roof; 163 neighbouring tests; lawcheck clean, every new module measured
directly against M008 (largest 63 of 80); validate 450.

ONE GATE CHECK IS RED AND IS NOT PATCHED, and it wants a ruling. check_a_cell_opens_where_the_family_opens
reads the cells that sound NEITHER anchor against the family's opening table, and with the band now at
Bach's own width that population is doubly selected -- the root above the anchor is often reachable only
AT the anchor, so root-opening cells are recruited into the anchor-carrying masks. It fails by four points
there (0.195 against [0.236, 0.309]) and by four points the other way pooled (0.312), because two anchors
pull 0.63-0.75 of cells where S4d's one pulled fewer. Every anchor-keyed split is biased the same way, so
there is no fair population to move it to, and widening the band to pass would be the knob the method
forbids. Either a real cost of planning two anchors, or a reason to weaken the roof from "must reach" to
"may reach".

NOT ADDRESSED: the roof can never be a SEVENTH (the grid carries triads, so the models' 0.171 and 0.138
are unspendable and fall to the non-chord tone); the apex bars are not held to the gap by design and are
now the only place the band is open (maximum span rose 33 -> 36 semitones); the inner strand is still
nothing; S5, S6, R9 and the bar-level shape organisation are untouched, so Bob's repeated-cell and no-close
faults survive entire.
