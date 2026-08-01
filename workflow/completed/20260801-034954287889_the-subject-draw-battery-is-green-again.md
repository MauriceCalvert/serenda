## 2026-08-01 (03:49) — The subject-draw battery is green again

#0230 closed the same day it was filed. The four calls now pass seats and what: 4 passed,
was 4 failed.

Each check got the predicate its own name implies rather than one blanket lambda. The
exhaustion check earned its keep on the way past -- it asserts the failure message NAMES the
requirement, so a placeholder 'what' made it fail with 'Expected regex: both seat'. That is
the check working: 'what' is not decoration, it is the sentence that tells whoever hits the
re-draw budget what was being asked for.

Two other callers exist, not one as I first wrote, and BOTH already pass the new arguments
(fortspinnung.py:138 and prelude_derivation.py:191). That is the shape of the defect:
production followed the signature change, its test did not, and nothing ran the test to
notice -- it fails in 1.6s.
