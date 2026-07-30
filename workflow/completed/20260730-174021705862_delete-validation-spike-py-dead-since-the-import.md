## 2026-07-30 (17:40) — Delete validation/spike.py (dead since the import-root collapse)

Operator ruling 2026-07-30: delete it. The earlier entry in this session recorded it as
deliberately NOT addressed; that is superseded.

`validation/spike.py` imported `from src.entry_renderer import render_entry`. The `src.`
prefix has not resolved since the import-root collapse, and `src/entry_renderer.py` does
not exist either (the code lives under `src/entry/`), so the script had been unrunnable
for some time. It described itself as "NOT production code" -- a vertical-slice spike from
before the implementation existed.

`validation/` is now documents only. Two live references were repointed rather than
silently left dangling (doc drift is a defect): the folder header in
`design_validations.md`, which told you to run all scripts from the serenda root and named
this as the example, and the "How to run" line in its section 1. Both now record that the
script was deleted, why, and that git history still has it. The historical record of what
the spike PROVED is untouched -- only the claim that you can still run it is gone.

With this, the operator's rule holds with no exceptions: no `.py` outside `src/`, `tools/`,
`tests/`, `workflow/` and `docs/` (the last being vendored viterbi reference material).
A010 still reports 0 violations under src/; validate.py clean (206 findings).
