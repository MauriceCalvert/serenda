---
id: 0158
slug: ritornello-literal-repeat-ruts
severity: medium
disposition: implemented
scope: ritornello, checker
rules: [E003]
blocked_by: []
---

# bwv1054 literal-repeat ruts: PAD plateau drones + hard-gate over-catch of idioms

Repro: `python tools/compose.py --genre bwv1054 --home-key G --seed 42`; the
piece checker reported **36 `literal_repeat` hard faults** (surfaced once the
`literal_repeat` hard checker landed with the WTC work). Operator on Audition 2
(2026-07-12): the close/suspensions/B7 are "excellent" but "there are indeed
repeats that need to be shortened".

Two distinct causes:

1. **The PAD plateau motor droned.** `verbs_solo.spin_bar` (pedal_lh / PAD) recited
   ONE chord tone in octave alternation for a whole harmonic plateau. Over the
   static plateau harmony the absolute (pitch,duration) stream literally looped --
   an octave dyad repeated 16-24 times across 2-3 bars (bars 17-19, 57-59, 71-72,
   75-76, 116-118). These are the audible "repeats" the operator meant.
2. **The hard gate over-caught genuine idioms.** The remaining faults were short
   (<=2-bar) 2-pitch oscillations -- the ritornello head octave-hammer, the
   operator-tuned B7 bariolage, a doubled-note walkup -- perpetual-motion idioms
   the repetition gate's WARNING mode deliberately spares ("BWV 1006 Preludio"),
   but its HARD mode (`_HARD_MIN_CELL_DISTINCT_PITCHES=2`, no span floor) flagged.

## Resolution

Operator ruling 2026-07-12 (via question): leave the idioms, narrow the checker.

**Source fix (the drone) -- `verbs_solo.spin_bar` PAD branch.** The reciting motor
now ARPEGGIATES the triad across the plateau: each half-bar is two 4-sixteenth
sub-cells, each octave-alternating a single chord member (root/third/fifth), the
member and octave phase stepping on by a strictly-monotonic per-sub-cell index so
no two adjacent sub-cells are identical and no (pitch,duration) cell survives
three literal copies. It stays a static-pitch-class-per-moment octave oscillation
(oblique against the walking bass -- no parallel 12ths), so the deliberate
anti-12th property (bwv1054_grammar.md S6) is preserved; it just no longer drones.
Determinism (A005) holds (no RNG; positional index only). This alone took the
piece 36 -> 29 faults and eliminated EVERY multi-bar drone (loop span >= 3 bars).

**Checker fix (the idiom over-catch) -- `checker/repetition._min_loop_bars`.** The
HARD gate now spares a genuine low-distinct 2-pitch oscillation (bariolage / drum
/ octave tremolo: `distinct <= _HARD_OSCILLATION_MAX_DISTINCT = 2`) UNLESS it
drones across `_MIN_LOOP_BARS = 3` bars. A cell with >2 distinct pitches (a real
figure -- the 3-pitch arpeggio rut the hard gate was BUILT to catch) stays caught
at any span. Pedals (1 distinct) remain exempt upstream. This clears the 29
short idioms while keeping multi-bar ruts and real-figure loops caught.

Result: `bwv1054 --home-key G --seed 42` -> **0 errors** (was 36), render
byte-identical to the drone-fixed audition (the checker change is diagnostic-only).

Falsifiable tests (E007):
- `tests/ritornello_pad_test.py` -- the body carries no >=3-bar literal drone
  (paired with a synthetic 3-bar octave drone the predicate must still flag).
- `tests/repetition_test.py` (hard-mode section) -- a short octave bariolage is
  spared; the SAME oscillation droning 3 bars is flagged; a short 3-distinct
  figure loop is still flagged.
- `tests/piece_checker_test.py` existing hard cases (3-pitch figure x3, 2-bar
  echo, pedal) still pass.

Verified: 236 targeted tests pass (repetition, piece_checker, episode/voice-
leading/planner suites, full ritornello suite); lawcheck clean; deterministic.
Landed on branch `s/ritornello-close` (uncommitted pending operator approval).
