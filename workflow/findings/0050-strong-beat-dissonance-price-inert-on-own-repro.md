---
id: 50
slug: strong-beat-dissonance-price-inert-on-own-repro
severity: medium
scope: subject_generator/solver, subject_generator/countersubject, planner/entry_planner
rules: [R015, D010, A005]
blocked_by: []
disposition: implemented
---

# The #0036 strong-beat dissonance price is structurally inert on its in-scope stretto clangs (bars 23, 26)

> **Unblocked from #0056 (2026-06-19).** #0056 fixed the EXPOSITION-entry
> clangs (single-vs-double counterpoint + an R014 seed inversion). The
> STRETTO clangs here are a separate mechanism -- subject-vs-subject at the
> stretto offset, fixable via the stretto delay, not the CS solve -- so
> this is now independent and READY.

This is the CS-solve class of the seed-3331 strong-beat audition. The
other two classes the same audition surfaced are split out:
[[0051-entry-simultaneous-attack-strongbeat-dissonance-unpriced]] (entry
clangs bars 4, 6) and
[[0052-episode-strongbeat-dissonance-not-prevented]] (episode clang
bar 11). This finding is ONLY the in-scope-but-inert pair.

## Repro

Lab audition, full / C / seed 3331, `subject_max_span_diatonic: 10`,
sweeping `data/rules/cs_weights.yaml::strong_beat_dissonance_penalty`:

| run  | penalty | `full_C_3331.note` |
|------|---------|--------------------|
| 0032 | 0       | baseline           |
| 0034 | 20      | byte-identical     |
| 0035 | 500     | byte-identical     |

(run-0035 via headless `lab_core.run_compose`.) Across 0→20→500 the
surface never changes: same 259 notes, `harmonic_quality` 0.5015, same
warnings. The two warnings this finding owns persist unmoved:

```
23.1 unprepared_dissonance (0,1): ic 11 (71 vs 60)   # bar 23, offset 22.0
26.1 unprepared_dissonance (0,1): ic 1  (72 vs 59)   # bar 26, offset 25.0
```

These are NOT out of scope — `full_C_3331.trace` places both in stretto
entries (`Entry bar 22 stretto voice=1`, `Entry bar 25 stretto
voice=0`), and in each the fixed subject attacks the downbeat while the
**countersubject sustains** a dissonance that does not resolve down by
step:

- 22.0: subject (v1) attacks C4; CS (v0) sustains B4 (deg 7, M7), next
  CS note D5 — up a third, no downward resolution → not exempt.
- 25.0: subject (v0) attacks C5; CS (v1) sustains B3 (deg 7), next CS
  note D4 — up a third → not exempt.

This is exactly the [[0036]] term's target shape. The plumbing reaches
it: `strong_beat_dissonance_penalty` loads via `_load_cs_weights`
(`countersubject.py` L52-74) into the CS solve at L119, the same path the
suspension weights use (those demonstrably change the CS). Yet the price
moves nothing — at any weight.

## Cause — structural inertness, NOT domination

Byte-identical at weight **500** refutes "the 20 weight was merely
dominated by a competing melodic reward" — a 500 penalty would swamp any
such reward. The term adds no *active* cost: it never shifts the argmin,
and no finite weight will. Two remaining sub-causes, indistinguishable
without one instrumented solve (count the cost vars the term emits):

1. **Pinned CS degree.** The sustained CS note is a constant, not a
   solver variable — part of the transformed kopfmotiv prefix or a
   contour-locked knot — so `d[k_sound]` is fixed, the penalty is a
   constant added to every feasible solution, and the optimum is
   unchanged.
2. **No matching offset.** The term's match conditions
   (`is_strong_beat_onset` AND a fixed attack landing strictly inside a
   CS sustain AND `k_sound is not None`) are never satisfied here, so no
   cost var is emitted at all.

Either way the headline holds: **weight tuning is futile; the fix is
structural.** The slider therefore stays at a sane taste ceiling (max 40)
— no value above 0 does anything on this piece.

This is why the [[0036]] price has never demonstrably fired on real
output: its tests are synthetic fixtures (arm A admits a degree-7
seventh, arm B removes it), but on the actual repro piece it is inert.
"A validator that has never failed proves nothing."

## Direction (gated on the instrumented solve)

- If pinned: free the offending sustained-CS degree to the solver's
  variable set so the price can act, or move prevention to where the pin
  is set (the kopfmotiv-prefix / knot derivation).
- If no-match: repair the term's match conditions so it sees the stretto
  sustain.
- Either way NOT a weight change.

[[0036]] is `implemented`; whether it becomes `superseded` depends on the
instrumented outcome and the fix here. Recorded, not silently re-flagged.

## Resolution (2026-06-19)

