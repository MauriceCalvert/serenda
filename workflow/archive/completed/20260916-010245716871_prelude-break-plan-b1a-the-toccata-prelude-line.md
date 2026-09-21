## 2026-09-16 (01:02) — Prelude break plan B1a: the toccata-prelude line (spun_leapbass) -- engineering gate held, prelude byte-identical, Bob NOT FIT on shared faults

Step 1 (B1a) of docs/Tier3_Design/prelude_break_plan.md. New genre line data/genres/toccata_prelude.yaml
(BWV 850's fixed-division texture as a PRESET, decision 1): one unbroken running line over a bass that
strikes one chord tone per beat by leap and never takes the figure. Machinery: the two-voice CONTRACT
(common/constants_two_voice_contract.py; ResolvedBrief.contract, genre key `contract:`, resolver-
validated, prelude.yaml names swap_dialogue explicitly), device_schedule/device_schedule_contract.py
(a fixed-division piece wears spun_leapbass on every spin device and switches the carrier swap off;
the develop schedule survives), realizer/spun_leapbass.py (the fifth second voice on render_spun_span's
seam: a short strike per beat -- theory/metre_beats.py -- from the held support's own candidate
authority, vetoed by the checker's parallel authority at source), registries + trace accomp line.

PREDICTION held: prelude seeds 1-2 byte-identical (.note/.mid/.trace; .brief +1 `contract` line);
toccata_prelude seeds 1-3 compose at 0 errors, one strike per beat on every body bar, leap share
0.94-1.00, treble:bass 3.7:1 in 4/4 (5.4-6:1 in 6/8), no hand-over, 0 parallel_perfect.

BOB (blind, three seeds, then a re-read of C/2): NOT FIT, all four. The first draft ranked every leap
alike and candidate order picked the lowest octave -- "a chord root in a random octave", G1 and G3 in
one bar, 43-semitone holes. Corrected from 850's measured bass (152 moves: leaps of a third to an
octave 82 %, the octave the commonest move, steps 14.5 %, beyond an octave 3.3 %, repeats 0; the low
root the floor): a strike prefers a leap within the octave, then a step, then beyond, never a repeat,
never under its seat. Re-read: register complaint gone ("C3-D4, leaping within each bar -- thirds,
fifths, octaves; a support pattern"). CHAZ on the remaining bass complaints ("plays a different chord",
"takes the seventh"): every struck pitch is a root/third/fifth of the PLANNED slot (bar 2 = the planned
vii half-dim 7, bar 13 = the planned E7) -- Bob is reading the quality route's seventh chords through
the figure -> filed #0404 (per-chord-row seventh rate drawn per bar-long chord; shared with prelude).
The rest of the verdict is the tiled figure (one cell 18-27 bars, verbatim bars) and the harmonic
walk (V7->ii four times, no second key reached) -- the material of steps 2-5. One B1a-specific
residual: after the leaping bass ends high (D4 at bars 20-21) the appended close's bass enters at C4-A4
under the treble (C/2 bar 22, G/3 bar 22 "hands fuse") -> filed #0405 (own session).

Not auditioned (operator: no auditions until morning); the line stays behind `--genre toccata_prelude`.
Next: A1 (prelude-provenance pool, companion at source, trace labels), in flight in the same worktree.
