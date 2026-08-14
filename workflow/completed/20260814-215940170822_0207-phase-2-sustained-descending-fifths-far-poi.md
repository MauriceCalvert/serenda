## 2026-08-14 (21:59) — 0207 phase-2: sustained descending-fifths far-point panel + 0298 pedal-arpeggio compass fix

#0207 phase-2 far-point arc, LANDED on the harmonic route (operator ruling).

The literal_repeat that reverted the prior sustained-panel cut was root-caused to a STATIC ROOT
(the phrase plan holds the far key; prelude_Am_1000 b60 panel roots = [7,7,2,5], bars 33-34
byte-identical), not a cell problem. Fix: widen_climax_panel grows the far-point D.modulate to a
4-bar panel; _sequence_climax_panel steps any repeated panel root a fifth down so the chord moves
every bar and both voices vary for free -- no suspension flip, no cell-alternation.

Measured C/G/D/Am/Em/Bm x 1000/1001 b60: mean tension_dtw -0.356, 11/12 improve, 0 worseners, 0
literal_repeat added, parallel_perfect gone on seed-1000. Full 8x8 b60 = 64/64, no crashes.

#0298 fixed in the same session (the harmonic change's register perturbation exposed it): the b60
compass crash is the PEDAL ARPEGGIO (cadence_arch summit rung 13 on a seventh ladder) overshooting a
fixed _MAX_OFFSET=12 reservation -- NOT the diminished far-point cell the finding blamed.
arpeggio_summit_offset reserves the true per-ladder summit; byte-identical on non-crashers.

Awaiting operator ear on audio before commit. 141 affected tests green.
