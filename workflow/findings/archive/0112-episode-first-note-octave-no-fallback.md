---
id: 112
slug: episode-first-note-octave-no-fallback
severity: medium
scope: episode/episode_planner
rules: [L025]
blocked_by: []
disposition: implemented
---

# The first episode note crashes when its register is too narrow for its degree

## Origin (lab ensemble selector, 2-voice recorder duo, 2026-06-27)

Composing an invention bound to a two-voice consort with tight compasses
(`baroque_recorder_duo`: recorder_alto `[65,88]` + recorder_bass `[53,76]`)
aborts in episode planning:

```
AssertionError: No octave places degree 5 within register (68, 78)
  episode_planner._assign_octaves (i == 0 branch)
```

`_compute_register` budgets each voice against its instrument's *planning* band
and clamps to the compass; with a narrow consort the lead register came out
`(68, 78)` = G#4..F#5, only ten semitones. A sub-octave register need not
contain every diatonic pitch class — `(68, 78)` omits **G** (pc 7) — and degree
5 in C major **is** G. The first note (`i == 0`) scans octaves for one strictly
inside `[reg_lo, reg_hi]`, finds none, and asserts. Every *subsequent* note
(`i > 0`) already had a `reg±12` extended-search fallback; only the first note
could not recover. `_MIN_REGISTER_WIDTH` is just 7, so a register far narrower
than an octave is reachable by design — keyboard registers are wide enough that
the strict scan always succeeds, which is why this stayed latent until a tight
consort exposed it. `opening_degree` is not involved: every genre opens on
degree 1, and the failing degree (5) is the *episode skeleton's* first degree.

## Repro

`compose({"genre": "invention", "affect": "Freude", "seed": 42,
"ensemble": "baroque_recorder_duo"})` — C major, lead register `(68, 78)`,
skeleton first degree 5 = G — aborts as above.

## Resolution

Gave the first note (`i == 0`) the same extended search the later notes have:
when no octave lands strictly inside the register, widen to `reg±12` and take
the octave nearest the register centre (within one octave of the band every
pitch class appears). The hard compass stays the checker's concern, exactly as
on the `i > 0` path. For C major / `(68, 78)` the first note now lands on G4
(67), a step below the floor, instead of crashing.

**Where it lives.** `src/episode/episode_planner.py`, `_assign_octaves`.

**Byte-identity (by construction).** The new branch is guarded by
`if best_oct < 0:` — it runs *only* when the strict scan already failed, i.e.
the path that previously asserted and crashed. Any piece that currently composes
took the strict branch (`best_oct >= 0`), so its octaves are unchanged. The
engraved corpus is therefore byte-identical; no successful `.note` relied on the
crashing path. (Full `.note` guard still to be run before landing.)

**Falsifiable tests.** `tests/episode_planner_form_test.py`:
`check_first_episode_note_recovers_from_too_narrow_register` exercises the bug
fixture (degree 5, register `(68, 78)`) and asserts G4=67 — it raised pre-fix;
`check_truly_unplaceable_register_still_asserts` pins that a register beyond the
octave grid `(200, 210)` still asserts, so the widened guard is not dead.

**Sibling note (not fixed here).** `planner/entry_planner.assign_octaves` raises
the same way for an impossible register; it did not fire for this repro (the
exposition placed cleanly) and is a different function with its own design, so it
is left untouched. Worth a look if a tight consort ever crashes exposition entry
placement.
