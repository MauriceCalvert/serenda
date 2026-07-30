# grammar / figures

The **figure implementations** registered into the grammar engine. The engine owns the
registry; a genre fills it from here, which is what keeps the executor genre-agnostic.

- `ritornello/` — the figures of the ritornello Form (the Bach concerto allegro).

Adding a genre to the engine means a new sub-package here plus its data under
`data/grammars/`, not a change to the engine.

## Outputs

None directly — the sub-packages supply the figure callables the bar interpreter invokes.
