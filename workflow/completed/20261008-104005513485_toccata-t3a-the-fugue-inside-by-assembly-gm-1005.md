## 2026-10-08 (10:40) — Toccata T3a: the fugue inside by assembly; Gm/1005 released, four fugues refused in the one-player fugue4

Toccata T3a (docs/Tier3_Design/toccata.md S6o-S6o.2): his "Harpsichord, fugue inside" -- one work in Bach's 910-916 form.

- Built: the toccata_fugue assembly (data/taxonomy/suites.yaml: the toccata, then fugue4, consort harpsichord4_hands); compose_suite(seeds=) for an explicit per-movement seed; assembly/section_join (join_notes; join_midi with one_tempo for the render, since REAPER reads one tempo -- critique F1 confirmed, 272 s vs 216 s); tools/toccata_fugue.py (compose, join, checker smoke test, render).
- Shape (A), not (B): Bach's Adagios close on the tonic (or unread) and his fugues open with the subject alone; ours already does both, so no plan has a seam to decide. S5 and the stage table updated.
- Results (output/t3b): Gm/1005 released (Bob no BLOCKER, the seam "works"). Dm/1002 (fugues 1002, 1001), C/1000 (1000), D/1004 (1006): each refused on a fugue BLOCKER -- stretto ninth, exposition tangle, CS collision, bass unison. Likely common cause: the one-player fugue4 (harpsichord4_hands squeezes four voices; Bob: "two manuals would separate"). Next: the same fugues on harpsichord4_woven.
- His process words: compose in parallel when the machine has room; heavy-job crash came from too many subtasks.
