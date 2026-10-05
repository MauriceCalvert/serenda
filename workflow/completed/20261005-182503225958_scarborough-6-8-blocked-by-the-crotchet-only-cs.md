## 2026-10-05 (18:25) — Scarborough 6/8: blocked by the crotchet-only CS figure mine

His 6/8 idea (halve the values: Scarborough is 16 notes, long only in bars) refused at the import: the countersubject figure mine holds crotchet-beat patterns only (counterpoint/cs_build_rhythm.py:118). No x/4 barring keeps the sung grouping at halved values. Cure = mine the compound beat (9/8, 12/8, gigues), a stage of its own; stopped at the wall, sources removed. Fixed on the way: is_long_subject now compares whole notes, not bars of differing metres (nothing composed moves). Design S9.
