## 2026-09-20 (00:17) — S3i: the soprano drawn per FIGURE WINDOW -- the rate is Bach's, BWV 1009 still refuses

Built the operator's redirection of 2026-09-19 at the grain the measurement supports: the top strand is
drawn one pitch per FIGURE WINDOW, not one per bar. Design: cello_prelude.md S19. Branch s/cello-soprano,
UNCOMMITTED, 20 files + 2 new.

WHAT THE MEASUREMENT FORCED THAT THE PLAN DID NOT ANTICIPATE.

1. The bar's gap is a MAX over its windows. Bar-grain median 16 semitones (1007) / 15 (1009) against
   window-grain 12 / 8. Seating a per-window roof from the bar histogram puts every window a fourth too
   high. The mine gained bass_top_interval.sizes/.band; re-running it reproduced every other value byte
   for byte, which also proved the motion vocabulary extracted to theory/melodic_motion.py classes exactly
   as the miner's private table did.
2. A roof must be one the window's own CELLS can reach. Bach's close opens its bars on ONE NOTE -- 12 of
   the 14 cells in the close/bar_line pool -- so that pool sounds both anchors only at heights 1-2. A roof
   drawn blind above it is unreachable, which is the architectural hole S18.1 named, and BWV 1009 (whose
   figure window IS one notated beat, so one cell) refused 200 of 200 seeds on it.
3. The CLOCK now runs BEFORE the soprano. What a window's cells may do is the clock's to say, and the
   three states it can produce admit different heights; requiring all three at once admits nothing at all
   at 1009's close.
4. A one-seat window is legal: a window whose roof IS its bass is what a one-note cell writes, and the
   mine finds one in 1009's 254 and none in 1007's 84.

OUTCOME. The rate is Bach's: 2.00 roofs a bar for 1007, 3.00 for 1009, against one before, and the drawn
motion tracks each model's own window table. 1007's realised gap median is now exactly its model's 12 (it
was 15 before the window-grain histogram). 1007 in C passes every line-gate check it passed at master.

BWV 1009 in F DOES NOT, and the refusal count is essentially unmoved: no_line_joins 111 of 200 against
master's 102, plus leap_lands[1009-F] newly red at 0.004 outside its band (1007's was already out at
0.006, now 0.011). 5 red against master's 4.

A NUMBER I PUBLISHED AND WITHDREW IN THE SAME SESSION. The gate read 53 of 200 before I closed off the
REST -- a halving. It was not: 58 of those "successful" seeds had written a REST into a planned window,
so the line had not joined, it had gone quiet. A window the vocabulary cannot fill at all is still a rest;
a window it CAN fill that the draw left no move into now refuses and says so. The rest was hiding the
failure, and a figure measured against a fallback measures the fallback.

STOPPED ON THE HARD STOP. Four follow-on faults came out of one change -- the blind roof, the clock's
order, the one-seat window, and now the SEAM between windows (a forward/backward disagreement, 13 of 18
at the bar line, in the two tails of the gap histogram). That is the coupled-space signal, so the attempt
stops rather than chasing the fifth. What is owed is in S19.6 and neither item is a knob.

NOT AUDITIONED. 1009 does not compose cleanly and delivering only the model that does would be half the
family. lawcheck --new-only clean, validate 456.
