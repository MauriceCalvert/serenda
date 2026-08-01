---
id: 0233
slug: quantise-anchors-the-bar-grid-on-the-first-note-not-the-notated-origin
severity: high
disposition: open
scope: src/corpus/tools/canonical/canonical_quantise.py, src/corpus/tools/canonical/certify_fields.py, corpus/canonical.db
rules: [D008, A007, L017, E007]
blocked_by: []
---

# The #0225 fix landed in `_origin` only; `_quantise_movement` kept its own first-note anchor

**#0225 is marked `implemented` and its fix `af2d67c6` is in HEAD. It is half-landed.**
That commit rewrote the helper `_origin()` to read `tMovement.origin_tick` and states in
its message:

> tMovement gains origin_tick [...] and read by canonical_quantise. **MIN(onset_tick) is
> gone.**

It is not gone. `af2d67c6` touched `_origin()` and nothing else in that module, so the
only caller it repaired is `movement_metre` (which anchors metre CHANGES).
`_quantise_movement` -- the function that actually stamps every note's
`rawOffset`/`Offset`/`bar`/`beat` -- carries its own inline anchor, which predates the
commit and survived it. The corpus was rebuilt at 11:18 on 2026-08-01, ten hours after
the fix, so the live `canonical.db` carries the defect.

`_origin()`'s docstring now names this exact failure mode:

> Read from `tMovement.origin_tick`, decided at LOAD by `plan_metre.notated_origin`. It used
> to be `MIN(onset_tick)`, the movement's first NOTE, which is the notated downbeat only
> where the movement opens on the beat with no rest; on an upbeat, a leading rest or a window
> boundary inside a combined file it rotated every bar and beat in the movement, silently,
> and stored a note notated on beat 2 as beat 1 (#0225).

`_quantise_movement` does not call it. It recomputes the anchor inline, as the reverted form:

```
line  77   origin = _origin(conn, movement_id=movement_id)   # movement_metre  -- correct
line 115   origin = min(int(r["onset_tick"]) for r in rows)  # _quantise_movement -- the #0225 bug
```

Within one module, metre CHANGES are measured from `tMovement.origin_tick` while note
OFFSETS are measured from the first sounding note. Where a movement does not open on the
downbeat the two zeros differ, and every `rawOffset` / `Offset` / `bar` / `beat` in that
movement is rotated by the difference. `quantise_rebar.py:11` documents the intended
contract ("anchored on `tMovement.origin_tick`"), so the file disagrees with itself in
three places.

## Repro

Bach's Invention 1 (BWV 772) opens with a **semiquaver rest**; the subject's first C is the
second semiquaver of bar 1. `canonical.db` movement 1385 (`origin_tick = 0`, ppq 480):

```sql
SELECT onset_tick, rawOffset, bar, beat, midiNote
FROM tNote WHERE actuator = 6611 ORDER BY onset_tick LIMIT 3;
--  2040 | 0.0    | 1 | 1.0  | 60     <- the rest is eaten; C lands on beat 1
--  2160 | 0.0625 | 1 | 1.25 | 62
--  2280 | 0.125  | 1 | 1.5  | 64
```

`onset_tick 2040` is one 4/4 bar (1920) plus one semiquaver (120). Anchored on
`origin_tick = 0` the first note is `rawOffset 1.0625`, bar 2 beat 1.25. It is stored as
`0.0`, bar 1 beat 1.0 -- the whole movement rotated forward by 1/16 whole note.

The rotation is visible without knowing the piece. In a perpetual-semiquaver 4/4 texture
the on-beat positions should be at least as populated as the off-beat ones. Every one of
the eight most-populated beat buckets in movement 1385 is an off-beat:

```sql
SELECT beat, COUNT(*) FROM tNote n JOIN tActuator a ON a.ID = n.actuator
WHERE a.movement = 1385 GROUP BY beat ORDER BY COUNT(*) DESC LIMIT 8;
-- 3.75|38  3.25|37  4.25|36  4.75|34  1.25|34  2.75|32  1.75|32  2.25|30
```

## Blast radius

Every movement whose first note is not its notated downbeat -- an anacrusis, a leading
rest, or a window boundary in a combined file. Measured across the metred preferred
movements, 443 of 1242 (35.7%) carry a non-zero `(MIN(onset_tick) - origin_tick) mod
bar_ticks`.

Everything keyed on metrical position is wrong for those movements, silently and
plausibly:

- **strong/weak beat** -- so `is_strong_beat_onset`, and every R015/D012 cadence-scoped
  judgement read off the corpus;
- **interior cadences** -- the agogic-arrest test needs a strong beat and finds none. The
  interior-cadence rate on rotated movements collapses to 7.7% against 42.8% on
  unrotated ones. This is why 14 of the 15 Inventions report only a final PAC;
- **any bar-indexed join** -- `tKeyArea.bar_lo`, `tSection.bar_lo`, `tCadence.bar`.

## Why nothing caught it

Two gates ran and both passed.

**The certify field rule** (`certify_fields.py:164-167`, added by `af2d67c6`) asserts only

```
x.origin_tick >= 0 AND x.origin_tick <= COALESCE((SELECT MIN(n.onset_tick) ...), x.origin_tick)
```

which every rotated movement satisfies -- `origin_tick` being *smaller* than the first
onset is exactly the rotated case. The invariant is satisfiable by the defect it should
reject, so it proves nothing (E007: a checker that cannot fail its own defect).

**The seven checks in `tests/corpus/notated_origin_test.py`** exercise
`plan_metre.notated_origin`, which is pure and which is correct. Nothing asserts that the
STAMPED `rawOffset` of a movement's first note equals
`whole_notes(MIN(onset_tick) - origin_tick)` -- i.e. nothing tests that quantise USES the
column the fix added. The fix shipped with tests for the half that worked.

## Fix

1. `canonical_quantise.py:115` -> `origin = _origin(conn, movement_id=movement_id)`. The
   helper already exists and is already used by `movement_metre`; the inline `min(...)` is
   a duplicated, divergent second source of truth (A007/L017). Completing `af2d67c6`'s
   stated intent is a one-line change.
2. Rebuild: `tools\corpus\build_canonical.cmd` from the main checkout.
3. Strengthen the certify invariant so it rejects the defect rather than admitting it.
   The stored grid must be derivable from `origin_tick`: assert that for every metred
   movement `MIN(rawOffset) == whole_notes(MIN(onset_tick) - origin_tick)`, which is false
   for all 443 rotated movements today and true after the fix. Ship it with one of them
   as the reject fixture (E007).
4. Add the end-to-end check the fix lacked: a movement that opens on a rest, quantised,
   whose first note's stamped `bar`/`beat` is NOT beat 1. It must fail against the current
   code.

`#0225` should be reopened rather than a second finding tracking its remainder, if the
operator prefers one record; this finding is written to stand alone either way.

## Do not paper over it downstream

Reading `rawOffset`/`bar`/`beat` and adding the rotation back at read time is a "fixing"
function and is illegal (CLAUDE.md, Problem Handling; D008). A reader that needs a correct
grid before the rebuild lands must derive it from the GIVEN facts -- `tNote.onset_tick`
and `tMovement.origin_tick` -- and not read the derived columns at all. That is
computing the value at source, not repairing a bad one.

## Notes

Raised while scoping the Bach-vs-engine divergence experiment on the 2-part Inventions,
where the rotation voids every metric comparison. That experiment does not wait on this:
its corpus loader derives offsets from `onset_tick` and `origin_tick` per the paragraph
above.