**Instrumented solve (the gated deliverable).** Set `subject_max_span_diatonic
=10`, swept `strong_beat_dissonance_penalty` to 500, and counted the cost vars
the #0036 block emits on `full/C/3331`:

- `prefix_len=0` in EVERY CS solve → sub-cause 1 ("pinned CS degree") **refuted**.
  There is no prefix pinning anything.
- **Zero** cost vars emitted at any weight → sub-cause 2 ("no matching offset")
  **confirmed** — byte-identical at 0/20/500, exactly the repro's symptom.
- Deeper cause from the .note/.trace: at bars 22–26 BOTH voices play the
  **subject** kopfmotiv (C-B-D-C) offset by the stretto delay. The clang at
  22.0 is the follower's sustained **leading tone B** (kopfmotiv note 2, deg 7)
  against the leader's downbeat **C** (a fortspinnung body note). **No CS note
  participates.** The #0036 price prices CS degrees only, so it is **inert here
  by DOMAIN, not by tuning or pinning** — no finite weight can ever act. The
  header's reframe (subject-vs-subject, fixable via the stretto delay) is right;
  the "no-match repair in the CS solve" branch is moot (no CS note to reprice).

**Structural fix — stretto-delay selection at the render (D010: generators
prevent).** First prototyped a subject-generator re-selection that screened
candidate delays with `check_piece` at the canonical pair-gate registers
(`build_voice_events`). It was **reverted**: those registers differ from the
real entry registers, so a delay it called clean clanged at render (seed 42
regressed 3→4 warnings, the stretto clang merely shifted from beat 1 to beat 3).
A register-approximate screen cannot be the authority.

The reliable place is `entry_planner._best_candidate_for_treatment`, which
already searches a register grid and ranks candidates by the faults their
REALISED entry ADDS (`check_piece`, #0008 seam contract). Added the stretto
**delay** as a search dimension (`_stretto_delay_candidates`): the canonical
kopfmotiv-length delay is tried FIRST, then the nearest beat-aligned delays that
keep a REAL stretto (the follower overlaps the leader for ≥
`STRETTO_MIN_OVERLAP_FRACTION` = 1/2 of the subject span, so a clang-dodging
delay can never hollow the device into a near-sequential entry). The grid picks
the delay with the fewest realised added faults at the ACTUAL registers.
Because the canonical delay is always in the set and tried first, the result is
**strictly non-regressing** (it never picks a worse delay) and **byte-identical
wherever the canonical delay is already best**.

**Verified.**
- Repro `full/C/3331` (span 10): stretto delay 3/4 → **1/2**; the #0050 clangs
  at 23.1 and 26.1 are **gone** (4 → 2 warnings; the remaining 9.3/11.1 are the
  split-out [[0051-entry-simultaneous-attack-strongbeat-dissonance-unpriced]] /
  [[0052-episode-strongbeat-dissonance-not-prevented]] classes, not this one).
- `v1_freude_c` seed 42: stretto delay 3/4 → 1/2, **5 → 3 warnings**.
- `full` seeds 7/13/100/200: each fewer warnings; seeds 1/42 byte-identical
  (their canonical delay was already best). No new errors anywhere; determinism
  preserved (byte-identical re-runs). Full suite 560 → 565 passing; new
  falsifiable fixture `CheckStrettoDelayCandidates` (rejects hollow,
  overlap-floor-violating delays).

**A pathological subject is honestly left warned.** Exhaustive screening shows
some subjects (the repro's at certain registers, seed-42's at default span)
admit no clean REAL stretto delay at all — every real-overlap delay clangs. For
those the canonical stretto stands with its D012 warning: a real stretto with a
mild, cadence-scoped warning beats a clang-free but hollow, near-sequential
entry that is a stretto in name only. "Fixable via the stretto delay" is true
where a clean real delay exists and false where none does; the search decides
per subject.

**Scope note resolved.** The lab slider `strong_beat_dissonance_penalty`
advertised reach over "bars 4, 6, 23, 26"; the instrument proves it cannot
touch the stretto pair (23, 26). Its manifest description now states it is
CS-only and that the stretto subject-vs-subject clangs are prevented by the
entry planner's stretto-delay selection, not this slider.

[[0036]] stays `implemented` (a legitimate CS-only price with passing synthetic
fixtures; it is simply out of domain for stretto clangs), NOT superseded.

## Scope/name note (separate, smaller defect)

`strong_beat_dissonance_penalty` is CS-only by construction (it fires
only in the CS solve, where `fixed_voices` is non-empty; the subject
solve has no fixed voice and the episode solve is a different engine).
Its name advertises whole-piece reach it does not have, inviting the
operator to turn it up expecting global effect. The slider should be
relabelled to make the CS-only scope explicit. Tracked here as a note,
not the main defect.
