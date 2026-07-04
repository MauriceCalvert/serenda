---
id: 125
slug: stepwise-head-space-contradicts-kopfmotiv
severity: medium
scope: src/figuration/fortspinnung/ (head_space, head_gate, heads, slot_figure)
rules: [D006]
blocked_by: []
disposition: implemented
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

## Resolution (2026-07-04, branch s/leaping-heads, ear-gate pending)

The fix couples the head SPACE, the head GATE, and the RENDER, deriving the
coupling from what each form's legs actually render (so it is byte-safe) --
plus two ear-driven refinements the operator asked for while auditioning.

1. **Leaping vocabulary.** `head_space.py` keeps the stepwise `_STEP_MOVES`
   (the classic default, byte-identical) and adds `_LEAP_MOVES =
   (-30,-20,-10,-5,0,5,10,20,30)` -- the operator's step/3rd/5th/7th choice.
   `enumerate_heads(notes, leaps=False)` selects the vocabulary; the leaping
   space is `9^(N-1)` (6561 for N=5), a strict superset of the stepwise space.

2. **The gate judges the head the way EVERY leg sounds it.** `head_gate`
   gains a `fig` param (rides `slot_figure.ride_slots` when `fig.slots`, else
   the classic rider) plus a relaxed `moves()` floor (turns + no-restrike,
   distinct DROPPED -- "narrow is fine"). `PreludeForm.head_riders()` derives
   the distinct riders across the legs (a dialogue leg renders the classic
   surface; a static leg its own `(slots, gain)` figure). `gated_head` requires
   a candidate to SING (the full gate) under the WIDEST rider and merely MOVE
   under each narrower one. So:
   - `grand` (one classic rider) -> stepwise space + full classic gate =
     **byte-identical**;
   - `leap_slots` (one slot rider) -> leaping space + full slot gate;
   - `evolved` (slot static legs + classic dialogue legs) -> leaping space,
     full slot gate AND `moves()` under classic, so the head reads as a
     Kopfmotiv on the wide legs yet cannot collapse to a one-pitch tremolo on
     the narrow legs. The floors (distinct 10 / turns 5) carry over; falsifiable
     slot fixtures added to `prelude_head_gate_test.py`.

3. **It must start expanded** (operator, 2026-07-04). The mixed form's leg
   order opens with a static SLOT leg (a held tonic pedal under the wide
   Kopfmotiv -- solo, then the pedal), the two dialogue contractions in the
   MIDDLE, expanding to a suspension climax, then the lock. So the tessitura
   breathes but never opens narrow.

4. **When fully contracted it must still move** (operator, 2026-07-04). This is
   the `moves()` half of (2): `kopf_leap_mixed_G` first opened `G x6` because
   the slots-only gate had picked a pure-oscillation head `(-20,+30,-20,+30)`
   that the classic rider collapses to a two-note tremolo. The both-rider gate
   now picks e.g. G `(-10,+30,-5,+30)` -- wide under slots, and under classic
   distinct 9 (narrow) but turns 12, no restrike (moving).

Two candidates rendered for the ear (C, Am, G; `tools/prelude_audition.py`
`--form leap_slots` / `--form evolved`). Gated heads differ per key -- the mixed
form gates C `(-10,+30,-5,+20)`, Am/G `(-10,+30,-5,+30)`.

Discovered in passing and filed separately: the walking bass leaves the
harmonic-minor ladder on a tonic-minor leg (**#0126**); the mixed form opens on
a held pedal (not walking) to sidestep it.

**Open (not weakened here):** `gated_head` still maximises the distinct+turns
margin among survivors, so the winners share a wide leap-oscillation family
(Goodhart -- the score is a floor, not a target). If the ear finds the heads
samey, refine the selection toward contour variety -- the follow-up thread.
