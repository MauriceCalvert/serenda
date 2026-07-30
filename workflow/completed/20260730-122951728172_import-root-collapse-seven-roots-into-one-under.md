## 2026-07-30 (12:29) — Import-root collapse: seven roots into one under src/

Collapsed seven Python import roots into one. `src/` is now THE root; the three flat tool
dirs (`tools/`, `tools/lab/`, `tools/callgraph/`) stay outside it as entry points, which is
the right direction of dependency.

    analysis/          -> src/analysis/        (tests -> tests/analysis/)
    rtsf/              -> src/chromatic/       (tests -> tests/chromatic/)
    publisher/         -> src/publisher/
    gestures/source/   -> src/vendor/barok/    (source.* -> vendor.barok.*)
    gestures/{tools,pipeline,research,vocab,reference}
                       -> src/corpus/          (tests -> tests/corpus/)
    gestures/corpus/*.db -> corpus/            (DATA, deliberately outside the root)

Test roots: 8 -> 4. `pytest.ini` is `pythonpath = src`. `src/__init__.py` deleted, so
`import src.common.domain` cannot resolve and create a second module object beside
`common.domain`.

WHAT THE DISCOVERY PASS CHANGED. Six blind sweeps plus two adversarial critics ran before
anything moved, and three findings redirected the work:

1. gitdate had no --follow, so `git mv` restamped every moved file as post-cutoff and
   silently re-armed M008 across ~1000 files. The pre-commit hook lints --diff-filter=ACM,
   which EXCLUDES renames (tested: R100 and R099 both unlinted), so it would have detonated
   weeks later on an unrelated commit. Fixed first.
2. `git check-ignore` proved src/corpus/corpus/*.db would NOT be ignored -- 969 MB, staged
   by `git add -A`, local commit succeeding, failing only at push. The DBs went to
   <repo>/corpus/ with root-anchored rules instead.
3. M006 needed 5 renames, not 24. The two check_filenames_unique guards hand-rolled a rule
   stricter than the law, ignoring the grandfathering M006 grants, in two duplicated copies.

DEFECTS FOUND AND FIXED EN ROUTE (all pre-existing, all invisible):
  - runtests.cmd ran 2 of 8 test locations; 252 tests never executed by "the full suite".
    Its unchecked pushd meant a missing root printed ALL SUITES PASSED.
  - rtsf/ had 3 collection errors against symbols src/ had deleted, plus a FigurationSpec
    that had gained a required field. Nothing ran it, so nobody knew.
  - vendored db.py subscripted sys.modules['source.datalayer.db'] as a LITERAL STRING,
    twice; the rename would have KeyError'd at the DB layer's entry point.
  - A scripted edit of mine turned "tools" into a literal TAB (Python's \t) on
    build_canonical.cmd's certify line. A control-character scan of all 519 changed files
    found that plus one \b in .gitignore, and nothing else.

FILED, NOT FIXED: #0211 (M006 is unenforced outside src/; master violates it in 3 more
groups), #0212 (five files that block a one-line edit behind an unrelated multi-law repair
-- four of them on L016 prints in a CLI's main() rather than the __main__ guard, which
looks like a gap in check_no_print rather than five separate problems).

The A009 checker carries the weight the directory layout used to: `gestures/` was never on
the engine's sys.path, which is what #0196 decided to keep true, and one shared root
dissolves that by construction. It is now a rule with reject fixtures -- engine importing
vendor.* or corpus.* or analysis.* is refused, and the falsifying pair proves it.
