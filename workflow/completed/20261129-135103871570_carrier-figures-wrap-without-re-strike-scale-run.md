## 2026-11-29 (13:51) — Carrier figures: wrap without re-strike, scale runs through the chord

Carrier figures: a wrap that no longer re-strikes, and scale runs through the chord (operator 2026-11-29: the duetto sounds modern).

Cause (repeated notes): a figure closing on its own first member (1-3-1-5-1, 1-5-3-1, 1-3-5-3-1) sounded that pitch twice running each time a slot longer than the figure went round again. arpeggio_anchor.figure_member enters the second round after the shared member.
Cause (stepwise 41% against Bach 62%, triad outlines 34% against 16%): every carrier figure was a triad outline. Two scale runs through the chord (1-2-3-4-5 up and down) join the table; a figure with a passing tone is not rotated.
Measured, Em 4513: repeated notes 5-6% -> 3% (Bach 1%); stepwise 42% -> 48%; triad outlines 37% -> 29%; 0 errors; warnings 7 -> 12 (parallel seconds and metric parallels where the run moves with the support). Gm 4513: repeated notes still 7% (the support's per-slot roots and the rep joints, not the carrier), 0 errors.
Tried and reverted (under 2%): no re-strike at any rep joint (7% -> 6%); an opening that avoids the previous slot's close (Em byte-identical).
Not done: the interior cadence bars' leading tone (authored comma_corrente template).
