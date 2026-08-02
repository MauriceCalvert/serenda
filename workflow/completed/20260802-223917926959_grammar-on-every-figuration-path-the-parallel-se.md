## 2026-08-02 (22:39) — Grammar on every figuration path, the parallel seam fixed, and the falsification test splits

Operator ruling: past ear-approvals do not constrain this -- it is a complete rebuild. So the
grammar went onto EVERY figuration path, not just the device-schedule preludes.

## A -- every path on the grammar

device_isa (5 device-schedule preludes), prelude_arch (wtc_prelude), fortspinnung_layout (the
wheel), progression_planner (figuration / periodic / arioso, so the minuet). The fifths cycles,
the tiled station constants and GAIT_PROGRESSION_CYCLES are all out of the fabric. Each path
keeps its own authored CLOSE as an explicit contract: (5,1) tonic, (5,) the wheel's dominant,
() the arch's spin, which also withholds the tonic.

    36-piece sweep            before -> after     Bach
    prelude_fortspinnung fifth  0.657 -> 0.138    0.178
      step                      0.059 -> 0.460    0.381
      mean circle chain        10.71  -> 1.14     1.39
      hard errors                  5  -> 0
    wtc_prelude fifth           0.598 -> 0.230    0.178
      step                      0.075 -> 0.402    0.381
      mean circle chain          2.42 -> 1.48     1.39

## B -- the parallel shadow's seam

The shadow tracks the figure at a locked 6th, so it had no voice-leading state and opened a span
wherever the figure was. _seam_shift gives it one octave shift per bar, chosen from the carry's
closing note, applied to every note so the contour inside the bar is untouched. Cleared all the
prelude_fortspinnung physical_leap faults.

## A third follow-on, fixed at source

My reversal rule closes 2-cycles, and the spun families tile ONE invariant cell per chord, so an
A-B-A-B root pattern renders as literally the same bars -- 12 hard literal_repeat faults on
wtc_prelude, C/1002 bars 18-23 being roots (5,6,5,6,5,6). The grammar now refuses to extend an
alternation to a third cycle (_closing_a_loop): the generator must not construct what the
checker hard-rejects (D010), upstream rather than by repair (D002/D008). 12 -> 1.

## The falsification test SPLITS

Section 4 says: if the root motion moves to Bach's distribution and the register does NOT follow,
section 1.4's mechanism is wrong and must be SAID rather than patched.

  * prelude_fortspinnung: median per-bar figure register move 4.06 -> 3.17, toward Bach's 2.46.
    The mechanism HOLDS.
  * wtc_prelude: root motion moved into Bach's band and the register went the WRONG WAY,
    4.50 -> 5.83. On the arch path root motion does NOT predict the register. Undiagnosed; the
    carrier swap moving the register home 64<->52 mid-piece is a candidate and nothing more.

Saying it, not patching it.

## Known regression, NOT fixed

ortspinnung (the Form, not prelude_fortspinnung) G/1001: one physical_leap, 88->62 = 26 st on
voice 0. Same class as the other two seams and a fourth instance: plan_figure_register covers
only spans carrying spun_cell, so spun_thread spans get NO planned trajectory and
spun_thread_figure opens each span at its role target with no reference to the previous span's
close. Pre-existing; the more varied wheel roots expose it. Stopped rather than attempt a fourth
seam fix on one change.

## Gates

123 passed, 1 failed (the above). validate.py OK on 264 findings, lawcheck clean. Nine test
repairs, two of them contract REWRITES rather than fixes: the wheel no longer walks the
descending-fifths stations (that contract is deliberately deleted -- a wheel-length chain is
outside the whole corpus) and the wheel-tiling check now asserts the slices abut, which is
stricter than the equality it replaces.

## Audition

D:\downloads\harmgram_audition -- prelude_fortspinnung G / Dm / C, seed 1000, 30 bars, 0 errors
each. .note for Bob (blind, nothing else), plus .mid/.human.mid/.ly/.pdf/.trace.
