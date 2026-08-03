## 2026-08-03 (22:31) — Cross-barline run measured -- the figure layer is exhausted

Measured the one candidate the campaign had named and never run: section 8 #5's "let a
long cell RUN across barlines instead of restarting it each bar, which would also vary the
bar for free". "For free" is false in all three readings of it, and with that all three
routes to per-bar variation in a non-elaborate spun span are refuted. The figure layer is
exhausted for the verbatim-repeat defect.

Harness rebuilt from scratch with its own predicates and it calibrates exactly to section
5.2's: 408/410 emitted-note reproduction, statements-per-bar regime {1: 226, 2: 138, 3: 46},
259/280 same-root pairs identical, 44/44 adjacent. So the new rows extend that table rather
than sitting beside it.

  variant                         reg med  mean  N=1  N=2  N=3   same-root   adjacent
  shipped                            2.00  2.49 2.00 2.00 2.00   259/280     44/44
  C1a carry cell index, re-anchor    2.00  3.07 2.00 3.00 2.00   113/280     12/44
  C1b carry index + anchor cursor    3.00  3.93 3.00 3.00 3.00    23/280      4/44
  C2  literal run, span-end truncate 3.50  3.61 3.00 4.00 3.00     2/280      0/44

C1a is the register-safe reading and it fails three ways: section 6's own per-regime check
catches it at N=2 (3.00 against a shipped 2.00) with octave-scale register events going
4/356 -> 20/356; it is exactly INERT on 26 of the 50 mined head gestures; and it leaves the
red test red. C2 closes the defect outright and passes the red test, at 736 of 1,892 figure
notes -- 38.9% -- sounding over a chord they were not seated for.

One premise of my own fell mid-session and is recorded as such in section 5.4. I first read
inertness as "the cell span divides the bar", 22 of 50. Wrong: the truncated final note
still ADVANCES the cell index, so the condition is "the bar ends inside the last note of a
statement", which is much wider. The red test's own cell is 11/32 -- not a bar divisor --
yet consumes exactly twelve notes over a four-note cell and resets at every barline.
Confirmed by printing bars 5-14 of C/1000/32, not inferred. True inert set is 26.

Also repaired the red test's docstring, which named two deleted mechanisms (STATIONS_SPIN
re-tiling, and the even-bar anchor reversal). Assertions untouched -- the check is still red
and still correct. Section 8 #6 closed as "no consumer, no change": route A was the only
thing that wanted the elaborate boolean split, and route A is refuted.

No behavioural change, so no compose / Bob / Chaz was due. lawcheck 0, validate 265 findings
OK, prelude_arch_form_test 9 passed and 1 failed (the deliberate red, unchanged).

Operator ruled the next target on this evidence: the ARCHITECTURAL GAP -- our engine tiles
one invariant cell per chord where Bach composes a different bar.
