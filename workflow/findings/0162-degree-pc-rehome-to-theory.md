---
id: 0162
slug: degree-pc-rehome-to-theory
severity: low
disposition: implemented
scope: figuration, theory
rules: [A007, A009]
blocked_by: []
---

# `degree_pc`/`scale_pcs`/`chord_pcs` live in the doomed fortspinnung tower package, on a live import edge

The three pure pitch-class helpers `scale_pcs`, `degree_pc`, `chord_pcs` (plus `triad`,
`step_below`) are defined in `src/figuration/fortspinnung/scale.py` -- inside the tower
package the fortspinnung Form rebuild (`fortspinnung_circle_of_fifths.md`, design v2)
will delete once the new `form: fortspinnung` is ear-approved. But one **live, non-tower**
module imports across that seam: `src/figuration/figuration_inner_fill.py:24`
(`from figuration.fortspinnung.scale import degree_pc`), on the broken_chord/arpeggio
inner-fill render path. Deleting the tower without re-homing these breaks the live
figuration render path.

This is the **hard prerequisite before any tower deletion** (design §6). It is filed
separately because it is an independent refactor on an unrelated live path, and doing it
inside the fortspinnung Form build would couple an arpeggio-render regression risk to the
Form deliverable.

## Repro

- `figuration_inner_fill.py:24` imports `degree_pc` from `figuration.fortspinnung.scale`.
- Every other importer of the three is inside the tower (`figuration/fortspinnung/*`) or
  a `fortspinnung_*` wrapper (both slated for deletion), or a tower test.
- Delete `src/figuration/fortspinnung/` -> `figuration_inner_fill` ImportError -> the live
  broken_chord/arpeggio figuration path is dead.

## Fix direction (designed, not built)

Re-home `scale_pcs`, `degree_pc`, `chord_pcs`, `triad`, `step_below` **and both constant
tuples** to `src/theory/harmony_scale.py` (pure, zero-import; already holds `KEY_PC`,
`parse_key`, `MAJOR_SCALE_ST`, `diatonic_pos_to_midi`). A009 is clean: `theory` imports no
`figuration`, and `figuration_inner_fill` already imports `theory.harmony`, so the edge
stays `figuration -> theory` with no cycle. Repoint `figuration_inner_fill.py:24` to the
theory home. Behaviour-preservation trap: the tower's `_MINOR_HARMONIC=(0,2,3,5,7,8,11)`
(raised 7th) is a DIFFERENT scale from `harmony_scale.MINOR_SCALE_ST=(0,2,3,5,7,8,10)`
(natural minor) -- the harmonic-minor tuple must travel with the functions; reusing
`MINOR_SCALE_ST` would silently drop every minor leading tone. Ship a test that the
re-homed functions are byte-identical to the old ones over a key/mode/degree sweep.

## Resolution

Re-homed (fortspinnung_circle_of_fifths.md design step 1):

- `scale_pcs`, `degree_pc`, `chord_pcs`, `triad`, `step_below` + the harmonic-minor
  tuple (`MINOR_HARMONIC_ST`, kept DISTINCT from the natural `MINOR_SCALE_ST` with a
  loud warning comment) now live in `theory.harmony_scale`. The MIDI→degree bridge
  `local_degree` (the tower's `_degree`, generalised) lands there too.
- `chord_tone_ladder`, `nearest_index`, `seat_on_pc` (the design's added scope: the
  chord-tone ladder + seat) live in the new pure `theory.chord_ladder`.
- The doomed tower's `figuration/fortspinnung/scale.py` and the ladder/seat of
  `figuration/fortspinnung/figure.py` are now thin re-export shims onto theory, so the
  tower is behaviour-preserved until its deletion (design §8) yet there is a SINGLE
  definition (A007). No live code imports the doomed package for these primitives.
- The one live edge, `figuration_inner_fill.py:24`, is repointed to
  `theory.harmony_scale.degree_pc`.

Test: `tests/theory_chord_ladder_test.py` pins the harmonic-minor behaviour
(minor leading tone in `scale_pcs`/`degree_pc`/`chord_pcs`, the augmented-second
`step_below`, non-scale-tone rejection) and the ladder/seat contracts — each fixture
falsifies the natural-minor mistake or a wrong ladder/seat. (Falsifiable invariants
rather than a byte-identity-vs-old comparison, per the removed byte-identity guard.)
