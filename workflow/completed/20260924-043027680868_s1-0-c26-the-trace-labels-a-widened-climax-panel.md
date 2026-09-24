## 2026-09-24 (04:30) — S1.0 C26: the trace labels a widened climax panel's absorbed bars from the span that covers them

S1.0 C26 -- a pre-existing trace fault surfaced by the C21 review, fixed: a widened climax panel's absorbed bars are labelled from the span that covers them. Notes and engravings identical; one trace moves, as predicted.

THE FAULT: the device-schedule trace tree takes its blocks from the TILING (`tiled_blocks`), not from `plan_break`'s widened blocks, and each block's per-bar leaves looked their bar up among the spans STARTING in that block (`_spec_at`), falling back to the block's LAST span when none covered it. A climax panel widened forward runs its spans into the next tiling block's first bars, so those bars were labelled with the follower's last span -- the wrong figure, lead and family (D003: the trace must state what the run did).

FIX: `_spec_at` looks the bar up over EVERY span of the plan, where exactly one covers it (asserted; the fallback is gone), and `block_node` takes the plan's figurations for that lookup; the block's own spans still drive its op line and realise leaves.

Prediction: .trace changes only at per-bar leaves of bars a widened climax panel absorbed from the following tiling block; nothing else moves. Q1 over P + A (15 pieces): 113 files identical; one trace moves, prelude Bb/1, bars 22-23 (tiling block b22-24 D.sequence.down): `F.subject soprano-led -> spun_parallel` becomes `F.subject/2 soprano-led -> spun_gesture` -- the b20-21 D.modulate climax panel's diminished cell, whose spun_gesture realise leaf counts 48 upper-voice notes (four bars of twelve) while the follower's spun_parallel covers b24 alone. (The Q1 diff tool crashed printing a box-drawing character under cp1252; re-run with PYTHONIOENCODING=utf-8, it compared every file.)

Tests: the plan-tree tests (half_bar_clock, solo_carrier, texture_trace: 57) green.
