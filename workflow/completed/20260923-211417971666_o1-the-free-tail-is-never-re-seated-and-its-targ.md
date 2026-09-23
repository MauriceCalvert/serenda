## 2026-09-23 (21:14) — O1: the free tail is never re-seated, and its target snap chooses only playable chord tones

Outstanding item O1 of the fingerprints W1/W6 lane, fixed (branch s/o1-tail-compass). Latent: no seed of today's census reproduces it; it refused invention C/1014 on the pre-W7 library.

Chain (rebuilt from the real functions in tests/free_tail_compass_test.py): a final seated at the compass top (soprano F6 = 89) is the free tail's arrival; the tail's chord snap took the nearest V chord tone, G6 = 91, past the compass; seat_voice then seated the tail's knots an octave down, moving its START knot -- the last repetition's sounded E4 -- to E3 under the G3 pedal, and the crossing gate refused the piece.

Fix at source: (a) the target snap chooses among chord-tone levels the voice can PLAY (_nearest_pl_for_degrees takes the playable band; identical wherever the old answer was playable), and the #0008 seam relaxation's window stays inside the band; (b) the free tail is never re-seated -- it continues the repetition's line in its inherited frame (#0472), so the two seat_voice calls are replaced by the band read once and an assert that both knots lie inside it, whose message names the fix. The trace line now reads "free tail keeps the rep's frame".

Evidence: census (seeds 1 + 1000-1019, invention C / duetto G / sinfonia C + invention G/1000) byte-identical to master 4acf5b527 in all 62 pieces, as predicted (every non-pedal tail's seat was +0; no final-cadence soprano reaches 86, so no pedal tail's snap reaches past 89). 9 new checks incl. must-rejects (the old G6 target refused; a start knot outside the band refused); 4 of the 9 fail with the compass-blind snap restored.

Owner (c), not changed and carried to the W5/close-handover owners: a two-voice final can sit at the compass top ~14 semitones over the body band -- final_seat bounds only the bottom line (#0417's floor has no ceiling twin), and cadence_gesture_render lowers a gesture only when its peak is strictly above the top voice's range.
