## 2026-10-06 (10:12) — Partite: Scarborough Bob notes finished -- arrival gate, joint octaves; Bob FIT

Finished under his /goal. The two follow-ons of the first round are resolved; blind Bob reads the result FIT ("just; nothing in it fails on its own"). docs/Tier3_Design/partite_genre.md S12.8.

- Bar 50: the authentic frame also requires the pair to ARRIVE together (finals_clausula.arrives_together): the bass on the tonic when the top's last note strikes. BWV 839's bass rests on Bach's final downbeat and the frame held its dominant over it. Of every drawable authentic frame in any metre and surface it refuses 839 alone. The partite now closes on 929's frame.
- Bars 40-41: the walk under the ornamented tune held one register to its end (C#5 a seventh above the next tune note). Closing onto a real next note, its last bar now takes the falling floor. Where a joint lands in octaves, the walk's last beat may not double the note the other part sounds into it (new module cantus_joint). Only bar 40 moved.
- Tried and reverted: pinning the walk's closing knot on a real close. It was byte-identical, so the soft knot was not the cause.
- M008: the joint helpers moved to cantus_joint.py (render at the cap); the refactor is byte-identical.

Gate: targeted tests (210, then 25), lawcheck clean on every edited module, validate OK. Screen: invention and duetto seeds 1000-1011 byte-identical. Render: d:\downloads\serenda\partite\scarborough_partite_Dm_1000_v9.{flac,mid}, crotchet 110.
