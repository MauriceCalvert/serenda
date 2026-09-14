## 2026-09-14 (22:30) — Two red gates fixed: the dead solo test and the stale py-modules declaration

Both surfaced by the project-wide uncompleted-work sweep and verified by hand before fixing.
Neither is in any targeted test set anyone runs at a gate, which is why both rotted unseen.

1. tests/subject_source_solo_test.py could not be COLLECTED.
   `ImportError: cannot import name _meets_intricacy from subject_source_dcp`.
   Root cause: 55af8e76 (the canon-breathing landing, 2026-09-05) split subject_source_dcp.py
   and moved `_meets_intricacy` to subject_source_dcp_select.py:38; the test's import line was
   not repointed. Nine days dead. Fix: split the import -- `DcpSubjectSource` still lives in
   subject_source_dcp.py:91, `_meets_intricacy` now comes from subject_source_dcp_select.
   Checked tree-wide first: this was the ONLY stale reference to the moved symbol.
   All 7 checks pass on the repointed import -- nothing had rotted behind it, so the solo
   route itself was sound the whole time; only its falsifiers were unreachable.

2. tests/packaging_test.py::check_py_modules_lists_every_loose_src_module was FAILING.
   pyproject.toml py-modules listed two deleted modules -- `driver_cadence_reseat` (deleted
   c87fa7b3, the max_leap excision) and `fortspinnung_compose` (54ef4c38) -- and omitted four
   live ones: subject_source_admits, subject_source_dcp, subject_source_dcp_select,
   subject_source_register_admits. Red since at least 2026-08-30. The omission is invisible
   under the editable install (all of src/ is on the path regardless) and only bites a real
   non-editable build, which would have shipped without the DCP subject route the canon engine
   imports. Fix: regenerate the list from the tree, 20 modules, alphabetical. The enumeration
   stays explicit by design -- pyproject.toml's own header explains setuptools' finder cannot
   discover loose top-level modules, and packaging_test.py is the guard.

Gate: 30 targeted tests green (packaging, solo, dcp, port), lawcheck exit 0, validate.py OK
(356 findings). No compose run -- a test import and a packaging declaration, zero engine
behaviour change.

OUTSTANDING, not fixed here (process, not code): nothing runs packaging_test.py at any gate,
and the house rule is targeted tests only. The guard exists precisely because the list drifts
silently, so it will drift again. Raising it for an operator decision rather than wiring a
hook unasked.
