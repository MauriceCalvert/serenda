## 2026-07-11 (19:00) — Bach works catalogue added to Tier6_Reference

Built a J.S. Bach works catalogue with key, time signature and meter, sourced
from the web, and landed it under docs/Tier6_Reference/bach_catalogue/.

Two provenances, joined by BWV:
- Complete BWV work list (title/key/scoring/date, 1917 rows) from the English
  Wikipedia "List of compositions by J.S. Bach" (CC-BY-SA 4.0).
- Per-piece time-signature/meter/key-signature (728 pieces) parsed from digitised
  Humdrum **kern editions (WTC I+II, inventions+sinfonias, brandenburgs, art of
  fugue, musical offering, 370- and 185-chorales) via humdrum-tools/humdrum-data.

Files: bach_catalogue_wikipedia.csv (complete list), bach_meter_kern.csv (per-piece
meter, 728/728 time-sig+meter, 726/728 key), bach_catalogue_joined.csv (merged;
674 rows / 388 BWV carry score meter data), README.md, and a SOURCES.md entry.

No single online source carries time-sig/meter for all works (they are per-movement
score properties), hence the two-source join. For multi-movement works only the
digitised movement(s) are represented; when score_source=chorales-*, the meter is
that of the work's chorale movement, not the whole cantata.

Pipeline/Bob-Chaz checkpoint N/A: reference-data drop, no composition output.
