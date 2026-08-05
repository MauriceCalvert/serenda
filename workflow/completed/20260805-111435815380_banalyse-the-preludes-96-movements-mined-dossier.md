## 2026-08-05 (11:14) — banalyse the preludes: 96 movements mined, dossiers blocked on #0276

Ran the banalyser skill on the prelude slice.

SLICE. `--genre prelude` is 126 movements; 29 carry 5-7 actuators and are the
BWV 531-569 organ preludes (plus 825, 880). voice_roles is fixed at
keyboard_2hand, so those are read wrongly, not coarsely. Added `--max-actuators`
to analysis.io.selection -- a texture FILTER, not a cap -- and ran at 4: 97
selected, 96 analysed, 92 featured. genre_bound: 538 of 1313 movements carry no
catalogue genre, so the slice is a LOWER BOUND.

MINED (phases 1-11 GREEN, data/mined/preludes/). Figures: 100% coverage of
16,104 cells, 0 residue, 8 figures -- F.scale 3471 cells/95 pieces (55% down),
F.hold 3785, V.neighbour 2531, F.osc_axis 1990 (third-axis 43%), F.arpeggio 1985
(100% chord-tone), F.trill 1616, F.suspension 489/63, V.turn 237. F.subject
insufficient_n, which is the right answer for preludes. Spans: D.trade GROUND at
31 bars over 96/96 paths; sequences 3, pedal 2, modulate 2, solo 1.

NOT DELIVERED. opening_dossier / form_dossier. The SKILL.md 3 hand-off passes
args.json BY VALUE -- 60KB compact for this slice, twice at grammar depth, which
is hand-transcription of thousands of floats that nothing downstream validates
(dossier.py checks the RESULT, never the input). Filed #0276 with two repair
candidates; the canonical one is to hand the workflow the PATH and let its first
agent read it, the same correction selection made when it stopped pinning ids.
SKILL.md 3 now carries the warning at the launch it documents.

Committed 70f32bb0 on s/preludes.
