## 2026-08-03 (14:26) — the carrier-swap period HALVES once at the intensification -- the corpus's one escalation

**Supersedes the "HELD, two tests red" entry logged an hour earlier the same day** — that entry
recorded a state, and this is the ruling on it. Operator, 2026-08-03: build the carrier-swap
escalation FIRST, then land it together with the prelude repoint. This is that build; both go in
one commit.

## What the corpus says, and it says it twice

`inventions_analysis/opening_dossier.md`, the two_voice lens, "Carrier swap of function packages":

> PERIOD is the state's parameter and its escalation lever: half a bar (8, halving to one beat per
> hand at the sequence's intensification, with the harmonic rate halving to match), two bars
> (1373), four bars (1366), six bars (9).

and the rhythm_figuration lens, "Complementary-rhythm carrier contract":

> The exchange period is fixed per piece and is the piece's structural clock — half-bar, one bar,
> two bars, four bars — and **halving that period is the standard, and often the only, structural
> escalation, applied exactly where the sequence needs driving.**

The census behind it (the two_voice lens's fourth invariant, 13 of the 15 attributed): half-bar in
8, 16, 1362; one bar in 1369; **two bars** in 13, 1363, 1364, 1372, 1373, 1376; four bars in 18,
1367, 1366. Median two bars — so the shipped `swap_period_bars: 2` was already the corpus median
and is not what was wrong. **What was wrong is that it never changed.** The form dossier's section
grammar puts the intensification (the climax PRESS) at 55-75% of the span.

## What was built

`D.trade` gains `swap_halves_at: 0.65` in `base_recipes.yaml` — the midpoint of that 55-75% band.
AUTHORED from the dossier, not mined, and the file says so: no detector measures a swap period, so
unlike `span_bars` this number has no slice to come from.

The escalation is the PIECE's, not the block's. `realise_device` therefore takes `total_bars` and
`press_bar()` reads the fraction against the whole piece, so a walk that draws two `D.trade` blocks
escalates ONCE, in whichever block holds the bar — "often the only structural escalation". A chunk
that straddles the boundary keeps the old period; clamping it would emit a short chunk at the old
period first, which sounds like an early swap rather than the escalation.

The trace says what it did, per D003: `swap every 2 bars x12, then every 1 x9`. The counts are what
keep it honest — a block whose last exchange is a short remainder shows as `x1` rather than posing
as a second escalation.

## Confirmed, once

    prelude_fortspinnung C/1000   42 bars, 0 errors, 0 warnings
      b3-35  D.trade   swap every 2 bars x12, then every 1 x9      (press = round(42*0.65) = 27)

    invention_schedule Am/1000    28 bars, 0 errors, 0 warnings
      b3-21  D.trade   swap every 2 bars x8, then every 1 x3       (press = 18)

Predicted before running: 42 bars, period 2 to b27 then 1. Exact.

**The ear-approved inventions change.** `D.trade` is shared, so Am/1000 and C/1000 — approved this
morning — move: 59 of 466 notes and 35 of 466 respectively, all inside the last three bars of the
trade block. Same length, same note count, no faults. They need re-hearing.

## The two red tests, resolved honestly — one rescoped, one DELETED

`check_successive_spans_get_different_harmony` is now asked of spans of TWO BARS OR MORE. It was
asked of every adjacent pair, and that stopped discriminating the moment the escalation began
cutting the second half of a block into one-bar exchanges: two adjacent one-bar spans sharing
`(1,)` is the tonic held for two bars, and a check that forbids it forbids prolongation rather than
repetition. At two bars and up an identical slice does mean the harmony did not move, which is the
regression it names (a tiled constant).

`check_repeated_spins_differ` is **deleted, not relaxed.** It asserted that every spin carries a
globally unique `(progression, develop)` — a spec-level PROXY for "no two spins render
identically", written when the fifths cursor was the only thing making spans differ and a piece had
four or five spins. Both halves are now false. The count: twenty-odd spins over seven diatonic
degrees breaks uniqueness by pigeonhole before any defect does. The proxy: two 2-bar spans thirty
bars apart sharing roots `(6, 7)` do NOT render identically — the figure is seated per bar from the
planner's register trajectory and the cell's rotation phase differs, neither of which is in the
tuple. Measured on C/1000: four such tuples recur while the piece checker reports no repeat.

The property is not lost. `checker.repetition` in hard mode owns it — an identical note-set three
times running is an ERROR (`piece_checker._check_literal_repeats`) — and it reads the NOTES, not a
spec tuple. `check_composes_gate_clean` asserts the piece raises none.

New: `tests/device_schedule_swap_escalation_test.py` — the period halves exactly ONCE, at the
piece's press and not the block's, the carrier still alternates across it, and a recipe with no
`swap_halves_at` keeps one period for the whole block (so an un-opted slice is unchanged). The
parser refuses `swap_halves_at` without a `swap_period_bars` to halve, and any fraction outside
(0, 1).

## Docs

`device_schedule_executor.md` §2 recipe + §the trade device + the trace sample;
`grammar_yaml_schema.md` device-recipe example; the composition guide (2 digests sites, rebuilt).

## Still open, and NOT touched

The figure voice has no physical-leap bound (see the 2026-08-03 span_bars entry): unchanged, and
the escalation neither helps nor hurts it.
