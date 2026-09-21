## 2026-09-16 (02:10) — Bob: duetto G/1005 is not fit -- the exordium dodge never prices a crossing (#0408 filed)

Ran the Bob checkpoint on duetto_G_1005, the piece #0395 made composable. Verdict: NOT
FIT to be heard.

His worst fault is #0395's own code path. At bar 2 beat 1 the upper voice falls 22
semitones, D5 to E3, and sounds a minor third BELOW the entering bass. Verified against
the .note rather than taken on his word: bar 1's upper voice ends D5 (74) at beat 4.5;
at bar 2 beat 1 the upper voice is E3 (52) and the lower is G3 (55).

The cause is a parameter never passed. exordium_span_octave.dodge_octave calls
_find_safe_octave without voice_below, which defaults False, and voice_below is the only
thing that enables the crossing charge -- so _count_crossings and _CROSSING_PENALTY are
dead code on every imitative exposition. The remaining guard,
_has_collision_with_events, fires only BELOW 3 semitones, so an exact minor third in
either order is free. Filed as #0408 with the verified evidence and a fix sketch that
deliberately does NOT say "pass voice_below=True": that is a hard directional contract,
and the exposition's voices are not ordered that way a priori.

This is not a reason to revert #0395. That change converts a crash into a piece and
leaves every other piece byte-identical, 12 of 12 files. Before it this seed produced
nothing, so no better-sounding alternative was displaced, and the octaves the screen
removed do not sound at all -- they leave MIDI. The crash was HIDING a seating problem;
the screen did not cause one. #0395 stays open with its crash half done.

Bob's other faults in that piece -- bars 3, 15 and 39 identical in both voices, 6, 12 and
42 likewise, the head stated twelve times, bar 14 with the voices 36 semitones apart, the
upper voice never resting in 48 bars, double stops at bar 47, a bare G4 over G1 at the
close -- belong to the duetto's development and episode paths. Not filed from one piece.
