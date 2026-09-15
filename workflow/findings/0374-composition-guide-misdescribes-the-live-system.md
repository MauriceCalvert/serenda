---
id: 374
slug: composition-guide-misdescribes-the-live-system
severity: low
disposition: open
scope: tools.composition_guide
rules: []
blocked_by: []
---

## Problem

After #0371 the Composer's Guide names no missing path, but it still misdescribes the live system.
`tests/composition_guide_paths_test.py` cannot see any of this: it checks paths, and these are
identifiers, omissions and facts. The #0371 re-harvest (one reader per section, 2026-09-15)
recorded them rather than fixing them, because none is an excision. By class:

- **Live things the guide never lists.** The Forms `canon` and `canon_engine` (both in
  `composition_model/__init__.py` MODELS and `legality.yaml`), yet `03_axes.html` still calls its
  Form list "the closed set". Ten presets are missing from the genres table and `source_files`:
  `canon`, `canon_engine`, `canon_contrary[_accompanied]`, `canon_fifth[_accompanied]`,
  `canon_third[_accompanied]`, `duetto` and `sinfonia`. `05_genres.html` says "Every preset". Three
  consorts are missing: `clavichord`, `sinfonia_trio`, `violin_duo`. So are the `motion_preludes`
  device slice and the `spun_parallel` / `spun_suspension` families.
- **Knobs retired after the re-harvest.** Master 5a93f623 retired `figure_trading`,
  `harmonic_shape` and `da_capo`; `brief_resolver_genre._RETIRED_KNOBS` now refuses them. The guide
  still documents all three: `figure_trading` in the idioms rows and `07_idioms.html`,
  `harmonic_shape` in the harmony rows and `16_harmony.html`, `da_capo` in `21_mining.html`.
- **Identifiers and mechanisms that are gone.** `resolve_total_bars` (now `body_bars`),
  `reseat_cadence_seams`, `driver_sections`, `forces.breath` (now `playability/breath.py`),
  `_FIFTHS_CYCLE`, `_MAX_DEVELOP_RUN`, `_INTRO_FAMILY` and the head_descent intro bar,
  `FIGURATION_LEAD_ROLE`. The `composition_model:` genre key is now `form:` and hard-asserted
  against. Module-qualified names in devices and grammar-figures still predate the 753bf89f rename
  (`figure_isa.PRIMITIVES`, `grammar_load.DEVICES`, ...). The per-TYPE grammars `fortspinnung.yaml`
  and `imitative.yaml` are replaced by slices, and piece_id 1746 is a retired bach.db id.
- **Facts that changed.**
  - `pipeline.how_to_use` gives the compose exit code as a fault count; it is a status (#0287).
  - `CONTINUOUS_FLOW_IDIOMS` is quoted as two idioms; it is three (with `broken_chord`, #0289).
  - `20_rules.html` says "exactly nine fault kinds" and then names a tenth.
  - `20_rules.html` and `08_consorts.html` still cite per-instrument leap bounds, excised at c87fa7b3.
  - The `invention` row says `subject_length_bars 3` and `anacrusis 1/8`; invention.yaml has 1 and
    no anacrusis.
  - `09_subjects.html` says the imitative model calls the kopfmotiv subject generator; the live
    path is the DCP library.
  - `development_journey_*` is now a mined dwell-weighted draw.
  - `13_realisation.html` and `14_surface.html` call continuo the one 3-voice exception, but sinfonia
    and the `*_accompanied` canons ship.
  - `01_intro.html` says Serenda never uses roman numerals, retired 2026-08-07.
  - `idioms` and `07_idioms.html` present `bass_idiom` as a working knob; it is inert (#0375).
- **Harvest debris.** `pipeline.notes_for_author` ends in a stray `"}`. The `build.py` docstring
  names a scratchpad frag dir and a music4dummies output path that the code no longer uses.

## Repro

```
git grep -n "closed set" tools/composition_guide/frag/03_axes.html
git grep -nE "resolve_total_bars|reseat_cadence_seams|driver_sections|forces\.breath|_FIFTHS_CYCLE" tools/composition_guide
git grep -nE "figure_trading|harmonic_shape|da_capo" tools/composition_guide
git grep -nE "never uses roman numerals|exactly nine fault kinds" tools/composition_guide/frag
```

Each hit is a statement the tree contradicts. The omissions have no hit, by nature: compare
`src/composition_model/__init__.py` MODELS and `ls data/genres data/consorts` against the forms,
genres and consorts tables.

## Why its own session

It is a re-harvest of all 16 sections against the current tree, by reading the code. It also
needs one design decision: how the guide documents the canon Forms and presets it has never
covered. #0371 was bounded to excised paths on purpose, so a guide documenting culled genres did
not wait on it.
