## 2026-10-02 (04:02) — M1w.1: the hand-over join (close tritone, span entry)

M1w.1 -- the hand-over join (faults.md W7), fixed forward the same night.

The census tool M1c's gate needed (output/nvoice_parts/m1c/gate/m1c_census.py), run on M1w itself, found M1w introducing 10 tritone joins at carrier-swap barlines (63 flagged joins introduced vs 87 removed). Two source gaps: the close into a known next note priced wide leaps but not a melodic tritone; and a successor solved first at a swap never read its part's own last runner note. Fix: close_cost prices a melodic tritone; a span's first note is charged on tritone and tier against its part's last planned note (spun_line_ahead.lead_in, spun_line_moves.entry_charge).

Gate: build == registration (58 plans); Q1 vs M1w's AFTER: 1,480 note events in 75 spun files; flagged hand-over joins 2 introduced / 47 removed; tritone joins vs BR.1b 10 -> 3; R38 0 introduced, 2 cured; E010 only the inherited duetto_G_1000; churn unchanged. Bob (C_1002, Bb_22): NOT FIT on inherited faults (no modulation, clockwork swaps, the shadow); his hand-over list names no join the census marks introduced.
