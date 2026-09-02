## 2026-09-02 (18:03) — Bar-23 register: carrier-member continuity built (operator ruling A), ff-integrated

Operator ruling (A): finish the seam-interpolated band direction. Built carrier-member continuity:
`counterpoint.arpeggiate._carrier_pls` voices each chord member within the band's reach (band plus
one step) choosing the figure's levels by the smallest leaps from the voice's previous close and
between members, every level beyond the band costing its excess (an exact pass over the figure).
An ascending figure keeps ascending one step past the band's edge instead of flipping an octave
(Bob's bar-8 C#5->C#4). Both lines read the previous close via one helper
(`render_certified_arpeggio._voice_near`; rep 0 = the voice's own arrival). Fixtures: edge member
continues ([0,2,+4]), first member follows the previous close, reach is a hard bound, V root still
voiced fifth-below when nothing pulls it; 27 targeted tests green, lawcheck clean.

Confirming compose seed 1000 / prize_Am_10_05: 0 errors; bar 23 = F#4-A#4-C#5 x2, B4-D5-F#5 (the
fifth continues past the edge), B4-D5-B4-F#4 -> bar 24 B4. prize_Am_29_903 618 notes / 0 errors,
prize_C_0_437 638 / 0. Remaining hops sit in joint-path (scalar) reps -- bar 8 beat 3 C#5->C#4-D4-E4,
bar 17 bass, bar 28's scale into bar 29 -- a separate pre-existing class the band model does not
govern. Bob's third judgement was stopped by the operator; the ear decides. A/B renders refreshed:
d:\downloads\serenda\bar23_ab. Operator: commit, ff, prune.
