---
id: 0301
slug: trace-fault-stamp-rounds-a-fractional-beat
severity: low
disposition: open
scope: src/tracer_faults.py
rules: []
blocked_by: []
---

# The .trace fault stamp rounds a fractional beat into a beat the bar does not have

`Fault.bar_beat` renders `f"{self.bar}.{self.beat:.0f}"` ([tracer_faults.py:22](../../src/tracer_faults.py)),
so a fault at bar 23 beat 4.75 is stamped **`23.5`** — beat 5 of a 4/4 bar. The reader
cannot tell that from a genuine beat-5 fault in 5/4, and the line disagrees with its own
message now that the message names bars and beats truthfully
(`piece_checker_render`, operator complaint 2026-08-15).

## Repro
Any piece fault off the beat grid. `compose --genre prelude --home-key C --seed 1000`
put a `parallel_perfect` at onset 367/16 = bar 23 beat 4.75; the `.trace` FAULTS list
stamps it `23.5`.

## Direction (summary analysis, not a fix on the spot)
The stamp's `bar.beat` shape is what forces the round: a fractional beat cannot be
joined to the bar with a dot (`23.4.75` reads as nothing). So the fix is the FORMAT,
not the rounding — `bar 23 beat 4.75`, the phrasing `piece_checker_render.at` already
produces and the console already prints. That is a change to every `.trace` FAULTS
line and to what `workflow/chaz.md` teaches Chaz to read, which is why it is its own
session rather than a line in the readability commit.

`format_fault` is the single renderer for both trace surfaces, so the change lands in
one place; `Fault.beat` should become a `Fraction` at the same time (it is one at
source — `theory.metre.bar_and_beat` — and is downcast to float only to fit this
field).
