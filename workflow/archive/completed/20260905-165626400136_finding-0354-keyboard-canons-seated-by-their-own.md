## 2026-09-05 (16:56) — Finding #0354 -- keyboard canons seated by their own map, not an authored octave

Finding #0354, implemented exactly as the operator's ruling specifies. Worked in the existing
`serenda-wt/canon-breathing` worktree (branch `s/canon-breathing`), on top of its uncommitted
breathing build; the main checkout was not touched.

ROOT (the ruling's, confirmed by measurement): the bands were not making the images collide, they
were a CAGE. `canon_compass._keyboard_bands` did two jobs -- it chose the SEAT (a register plan) and
it defined the GATE's range -- and applied one authored octave where the preset's map already states
the interval. The two bands intersect in 14 semitones for the third against 18 for the octave, and
the subject already occupies 10 to 15 of it, so nearly every candidate failed the range gate and the
solve visited its whole domain at every node. The octave canon lived in the same cage with two more
semitones of slack, which is why it composed and the third did not.

BUILT, two functions in `canon_compass`:
- `notional_compass` -- the hard GATE compass. A keyboard voice's is the INSTRUMENT's, read off the
  very `Scoring` the render gates through (`_resolve_scoring`'s own keyboard branch, called rather
  than re-derived, L017). Harpsichord (29, 89). Distinct-body consorts untouched.
- `seat_centres` -- the register PLAN. The upper image voice on the tessitura anchor
  (`voice_planning_band` ceiling less 9 = 75, exactly the former upper band's centre); every other
  image voice transported from it by `real_semitones` of `image_position(m, pos=0)`, which reads a
  direct map as its level and folds an inverted map's mirror about the axis into the same number.
Plus: `canon_admit.admits` -> `refusal`, returning WHICH gate refused, so a burnt draw names the
breathing filter, the seat or the solve; `canon_image._real_semitones` made public;
`KEYBOARD_DEFAULT_INSTRUMENT` de-duplicated into `constants_cadence`.

MEASURED, 20 drawn subjects per genre, C/1000. Seated old -> new: octave 20/20 -> 20/20, third
14/20 -> 20/20, fifth-by-inversion 2/20 -> 20/20 (the ruling did not measure that one; it was
refusing 18 of 20 and composed only because the draw redraws forty times). Median free room 6 st ->
48 st. Third pair gap median 3 st.

CONFIRMING COMPOSE, all seven engine canons, 0 errors:
- `canon_third_accompanied`: did not complete in 5 minutes -> 12 s, 18 bars, 420 notes, 81 nodes.
- `canon_engine`: BYTE-IDENTICAL -- same seats (5/5), same 32 nodes, identical placed notes when the
  gate alone is widened. The cage never rejected a candidate the octave canon wanted.
- `canon_fifth_accompanied`: 8 s, 33 nodes; its pair is now a fifth where the old seating gave a
  twelfth.
- the four distinct-body genres: unchanged by construction (both branches return the identical
  numbers), 7-14 s, 0 errors.

Predictions filled before the compose, per the ruling. All three keyboard genres are the operator's
A/B; the octave one is a true no-op, so the ear gate is really the third and the fifth.

TWO FINDINGS FILED off it, neither fixed here:
- #0355 (high) -- an INVERTED image is seated against a line it never sounds:
  `weave_place.seat_octave_for` probes `line` transposed by `level`, while `canon_image` mints the
  mirror. Reproduced: a seat asked for a median near 75 picks octave 4 and the image sounds 64.
  Pre-existing; the old narrow bands were catching it as a `range` fault and the instrument compass
  no longer does. Not folded in because the fix reseats six genres, three of them already
  ear-approved, and #0354's own must-not forbids a silent reseat.
- #0356 (medium) -- the presets' `crossing_exempt: true` never reaches the checker (it dies at load
  in `canon_spec_refuse`; `driver_spans` marks only ENTRY spans and a canon plan has none), so the
  pair's now-real crossings read as unplanned. Warnings only; E010 holds.

Docs updated in the same change: `canon_engine_specs.md` sections 11 and 21 (rewritten) and the
STATUS header; `canon_engine.md` section 6, the Stage-3 register bullet (NARROWED, not deleted -- a
distinct-body consort is still right, it is no longer the ONLY answer), the Stage-3 table row and the
free-bass float paragraph; `canon_breathing_solution.md` Stop 2 (RESOLVED) and section 7;
`canon_breathing_brief.md`; `src/canon/_readme.md`; the three non-octave presets and
`data/canon/presets/_readme.md`; three genre YAMLs; `workflow/todo.md`. Stale in-source docstrings
fixed too (`canon_gate` on the absent `max_fast_run`, `canon_bass._bass_anchor` on the tenth/twelfth).

Gates: `validate.py` OK (349 findings), lawcheck clean on every changed path, 113 targeted tests
green. Not committed -- awaiting operator approval, and the change sits on top of the uncommitted
breathing build so the two would land together.
