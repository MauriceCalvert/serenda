## 2026-08-06 (13:59) — M008 steps back from test code, and the axis_draw split comes out

Operator ruling 2026-08-06: **M008 does not apply to test code.** The cap was reaching
`tests/` and should never have been.

The reason is what the cap is FOR. Size forces cohesion in code that must be read and
changed as a whole; a test module is a flat list of independent fixtures, so cutting it at
a statement count moves fixtures away from the thing they test and buys nothing. Only
M008 steps back -- every other law still governs test code.

`check_m008.check` gains an `_is_test` gate before the `gitdate` gate, with TWO clauses
because the tree keeps tests in two places: first path segment `tests` (via
`pathroot.first_segment`, so this law and A010/L016 agree on where boundaries are, A007),
OR a filename ending `_test.py`. Either clause alone leaves half the tree capped -- the
first misses `workflow/tools/lawcheck/lawcheck_test.py`, the second misses
`tests/annotation_fixtures.py`.

`check_m008_exempts_test_code` asserts the SAME oversized source three ways: clean at
`tests/fixtures.py`, clean at `workflow/tools/lawcheck/big_test.py`, and still ["M008"] at
`src/big.py`, with SERENDA_LAWCHECK_NEW=".py" forcing all three post-cutoff so the two
clean results are the exemption and not grandfathering. Drop the gate and the first two
report; drop the cap and the third stops. Verified: 405 test modules forced post-cutoff,
M008 flags 0.

Consequence for step 4: `tests/axis_draw_test.py` was split three ways plus a fixtures
module because 29 fixtures came to 143 statements against the cap. That split is COLLAPSED
back to the one file S14.3 names, fixtures inlined -- the seams were sound but the only
thing holding them up is gone, and a structure with no remaining reason is drift. The one
file now measures 154 statements and M008 reports 0 on it, while the identical bytes at
`src/big.py` still report 1.

#0279 is unaffected and arguably cleaner: its evidence is `r1_rules.py` at 98 statements,
a governed NON-test module, and the fail-open still hides exactly that. The one arguable
counter-example -- "maybe the cap should not have applied there anyway" -- is removed from
the test half and left standing in the code half.

Gate: 29 passed in the collapsed file; lawcheck suite 105 passed, 1 failed (the
pre-existing M006 `roundtrip.py` collision, red on master); `lawcheck --new-only` exit 0;
`validate.py` OK at 272.
