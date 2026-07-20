---
id: 0163
slug: spun-gesture-cross-seed-parallels-and-seat-crash
severity: medium
disposition: implemented
scope: src/figuration/figuration_spun_gesture.py, src/figuration/_skeleton.py, src/subject_generator/spun_cell.py, src/composition_model/device_schedule_model.py
rules: [D012, D013, L003, L021]
blocked_by: []
---

# The spun_gesture texture has pre-existing cross-seed parallels and a figure-seat crash on narrow compasses

Across a seed/key sweep of `prelude_fortspinnung` (11 seeds x 5 keys = 55 pieces), the shipped
spun_gesture texture produces two classes of pre-existing defect that are **not** caused by the
device-schedule VM rework (they are IDENTICAL in state/rotate mode and in the new develop/rosalia
mode — ~10-12 pieces with errors + 4 crashes in both):

1. **Parallel octaves (D013).** Over a long descending-fifths spin the descending figure and the
   held strong-beat support complete consecutive octaves at common offsets (e.g. seed 1002/C:
   `74/50 -> 65/41`, both voices two octaves apart moving in parallel). The support's imperfect-
   consonance preference is meant to guarantee the "all-imperfect" invariant, but a systematically
   descending figure against a held support defeats it at some seams.
2. **Figure-seat crash (L003).** On a narrow instrument compass in some keys the figure root cannot
   be octave-placed: `_skeleton._voice_octave` asserts `no octave places the figuration root
   (degree 3 of 'C', span +2) inside instrument range [53, 65]` (seed 1007, several keys). A hard
   born-in-compass abort, not a logged fault.

The audition target (fortspinnung **seed 1000**, all keys) is clean; these bite other seeds/keys.

## Repro

```
for seed in [1001,1002,1007,3331,99]:
  for key in ['C','G','Am','Em','Dm']:
    compose({'genre':'prelude_fortspinnung','seed':seed,'home_key':key})
# seed 1007/{C,G,Em,Dm}: AssertionError from _skeleton._voice_octave (seat crash)
# seed 1001/Am, 1002/{C,Em,Dm}, 99/{C,Am,Dm}, ...: parallel_octave/unisons ERROR
```
Forcing `spun_develop=None` (rotate/state mode) reproduces the same counts, confirming these are
texture-level, not develop-level.

## Fix (deferred)

Two independent fixes: (a) the support (or a moving peer) must break the systematic parallel over a
descending spin — either give the develop spans the dialogue peer's active parallel-veto second
voice, or add a D013 common-offset check to the held support's selection; (b) the figure seat must
widen or re-octave when a narrow compass cannot hold `root + span` (fix `_voice_octave` / the seat,
never clamp the pitch — L003). Both are spun_gesture-texture work, out of scope for the VM rework.

## Update 2026-07-15 (ear-iteration; operator "address root causes")

- **Class 1 (parallels) for the spun_dialogue PEER is resolved.** `spin_bar_peer` had hand-rolled
  its own attack-sampled D013 check (`_is_direct_perfect`) instead of the shared authority. Replaced
  it with `find_pair_parallels` at source (mirroring `figuration_inner_fill.py`) — the peer now
  consults the same detector the checker does, so a sustained peer over the moving figure cannot
  slide into hidden octaves/fifths (L017). The `prelude_fortspinnung` sweep no longer shows peer
  `parallel_perfect` errors. Class 1 as it bites the spun_GESTURE **held support** (wtc_prelude) is
  unchanged — that texture still needs a D013 check on its held-support selection (fix (a)).
- **New class 3 — figure seam register-leap (`physical_leap`).** On some seeds (e.g. 1008/1013/1014
  in C) voice 0 (the figure) leaps >24 semitones at a section seam (`84->57 = 27st`). Root cause:
  the figure is seated per-bar near a register target with mode-dependent lifts (`_DEVELOP_SEAT_LIFT`
  +12 for descend, the bass-led lift) with **no continuous voice-leading thread across span/block
  seams**, so a seam between spans of different lift jumps the register. Fix: thread the figure seat
  from the previous span's ending register (or clamp the seam leap <= octave) at source — a companion
  to the class-2 seat rework. Still open; operator deferred to a focused change (2026-07-15).

## Skipped 2026-07-18 (overnight run) -- the crash is cell-doesn't-fit-compass, not a seat bug

Skipped: needs an operator ear-decision on a figure-reach/figure-clip design for narrow-compass
figure voices that I cannot make unattended; the audition target (seed 1000) is clean and all three
classes are ear-gated or operator-deferred.

