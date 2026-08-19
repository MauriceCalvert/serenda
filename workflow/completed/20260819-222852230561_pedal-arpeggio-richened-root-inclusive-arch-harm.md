## 2026-08-19 (22:28) — Pedal arpeggio richened: root-inclusive arch + harmonic motion; 9/8 restored

The wide-bar prelude_arch pedal was a bare 3rd+5th sawtooth that reset every 4 notes and looped
(literal_repeat; the reason 9/8 was retired). Two coordinated changes, ear-approved:

1. ROOT-INCLUSIVE COMPASS ARCH (realize_broken_chord.py, chord_ladder_pos.py). `realize_broken_chord`
   is reached ONLY for pedal-family spans, so it is shaped for the held pedal. The ladder gains an
   `include_root` option (chord_ladder_pos), the D4 exception for a HELD bass -- prepended where it
   stays a chord-tone leap run (triad yes; a seventh keeps 3rd/5th/7th). Corpus-grounded: over a
   pedal the upper voice sounds the root in 99% of regions, interval 0 the top tone at 21%
   (pedal_analysis, WTC/organ preludes). The figure fills each bar with a turn-SKIPPING triangle
   (period 2*span_rungs-2 = 8, vs the sawtooth's 4), osc-clean via the rung-skip at each turn, so a
   wide 9/8 bar is one traveling gesture, not a looped cell. Leading direction alternates by bar
   parity. cadence_arch stays root-inclusive but funnels to the low 3rd (rung 1), not the root -- a
   root-doubled funnel parallel-octaves the moving bass at the span seam (found + fixed in flight).

2. HARMONIC MOTION over the pedal (prelude_arch.py, constants_prelude.py). The pedal spans held one
   chord for their whole span -> the arpeggios read as one static block (operator ear). Now the bass
   HOLDS the pedal degree while the upper voice arpeggiates a CHANGING harmony over it (the figuration
   progression drives the per-bar chord; the bass is seated once, decoupled). GATHER = STATIONS_GATHER
   (1,3,5) = I64-iii-V, whose per-bar arpeggio PEAKS ascend G-B-D (the dominant triad), building to V;
   PEDAL = STATIONS_PEDAL (1,4) = I-IV. Every chord keeps the pedal a chord tone (consonant,
   checker-clean). This replaced a first pass (5,1,5 = V-I64-V) whose two V bars still peaked on D
   (operator: "top note still D in 31-33").

metre_exclude [[9,8]] LIFTED in data/genres/prelude_arch.yaml -- the pedal richness brings 9/8 back.

VERIFY: 60-piece serial sweep (6 keys incl. minors, 9/8 enabled) literal_repeat=0, lily=0, crashes=0,
parallels at pre-existing baseline level; 48-piece sweep on the final gather harmony likewise clean.
Bob (blind) praised the pedal arpeggios as "genuinely full, two octaves of triad, not a mean
three-note oscillation. No literal repeats." Tests: tests/pedal_arch_test.py (arch non-loop + osc-clean
+ NEG control that the retired sawtooth WOULD loop), chord_ladder_pos_test (include_root), prelude_arch_test
(pedal harmony moves + pedal is a chord tone of every chord). Auditions: prelude_C_1007_6-8 + _1021_9-8.

NOTE (out of scope, flagged): parallel-batch composition (--workers default) reported wildly inflated
fault counts vs serial for 9/8 (Em 32 vs 2); serial is authoritative and clean, the parallel path may
carry a pre-existing non-determinism (or interleaved-stdout grep artifact) -- worth a look, unrelated
to this change. resolve_contour is now dormant (the arch realises the mined 62%-arch contour as its
shape); left in place because removing it would shift the realize_context salt array (determinism).
