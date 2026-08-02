## 2026-08-02 (22:08) — one data home: data/mined/<slice>/ in and out; src/analysis/runs/ is GONE

Operator ruling 2026-08-02: *"all data input and output by the analysis pipeline must live
together in data/mined/[slice]. \analysis may not contain any data that changes at each
mining run."*

`src/analysis/runs/` is DELETED, not relocated. The engine's default output directory is now
`data/mined/<slice>/` and everything lands there: the agent-step digests (piece/, form/,
tier2/, features.json, payload/, args.json, run.json) beside the mined artefacts
(detected_raw.json, decorated/, gesture_grammar.yaml, grammar.json, grammars/,
figure_recipes.yaml + evidence) and provenance.json dating the set.

THE SIMPLIFICATION THIS BOUGHT. Yesterday's split had TWO directories and, to keep tests from
depositing junk in the repo, a `mined_root` override on the Context dataclass. Both are gone:
one directory needs one path, so a test redirects `out_dir` like any other caller and the
override has nothing left to do. A ruling that removes a mechanism is worth more than one that
adds a directory.

FOUR CALLERS COMPUTED THIS PATH APART. `analysis_engine`, `analyse.py`, `detect_eval.py` and
`mine_figure_recipes.py` -- and three of them wrote `Path(analysis.__file__).parent / "runs"`,
i.e. per-run data INSIDE the installed package, which is precisely what the ruling forbids and
would have survived a sweep that only looked at the engine. Now one function,
`analysis.io.paths.mined_dir`.

WHY ITS OWN MODULE. It went into `selection.py` first, beside `default_corpus`. Lawcheck then
failed M008: 94 statements against a cap of 80. Measured against HEAD, that module was ALREADY
at 90 before this session touched it -- a pre-existing breach, not one I introduced -- but
"already broken" is not a licence to push it further. `src/analysis/io/paths.py` is a new
20-statement module and selection.py is back byte-identical to HEAD. The pre-existing 90 is
reported here rather than filed, per the operator's instruction to stop filing findings; fixing
it means splitting selection.py, which is real work and not this change.

DOC SWEEP, and one lesson in it. A scripted path substitution across six files produced the
sentence "the corpus DBs stay gitignored; `data/mined/` is gitignored" -- the exact OPPOSITE of
the ruling, manufactured by a blind replace of a path inside a claim about that path. Every
substituted site was re-read and the three that changed meaning were rewritten by hand. Also
updated: SKILL.md, analysis_harness.md 15a, src/analysis/io/_readme.md (readme_drift_test
requires a bullet per module), src/analysis/docs/README.md, discovery_io, the two mining CLIs,
run_cli, and .gitignore -- where the deleted rule is replaced by a comment saying the directory
must not come back, because an ignore rule for it would be the first step to losing the data
again.

DEDUPLICATION. `docs/Tier3_Design/inventions_analysis/` no longer carries args.json or
corpus_stamp.json: the slice's data directory holds the payload and provenance.json, and a
second copy is a second source of truth able to drift from the first (L017). The dossier folder
is now prose + structured return only. 15a rewritten to say so, and to say that WHERE the date
lives changed while the requirement to have one did not.

VERIFIED: analyse.cmd green through 11 phases into one directory; --coverage exit 0, 10 FLAGS
entries, UNDECLARED empty; 286 passed in tests/analysis/; lawcheck clean on everything except
the pre-existing selection.py breach.

A NOTE FOR THE NEXT RUN: phase 7 OOM'd OpenBLAS on the first attempt. The BLAS cap in
workflow/runbook.md is not compose-only -- the gesture leg needs it too. Export
OPENBLAS_NUM_THREADS=1 (and friends) before an analyse run.
