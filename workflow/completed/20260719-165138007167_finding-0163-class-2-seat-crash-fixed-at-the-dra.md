## 2026-07-19 (16:51) — Finding 0163 class-2 seat crash fixed at the draw (seatable spun cell)

Finding 0163 worked on branch s/fig163 (off master). Broad re-measure (180 pieces,
seeds 1000-1015+99+3331 x C/G/Am/Em/Dm, D013 detector verified live):

- Class 1 (held-support parallels): does NOT reproduce (0/180, incl. wtc_prelude and the
  named seed 1002/C). Stale -- the old cells that paralleled were changed away by the
  subject/head evolution (incl. #0164). Left as-is (latent gap in _support_pos, not biting).
- Class 2 (seat crash): FIXED at the draw. Root: prelude_fortspinnung runs the device_schedule
  Form, whose cell draw took candidates[0] with NO seat guard (#0164's guard is in the
  fortspinnung Form, a symmetric-reach cap that misses the asymmetric down=10 plunge anyway).
  Operator chose "draw a seatable cell" (the #0164 shape).
- Class 3 (seam register-leap): still open, split to new finding 0175 (3 seeds leap > 2 octaves
  at a section seam; operator-deferred since 2026-07-15).

Fix (the operator's chosen direction): generate_subject_cell now takes a `seats` predicate and
returns the top-ranked kopfmotiv whose cell SEATS, not blindly the first. The gate cell_seats_spans
re-runs the exact render seat non-throwing (new voice_base_fits, sharing _find_octave with
_voice_octave, A007), over the real grid/scoring/roles -- so "predicate seats <=> render seats",
no drift, no false-accept, no currently-composing piece can newly assert. The device_schedule model
builds the probe cell + grid, then swaps in the seatable cell only when the probe doesn't seat. New
sibling module composition_model/device_schedule_seat.py holds the selection (M008, the #0164
sibling-module pattern).

Confirmed vs prediction: 8 crashers (seeds 1005/1007 x {C,G,Em,Dm}) now compose; EXACTLY those 8
pieces change cell; every other piece byte-identical (incl. 1005/Am,1007/Am which keep their cell);
0 parallels, 0 new crashes. e.g. seed 1007/C: rejected (-4,-2,-4) reach-10 plunge -> seated
(2,-3,-3) reach-4 arch, figure v0 in A3-A5 over a clear bass.

Tests: tests/spun_cell_seat_gate_test.py (6, falsifiable: gate rejects a down=10 cell on a one-octave
compass / accepts a compact one / asserts when none seats / seed 1007/C composes). Regression:
device_schedule model+roundtrip + fortspinnung/prelude_arch/spin_develop/spun_peer/melody_core/
head_descent/consort_floor all green (69+6). lawcheck clean on all touched files except the
PRE-EXISTING M008 on device_schedule_model.py (~145 stmts on master; my touch +2 for the seat call).

Files: figuration/_skeleton.py (_find_octave split + voice_base_fits), figuration/
figuration_spun_gesture.py (_fig_seat_window + cell_seats_spans), subject_generator/spun_cell.py
(seats predicate + _cell_of), composition_model/device_schedule_seat.py (new), device_schedule_model.py
(wire). Finding 0163 -> implemented + Resolution; finding 0175 filed.

NOT committed, NOT merged (ear-gated: 8 pieces now carry a re-drawn figure -- awaiting operator audit
+ commit approval).
