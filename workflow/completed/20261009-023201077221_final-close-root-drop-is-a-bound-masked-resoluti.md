## 2026-10-09 (02:32) — Final close root drop is a bound: masked resolution under final_ninth gone

The final close's root drop is a bound, not a nearest-to aim: the masked resolution under final_ninth is gone

Cause, recurring (both final_ninth draws among six minor scarlatti seeds: Dm/4, Em/3): cadence_planner_octaves seated a template final's root at the octave NEAREST two octaves under the soprano's arrival. A soprano closing low on the third finds the octave below nearer, so the close grounded 19 st under its own approach (A3->D2, B3->E2) beneath final_ninth's 9-8 suspension: the checker's masked_resolution. #0417 had kept it out only through the arc band, and the scarlatti band admits the low root.

Fix: _root_seat takes the lowest root octave at or above the drop, else the band's highest (formal_planner_test re-pinned: C2 is now refused however wide the band). Blast radius: 8 scarlatti seeds and 2 prelude_arch seeds (Dm/1003, Am/7, the latter before/after). Exactly Dm/4 and Em/3 moved; all ten are checker-clean. Bob passed both moved pieces blind, no BLOCKER: each close lands by a falling fifth with the suspension resolved. FLAW, both: the 9-8 is re-struck over a bare dominant octave (no third), which sounds hollow.

Tests: 30 files reading the cadence planner / prelude_arch / periodic pass (596). Lawcheck is clean. Dm/4 and Em/3 were added to d:\downloads\serenda\scarlatti_g1\.
