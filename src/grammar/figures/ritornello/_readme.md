# grammar / figures / ritornello

The **ritornello Form** — the Bach concerto allegro, the project's sixth Form and the one
worked genre built on the grammar engine. Its figures are registered into the engine's
registry and invoked by the bar interpreter.

**Model and plan**

- `ritornello_model.py` — the composition model.
- `ritornello_plan.py` — the movement plan type: the genre's whole-piece assembly.
- `plan_builder.py` — plan assembly as one deterministic function of seed and home key.
- `grid_builder.py` — the directly built harmonic grid.

**Figures**

- `figure_registry.py` — fill the engine registry with the genre's figures.
- `figures_tutti.py` — the tutti identity figures (HAMMER, TURN).
- `figures_walkup.py` — the universal branch joint.
- `figures_chain.py` — the Fortspinnung chain: drum motor, chain tip, cascade.
- `figures_solo.py` — the solo-episode spin family (SPIN, PAD-SPIN, scaffold).
- `figures_episode.py` — the solo-episode B-span family: axis engine, scale chain, crest close.
- `figures_b.py` — the B-span specials: lament launch, chromatic-lift bar, interior events.
- `suspension.py` — prepared-suspension vocabulary for the upper strand.

**Closing material**

- `render_far.py` — the far-point complex and the evasion bar.
- `render_epilog.py` — the epilog cells: sigh chain, paired ascent with echo, the close.

## Outputs

A complete concerto-allegro movement — ear-approved as a genre — rendered through the grammar
engine.
