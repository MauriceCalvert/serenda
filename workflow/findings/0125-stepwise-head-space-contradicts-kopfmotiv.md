---
id: 125
slug: stepwise-head-space-contradicts-kopfmotiv
severity: medium
scope: src/figuration/fortspinnung/ (head_space, head_gate, heads, slot_figure)
rules: [D006]
blocked_by: []
disposition: open
---

# The generated head space is all-stepwise, which contradicts head-as-Kopfmotiv

`head_space.enumerate_heads` draws every head's moves from
`_MOVES = (-10, -5, 0, 5, 10)` -- the largest interval is **one diatonic
step** (10 tenths). So the entire scoreable head vocabulary is stepwise; the
gate (`head_gate.walk_metrics`, measured through the *classic* rider
`figure.ride_figure`) can only ever select a stepwise head.

This was not a musical choice. The head space was built *for the classic
rider*, whose defining behaviour is collapsing every interval to the same
+-2 / +-1 ladder rung (its own docstring: "the figure rider collapses
interval magnitude ... so a head IS its up/down/stay move pattern and the
whole scoreable space is 5^(N-1) patterns"). Once the rider collapses
everything, leaps in the head are pointless -- so none were added.

**Why it is a defect (operator, 2026-07-04):** the head is meant to be the
**Kopfmotiv** -- the piece's characteristic opening gesture. A Kopfmotiv
earns its name by a distinctive interval (typically a leap) that makes it
identifiable when it returns/spins. An all-stepwise vocabulary yields the
*least* motivic shapes possible -- bland, interchangeable scale fragments.
And it is exactly why the (now gain-tunable) magnitude rider had nothing to
reveal: with no leaps in the head, "preserve the head's magnitude" preserves
nothing but steps.

## Repro

`enumerate_heads(notes=5)` -> every `HeadGesture.intervals_raw` entry is in
`{-10,-5,0,5,10}`; `max(abs(iv) ...)` over the gated head of any full prelude
is 10 (a single step). Rendered under `slot_figure.ride_slots` at gain 1 the
line is a narrow scalar wiggle; the classic rider spreads the same head into
a generic wide arpeggio (character-blind either way).

## Fix (design, this session's tuning as the runway)

The magnitude rider + a `gain` knob now exist and are ear-tuned (gain 2 is the
operator's "clear win": wide enough to read, step-vs-leap ratio preserved).
The missing half is a **leaping head vocabulary**, plus a gate that judges
candidates under the rider that will actually render them:

1. extend `_MOVES` with leap magnitudes (a third +-20, a fourth +-30, ...),
   so `enumerate_heads` yields Kopfmotiv-shaped heads;
2. make `head_gate` score under `slot_figure.ride_slots` (at the shipped
   gain), not `figure.ride_figure` -- a head must be judged the way it will
   sound. Today the gate's classic-rider measurement is blind to leaps;
3. the head's leaps then survive into the rendered figure (character), and the
   magnitude rider earns its place: two preludes on different heads sound
   genuinely different instead of sharing one arpeggio shape.

This is the natural continuation of the 2026-07-04 prelude-refactor session
(recipe->data, directed climax, magnitude rider + gain). Related:
prelude_refactor_plan.md root (ii), head_scoring_generation memory.
