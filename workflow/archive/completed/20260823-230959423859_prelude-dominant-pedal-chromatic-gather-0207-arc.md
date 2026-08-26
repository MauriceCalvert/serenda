## 2026-08-23 (23:09) — Prelude dominant-pedal chromatic gather (#0207 arc apex)

Built the #0207 pedal gather (Option B), prelude-scoped, landed @9f13c14d (ff master; maurice ff
blocked by the auto-mode classifier, operator to run). On prelude_Am_1000 the arpeggio top traces
D6->D#6->E6 (chromatic 4->#4->5) over a held E dominant pedal into a cadential i6/4 apex -- the
BWV846 mechanism, and the first #0207 carrier the operator's ear accepts ("apex bars ok").

Mechanism: the pedal arpeggio's top note IS the chord's summit tone (+2 octaves), so authoring the
gather chords (V7 -> V7#4 -> i6/4) controls the summit line; the #4 is a declared raised_natural_pcs
alteration. Deploy is walk-level (plan_devices, every seam re-derives) at a ~14% seed-drawn rate
(salt 0x6A7E, seed 1000 fires); backward-widen to 3 bars in tiled_blocks. Found+fixed a Cm compass
crash (raised #4 breached the ceiling) via FigurationSpec.summit_headroom -- the gather re-octaves
down at source; compass-clean all 24 valid keys, Am byte-identical to the approved audition.

Tests 15 green + round-trip/plan-tree/climax/realize; lawcheck+validate green. Filed #0322 for the
bar-16 1/32s (pre-existing figure-density the operator flagged, separate). #0207 stays open.
