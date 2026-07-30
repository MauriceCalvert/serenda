# grammar

The **grammar engine** — one executor driving a genre whose vocabulary, programs and skeletons
live in `data/grammars/`. Currently the ritornello Form (the Bach concerto allegro) is the
genre built on it, but the engine itself is genre-agnostic: figures register into it, and a
program table drives them.

- `registry.py` — the engine-owned figure registry that genres fill.
- `program_loader.py`, `program_types.py`, `program_validate.py` — parse, type and
  load-time-close the program table.
- `program_fit.py` — fit the program: seed-drawn segment lengths.
- `segments.py` — program fit plus home key → the movement's segment lists.
- `render_dispatch.py` — each segment's recipe names a bar program; this dispatches it.
- `bar_interpreter.py` — the bar-program interpreter: YAML → figure calls.
- `skeleton_lang.py` — the harmonic-skeleton composer: skeleton YAML → chord rows.
- `tables.py` — the vocabulary-table loader (the figures' cells).
- `key_resolver.py` — the key derivations of the concerto tour.
- `emit.py` — two-voice emission primitives.
- `replay.py` — the da capo return as a composition-level act, not a copied MIDI block.
- `plan_types.py` — the frozen record vocabulary the engine shares.
- `figures/` — the registered figure implementations.

## Outputs

A rendered movement: segments realised bar-programme by bar-programme into notes, over a
composed harmonic skeleton.
