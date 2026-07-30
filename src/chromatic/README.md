# chromatic — the chromatic harmonic planner

An implementation of `docs/Tier3_Design/chromatic_planner.md`: the four-layer,
top-down chromatic planner for the M4 fantasia model. The deliverable is a set
of listenable `.mid` files in `src/chromatic/out/`.

Everything for this component lives under `src/chromatic/`. It
reuses the shipped engine through narrow seams — the domain types, the
chord-pitch helpers, the figure-over-bass renderer, the humanisation pass and
the MIDI writer — and adds nothing to `src/`.

## Run

    python tools/chromatic/generate.py       # writes src/chromatic/out/*.mid (+ .note .trace .json)
    python -m pytest tests/chromatic   # the per-layer falsifiable fixtures

Each `.mid` ships with a mechanical `.note`, a `.trace` (D003) and a `.json`
provenance record (seed + chosen derivation + score breakdown), so every
artifact is reproducible (design §10).

## The thesis

Intentionality is structural, not statistical: a passage sounds intentional iff
it *reduces* to a short derivation from a simple background. So the planner
generates by derivation (coherence guaranteed by construction), shapes the
surface by voice-leading geometry, chooses among derivations by an
interestingness objective, and binds the whole to a planned tension arc. The
chromaticism is carried as the **key journey** — recursive tonicization re-roots
each region into a new key, so every chord is diatonic within its own key and
the remoteness is reached by stacked, individually-licensed local moves.

## The four layers (design → code)

| Layer | Module | What it supplies |
|---|---|---|
| L1 Rohrmeier grammar | `chromatic/grammar.py`, `data/grammars/tonal_functional.yaml` | A seeded PCFG over functional harmony (T/PD/D within a key). Recursive tonicization is the chromatic engine; a `CAD` frame forces the home-key close. Emits a derivation tree whose yield is a `ChordRegion` sequence. Ships a tree validator (the falsifiable check). |
| L2 Tymoczko geometry | `chromatic/geometry.py` | Voices each region as a triad and scores each adjacency by orbifold (minimal-displacement) path length. A hard cap prunes the impossible (D008); the graded smoothness preference feeds the selector (§4.3). |
| L3 Schmidhuber selector | `chromatic/selector.py` | `R(tree) = -log P` under the PCFG (coherence) + `I(seq)`, an IDyOM online variable-order predictor measuring learning-progress (interestingness as compression-progress). Rejects both poles — cliché and noise. |
| L4 Farbood arc | `chromatic/arc.py` | The realised harmonic-tension curve (remoteness + function, temporally integrated) vs a planned dual-tension arch, scored by DTW. Drives the journey-to-remote-and-home dramaturgy. |
| §7 compose | `chromatic/compose.py` | Generate-and-select over K seeded coherent candidates: `score = -αR + βI - λ·arc - γ·vl`. |
| render | `chromatic/panel_render.py` | Binds the chosen skeleton to a `HarmonicGrid` + `FigurationSpec` spans and renders to `.mid` through the shipped figure-over-bass renderer (D004 — nothing downstream changes). |

## Laws honoured

- **A005** — all RNG (the PCFG draw, the candidate seeds) is in the planner;
  the executor (geometry, selector, arc, render) is a pure function. Output is
  deterministic per seed.
- **A003 / A001** — the grammar is rules-as-data (YAML productions); the engine
  dispatches on production arity/lhs, not a hand-coded if-chain over rule ids.
- **D004** — the planner produces only the harmonic formula; the figure
  renderer spins the melodic surface over it.
- **D008** — geometrically-impossible adjacencies are pruned at generation,
  never voiced-and-repaired.
- **D005** — the panel is shaped by the budget (its bar span) and the arc, not
  a predefined progression list.

## Calibration note

The selector/arc weights (`SELECTOR_R_WEIGHT`, `ARC_FIT_WEIGHT`,
`SELECTOR_VL_WEIGHT`, …) are the constants the design's probe loop calibrates
against the operator's pairwise ear (§5.2, §10). They are set here so the arc
dramaturgy leads — the planner reaches remote territory at the climax and
returns home to cadence — which is the point of a chromatic fantasia panel.
They are tuning knobs, not claims of a perfect aesthetic (§5.3): the proxies
reliably exclude the cliché and noise poles; the interior ranking is the ear's.

## Deviations from the project laws (sandbox)

This component is a self-contained package under `src/chromatic/`, so two
project conventions are relaxed *within it*: its constants live in
`chromatic/constants.py` rather than `common/constants.py`, and its grammar
data lives under `src/chromatic/data/`. The dual-tension arc is kept as a local
`PlannedArc` rather than retrofitted onto the shipped `DramaturgicArc` — the
design (§8) flags widening `FormalPlan` as an architecture gap to file, not to
branch in place.
