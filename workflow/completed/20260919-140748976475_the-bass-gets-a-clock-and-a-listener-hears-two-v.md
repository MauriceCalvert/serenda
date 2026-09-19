## 2026-09-19 (14:07) — The bass gets a clock, and a listener hears two voices

S3e made the upper strand an object; the operator heard "still only one voice jumping around, not 2 in
harmony". Blind Bob had said the same twice unprompted and named the missing half: "compound melody needs
registral AND metrical invariance", "the bass needs a clock -- a fixed register and a fixed beat it sounds
on, every bar".

THE MEASUREMENT. The strike RATE was already Bach's (1.93/bar against his 2.17); the MOMENT was not.
`strands.yaml` reads a modal strike period off every one of 1007's bass pedal runs and gets a single
number each time -- 8, 8, 2, 8, 8, 16, 8, 2 onsets, eight being the half bar, the model's own
`figure.window`. Ours took eleven different gaps inside one piece. A stream the ear cannot predict does
not segregate. S12 had retired the `figure` block from the line saying "section 13 gives it its new role":
this is it -- the figure unit is not what the line draws, it is what the BASS counts.

BUILT (S14). The clock's period is the model's figure window; which windows carry is drawn, and over a
PEDAL it is exact because that is where the periods were measured; a carrying window OPENS on the anchor
at `opens_window`, pinned in the OFFER so the two passes cannot disagree; and the clock is EXCLUSIVE -- a
cell outside a carrying window may not sound the anchor at all (Bach's 1007 pedal strikes 0.113 of onsets
against the 0.125 a strict grid allows: less often than the grid, never off it). Also the piece now ENDS
on its anchor: S8.13 measured the final bar's anchor as the tonic at its lowest seat 3 of 3, and the line
simply ran past it -- seed 1002 struck its C2 on the last beat and left for a semiquaver E2. That is the
operator's "final cadence note missing", and it is one line, not S6.

A BUG I INTRODUCED AND THE GATE CAUGHT. Splitting the two anchors onto different clocks dropped the
invariant that every bar sounds its bass: the floor bit resets at each figure window, so a bar-end check
for it only ever sees the LAST window. The bar line requires the ROOF; the floor is the window clock's,
and the apex bars -- which the clock exempts, their band being the architecture's -- carry their first
window so they still sound their anchor. Both invariant checks pass on both models.

OUTCOME, seed 1002 at his approved tempo: strikes on the grid 28% -> 62%, commonest gap 4 -> 8 (the half
bar), strikes/bar 1.93 -> 2.19 against Bach's 2.17. OPERATOR: "clock2 is very close, starting to hear 2
voices well", then "fixed sounds right". First time a listener has reported two strands in this Form.
Seeds 1000 and 1002 error- and warning-clean.

KNOWN BROKEN, FILED #0487: the 1009 model does not compose. The carrying rate reads `restated`, whose
denominator is the figure windows inside LONGER chord windows, not "every window after the first" -- it
gives 1.79 strikes/bar on 1007 where Bach makes 2.17 and 2.23 on 1009 where he makes 1.86, and 1009's
figure window is ONE CELL wide, so the bass fills two cells of every three and starves the upper strand.
The right quantity was mined this session and is promoted and unread: census `bass_anchors.strikes_per_bar`
split free/pedal -- 1009 strikes once in 33 of its 52 free bars, on every beat in 18 of its 36 pedal bars.
Four attempts to draw from it all refused in the CLOSE, on every seed; the cause was not isolated and the
wrong rate is kept knowingly because it is what the approved audio was drawn with.

ALSO FILED: #0486 the tempo density pull counts notes per BAR, so a 2/4 semiquaver line plays 41% faster
per note than the identical music in 4/4 -- the operator diagnosed it by ear ("plodding simply because the
tempo is slower"). #0488 --publish cannot render through a target, so a sustained consort publishes a flat
performance.

GATE: 5 red of 144. Two are the opening-table checks (S13.7, structural, deliberately unpatched), one is a
0.006 margin on the leap check, two are the 1009 model. lawcheck clean, validate 453.
