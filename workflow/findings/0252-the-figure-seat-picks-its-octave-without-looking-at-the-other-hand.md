---
id: 0252
slug: the-figure-seat-picks-its-octave-without-looking-at-the-other-hand
severity: high
disposition: open
scope: src/figuration/figuration_spun_seat.py, src/figuration/figuration_spun_support.py, src/planner/figure_register_trajectory.py
rules: [L004, E003, D008]
blocked_by: []
---

# The figure's octave and the support's octave are chosen independently, so the two hands can land two semitones apart and hold there

Found by Bob, blind, on an unlabelled A/B of six readings (2026-08-02). He was told only that the
readings differ in where the lines sit, and he flagged it unprompted in BOTH directions -- it is
not a property of either reading, it is a property of the seat:

> the left hand holds C-sharp 4 for half the bar and E4 for the other half -- already high for a
> left hand -- and the right hand, instead of sitting above it, sits **on** it. At beat 3.50 the
> right hand plays F-sharp 4 against a held E4. **Two semitones. Sustained.**

and, on a different piece and the other reading:

> the running left hand climbs to D4 underneath a right hand on F4. **Three semitones between the
> hands**, the tightest point in either reading of any of the six files.

His diagnosis, which is correct: *"Whatever chooses the octave is not looking at what the other
hand is doing that bar."*

## The mechanism

`figuration_spun_seat._bar_bases` returns two base positions and computes them independently:

```
fig_base = voice_base_pos(..., target_midi=fig_target, inst_low=seat_low,  inst_high=seat_high)
sup_base = voice_base_pos(..., target_midi=sup_target, inst_low=..., inst_high=...)
```

`fig_target` is the planner's per-bar register (#0229); `sup_target` is `roles.walk_target` plus
`_BASS_LED_SUPPORT_LIFT` where the bass leads. Neither reads the other. Each is individually
correct and in compass, and L004 (voice 0 above voice 1) holds because the ROLE frame guarantees
it -- but "above" is satisfied by two semitones as happily as by two octaves.

There IS a clearance mechanism, and it is one layer too low to help: `figuration_spun_support`
ranks its chord tone for a minor sixth of clearance above a bass-led figure (#0244, 2026-08-01,
the interval read off the ear's own A/B). That ranks the NOTE inside an already-chosen octave. It
cannot move the octave, so when the two bases collide the support has nothing left to rank.

## Why it is worth its own finding

It is not the register trajectory (#0229) and not the anchor (#0251). Both of those are about
where ONE line sits over time; this is about where TWO lines sit relative to each other in ONE
bar. A perfect answer to either of the others leaves this untouched -- which the A/B demonstrates,
since the collision appears in the planned reading of one piece and the argmin reading of another.

It is also the cheapest of the three to state a contract for: the two seats are chosen in the same
function, three lines apart, and one of them already knows the other's target.

## Reject fixture (E007)

Falsifiable and failing today: for every bar of every spun span, the minimum vertical interval
between a SUSTAINED support note and any simultaneous figure note must be at least the clearance
`_BASS_LED_SUPPORT_LIFT`'s sibling constant names. The two bars Bob found are the fixture --
`prelude_fortspinnung` G/1000 bar 15 (2 semitones) on the planned reading and Dm/1000 bar 13
(3 semitones) on master's. Both are `exposed_second` warnings the checker already emits, so the
gate exists; what is missing is that nothing upstream is obliged to prevent it.

Note the trap: the fix is NOT to move the colliding note after the fact (D008, and L025 for the
octave). It is that `_bar_bases` must choose the two octaves together, so the pair is born clear.

## Acceptance

Ear (E003). The clearance interval itself is already ruled -- a minor sixth, from the #0244 A/B
where 1, 2 and 5 semitones were rejected and 8 accepted -- so this does not need a fresh ruling on
the number, only on the seat choosing the pair jointly.
