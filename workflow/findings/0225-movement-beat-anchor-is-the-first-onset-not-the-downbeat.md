---
id: 0225
slug: movement-beat-anchor-is-the-first-onset-not-the-downbeat
severity: medium
disposition: open
scope: src/corpus/tools/canonical/canonical_quantise.py, src/corpus/tools/canonical/quantise_rebar.py
rules: [D003, E007]
blocked_by: []
---

# Two modules document two different anchors for bar 1 beat 1, and one of them rotates the metre

## Repro

`quantise_rebar.py`'s module docstring:

> bar is 1-based and FILE-ABSOLUTE: a windowed encoding's movement-relative bar is a
> consumer derivation, never a stored rebase

`canonical_quantise.py`'s, and its code:

> **Bars are numbered from the MOVEMENT's start.** ... The movement's origin is its
> first onset

```python
def _origin(conn, *, movement_id: int) -> int:
    """The movement's first onset -- its bar 1, and the zero of its offsets."""
    row = conn.execute(
        "SELECT MIN(n.onset_tick) FROM tNote n JOIN tActuator a ON a.ID = n.actuator "
        "WHERE a.movement = ?", (movement_id,)).fetchone()
```

The re-key to movements (E2) made the second one true and left the first one's docstring
in place. They are not two phrasings of one rule: one anchors at the file's tick 0, the
other at whatever tick the first note happens to sound.

## Why the first-onset anchor is wrong, not merely different

`MIN(onset_tick)` is the first note, which is the notated downbeat **only if the movement
opens on the downbeat with no rest**. Where it does not -- an upbeat, a leading rest, or a
window boundary inside a combined file -- every `bar` and `beat` in the movement is
rotated by that offset, silently. A note notated on beat 2 is stored as beat 1.

Nothing detects this. `metre_authority` says where the time signature came from, and
`MetreMap.usable` says the changes land on bar lines; neither says whether bar 1 beat 1
is the bar 1 beat 1 a reader of the score would point at.

Note the corpus already refuses to store an anacrusis as a metre -- finding #0220 keeps
numerator-1 signatures out of `tMovement`/`tMovementMetre` because "an anacrusis is not a
metre". That was the right call about the METRE and it leaves the ORIGIN unaddressed: the
upbeat is still there in the notes, and it is still what the origin lands on.

## Measured

Over the 3/4 movements the corpus states a sarabande or menuet occasion for
(2026-07-31), counting movements whose first onset is not a multiple of the bar length in
ticks:

| population | movements | first onset off the bar line |
|---|---|---|
| sarabande | 34 | **5** (ids 373, 1505, 1519, 1527, 1774) |
| menuet | 25 | **1** (id 82) |

Shifts are a whole number of beats or a clean fraction of one -- 373 by 2 beats, 1774 by
5/2, 1519 by 7/4, 1527 by 2 -- which is the signature of an upbeat or a leading rest, not
of noise. Roughly one movement in seven of that slice, and the slice was not chosen for
this property.

## Impact

Medium, and broad rather than deep. Every beat-keyed consumer reads `tNote.beat`: the
decoration passes' beat-strength weights, `interpret_cadence`'s placement, any metric
statistic in Tier 2, and the analysis harness. A rotated movement does not fail loudly
anywhere -- it contributes confidently wrong positions to whatever aggregates over it.

It is what surfaced this: a movement's gait profile came out one beat-position rotated
from an independently published figure for the same music, which is what sent the probe
looking at the anchor at all.

## Fix

Root cause first, and there are two candidates -- pick by evidence, not by convenience:

1. **Anchor at the file's tick 0 for a single-movement file**, and at the movement's
   window boundary for a windowed one, so the origin is the notated start rather than the
   first sound. This restores what `quantise_rebar`'s docstring already claims, and makes
   a leading rest cost nothing.
2. **Keep the first-onset anchor and state the anacrusis**, i.e. detect the upbeat and
   store the offset from the notated downbeat, so a consumer can undo the rotation.

Whichever lands, the other module's docstring goes with it -- the disagreement is half
the defect.

Ship the E007 fixtures the change demands: a movement whose first note is an upbeat must
report the notated beat, and a fixture with a leading rest must number bar 1 from the
rest, not from the first sound. Both must FAIL against today's code.

## Provenance

Found 2026-07-31 diagnosing #0224's gait discrepancy. Carried forward when #0209 and
#0224 were superseded by the excision of the gait axis: this defect has nothing to do
with gait and outlives it.
