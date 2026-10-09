## 2026-10-09 (03:41) — unresolved_struck_second: a warning kind Bach never triggers

unresolved_struck_second: a WARNING kind for a 2nd struck in two voices that neither resolves (Bach 0 in 1,018 bars)

The checker lumped a second struck in two voices at once that NEITHER resolves (both leap, rest or hold) with Bach's treated accented dissonance under R015's unprepared_dissonance (Bach 37 in the inventions). Measured on the engine's reading of Bach: the untreated form occurs 0 times in the inventions' 474 bars and the sinfonias' 544. Ours: organ trio F/6 bar 32 (Bob's BLOCKER on the re-mined table, and on master's too), sinfonia Dm/1001 bar 7, trio Gm/1002 bar 13. It is a WARNING at first, the part kinds' precedent; promotion to error is his ruling.

As a cost it moves nothing: every woven piece is byte-identical on both tables, F/6 included. The clash is built by construction (the peroration statement plus a dominant_prep episode), not chosen under cost. So the entry_spacing table stays held until he promotes the kind to an error, or a construction cannot strike it (data/mined/_readme.md).

Tests: piece_checker_struck_second_test (6; must-reject a both-leap and a rest; spares a step, a held note, a third, a retrieved span). 56 checker-related files pass (1,094). Lawcheck clean.
