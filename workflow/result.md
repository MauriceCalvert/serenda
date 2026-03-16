# T5 — Zone-Specific Rhythm Patterns: Result

## Code Changes

### sg_constants.py
- Added `LONGER_DURATION` and `LONGER_2` lookup tables mapping base durations
  to their next-longer and twice-longer counterparts.

### sg_rhythm_enum.py
- Added `zone: str = "fortspinnung"` parameter to `enumerate_rhythm_patterns`.
- Added `_enumerate_kopfmotiv`: long-opening pattern + uniform fallback.
- Added `_enumerate_cadential`: body quavers → penultimate crotchet → final minim.
- Added `_enumerate_running_with_pillars`: uniform + single-pillar variants on
  strong beats for the Fortspinnung zone.
- Dispatch now routes kopfmotiv/kadenz zones before the archetype check;
  "running" archetype for fortspinnung calls the pillar variant.
- Strong-beat filter restricted to `zone == "fortspinnung"` only.

### sg_generate.py
- Phase 1 loop passes `zone=zone_name` to `enumerate_rhythm_patterns`.

### tests/sg_rhythm_enum_test.py
- Replaced `check_running_moderate_4_4` with `check_running_fortspinnung_moderate_4_4`.
- Added: `check_running_fortspinnung_has_pillar`, `check_kopfmotiv_long_opening`,
  `check_kopfmotiv_sparse_short`, `check_kadenz_broadening_moderate`,
  `check_kadenz_short_zone_fallback`.
- All existing tests updated with `zone=` parameter.
- `check_mixed_single_bar_fallback` compares first pattern only (both now
  include pillar variants).

## Chaz Diagnosis

1. Kopfmotiv: returns 2 patterns — `[1/4, 1/8, 1/8]` (long-opening) and
   `[1/8]*4` (uniform). Verified.
2. Kadenz: returns 1 pattern — `[1/8, 1/8, 1/4, 1/2]`. Last = minim,
   penult = crotchet. Verified.
3. Fortspinnung running: returns ≥2 patterns — uniform `[1/8]*8` plus
   pillar at beat 3 `[1/8,1/8,1/8,1/8,1/4,1/8,1/8]`. Verified.
4. All durations in VALID_DURATIONS, all sums exact. Double-asserted in
   both private helpers and the public post-filter.
5. Suspensive/dotted/mixed paths unchanged. Zone parameter defaults to
   "fortspinnung", existing code paths unaffected.
6. LONGER_DURATION and LONGER_2 in sg_constants.py. Verified.
7. sg_generate.py passes `zone=zone_name`. Verified.
