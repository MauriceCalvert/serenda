## 2026-07-18 (23:40) — Finding 0147: note-writer duration precision

Fixed finding 0147: the .note writer's %.4f offset/duration format truncated
1/32 = 0.03125 to '0.0312', silently degrading the plagiarism gate's exact
Fraction ratio matching. Root cause spanned three duplicated writers:
subject_writer_midi.write_note (CLI demo), exordium_buildmid._write_note (the
PRODUCTION compose writer that feeds the gate), and fakes.BufferNoteWriter
(the contract-test oracle).

Fix: one shared lossless primitive common.note_event.note_decimal, emitting
the EXACT decimal of a dyadic Fraction (n/2**k == n*5**k/10**k) by integer
arithmetic, asserting dyadic and refusing non-dyadic rather than truncating.
Decimal (not raw Fraction string) is required because consumers split into
Fraction(text) (note_stream_reader, the gate) and float(text) (lab_core,
contract sort) camps; a "1/32" string breaks the float camp. All three writers
now call note_decimal, so one source of truth and the production path is fixed.

Tests (tests/note_writer_contract_test.py): POSITIVE end-to-end round-trip of a
1/32 onset+duration through the real writer and the gate reader read_voices;
NEGATIVE fixture proving the old %.4f produces a different fraction; grid
round-trip over VALID_DURATIONS + 1/32/1/64; and a non-dyadic rejection.
Targeted run only: python -m pytest tests/note_writer_contract_test.py -q -> 10 passed.
