## 2026-09-23 (06:58) — W4 fix: the beat-octave term prices nothing once a voice has stopped, instead of refusing the episode

**W4 fix: beat_octave_term refused a composable episode when one voice stopped before the other.**

solve_episode_pair passes end = the EARLIER of the two voices' last note ends, so the merged grid can carry the longer voice's onsets past it; the term then asserted ('merged position 3 at 31/8 stops sounding at 15/4'). Latent on master (its 40-seed batch never reached it); W1's layout settle, with longer links, reached it on 4 of 40 duettos (C/1001, C/1009, G/1001, G/1009). A position at or past end has one voice left and no vertical to price; a span end cuts short closes there. Two new fixtures (the failing case's own numbers, and a span cut by end); 94 targeted tests green; beat_octave_term 20 statements, module 29.
