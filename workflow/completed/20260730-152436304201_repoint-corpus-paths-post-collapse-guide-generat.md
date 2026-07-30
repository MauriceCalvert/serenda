## 2026-07-30 (15:24) — Repoint corpus paths post-collapse; guide-generator divergence found

Operator ruled the gestures/corpus -> <repo>/corpus move permanent and asked for the
three references I had flagged to be repointed. Swept the whole tree rather than take
the three on trust -- two of them were already done by the import-root collapse.

ALREADY REPOINTED BY THE COLLAPSE (@c42e7ed), no action needed
- worksets.default_corpus() already returns <repo>/corpus.
- The analysis conftest already resolves <repo>/corpus -- and is now BETTER than what
  I would have written: it distinguishes a missing DB (skip, the worktree case) from a
  missing corpus DIRECTORY (hard error, the relocation case), with a docstring naming
  the exact failure I hit earlier in this session, where a relocation reads as green
  because every DB-backed test skips.
- CLAUDE.md already says the DBs live in corpus/.

ACTUALLY STALE, NOW FIXED
- docs/Tier6_Reference/bwv855_analysis.md provenance line (mine).
- docs/Tier5_Guides/composition_guide.html default_corpus() row.
- analysis_harness.md S14: four paths the collapse moved out from under
  (analysis/ -> src/analysis/, analysis/tests/ -> tests/analysis/), plus a note that
  the IMPORT name is unchanged because pythonpath = src.

After the sweep: zero `gestures/corpus` references anywhere outside workflow/ history,
which is a historical record and was deliberately left alone.

STOPPED ON A SURPRISE -- #0213 FILED
The guide is GENERATED (tools/composition_guide/build.py from digests.json + frag/).
Its source already had the corpus fix, so I regenerated rather than hand-edit. The
rebuild produced 104 insertions / 104 deletions and every sampled line was a
REGRESSION: digests.json still says grammar/verbs/ritornello (the tree has
src/grammar/figures/, no verbs/), build_sections/PlanSections (the code has
build_spans at composition_model/base.py:213), ambitus for compass, forces for
instrumentation. digests.json never received the verb->figure rename; the committed
HTML did. So the two have drifted in OPPOSITE directions and neither is authoritative.
Reverted the rebuild -- trading one correct line for ~100 wrong ones is a net loss --
hand-edited the single stale line instead, and filed #0213 with the repro, the
four-way table and a suggested guard (assert every repo-relative path in digests.json
exists on disk; that alone would have caught grammar/verbs/ritornello/model.py).
The hand-edit deepens the divergence by one and the finding says so.

FIXED IN PASSING -- broken CLI invocation in all four analysis modules
Post-collapse `python -m analysis.X` fails: only pytest.ini's pythonpath puts src on
the path. Every analysis CLI docstring still documented the bare form -- form_digest,
features, run and my piece_digest. Three were pre-existing collapse fallout, not mine.
Fixed all four rather than leave three broken while fixing my own, since each is one
line and doc drift is a defect here. Documented form is now
`PYTHONPATH=src python -m ...`, with the reason stated, plus a note that a worktree
needs --corpus or SERENDA_CORPUS because the DBs are main-checkout only.

VERIFIED
172 tests_analysis pass; lawcheck clean; validate.py OK (206 findings); the digest runs
from the documented command line and reproduces the BWV 855 numbers.
