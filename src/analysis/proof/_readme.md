# analysis / proof

The **round-trip proof** that a mined grammar is real. Mining that cannot be executed back
into notes, and recovered again from those notes, has proved nothing — this package closes
that loop.

- `grammar_executor.py` — run a `grammar.yaml` into notes.
- `roundtrip.py` — executor(grammar) → notes → RECOVER the grammar, then compare.
- `grammar_min.yaml` — the minimal grammar the proof runs on.
- `out.note` — the executed result, kept as the worked example.

## Outputs

`out.note` (the executed grammar as notes) and the recovered grammar, with the comparison
against the input grammar as the actual verdict.
