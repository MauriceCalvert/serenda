---
id: 0147
slug: note-writer-duration-precision
severity: low
disposition: open
scope: output
rules: [L006]
blocked_by: []
---

# .note writer formats durations %.4f -- cannot represent 1/32

Repro: `src/output/subject_writer_midi.py write_note` formats offsets and
durations with `%.4f`; 1/32 whole note = 0.03125 would be written "0.0312"
(and 1/64-level humanisation offsets likewise truncate).

Found during the bwv1054 plagiarism-gate build (2026-07-08): the gate parses
generated `.note` files with exact `Fraction(decimal_string)`, so a truncated
duration would silently degrade ratio matching. Harmless today -- the
composition grid's VALID_DURATIONS has nothing finer than 1/16 (the fantasia
1/16-grid ruling keeps it that way) -- but the writer should not be the
component that silently forbids a finer grid. Fix at source when touched:
emit exact fractions or enough decimals for the finest VALID_DURATION.
