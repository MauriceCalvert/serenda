## 2026-07-28 (12:25) — M006 back to green: two duplicate basenames, not one (#0197)

Fixed #0197. The finding described one duplicate basename under `src/`; there were two,
and its acceptance test would have failed on the fix it prescribed.

`check_filenames_unique` (tests/sg_rhythm_enum_test.py:333) asserts on the FIRST collision
`os.walk` reaches, so `plan.py` sat hidden behind `model.py`. A whole-tree scan
(`find src -name '*.py' ! -name '__init__.py' -printf '%f\n' | sort | uniq -d`) shows both.
Renaming only `model.py`, as the finding specified, would have left the checker red -- the
exact standing-red condition #0197 exists to clear.

Neither `plan.py` is grandfathered: `src/figuration/fortspinnung/plan.py` 2026-07-03,
`src/grammar/figures/ritornello/plan.py` 2026-07-11. The same asymmetry that chose the
ritornello `model.py` chooses the ritornello `plan.py` -- 3 importers, all inside its own
package, against 12 for the fortspinnung one across composition_model/, figuration/ and tests/.

Two `git mv` renames, giving the package a consistent prefix on both of its generic names:
  src/grammar/figures/ritornello/model.py -> ritornello_model.py
  src/grammar/figures/ritornello/plan.py  -> ritornello_plan.py

Five import sites repointed, not the one the finding listed -- it missed
tests/ritornello_ending_test.py:22, which pulls two module-privates
(_FINAL_CLOSE_TEMPLATE, _truncation_seam). Doc drift fixed in the same commit:
docs/Tier3_Design/analysis_harness.md:609 named the old path.

Verification: 46 passed across `check_filenames_unique` plus all seven ritornello test files;
`compileall -q src tests` clean; lawcheck over the six touched files 0 violations, exit 0 --
and proven falsifiable in the same session (a probe carrying `try:` + `print()` is rejected
L001+L016, exit 1), because a silent pass from that runner proves nothing on its own.
`src/` now holds no duplicate basename at all.

No behaviour change: pure rename plus import repoint.

Filed #0202 alongside: `tools/composition_guide/digests.json` carries 14 references to
`src/grammar/verbs/`, a tree deleted at the 2026-07-22 verb->figure rename, and the staleness
reaches the published composition_guide.html. Pre-existing and not mechanically fixable --
the digest is hand-harvested, not generated -- so it is a re-harvest job, not a rename repoint.
