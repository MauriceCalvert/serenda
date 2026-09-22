## 2026-09-23 (00:45) — 0411 the stated-dominant gate reverted on Bob's refusal

The stated-dominant gate (fc2242168) is reverted on blind Bob's refusal: weave_stated_dominant.py and
its test deleted, weaver_search back to e530b0c7b. Kept: tools/probe_station_dominant.py (the run
definition moved into it), theory.grid_harmony.leading_tone_pc (the speller and the tool read it),
and the probe_notes_moved multiset fix. weaver_algorithm.md sec 2.5b now records the gate as built
and refused, with its re-entry condition (W8 sec 5's register-bounded march copies first); the W8
spec and the campaign status say the same. Confirmed: the reverted tree composes sinfonia C/1002
exactly as master (636 notes, the same five dominant runs, 16+1/2 and 24+1/2 silent).
