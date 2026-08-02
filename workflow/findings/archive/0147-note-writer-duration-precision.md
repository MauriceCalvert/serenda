---
id: 0147
slug: note-writer-duration-precision
severity: low
disposition: implemented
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

## Resolution

**Root cause spanned three writers, not one.** The `%.4f` row format was
duplicated verbatim in `src/subject_generator/subject_writer_midi.py`
`write_note` (the finding's cited site, feeding the subject-writer CLI demo),
`src/exordium/exordium_buildmid.py` `_write_note` (the PRODUCTION `compose`
writer, reached via `NOTE_WRITER` in `driver_outputs.py`, and the one that
actually feeds the plagiarism gate), and `src/common/testing/fakes.py`
`BufferNoteWriter` (the independent oracle the contract test asserts equal to
the real writer). Fixing only the cited site would have left the production
path truncating, so all three were fixed at a single source.

**Parser-contract reasoning -> decimal, not raw fractions.** Consumers split
into two camps: `Fraction(text)`-based (`src/checker/note_stream_reader.py`,
the plagiarism gate) which would accept either `"0.03125"` or `"1/32"`, and
`float(text)`-based (`tools/lab/lab_core.py` `parse_note_file`, and the
contract test's sort check) which would raise on a `"1/32"` string. A raw
Fraction string is therefore INCOMPATIBLE with real consumers; a lossless
DECIMAL satisfies both. Because every engraving-grid value is dyadic
(`SLOTS_PER_WHOLE_NOTE` = 16, so n / 2**k), it has a finite exact decimal
(n * 5**k) / 10**k. A new shared primitive `common.note_event.note_decimal`
builds that decimal by integer arithmetic (never `float`, which truncates and
can flip to scientific notation), asserting the value is dyadic and refusing a
non-dyadic one rather than truncating (L021). It lives beside `midi_name` in
`common/note_event.py`, the existing home of the `.note` output primitives; the
three writers all call it, so the format has one source of truth (DRY) and the
production path is fixed. The `BufferNoteWriter` oracle already shared
`midi_name`, so sharing `note_decimal` follows the same pattern -- it still
reimplements the row assembly / sort / header independently, so the contract
test keeps its teeth.

**Falsifiable check** (`tests/note_writer_contract_test.py`):
`check_thirtysecond_duration_survives_write_then_gate_read` is the POSITIVE
end-to-end round-trip (real writer -> `read_voices`, the gate reader) proving a
1/32 onset AND duration survive exactly;
`check_old_percent_4f_truncation_is_rejected` is the NEGATIVE fixture proving
the old `%.4f` wrote `'0.0312'` which parses back to a DIFFERENT fraction (so
the round-trip genuinely rejects the broken behaviour) while `note_decimal`
recovers 1/32 exactly. `check_note_decimal_roundtrips_the_dyadic_grid` covers
the whole VALID_DURATIONS grid plus 1/32, 1/64 and compound onsets, and
`check_note_decimal_rejects_non_dyadic` proves the new assertion rejects a
triplet (1/3). Command: `python -m pytest tests/note_writer_contract_test.py -q`
-- 10 passed.
