## 2026-07-19 (14:14) — Finding 0164: fortspinnung kopfmotiv-cap re-draw (implemented)

Shipped the localized deterministic re-draw for #0164 (operator picked option 3 over the
canonical shared-generator filter). The fortspinnung HEAD renders the kopfmotiv as a
spun_gesture whose seat reserves the cell's reach and throws on overflow (reach > 5), so
~10-20% of minor seeds aborted the whole Form.

Fix (no shared-generator change, no subject-grammar narrowing):
- head_from_subject.kopfmotiv_seats(pair): non-throwing seatability pre-check, sharing
  _kopfmotiv_intervals with cell_from_subject_pair (A007).
- new composition_model/fortspinnung_subject_draw.draw_seatable_subject(): bounded (12),
  deterministic (seed offset, no RNG) re-draw until the kopfmotiv seats; asserts with a
  fix-naming message on exhaustion (no silent fallback). FortspinnungModel.generate_pair
  calls it in one statement (fortspinnung.py stays 73 SLOC, under the M008 cap).

Byte-identity: the first draw wins for every already-seating seed (offset only fires on
over-reach), so a seating seed is identical to the pre-fix first-draw-wins selection and
only an over-reaching seed re-selects. Verified: Em/1003 FAILED on master ("kopfmotiv reach
6 exceeds budget"), composes 0-error on the fix (trace logs the re-draw); Em/Am/Dm 1000-1004
compose 0-error with 0 re-draws on the seating seeds. 17 targeted tests green; lawcheck clean.
