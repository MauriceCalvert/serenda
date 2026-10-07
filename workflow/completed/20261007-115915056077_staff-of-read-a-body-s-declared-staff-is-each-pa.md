## 2026-10-07 (11:59) — staff_of read: a body's declared staff is each part's grand-staff home (toccata D/1004 engraves)

Branch s/staff-of (serenda-wt\staff-of), UNCOMMITTED pending his OK. Engraving only: no note moves.

Fault: the four-part toccata D/1004 (Majestaet, harpsichord4_hands, keyboard_4_hands) could not engrave at all --
`_numbering` refused "3 voices are native to staff 2", because a grand staff homed every voice by its realised median
and D/1004's alto median sits below middle C, so alto, tenor and bass were all native to the lower staff.

Cause and fix: the formation's `BodySpec.staff_of` hook existed but was asserted empty (R18's allocation was to come
from KB4, now WONTFIX). It is now READ: a body that declares `staff_of` homes each part on its declared staff, ahead of
the realised median and a texture preset's planned centre (`output/part_staff.declared_staff`, the full rule in
`part_staff.voice_home`, read by `staff_assign._grand_staff` and `staff_home_planned`); excursions are still judged by
register, numbering by pitch. keyboard_4_hands declares {soprano: 1, alto: 1, tenor: 2, bass: 2}. The loader
(`common.formation_rules._staff_of`) refuses a non-empty staff_of that is partial, names a non-part, a staff other
than 1 or 2, climbs back up a staff down the body's order, seats > NOTATION_MAX_NATIVES on a staff, or sits on a body
that is not grand or not the formation's only body (a grand staff engraves one body, so it would be unread).

Screen (byte compare of .note/.ly/.brief/every .mxl member, before vs after, master tree): duetto D/37, prelude C/42,
Am/3, G/11 (texture-preset planned homes), praeludium D/1, toccata Dm/1002 (2-part), fugue4 woven C/1, fugue4 on
harpsichord4_hands C/1, Dm/3, C/6 -- 10/10 identical (the three hands fugues' medians already homed {S, A}/{T, B}).
Toccata tree (s/toccata WIP + patch): Dm/1002 and Gm/1005 identical; D/1004 now engraves and renders (.ly/.mxl/.pdf/
.flac), its .note identical to the failed run's and its .trace identical but for the deleted refusal: 0 errors, 13
warnings, checker unchanged. The .ly holds two voices per staff, no staff change (the low alto stays home on ledgers,
the lower staff being occupied).

Not reached by the screen (each fails on master at PLANNING, before engraving, untouched by this change): fugue4 on
harpsichord4 (keyboard_4_rh; "S10: registers overlap at bar 2" on C/1, C/6, Dm/3), prelude on harpsichord3_free
(register DP / secondaries on C/1, C/42, Gm/7), prelude on harpsichord3 (texture per formation), fugue4 on
harpsichord_duo_4 C/1 (weave pool). Their bodies keep staff_of empty: same code path, covered by the unit tests.

Docs: nvoice_parts.md S2.2 rules list, S9.1 S90 row, S10.6 item 90, BodySpec comment; prelude_voices.md S4.2 / S9
R18 rows; notation_output.md S3.3; grammar.md formation body; data/formations/_readme.md. Tests: part_staff_test,
formation_load_test (must-rejects: non-part, staff 0, staff 3, partial, climbing, three per staff, one-staff body,
one of several bodies), notation_homes_test (declared home, declared beats planned, undeclared still refused,
excursion still made). 290 targeted tests green; lawcheck clean.
