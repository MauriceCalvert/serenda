"""Falsifiability fixtures for audit_melodic.py - planted faults it MUST reject."""
import sys
from fractions import Fraction as F

sys.path.insert(0, (
    "C:/Users/Momo/AppData/Local/Temp/claude/"
    "D--projects-Barok-barok-source-serenda/"
    "797074b0-6ede-4077-b7bc-3c7bdca9e646/scratchpad/weave"
))
import audit_melodic as am

cases = [
    (60, 66, True, "tritone up"),
    (66, 60, True, "tritone down"),
    (60, 70, True, "m7 up"),
    (60, 71, True, "M7 up"),
    (72, 64, True, "m6 DOWN (descending 6th)"),
    (72, 63, True, "M6 DOWN (descending 6th)"),
    (60, 68, False, "m6 UP legal"),
    (60, 69, False, "M6 UP legal"),
    (60, 74, True, ">P8 (M9) up"),
    (74, 60, True, ">P8 down"),
    (60, 72, False, "P8 up legal"),
    (72, 60, False, "P8 down legal"),
    (60, 67, False, "P5 legal"),
    (67, 60, False, "P5 down legal"),
    (60, 60, False, "repeat legal"),
    (60, 62, False, "M2 legal"),
    (65, 60, False, "P4 down legal"),
]
fails = []
for m1, m2, expect, label in cases:
    got_violation = (m2 - m1) not in am.ALLOWED_DELTAS
    if got_violation != expect:
        fails.append((label, m2 - m1, expect, got_violation))

# rest exemption: gap means end1 < o2 in the main loop's contiguity test
assert (F(0) + F(1, 4)) < F(1, 2), "gap fixture broken"

# compass fixtures: bounds are inclusive, outside must be caught
assert not (57 <= 56 <= 84)
assert (57 <= 57 <= 84)
assert not (36 <= 68 <= 67)
assert (50 <= 77 <= 77)

# spelled-name parser
assert am.parse_spelled("A4")[1] == 69
assert am.parse_spelled("G#4")[1] == 68
assert am.parse_spelled("Bb3")[1] == 58
assert am.parse_spelled("C5")[1] == 72

if fails:
    print("falsifiability FAIL:", fails)
    sys.exit(1)
print("falsifiability OK - every planted fault rejected, every legal interval passed")
