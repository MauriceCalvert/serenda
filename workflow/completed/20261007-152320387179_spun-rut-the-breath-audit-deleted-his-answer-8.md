## 2026-10-07 (15:23) — spun-rut: the breath audit deleted (his answer 8)

His answer 8 (survey_2026-10-07_constraints S5): the post-hoc breath audit deleted -- `phrase_breath_assert.py`,
`phrase_breath_assert_seat.py`, `phrase_breath_parts.py`, their tests and `breath_door_fixture.py` (6 files, 1,020
lines). About 20 asserts restated the source filters after fill 2; the gesture is built at source, and whether a
planned breath is heard is `checker/breath_report`'s MISSED line. No rule was folded: each one is already a source
filter (`spun_breath*`, `phrase_breath_seat`, `phrase_breath_held`) or the report's.

Docs: laws.md D017, vocabulary.md, breath_and_attention.md, figure_memory.md, nvoice_parts.md, planner _readme.
Measured: N2+DA+S composed before/after, every `.note` byte-identical (the audit only refused).
