---
id: 0266
slug: validate-py-is-lawcheck-red-so-the-link-checker-cannot-be-wired
severity: medium
disposition: implemented
scope: workflow/tools/validate.py, workflow/tools/finding_links.py
rules: [L001, L016, E007]
blocked_by: []
---

# `validate.py` is lawcheck-red on two pre-existing violations, so the finding-link checker cannot be wired into it

## Repro

Add any line to `workflow/tools/validate.py` and commit. The pre-commit lawcheck
rejects the commit on violations that were already in the file:

```
workflow/tools/validate.py:16: [L001] try/except forbidden (L001); assert preconditions, fix at source
workflow/tools/validate.py:61: [L016] print() in library code (L016); use logging
workflow/tools/validate.py:63: [L016] print() in library code (L016); use logging
workflow/tools/validate.py:65: [L016] print() in library code (L016); use logging
```

Both constructs are present on `master` and predate this finding — lawcheck only
inspects changed files, so the file has been quietly red for as long as nobody
edited it. This is the same class as
[#0250](0250-domain-plan-breaches-m008-and-lawcheck-is-red-on-master.md).

## Why it matters now

`workflow/tools/finding_links.py` (added 2026-08-02) checks that every markdown
link to a finding file resolves. It exists because `cleanup.py` archives closed
findings and thereby kills any doc linking to the live path — two links
(`workflow/baselines/README.md` → #0023, #0026) stayed dead across two sweeps
because `FindingStore` reads both directories and so nothing else notices.

Its natural home is `validate.py`, which pre-commit already runs. **It could not
be wired there**: the one-line import plus one-line call trips the four
violations above, and rewriting `validate.py` to clear them is a follow-on
change to working code that this sweep did not set out to make. The checker
therefore ships standalone and must be run by hand after `cleanup.py`, which is
exactly the kind of "remember to run it" guard that failed twice already.

## The two violations are not the same kind of problem

**L016 (three `print` calls) is mechanical.** The sibling `cleanup.py` already
uses `sys.stdout.write` with the comment `(L016: not print)`, so the precedent
and the shape of the fix both exist in the same directory.

**L001 (the `try`/`except graphlib.CycleError`) is a real question, and it is
the operator's, not the implementer's.** The block is:

```python
try:
    graphlib.TopologicalSorter(graph).prepare()
except graphlib.CycleError as exc:
    return [f"dependency cycle: {exc.args[1]}"]
```

Raising is `graphlib`'s only cycle signal, so catching it is how the library is
meant to be used. CLAUDE.md permits `try` when "absolutely necessary"; lawcheck's
L001 admits no exception. Either

1. **lawcheck is too strict here** and L001 needs a sanctioned narrow opt-out
   (there is precedent: the `# lawcheck: vendored` marker), or
2. **the code should not use `graphlib`** — peel nodes whose blockers are all
   resolved, and whatever cannot be peeled is on a cycle or feeds one. No
   exception, ~8 lines, but it replaces working, exercised code and reports a
   slightly broader set (cycle members *plus* their feeders).

Option 2 also needs a reject fixture per E007: `_cycle_errors` currently has no
test that constructs an actual cycle, so a rewrite would be unverified against
the one case it exists for.

## Acceptance

- `validate.py` passes lawcheck.
- `broken_finding_links()` is called from `validate.py:main`, so a dead link
  fails pre-commit.
- `_cycle_errors` ships a fixture containing a real cycle that it must reject
  (E007) — whichever option is chosen, since option 1 leaves it untested too.
- `workflow/README.md` and `cleanup.py`'s docstring drop the "run it by hand"
  instruction in the same commit.

## Resolution

Closed 2026-08-02. The finding named the L001 half as the operator's question,
and the operator answered it by ruling on the law rather than on this file.

**L001 relaxed to "try blocks are forbidden unless justified"** (laws.md, plus
the CLAUDE.md line that carried the older "absolutely necessary" wording). This
is option 1 of the two the finding weighed. `check_no_try.py` now rejects an
UNJUSTIFIED block and accepts one carrying `# lawcheck: L001 <reason>` as a
trailing comment on its own `try:` line; a bare marker with no reason is still
rejected, because a silent bypass is the one thing the relaxation must not
become. Per E007 the truth of a justification is a named review-gate — no
checker can judge it.

The relaxation is purely permissive: a tree sweep counts the same 26 unjustified
blocks before and after, since none carried markers. Nothing went newly red.

**`validate.py` is now lawcheck-clean** (0 violations):

* the `graphlib` block carries its justification — `graphlib` reports a cycle
  only by raising `CycleError`, so catching it is how the library is designed to
  be read;
* the three `print` calls became `sys.stdout.write`, following the
  `(L016: not print)` precedent already in `cleanup.py` three files away.

**`broken_finding_links()` is wired into `validate.py:main`**, which pre-commit
runs, so a dead finding link now fails the commit that would introduce it. The
"run it by hand after cleanup.py" instructions in `cleanup.py`'s docstring and
`workflow/README.md` are gone in the same commit.

**The E007 gap this finding flagged is closed too.** `_cycle_errors` guarded the
queue with no test that ever built a cycle. `tests/validate_findings_test.py`
adds five fixtures: a two-finding ring, a three-finding ring, a self-blocking
finding, the no-op direction (an acyclic chain must pass, so a check that
rejects every graph cannot), and a blocker outside the set — which belongs to
referential integrity, not the cycle check, and must not crash here.

Option 2 (hand-rolled peel, dropping `graphlib`) was NOT taken. It was only ever
attractive while L001 admitted no exception; with the law relaxed it would
replace working, exercised code with a broader report — cycle members plus their
feeders — for no gain.

Tests: 67 passed (lawcheck 58 incl. 3 new L001 fixtures, finding-links 4,
validate cycles 5).
