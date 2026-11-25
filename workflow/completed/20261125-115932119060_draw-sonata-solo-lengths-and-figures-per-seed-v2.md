## 2026-11-25 (11:59) — Draw sonata solo lengths and figures per seed (V2)

Sonata solo (violin prelude) V2 seed variety built on the operator's rulings A and B (violin_prelude.md S13.10-S13.11).

A: frame.yaml pools section lengths (statement 3-9, approach 3-4, pin 3/5/7, arrival 2-5), drawn after the middle. Pins of 4, 6 and 8 bars were removed after a census of 1,296 placements over all 24 keys found them unplaceable: 4 in every major key's late draw (the home pin's walker ends on the 2nd), 6 and 8 in G and G-sharp minor (cause not traced).
B: passages.yaml figure_rules; solo_line_figure_pool generates every fall and pin cycle the rules admit, screened by the checker's own literal-repeat gate, and each passage section draws its own. A new `ruling` door admits both.

Four composes (A 5469, A 3881, B minor 1003, G minor 1000) are 0 errors, 0 warnings, 22-28 bars. Same-position bars sharing a figure between the two A major seeds fell from 17/27 to 0/23. Rhythm stays all 16ths (V2-1). The first round hit two predicted stops (a tripled cell, an unplaceable 6-bar pin in G minor), both fixed at their cause before the second. Renders: d:\downloads\serenda\sonata_solo_v2\. Solo-line tests pass; the frame census harness keeps base frames, and the engine-composing tests read the drawn frame.
