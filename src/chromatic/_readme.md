# chromatic

A **self-contained four-layer chromatic harmonic planner** — the chromatic fantasia
experiment. It is a research line with its own README, data and output folder, deliberately
kept apart from the main composition pipeline.

The four layers, and how they compose:

- `grammar.py` — Layer 1, the Rohrmeier grammar: the spine, coherent by construction.
  `keys.py` supplies the key arithmetic its tonicization productions need.
- `geometry.py` — Layer 2, Tymoczko voice-leading geometry: smoothness, measured.
- `selector.py` — Layer 3, the Schmidhuber objective: interestingness as a selection criterion.
- `arc.py` — Layer 4, the Farbood tension curve: the target the whole thing aims at.
- `compose.py` — generate-and-select over coherent candidates, composing the four layers.

Supporting: `cp_types.py` (typed schemas), `constants.py` (config), `generate.py` (the driver
that plans a set of panels), `panel_render.py` (skeleton → listenable surface),
`data/grammars/tonal_functional.yaml` (the grammar as data), and `README.md`.

## Outputs

Per-panel artefacts in `out/` — `.mid`, `.note`, `.json` and `.trace` for each planned
fantasia (e.g. `fantasia_Am_3331_chromatic`), i.e. an audible render plus the full record of
why the planner chose what it chose.
