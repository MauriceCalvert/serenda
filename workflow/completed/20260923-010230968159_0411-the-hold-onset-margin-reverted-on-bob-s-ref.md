## 2026-09-23 (01:02) — 0411 the hold onset margin reverted on Bob's refusal

The hold onset margin (484ec8f31) is reverted on blind Bob's refusal: weave_dwell.py and its test are
back at 1432a73a2, so the weave is master's again. Kept: tools/probe_hold_sides.py and both sinfonia
miners' population fix. weaver_algorithm.md sec 2.4 keeps the margin as evidence, not imposed, and
records the build, the measurement (129/129, 116/116, 56/56 against our 10/69 and 2/48) and why it
was refused: the search takes the next gate-clean candidate and ranks nothing among them.
