---
id: 135
slug: walking-bass-scalar-figure-families
severity: medium
scope: src/figuration/figuration_renderer.py, src/common/constants_figuration.py, src/common/constants_taxonomy.py
rules: [D005]
blocked_by: []
disposition: implemented
---

# figuration idioms `walking_bass` and `scalar` are legal but their figure families are unbuilt

genre_taxonomy.md Phase 2 makes idioms first-class selectable on the figuration
Form. `broken_chord` (→ arpeggio) and `chromatic` render; `fortspinnung` routes to
the tower. But two legal figuration idioms map to figure families that do not
exist in the renderer:

- `walking_bass` → figure family `walk` (plan wants 🟡→✅: promote the walk-line
  from bass accompaniment to a selectable LEAD idiom — a stepwise running lead
  over a slower bass).
- `scalar` → figure family `scalar` (plan marks ⬜, "needed for toccata"; a scale-
  passaggi lead).

`IDIOM_FIGURE_FAMILY` already maps both names; `render_figuration` only builds
`arpeggio` and `chromatic`. Selecting either idiom is a **hard, named error** (no
silent fallback — the honest boundary), not a broken render.

## Repro

`python tools/compose.py --occasion prelude --form figuration --idiom walking_bass`
→ `ValueError: idiom 'walking_bass' selects figure family 'walk', which is not
built yet on the figuration Form ...`. Same for `--idiom scalar`.

## Fix

Add a `walk` family (`_render_walk_span`) and a `scalar` family
(`_render_scalar_span`) in `figuration_renderer`, add them to
`VALID_FIGURE_FAMILIES`, and ship each with an idiom-fingerprint (per
`idiom_fingerprint.py`, e.g. walking = high stepwise fraction / low leap; scalar =
long monotonic runs) + a wrong-idiom rejection fixture. `walk` can reuse
`figuration_walk_line._walk_bass_pitches` as the LEAD line.

## Resolution

Both figure families are built and selectable, fault-clean across the key/seed
sweep, and fingerprinted:

- `scalar` -- `src/figuration/figuration_scalar.py`: a diatonic scale-run figure
  (chord tones on beats, passing tones between) over a held bass.
- `walking_bass` -- `src/figuration/figuration_walk.py`: a stepwise quarter-note
  walking bass (the feature, voice 1) under a held chord third.
- `chordal` (a Phase-4 addition) -- `src/figuration/figuration_chordal.py`: block
  root+third chords, the sectional-contrast texture.

`VALID_FIGURE_FAMILIES` gained walk/scalar/chordal; `render_figuration` dispatches
them via a declarative `_FIGURE_FAMILIES` map (A001). `_resolve_figure_family` now
maps the four figure idioms and THROWS for a legal-but-unbuilt figuration idiom
(pedal/dialogue/suspension_chain/batterie -- no silent arpeggio fallback).
`idiom_fingerprint.py` fingerprints all four idioms with cross-idiom rejection
(tests/idiom_fingerprint_test.py). walking_bass reads the bass voice; the others
the lead.
