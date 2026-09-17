## 2026-09-17 (16:55) — Compound-metre tempo: density counted per dotted-quarter beat, not per bar

Operator ear (2026-09-17): the close_guarantee 6/8 and 9/8 pieces played "half speed" against 4/4, in .mid and in our REAPER flac render alike (so not a player misreading; the .mid is standard, tempo in quarters).

Root: planner.tempo.derive_tempo_bpm slows the quarter by the running-note density of the whole BAR. A compound bar is a row of dotted-quarter beats, so every added beat slowed each beat: Andante sixteenths beat dotted-quarter = 56 in 3/8, 40 in 6/8, 32 in 9/8, 28 in 12/8.

Fix: a compound /8 metre (theory.tempo_notation.metronome_unit dotted quarter) counts its density over ONE dotted-quarter beat. Every compound metre now takes the one-beat 3/8's ear-approved pace (2026-08-25, Andante quarter 84 = dotted 56, the 4/4 Andante's felt beat in a dotted unit). 3/8 and every simple metre are unchanged (4/4 51, 3/4 59, 2/4 73, 2/2 64). The Em klage piece stays Grave: 25 -> 36 (dotted 24, a 4/4 Grave's felt beat); if still too slow, that is Grave over running sixteenths, a separate call.

Confirmed: tests (metre_seed, tempo_term; new reject fixture), lawcheck; seeds 34 and 1002 re-composed note-identical at quarter 36 and 84, flacs 120 s and 74 s, delivered to d:\downloads\serenda\close_guarantee. Uncommitted, awaiting the operator's ear.
