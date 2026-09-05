## 2026-09-04 (11:37) — Accompanied third/fifth on harpsichord + free-bass register seed

Landed @aa621aa8 (master=maurice, worktree s/canon-accompany PRUNED). Operator ear-gated.

WHAT: new canon_third_accompanied / canon_fifth_accompanied genres (voice_count 3 on
harpsichord3, crossing_exempt) -- the third / fifth-by-inversion pair + a composed free
bass, the Goldberg accompanied-canon texture on ONE keyboard. Operator ruling: compose
solely for harpsichord (a harpsichord plays up to 4 voices); the three voices engrave on
the existing two-staff PianoStaff (compose voices, engrave staves). 0-error, no literal_repeat.

FREE-BASS REGISTER FIX (canon_bass._bass_anchor): the float root was a mis-seeded anchor
(an octave below the PAIR CENTRE, which a non-octave follower skews up, planting the bass in
the leader). Fix = seed an octave below the LOWER STRICT VOICE and let the solver spacing cost
(ideal 7-14) keep the wandering bass clear -- an ATTRACTOR, not a fixed register band (operator
steer: fixed bands are contrary to music; the spacing cost already IS the soft repellor). Result:
third 21->3 warnings, fifth 8->3, octave canon_engine 4->1 with strict pair BYTE-IDENTICAL;
contrary_accompanied BYTE-IDENTICAL. Additive across every accompanied canon.

BLIND BOB (harpsichord): the register fix confirmed (the "floating bass / no floor" fault cleared).

OPEN CORE (#0349, next session): the JOURNEY. Operator ear on all three: "they are all rather
repetitive... there's no journey." Harmonic rhythm, no travel. Next = give the free bass a real
tonicizing/modulating itinerary (secondary dominants), gated against the fixed pair -- travel
without a full pair modulation (the seam still blocks that). Docs: canon_engine.md 11.6; finding
0349 Update 2026-09-04b.
