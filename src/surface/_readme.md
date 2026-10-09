# surface

The **surface algebra** — a sub-genre declares its note surface as a recipe, and one
recipe-driven dispatch renders it, replacing what used to be a bespoke renderer per genre.
Five families compose to make a surface: rhythm, deployment, accompaniment, voicing and frame.

- `surface_types.py` — the shared types and the five family interfaces.
- `surface_recipe.py` — load a `SurfaceRecipe` from a genre YAML's `surface:` block. The block's key
  set is closed (#0397): exactly the recipe's five keys (`register`, `rhythm`, `deployment`,
  `accompaniment`, `voicing`, read off `SurfaceRecipe`). Any other key is refused, naming the genre
  file, the block, the key and the legal set.
- `surface_render.py` — the one dispatch that renders a recipe. It asserts nothing about the span's
  head or its `AriosoPlan` (#0372): **a precondition belongs to the primitive that READS the input.**
  Only `voice_led_cantabile` reads the head, and only it and `cantabile` read the plan; register,
  accompaniment and voicing read neither. A missing input is never defaulted — a default head is a
  fallback — so the refusal names the primitive that needs it.
- `surface_contract.py` — the primitives' construction contracts.

**The families**

- `surface_rhythm.py` — a bar's duration cells.
- `surface_deploy.py` — the lead voice's pitch line.
- `surface_accompany.py` — the lower voices.
- `surface_voicing.py` — the voicing service injected into accompaniment.
- `surface_frame.py` — per-voice ranges and the register frame.

**Specialisations**

- `surface_dance.py` — dance rhythm primitives, the family that makes a new sub-genre cheap.
- `surface_continuo.py`, `surface_companion.py` — continuo realization: the accompany producer
  for the three-voice continuo texture and its single monophonic arpeggiated inner voice.

- `surface_figure.py` — the head-derived right hand (the `scarlatti` genre's keyboard texture,
  scarlatti_genre.md S4 G3): the `figure_cells` rhythm and the `sequence_head` deployment, both read off the
  piece's figure plan (`FigurationSpec.figure_plan`); the line itself is `melody_fill.fill_line`.
- `surface_beat_bass.py` — `beat_bass`, a left hand that MOVES, striking the planned lower-part cell: the gait's
  legal bass-line search with its moving preference (`GaitBassBeat.prefer_motion`).

Continuo is the one sanctioned exception to the standing two-voice rule.

**Live user (2026-10-09):** the `scarlatti` genre declares the first live `surface:` block (operator ruling
2026-10-09: the surface algebra revived for this genre; the dances stay shelved). Every deployment takes
`departure`, the first lead pitch of the cadence stamp that follows the span, from `render_surface`.

## Outputs

The rendered notes of a span, produced from a declared recipe rather than from genre-specific
code.
