## 2026-07-16 (18:46) — VM gather seam fixed (cadence arch) — operator: fix seam, sweep fine

Operator: "fix the seam. sweep is fine." Implemented Bob's cure for the gather->close seam within
the VM: the gather's FINAL bar is now a `cadence_arch` (realize_broken_chord.cadence_arch, dispatched
in realize_span for drive_to_finest broken_chord bars) -- it climbs the ~2-octave sweep to the summit
through the early beats, then descends chord-tones to the chord base over the LAST beat, funnelling the
run DOWN into the low cadence register instead of being cut off at its apex.

Analysis that pinned the shape: a full-bar descending SCALE breaks R.metricConsonance (no start lands
chord tones on both strong beats 8 apart); a full-bar descending ARPEGGIO spans ~5 octaves (leaps).
So climb-then-descend-final-beat is the osc-clean, metric-consonant, in-range solution; the descent
rungs (n-1-k over the last beat) never repeat a climb rung two-back at 4/4.

RESULT (seed-1000 walk, C, vm): bar 20 = A4 C5 E5 A5 C6 E6 | A4 C5 E5 A5 C6 E6 | A5 E5 C5 A4 -- climbs
to E6 (summit kept) then descends to A4; the cadence opens F4. SEAM gap A4->F4 = 4 st (was 16 st, a 4x
reduction). 0 error/0 warn, deterministic, 25 realizer tests + lawcheck clean. Sweep (2-octave climb,
E6 summit) kept per operator. Re-rendered the tuned+seam-fixed FLAC as prelude_fortspinnung_C_1001 to
d:\downloads. Awaiting operator ear + commit approval (nothing committed; branch s/fortspinnung-compare).
