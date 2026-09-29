## 2026-09-29 (20:54) — M011 lint: an instrument's file name in engine code is refused too

**Verdict:** the M011 lint now also refuses an instrument's FILE name in engine code (`"<stem>.yaml"`, alone or ending a path in either separator), as the operator ruled on 2026-09-29. No engine module trips it (0 hits over 1348 `src/` modules).

Why: the exordium's `"harpsichord.yaml"` read passed the old equality test, so the lint could not see an instrument named through its file. K10 removed that read; the widened rule keeps it from coming back.

Changed: `workflow/tools/lawcheck/check_m011.py` (one predicate, `_names_an_instrument`: a stem, a keyboard actuator name, or `<stem>.yaml`; a stem only contained in a longer name, or a non-instrument yaml, passes); `lawcheck_test.py` gains the must-reject (three spellings) and must-pass cases (`q1_sets.yaml`, `harpsichord_rh`, `organ.yml`); `laws.md` M011's enforcement sentence and `data/lawcheck/_readme.md` reworded to match (his ruling covers the rewording); `nvoice_parts.md` S10.6 item 128 records the ruling.

Gate: 145 lawcheck tests pass; lawcheck clean; validate OK. No compose: a lint change moves no note.
