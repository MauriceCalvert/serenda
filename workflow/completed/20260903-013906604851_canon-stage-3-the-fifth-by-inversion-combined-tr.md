## 2026-09-03 (01:39) — Canon Stage 3 — the fifth by inversion (combined transforms)

Added canon_fifth: a canon at the fifth BY inversion (level 4 + inversion together) -- the
design's Stage-3 gate example / Goldberg 15's type. Verifies the engine composes TWO
transforms at once. New preset fifth_inverted + genre canon_fifth (violin_cello, voice_count 2).

GATE: seed 1000 = 10 bars, 181 notes, 0 err, 0 warn; strict (derivation invariant asserted);
deterministic; register-separated (violin mean 75.5 over cello 59.2). Confirmed the combined
transform: leader +9,-5,+1,-3 -> follower -8,+5,-2,+3 (inverted contour), opening a twelfth
apart (fifth + octave). cell_images fixture extended with the level+inversion case (13 green).
Docs: canon_engine.md 11.2 (three genres), both _readme. Audition -> canon_stage3/.
