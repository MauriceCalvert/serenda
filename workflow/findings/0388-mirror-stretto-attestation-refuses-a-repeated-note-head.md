---
id: 388
slug: mirror-stretto-attestation-refuses-a-repeated-note-head
severity: medium
disposition: implemented
scope: checker.device_attest_recover
rules: [E007]
blocked_by: []
---

## Problem

The duetto publish attestation falsely refuses a real mirror stretto when the subject's head repeats
its opening pitch. `checker.device_attest_recover.recover_delayed_imitation` decides whether the
follower is the leader inverted by comparing only the FIRST melodic move of each line (`_first_step`).
A head that opens on a repeated note has a first move of 0 in both lines, so there is no direction to
compare. Every mirror-stretto entry then refuses with "a voice has no melodic move to test the
inversion against", and an E010-clean duetto cannot be published.

## Repro

On master `5bf772b7`, duetto in C or G at seed 1001 draws `prize_C_16_17`, whose pitch levels are
0, 0, 2, 2, 2, -2, 0. Composed the way `publish_piece` composes it, the attestation refuses at all
four mirror-stretto entries: bars 30, 33, 36 and 39. It refused 2 of the 8 composing duetto seeds
measured for #0370 (C and G, seeds 1000-1004), with or without #0370's change.

```
.venv\Scripts\python.exe tools\compose.py --genre duetto --home-key C --seed 1001 --publish
```

## Fix sketch

- Test the first NON-ZERO move of both lines, or the sign sequence of the whole head, never a move of 0.
- Must-reject fixture: a follower moving in the SAME direction as a repeated-note head.
- Hold fixture: a true mirror of a repeated-note head.
- Measure first how many committed grails open on a repeated pitch, so the reach of the false refusal is
  known.

## Why its own session

This is the recovery semantics of the attestation, independent of #0370's owed-device fix (which only
changes which devices are owed). Surfaced by #0370's 2026-09-15 measurement.

## Resolution

2026-09-16. `recover_delayed_imitation` compares each line's first move that CHANGES pitch
(`_first_move`), not its first move. A melodic inversion maps a repeat to a repeat and a move to its mirror,
so that change sits at the same note in the leader and in its mirror, and a head that repeats its opening
pitch shows its direction there. A line that never changes pitch still refuses, with the same reason.

- **Reach, measured first:** 8 of the 70 prizes in `data/counterpoint/subjects/4-4_1bar_bar_2v` (the duetto's
  grail frame) open on a repeated pitch, as do 80 of its 500 listed rows. No other committed frame has one.
- **Fixtures** (`tests/duetto_devices_test.py`): HOLD, a mirror of a repeated-note head, repeating and then
  falling where the leader rises. MUST-REJECT, a follower of the same head that repeats and then RISES with
  the leader. The existing refuse/hold pair for a moving head is unchanged. Targeted file: 29 passed.
- **Confirmed** with the repro, `compose.py --genre duetto --home-key C --seed 1001 --publish`. The piece
  passed E010 and the device attestation and reached the render: the four mirror-stretto refusals are gone.
  The render itself then failed on an unrelated limit. Harpsichord channel 1 needs two temperament bends at
  once on one pitch wheel (`publisher.temperament.temper_track`; per-note channels,
  `performance_render_model.md` S9.3). That is #0382's tempered-render refusal, not this finding's, and no
  bundle was written.
