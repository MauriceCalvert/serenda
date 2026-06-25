---
id: 102
slug: cs-suspension-restore-left-guards-and-invariants-stale
severity: medium
scope: subject_generator/countersubject, tests (cs_byte_identity_guard, sg_generate)
rules: [A005, D012]
blocked_by: []
disposition: open
---

# The #0092 CS-suspension restore left its byte-identity goldens stale and its strong-beat-consonance invariants failing (11 red tests on master)

## Origin

Surfaced 2026-06-25 during the parallel queue drain (Wave 2 integration).
Running `tests/sg_generate_test.py`, `tests/cs_byte_identity_guard_test.py`
and `tests/lab_core_test.py` against clean `master` (after the Wave-1 ff,
7638da3) reported **20 failures**. Nine were a Wave-1 regression (the
`anti_planing_pull` MANUAL.md gap, fixed in the Wave-2 integration commit).
The remaining **11 are pre-existing two-voice CS failures** that this
session's work never touched — they are residue of the earlier #0092
(CS-suspension reification + strong-beat-dissonance price) drain, which
changed the CS solve (ear-approved) but did not update these guards.

The two-voice CS solve (`countersubject.py`) was not modified by any
Wave-1/Wave-2 branch (verified: #0096/#0097 byte-identical, #0065 .note
unchanged, #0100/#0095 episode-only, #0098 consort-register/exposition
only), so these 11 failures predate this session.

## Repro

`python -m pytest tests/sg_generate_test.py tests/cs_byte_identity_guard_test.py`
on master reports:

```
FAILED sg_generate_test.py::check_generate_cs1_consonant
FAILED sg_generate_test.py::check_generate_pair_invertible
FAILED sg_generate_test.py::check_generate_fugue_cs2_consonant
FAILED sg_generate_test.py::check_generate_fugue_cs1_vs_cs2_consonant
FAILED cs_byte_identity_guard_test.py::...[invention_C_7]
FAILED cs_byte_identity_guard_test.py::...[invention_G_42]
FAILED cs_byte_identity_guard_test.py::...[fugue_2_Cm_7]
FAILED cs_byte_identity_guard_test.py::...[full_C_7]
FAILED cs_byte_identity_guard_test.py::...[sinfonia_C_7]
FAILED cs_byte_identity_guard_test.py::...[sinfonia_Em_42]
FAILED cs_byte_identity_guard_test.py::...[sinfonia_G_7]
```

## Two distinct, coupled causes

**(1) The consonance/invertibility invariants are now stale (4 tests).**
`check_generate_cs1_consonant` / `check_generate_pair_invertible` (and the
two fugue analogues) assert that at *every* strong beat the subject–CS
interval is in the consonant/invertible safe set. #0092 deliberately
restored **prepared suspensions** — a suspension *is* a strong-beat
dissonance that resolves. So the approved behaviour now legitimately places
a dissonant interval on a strong beat, which these assertions forbid
outright. The invariant must be reconciled with the suspension exception:
the strong-beat interval must be **consonant OR a correctly-prepared and
resolved suspension** — NOT simply "always consonant." This is a quality
judgment (is the strong-beat dissonance genuinely a prepared, invertible
suspension, or did #0092 admit an unprepared clash the old invariant was
right to forbid?), not a blind assertion-relax — hence a finding, not a
silent test edit.

**(2) The `cs_byte_identity_guard` goldens were never regenerated (7 tests).**
The guard's own message says the CS engraved `.note` changed via "a changed
CP-SAT emission order" and to "regenerate with SERENDA_REGEN_GOLDENS=1 if
the music change is INTENDED and reviewed." #0092's change was ear-approved,
so the four two-voice goldens (invention_C_7, invention_G_42, fugue_2_Cm_7,
full_C_7) want regeneration to record the approved state. The three sinfonia
goldens (sinfonia_C_7, sinfonia_Em_42, sinfonia_G_7) additionally moved under
this session's approved consort work (#0100 cadence interior, #0098 compass
fit), so their regen records BOTH approved changes.

## Why it matters

A red suite hides the next regression: with 11 CS tests already failing,
`runtests.cmd` can no longer distinguish "this change broke the CS" from the
standing noise. A005's byte guard and the invertibility invariant — the two
instruments that make a CS-touching change safe — are both currently
non-functional for the two-voice CS path.

## Resolution path (not done here — filed)

1. Confirm by ear / by inspection that #0092's restored strong-beat
   dissonances are genuinely *prepared, resolved, invertible* suspensions
   (the operator/Bob call), then update the 4 sg_generate invariants to
   "consonant OR prepared-suspension" with a falsifiable fixture that still
   rejects an *unprepared* strong-beat dissonance.
2. Regenerate the 7 cs_byte_identity goldens (SERENDA_REGEN_GOLDENS=1) in the
   same commit, the prescribed action for an intended, reviewed change.
3. Verify the full suite is green afterwards.

## Relation

#0092 (the CS-suspension restore that changed the behaviour these guards
pin), #0100 (this session's consort R015 fix — moves the sinfonia CS goldens
too), #0098 (consort compass fit — moves the sinfonia subject). See
[[serenda-byte-identity-guard]] (two guard instruments) and
[[never-run-test-suite]] (why this debt accumulated unseen).