Root traced end to end (class 2, the crash): the assert in `_skeleton._voice_octave` is NOT the
disease. It is the FIRST of three born-in-compass guards that all catch the SAME impossibility --
the drawn cell (root .. root+up-reach, and down to root-down-reach) does not fit the figure voice's
instrument compass at this chord root. `fig_inst.sounding_high` is the figure voice's assigned
instrument sounding ceiling (F4=65 for this scoring, a genuine physical compass, not a bug). The
seat reserves the whole cell both ways (`figuration_spun_gesture._bar_bases`: `max_offset=up+cushion`
above, floor raised to `sounding_low + 2*(down+cushion)` below). On this compass no octave holds both
-- degree 3 of C (E): E3=52 falls below the raised floor 53, and E4's top G4=67 exceeds the ceiling
65. Relaxing `_voice_octave` to seat root-in-compass does NOT fix it: the figure tiler
`_in_compass_anchor` (figuration_spun_cell) then oscillates (drops an octave at the ceiling, leaps one
at the floor, never satisfying both) and breaks out of compass, and the final net
`assert_in_range` (figuration_spun_gesture:196) asserts instead. The crash just MOVES downstream --
a predictable follow-on fault (way_of_working hard stop a). L003 says the seat's range hard-reject is
wrong in principle (planning-time range is soft), but the born-in-compass CONTRACT of this whole
texture (seat -> rotation wrap -> support `_support_pos` assert -> `assert_in_range` net) assumes the
cell fits; you cannot relax one guard without redesigning the contract.

Real fix (design, ear-gated, not overnight): bound the figure CELL's reach at the cell/subject source
for a narrow-compass figure voice (the same shape as #0164's kopfmotiv-reach cap -- fix feasibility at
source, L021), OR make the texture CLIP/adapt the figure on a compass genuinely too narrow to hold the
drawn cell (an ear-judged surface change). Both change the figure shape on the biting seeds and need
the operator's ear (E008); Bob's floor cannot rule "is the clipped figure musical". Class 1 (held-
support parallel, wtc_prelude) and class 3 (seam register-leap) are separately ear-gated, and class 3
was already operator-deferred (2026-07-15). Left open for a focused, operator-audited figuration-seat
session.

## Resolution 2026-07-19 (operator chose "draw a seatable cell", the #0164 shape)

Re-measured on a fresh branch off master (broad sweep, seeds 1000-1015 + 99 + 3331 x keys
C/G/Am/Em/Dm = 90 pieces per genre; the D013 detector verified live against a synthetic parallel):

- **Class 1 (held-support parallels): initially left as latent, then FIXED at source 2026-07-19.**
  First re-measure: 0 parallels across 180 pieces (the old paralleling cells were changed away by the
  subject/head evolution), so it was left as a latent gap. The later textural-contrast work (lever 2)
  routed `D.modulate -> spun_gesture`, putting `prelude_imitative` through the held support, which
  RESURFACED the gap (a parallel fifth). Fixed at the shared root: `spin_bar_support` now ranks its
  candidates (`_ranked_support_positions`) and takes the first that adds no D013 parallel against the
  running figure via the shared `find_pair_parallels` authority (L017), REUSING the peer's own
  `_first_parallel_free` -- so the held support consults the same detector the checker and the peer
  do, and cannot slide into hidden octaves/fifths. Confirmed: 36 pieces across fortspinnung/wtc_prelude/
  imitative compose 0-parallel; wtc_prelude is byte-identical (its support never paralleled, so the
  veto never fires). Class 1 is now closed, not merely dormant.
- **Class 2 (seat crash): FIXED at the draw.** Root sharpened: `prelude_fortspinnung` runs the
  `device_schedule` Form, whose cell draw (`generate_subject_cell` -> `candidates[0]`) had NO seat
  guard -- #0164's guard lives in the `fortspinnung` Form (a different model) and is a symmetric-reach
  cap (<=5) that seed 1007's cell (reach 4, but asymmetric up0/down10) passes anyway. The discriminator
  is the cell's DOWNWARD reach via the `2*(down+cushion)` floor reservation: a down=10 cell reserves 24
  semitones below and cannot octave-seat a ~2-octave figure compass for some chord degree/key.
  Fix (the operator's chosen direction, the #0164 shape): `generate_subject_cell` now takes a `seats`
  predicate and returns the TOP-RANKED kopfmotiv whose cell seats, not blindly the first; the
  device_schedule model builds that predicate from the REAL grid + scoring and swaps the cell onto the
  spun specs only when the probe cell does not seat. The predicate `cell_seats_spans` re-runs the exact
  render seat non-throwing (`voice_base_fits`, sharing `_find_octave` with `_voice_octave`, A007), so
  "predicate seats <=> render seats" -- no drift, no false-accept, no currently-composing piece can
  newly assert. Confirmed: the 8 crashers (seeds 1005/1007 x {C,G,Em,Dm}) now compose; EXACTLY those 8
  pieces change cell; every other piece is byte-identical; 0 parallels, 0 new crashes across 180
  pieces. Falsifiable tests in `tests/spun_cell_seat_gate_test.py` (the gate rejects a down=10 cell on
  a one-octave compass and accepts a compact one; no-seatable asserts with a fix-naming message; seed
  1007/C composes). E.g. seed 1007/C: the rejected `(-4,-2,-4)` reach-10 plunge -> a seated
  `(2,-3,-3)` reach-4 arch, figure v0 in A3-A5 over a clear bass.
- **Class 3 (seam register-leap): still open**, split to its own finding (see the new seam-leap
  finding) -- 3 seeds (1005/Am, 1007/Am at 25st; 3331/Em at 27st) still ride a wide-reach cell and
  leap > 2 octaves at a section seam. Unchanged by this fix (those keys compose, so their cell seats
  and is not re-drawn); operator-deferred since 2026-07-15.
