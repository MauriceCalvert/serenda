## 2026-10-08 (21:12) — DCML S2: expert labels as Tier 2; home key per movement; S3 metre at the origin

dcml_programme.md S2 + home-key repoint + S3 built and rehearsed (certify GREEN).

S2 -- expert labels as the Tier-2 authority where they exist. The load pass stores a DCML file's
annotations as given facts (tScoreMeasure, tScoreChord, tScoreMark -- relations, no nullable columns;
a cadence may stand on a label of its own). The interpret pass transcribes them (method dcml,
confidence 1) into tKeyArea, tHarmony, tCadence for the 89 DCML movements; tSection and tNoteRole stay
derived. New corpus vocabulary: cadence type `evaded` (DCML EC; deceptive's strength and seam grade),
annotation-only qualities minmaj7/augmaj7/italian6 (R4; not identifier templates). Certify: tKeyArea
method `dcml`; the beat-floor and root-coalescence span checks skip dcml rows (R3). interpret 3.1.0,
load 2.2.0. Agreement tool on the rehearsal DB: all 89 suite movements measured, root/triad/bass 100%,
keys 97% (bar-granular areas), cadences 95-100%, 1 extra of 579.

Home key repointed (found by the first S2 rehearsal: certify inv 14, 6 violations). decorate_key.home_key
read tWork.work_key for every movement, so the English suites' second dances (parallel/relative key)
were anchored to their suite's tonic -- and in today's corpus so are 13 preferred movements whose
catalogue record states their own key (1001/3 B-flat under G minor, 1007/6 Menuet II G minor, ...).
Now: the movement's own catalogue key (tMovement.key, authority catalogue), else the work's. The six
second dances gained their keys in bach_catalogue.yaml (from the scores). Certify's anchor and
degree-withholding checks read the same home_key (A007). decorate 2.1.0. Gain: the 6 St John
Passion movements with no work key but their own catalogue key are now anchored and degree-decorated.

S3 -- a movement's metre is the one in force at its NOTATED ORIGIN (plan_metre). Fixes the 14
preferred movements whose real signature starts at an origin music_origin moved past an empty
anacrusis/count-in bar (cantatas 207, 204, passion 245, 1056/2 ...), and the header of 4 (78/1 3/4,
248/4 3/8, 1060/2 12/8, 661/1 2/4). Deferred with reason: 25 genuine short pickups would need an
origin before tick 0, breaching origin_tick >= 0; no mining slice reads them. load 2.3.0.

Verified against the S1 rehearsal snapshot, per movement: every non-DCML movement's Tier 2 is
byte-identical except the 11 home-key repoints, the 6 Passion movements newly anchored, and the 13
newly layered by S3. No movement changed otherwise.

S4 analysis begun (no code): the key areas' dominant drift is NOT short areas (merging them moves
nothing on the held-out set); 61-68% of fifth-related errors sit inside stable expert keys and
66-75% read a fifth ABOVE -- Krumhansl-Schmuckler on dominant prolongation. A 'modulation by fifth
needs its new accidental' rule (theta 3% of the area's duration, chosen on the suites) lifts key
agreement 54.0 -> 57.7% on the suites and 52.5 -> 56.6% on the held-out solo works.
