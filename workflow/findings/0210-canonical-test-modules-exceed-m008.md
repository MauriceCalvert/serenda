---
id: 0210
slug: canonical-test-modules-exceed-m008
severity: low
disposition: open
scope: gestures/tests
rules: [M008]
blocked_by: []
---

# Two canonical test modules exceed the M008 module cap

`lawcheck` reports, at their state on `master` @8e9d0d7:

- `gestures/tests/canonical_certify_test.py` — 149 statements (cap 80)
- `gestures/tests/canonical_select_test.py` — 184 statements (cap 80)

## Repro

```
cd workflow/tools/lawcheck
PYTHONPATH=. python lawcheck_run.py ../../../gestures/tests/canonical_certify_test.py \
                                    ../../../gestures/tests/canonical_select_test.py
```

Exit 1, two `[M008]` violations. Both files postdate 2026-06-29, so M008's
not-retroactive gate does not exempt them.

## Why it is filed rather than fixed

Found while excising the voice surface (SPEC S4a). That change *touched* both files —
which under lawcheck's own rule ("any file you touch must comply") obliges compliance —
but it only ever **removed** statements from them: `canonical_certify_test.py` went
149 → 137 with the invariant-8 and `voices`-agreement fixtures deleted, and
`canonical_select_test.py` stayed at 184. Bringing either under 80 means splitting a
test module along a seam the excision has no opinion about, which is a different change
wearing this one's commit message.

The one violation the excision *did* cause was fixed in place: the new absence gate
pushed `canonical_rulings_test.py` from under the cap to 93, so it moved to its own
module, `canonical_excision_test.py` (its own ruling, which is what M008 was pointing
at). Both files are clean.

## Acceptance

Each file split along a real seam — not a mechanical cut at statement 80 — so
`lawcheck_run.py` exits 0 on both, with the full canonical battery still green
(`PYTHONPATH=.:tests python -m pytest tests/ -q` from `gestures/`). The certify battery
is one fixture per S10 invariant plus the accept report; the selection battery is the
rule engine plus the D5 reason roster. Those are candidate seams, not a prescription.
