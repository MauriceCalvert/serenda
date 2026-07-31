---
id: 0225
slug: movement-beat-anchor-is-the-first-onset-not-the-downbeat
severity: medium
disposition: implemented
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

## Verified 2026-07-31 -- CANDIDATE 1, and the origin must be decided at LOAD

Re-verified against the tree; the defect stands. The Fix asks for the two candidates to be
weighed on evidence. They were, and the evidence settles it: **candidate 1 (anchor at the
notated start), with the origin computed at LOAD and STORED on `tMovement`.**

The decisive point is that **it cannot be derived later**, which neither candidate as
written accounts for:

* the window boundary of a combined encoding exists only inside `file_plan._windows`
  (`file_plan.py:80-98`) and is DISCARDED at `:129-130`;
* the numerator-1 anacrusis markers -- the corpus's own best evidence of where a pickup bar
  starts (#0220, `plan_metre.py:20-26`) -- are filtered out at `plan_metre.py:77` and never
  persisted.

So by the time `canonical_quantise._origin` runs, every fact that could distinguish "the
movement starts here" from "the first note sounds here" has already been thrown away.
`MIN(onset_tick)` is not a shortcut it took; it is the only thing left to it.

### The shape

1. `plan_metre.notated_origin(*, time_sigs, tick_lo, ppq) -> int` -- pure: walk the file's
   signature stream from tick 0 accumulating bar lines (a leading numerator-1 signature
   counts as its own SHORT bar, which is exactly what it encodes) and return the greatest
   bar line `<= tick_lo`. No signature in force -> return `tick_lo`; no metre means no bar
   lines, and bar/beat are NULL anyway.
2. `MetrePlan` gains `origin_tick`; `plan_metre` gains `ppq`; `file_plan` passes
   `parse.ppq`.
3. `tMovement` gains `origin_tick INTEGER NOT NULL CHECK (origin_tick >= 0)`;
   `file_writer._write_movement` writes it.
4. `canonical_quantise._origin` reads that column instead of `MIN(onset_tick)`, and the
   DUPLICATE origin query at `:105` goes -- `quantise_all` should read it once per movement
   and pass it to both `movement_metre` and `_quantise_movement` (A007).
5. `quantise_rebar`'s docstring is corrected to match, since the disagreement is half the
   defect.

**A schema change, so it needs a full `build_canonical.cmd` rebuild**, not just a
re-quantise -- which is why this is `large` despite being mechanical, and why it wants its
own session. NOT ear-gated: it is a correctness fix with measurable fixtures (a movement
whose first note is an upbeat must report the notated beat; a leading rest must number bar 1
from the rest), both of which FAIL against today's code.

## Resolution (2026-08-01) -- candidate 1, decided at LOAD and stored

The origin is now `tMovement.origin_tick`: the bar line at or before the movement's window,
computed once by the pure `plan_metre.notated_origin` and read by
`canonical_quantise._origin`. `MIN(onset_tick)` is gone.

It is a COLUMN rather than a derivation because it cannot be recovered afterwards, which is
the point neither candidate in the Fix accounted for. By quantise time both facts that could
distinguish a pickup from a downbeat are gone: the window boundary lives only inside
`file_plan._windows` and is discarded, and the numerator-1 anacrusis markers are filtered out
of the metre stream by `plan_metre` (#0220, correctly -- an anacrusis is not a metre). So
`MIN(onset_tick)` was not a shortcut the old code took; it was all that was left to it.

`notated_origin` reads the UNFILTERED signature stream for exactly that reason: an anacrusis
is not a metre but it IS a bar, and counting it as its own short bar is what puts the next bar
line on the real downbeat.

Threaded through: `MetrePlan.origin_tick` -> `plan_metre(ppq=)` -> `file_plan` (passes
`parse.ppq`) -> `tMovement.origin_tick INTEGER NOT NULL CHECK (origin_tick >= 0)` ->
`file_writer` -> `canonical_quantise`. The docstring disagreement that this finding calls
"half the defect" is resolved in `quantise_rebar`: bar is MOVEMENT-relative, not
FILE-ABSOLUTE -- E2 made the movement the unit -- while what the old warning was really
protecting survives and is restated, that the origin is a stored fact decided once at load and
never a rebase applied by a reader.

### The certify gate caught the change, correctly

Adding the column turned `certify_fields` red: *"exists in the schema but has no field rule --
every column must declare when it may be NULL and what values it admits, or 'every field is
checked' is false the moment a column is added."* That is the gate doing its job. The rule
added is stronger than NOT NULL: `origin_tick` must lie AT OR BEFORE the movement's first
onset, because an origin after the first note would mean a note sounding before the bar it is
numbered in -- the rotation this column exists to stop, inverted.

### Falsifiability (E007)

`tests/corpus/notated_origin_test.py`, 7 checks, pure. The two the finding demands are
`check_an_upbeat_reports_the_notated_bar_line_not_the_first_note` and
`check_a_leading_rest_numbers_bar_one_from_the_rest`; each asserts the notated anchor differs
from what the first-onset anchor would give, so each fails against the old code by
construction. Both also assert `origin != first_onset` explicitly, so a fixture that stopped
distinguishing the two anchors fails loudly instead of passing vacuously. A downbeat-opening
movement is asserted UNAFFECTED, so the fix cannot be a regression where there was no bug.

440 corpus checks green.

### It takes a REBUILD to reach the data

Same shape as #0223, and structural: this is a schema change, so the installed `canonical.db`
has no `origin_tick` and `canonical_quantise` refuses it by name, pointing at the rebuild. Run
`tools\corpusuild_canonical.cmd` from the main checkout after this merges. Until then the
code and the DB disagree, and the refusal is what makes that legible instead of silent.
