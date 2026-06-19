---
id: 44
slug: episode-upper-voice-undercrosses-bass-bar12-seam
severity: medium
scope: episode/figuration, checker/piece_checker
rules: [L004, D010, D008, D011]
blocked_by: []
disposition: implemented
---

> **Unblocked from #0054 (2026-06-19, implemented).** #0054's soft-knot
> mechanism re-pitches pinned FOLLOWER degrees to satisfy hard parallel /
> cadence-dissonance rules, but voice crossing is a SOFT cost in the joint
> solve, NOT a hard constraint -- so a pinned crossing is not yet prevented.
> The free tail now goes through `solve_episode_pair`; re-confirm this repro
> (the lab `subject_max_span_diatonic: 10` case) and, if it persists, decide
> whether crossing should join parallels/cadence-dissonance as a hard
> realised-vertical constraint (then the soft knots would correct it too).

# Episode free tail: the upper voice plunges to C3 and sits below the lower voice for a full bar — detected, not prevented

> **Blocked on #0054 (2026-06-18):** if the C3 is a skeleton knot it has
> one legal pitch level, so no episode-solve soft cost can move it; the
> crossing must be prevented in knot construction. Resolved via #0054.

## Repro

Lab compose `full / Full / C`, seed 3331, `subject_max_span_diatonic: 10`
(lab run-0032). `result.json`, `hard_fault_count` = 0.0; the bar-12
crossing is now the dominant structural warning:

```
voice_crossing at 11.75: voice 0 sounds below voice 1 from 47/4 to 51/4
(persistent crossing, L004; hand identity lost, #0015)
```

`full_C_3331.note`, offsets 11.75–12.75 (bar 12 beat 4 → bar 13 beat 4):

- voice 0 (upper / right hand): **C3 (48)** attacks at 11.75 for a
  crotchet, then F#3 (54) at 12.0 — the upper voice lives in the third
  octave for a full bar.
- voice 1 (lower / left hand) over the same span: D4 (62) at 11.75,
  B3/C4 through 11.875, then D4–C4–D4–C3–B3 across bar 13 — the lower
  voice sits ~7–14 semitones **above** the upper voice throughout.

For one full bar the two hands are inverted with no registral
distinction, then the upper voice climbs back (C4 at 12.75). Audible as
a knot / muddiness — Bob's first-pass reading (run-0032): "the right
hand plunges below the left and for about a beat you lose track of who
is who."

This is the same bar-12→13 episode seam as [[0042]] (rhythmically dead
free tail) and [[0043]] (realised D013 parallel at the seam). [[0043]]
reordered the bass's bar-13 pitches and took `hard_fault_count` 1.0 →
0.0; the crossing that shares the span was untouched and is now the
leading warning on the canonical regression seed.

## Cause (hypothesis — requires instrumentation before any fix)

Detection exists, prevention does not, for this direction and this site.

- **Detection.** The `voice_crossing` warning class added by [[0015]]
  (lower-index voice below higher-index voice for ≥ half a bar, outside
  `crossing_exempt` sections) correctly fires here — that is why the
  warning appears. D010 ("guards detect, generators prevent") is half
  satisfied.
- **Prevention gap.** [[0015]]'s *preventive* half clamps the **CS
  anchor target** to the voice's own register window
  (`pl_anchored_octaves`, `PL_ANCHOR_REGISTER_MARGIN_SEMITONES`). That
  addresses the *lower* voice wandering up into the treble at entries.
  It does not govern the **upper** voice's contour inside an **episode
  free tail**, which is chosen by `episode_solver._find_path`, not by the
  entry/anchor planner. So the episode line is free to dive to C3 below
  the bass with nothing in the solve objecting to the inverted register.
- **Open question for instrumentation.** [[0043]]'s instrumentation
  reported the free tail knots at onsets **11.75** and 12.75. If the C3
  at 11.75 is a pinned knot (a forced endpoint, not a free-interior
  choice) then the cause is upstream — whatever sets that knot's pitch
  level — and a contour cost in `_find_path` cannot reach it. Before
  proposing any change, confirm whether 11.75's C3 is knot-pinned or
  free-interior (the [[0043]] instrumentation path: leader/follower voice
  ids, knot offsets, free-interior vs pinned). The fix site differs
  entirely by that answer; do not pattern-match to a contour-penalty.

What this is NOT:
- Not [[0036]] (the recurring strong-beat M7/ic-1 clangs at 3.5/5.0/
  22.0/25.0 — that is the `strong_beat_dissonance_penalty` price, wired
  but zeroed, audition pending; a separate family).
- Not [[0043]] (the realised parallel at the same seam — cleared, hard
  fault gone). This is the residual register-identity warning left in
  that span.

## Direction (operator ruling required, per [[0015]] precedent)

Per D008 / D010 the fix is prevention at the choice point, not a
post-hoc swap on the finished surface. Candidate sites, gated on the
knot question above:

- if free-interior: a register-identity soft cost in
  `episode_solver._find_path` that prices the follower/free voice
  sounding below the other voice's sounding pitch over the common
  offsets (the realised-surface semantics of [[0043]], not attack-
  sampled), defaulting inert until auditioned (the
  no-defaults-without-audition rule, cf. [[0036]]).
- if knot-pinned: correct the knot's pitch-level assignment upstream;
  a contour cost would fight a pinned endpoint and lose.

Falsifiability: any checker/solver change ships a fixture that reproduces
the bar-12 undercross and asserts the new term/clamp removes it, plus a
zero-weight identity test (seed-3331 output byte-identical at default).

## Resolution (2026-06-19)

The documented repro no longer reproduces. Re-confirmed via the lab compose
path (`subject_max_span_diatonic: 10`, seed 3331, `full / Full / C`): the
piece is crossing-clean -- no `voice_crossing` fault in `result.json` and no
crossing warning in the trace. At offsets 11.75-12.75 voice 0 (upper) now
sounds E4 (64), A4 (69), G4 (67), C4 (60) -- above voice 1 throughout, where
it previously plunged to C3 (48) below the bass. The free-tail undercross is
gone.

Cause of the fix: the joint pair solve (#0057) replaced the two sequential
blind per-voice solves on the free-tail path, and the soft follower knots
(#0054) gave the solve the freedom to route the upper voice above the bass.
The C3 that was a pinned knot (the lever this finding identified) is now a
soft knot the solve moves.

The finding's open architectural question -- should voice crossing become a
hard realised-vertical constraint (R014 ranks it priority 2, "never relaxed",
above parallels)? -- was investigated. Verdict: yes in principle, but it
cannot land as a blanket per-position veto today. Two blockers, both split
out as their own findings:

- [[0059-joint-solve-compares-pitch-levels-across-voices-without-base-offset]]
  -- the solve's spacing/crossing costs compare pitch levels across voices
  without the per-voice base-position offset, so they measure register in the
  wrong frame. Must be corrected first.
- [[0060-crossed-rep-opening-seam-blocks-hard-crossing-constraint]] -- some
  repetitions open already crossed at the hard seed knot (e.g. seed 42 rep 2),
  a persistent crossing the solve cannot re-pitch; a hard veto turns it into
  infeasibility rather than a fix. The crossed opening register must be
  prevented at the planner before the veto can be safe.

Crossing is therefore left as the soft cost it already was; the persistent
class is tracked by [[0060-crossed-rep-opening-seam-blocks-hard-crossing-constraint]].
No code change was needed to close this finding's repro.
