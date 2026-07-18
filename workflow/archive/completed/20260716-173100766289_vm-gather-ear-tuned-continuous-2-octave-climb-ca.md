## 2026-07-16 (17:31) — VM gather ear-tuned: continuous 2-octave climb + cadence drive

Operator asked to tune the VM gather per Bob's first read before any commit. Three VM-side
changes to the recipe-driven realizer (all within the frozen interfaces, ear-tuned per E001):

1. realize_broken_chord now lays a bar-CONTINUOUS climbing chord-tone sweep (indexed by a
   bar-global note counter threaded through pack_runs, ctx.notes_before) modulo an
   _ARPEGGIO_SPAN_RUNGS(=6) ~2-octave window. Consecutive notes differ by one rung, two-apart
   notes by two (never 0 mod the span) -> osc-clean by construction across run+grain boundaries.
   Replaces the per-run reset-to-root (the "study"): each bar now CLIMBS 2 octaves then octave-resets.
2. drive_to_finest (a new ctx flag, set on the span's final bar in realize_span): the gather's last
   bar drives in the finest grain (1/16) into the close -- an ear-tuned cadence-approach knob (NOT a
   mined field).
3. _MAX_OFFSET raised 9->12 so the climbing gather does not overflow the instrument.

RESULT (seed-1000 walk, C, realizer=vm): 0 error/0 warn, deterministic, 25 realizer + regression
tests pass, lawcheck clean. The gather (b18-20) climbs B-D-F-B-D-F.. / E-G-B.. / A-C-E.. with
summits F5->B5->E6 (rising), bar 20 all-16ths; peaks E6(88) above the body's C6(84).

BOB re-read: fixes 1+2 land clean ("the study is gone; the middle no longer sags"); fix 3 modest.
NEW residual he would fix: the SEAM into the close -- bar 20 peaks high (A5 mid-figure) and the
cadence opens low (F4), a 16-st + rhythm cliff ("drops the parcel at the door"); cure = funnel bar
20's final run DOWN into the cadence register. Taste calls for the operator: the ~2-octave sweeps
are wide/virtuosic; the E6 summit pings near the harpsichord ceiling. Delivered the tuned FLAC as
prelude_fortspinnung_C_1001 to d:\downloads. Awaiting operator ear on the .flac + direction on the
seam / sweep width, then commit approval.
