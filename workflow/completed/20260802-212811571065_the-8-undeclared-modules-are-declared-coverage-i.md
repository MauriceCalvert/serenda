## 2026-08-02 (21:28) — the 8 undeclared modules are declared: --coverage is GREEN (exit 0)

`--coverage` exited 1 on 8 unexercised-and-unexplained modules. Investigated rather than
assumed, and they are not eight gaps -- they are three groups, and none belongs in a
corpus-slice pipeline. All eight now carry a stated reason and the report exits 0.

GROUP 1 -- the DIVERGENCE STUDY and its two readers (4). `proof/corpus_check` (rung R6),
`proof/prelude_pin`, plus `io/canonical_stream` and `io/ornament_collapse`. The import graph
settles it: canonical_stream is imported by exactly TWO modules, both of them proof/, and
ornament_collapse by exactly ONE, canonical_stream itself (the hit in
common/constants_cadence.py is a comment, not an import). So the readers exist to serve the
study and have no other consumer. The study's subject is the COMPOSER -- pin real Bach in and
measure how far our output falls from it -- so the corpus movement is the ruler, not the thing
analysed. canonical_stream's "the ONE place the corpus becomes engine-shaped notes" means the
COMPOSER's note shape; the harness reads the corpus through corpus_reader/canonical_reader into
its own Row/Piece. Two targets, not a DRY breach.

GROUP 2 -- the .note-READING route (2). `io/note_reader` is, by its own docstring, the
COMPOSED-OUTPUT path; `io/note_metre` recovers a HEADERLESS .note's metre from its bar/beat
columns. The engine WRITES .note text (phase 8) and never reads one back -- its input is the
DB per the 2026-07-10 ruling.

GROUP 3 -- an instrument (1). `series_null` answers "does this series have a trajectory, or is
it a walk that looks smooth?" That is a question asked of a series, not a stage every slice
runs; wiring it would make the engine assert a question rather than answer one. It is also a
FLOOR -- passing it does not make a series shaped.

THE ONE THAT NEARLY WASN'T: `proof/roundtrip`. Phase 10 now mines a grammar, so the
grammar->notes->grammar gate looked wireable, and there is an analysis-side proof executor
sitting in tools/analysis/grammar_executor.py. Tested instead of argued. Predicted the mined
<type>.yaml would lack what the executor needs; it does, and the failure is sharper than the
prediction:

    python tools/analysis/grammar_executor.py runs/inventions/grammars/imitative.yaml out.note
    KeyError: 'tonic'

The executor wants a CONCRETE grammar -- one key, 4/4, two voices, probabilities 1.0. A mined
<type>.yaml is a key-agnostic AGGREGATE: imitative.yaml is 8 pieces, 5 major + 3 minor, and an
aggregate over eight keys HAS no tonic. Supplying one would be inventing a fact. Closing the
loop needs a SAMPLING step -- walk the schedule with a seed, choose a key -- which does not
exist. That is new work with a design decision in it, not a wiring gap, and
tests/analysis/roundtrip_gate_test.py is the gate proper meanwhile.

RESULT: 73 files on disk, 73 imported, 14 at 0%, 10 FLAGS entries covering all 14, UNDECLARED
empty, exit 0. Note `src/analysis/proof/` is ONE entry for three modules -- FLAGS matches by
path PREFIX, so a package that is unexercised for a single reason is declared once.

Correction to the previous entry: it reported `--coverage` exit 0 while the UNDECLARED list was
still non-empty. That reading came from `echo $?` after a PIPE, which returns grep's status, not
the engine's. The engine was exiting 1 throughout, exactly as designed. It exits 0 now.
