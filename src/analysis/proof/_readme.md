# analysis / proof

The **round-trip proof** that a mined grammar is real. Mining that cannot be executed back
into notes, and recovered again from those notes, has proved nothing — this package closes
that loop.

- `roundtrip.py` — the GATE: recover the grammar's schedule, figures and rules from the
  executed notes and return a `Verdict`. Pure and importable, so a test can run it; the
  executor that produces the notes is an entry point (`tools/analysis/grammar_executor.py`)
  and the ledger that prints the result is its CLI (`tools/analysis/roundtrip_cli.py`).
- *Retired 2026-09-15:* the `roundtrip_vm` module, T5a's LAYER-1 ledger forked from the gate above for
  the VM path. Only its own test called it (operator ruling, survey tranche B).
- `corpus_check.py` — the corpus-side proof: that what the harness reads back matches what
  the corpus states.
- *Retired 2026-09-15:* the `opening_cell_pin` module, the pinned prelude reading. Nothing imported it,
  and the prelude_arch port it fed no longer existed (operator ruling).
- `grammar_min.yaml` — the minimal grammar the proof runs on.
- `out.note` — the executed result, kept as the worked example.

## Outputs

A `Verdict` — the recovered elements, each with whether it held and the evidence. The gate
is `tests/analysis/roundtrip_gate_test.py`, which runs executor → recovery → assert; before
it existed the loop was two `__main__` scripts nobody ran, and a loop nobody runs proves as
little as a validator that never fails.
