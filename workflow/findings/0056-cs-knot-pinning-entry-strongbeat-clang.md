---
id: 56
slug: cs-knot-pinning-entry-strongbeat-clang
severity: high
scope: subject_generator/countersubject, subject_generator/solver
rules: [R015, D010, D012, A005]
blocked_by: []
disposition: open
---

# The CS solve pins entry-region degrees that clang with the fixed subject on strong beats

# The CS-side sibling of #0054 (episode knot-pinning)

#0054 moved the strong-beat / crossing constraint upstream into knot
construction for the EPISODE solve. The same pathology lives in the
COUNTERSUBJECT solve, and it is the larger share of the warning census:
the recurring unprepared strong-beat dissonances at statement and
stretto ENTRIES (operator directive 2026-06-18: "episode first, split
CS"). This finding owns the CS side; #0050 and #0051 are its concrete
repros and are re-pointed here.

## Repro

Full (`briefs/full.yaml`, default tunables), the three acceptance seeds.
Entry-region `unprepared_dissonance` warnings, all voices (0,1):

```
seed 42:  4.3, 5.3, 6.1, 6.3 (statement entry bar 4-6); 23.1, 28.1 (stretto)
seed 3331: 5.3, 6.3 (statement); 23.1, 26.1 (stretto)
seed 13:  6.1, 6.3 (statement); 20.1, 29.1 (stretto)
```

plus the entry-region voice_crossings (4.2/4.1/6.1). Each is the
countersubject forming a 2nd/7th (or persistent crossing) with the
FIXED subject on a strong beat. The subject is frozen (v8 generator);
the CS is solved against it.

## Root cause (shared with #0054)

The offending CS degree is a pinned knot in the CS solve -- part of the
transformed kopfmotiv prefix or a contour-locked knot -- so it has one
legal pitch level and no soft cost (the #0036/#0050
`strong_beat_dissonance_penalty`, wired but inert) can move it. This is
the #0054 mechanism (`episode_solver.py:996` analogue) in the CS solve:
prevention must move into the CS knot derivation (where the prefix /
contour-locked degrees are set), not a weight. D010: the generator must
not pin a degree that R015 forbids against the fixed subject on a strong
beat.

D012 scoping: a non-cadential strong-beat CS attack is downgraded to a
warning, so Step 2's hard consonance gate does not reject it (#0051) and
the #0036 price is inert (#0050) -- the dissonance falls between the two
nets. The fix is cost-free prevention at the knot, not a hard veto over
a fixed-subject region (which would empty the feasible set, the #0032
precedent).

## Direction

In the CS knot derivation (the kopfmotiv-prefix transform and the
contour-lock), when a knot degree lands on a strong-beat onset coincident
with a sounding subject degree, reject a level that forms an R015
strong-beat dissonance (2nd/7th, and the register-dependent 4th where the
CS is the lower voice) or a persistent crossing with the subject, and
pick the nearest legal level. Deterministic, planner-side (A005). Mirror
the episode-side #0054 knot_safe technique
(`episode_renderer._decouple_locked_knots`).

## Diagnostic narrowing (2026-06-18, probe)

Empirically confirmed the clangs are pinned, NOT free-body:
- Probe: dropped the simultaneous-attack skip at `solver.py:832` AND set
  `strong_beat_dissonance_penalty = 60`, then regenerated Full seed 42.
  The entry-region warnings (4.3, 5.3, 6.1, 6.3, 23.1, 28.1) were
  **unchanged**. An active, simultaneous-attack-covering solve term moves
  nothing -> the clanging CS degrees are constants in the CS solve, not
  variables. This rules out "drop the skip + weight" as the fix (the
  #0050 inertness, now confirmed for the statement entries of #0051 too).
- Seed-42 clangs are a mix: P4 (4.3 F4/C4, 5.3 D5/A4) and 2nd (6.1
  F5/E4, 6.3 D5/C4). The CS (voice 0) sits BELOW the subject; the P4 is
  the lower-voice 6-4 dissonance the checker flags. `_adjust_for_consonance`
  (`transform.py:246`) already treats class 3 (the 4th) as unsafe and
  adjusts prefix strong beats, yet these survive -- so the pin is either
  beyond the kopfmotiv prefix or `_adjust` is giving up under its
  `PITCH_ADJUSTMENT_MAX_FRACTION` (1/3) cap or its single-step /
  contour-preserving search. The next step is to INSTRUMENT the CS solve
  for seed 42: which solver indices are constants (prefix vs other pin)
  at onsets 0.5/1.5/2.0/2.5 (the generation-frame equivalents of the
  entry clangs), and whether `_adjust_for_consonance` returns an adjusted
  prefix or bails. The fix follows that answer: extend `_adjust` (raise
  the cap / widen the search) if the pin is the prefix, or move
  consonance into whatever else pins the body.

## Diagnostic 2 (2026-06-18, instrumented generation) -- PREMISE CHALLENGED

Temporary logging inside `generate_countersubject` (after the solve),
computing cs-vs-subject strong-beat verticals in the GENERATION frame for
Full seed 42, reported: `plen=0` (NO kopfmotiv prefix survived -- the CS
is solved fully free, not pinned) AND an EMPTY clang list (no 2nd/4th/7th
between cs1 and the subject at any strong beat in the generation frame).

So the generated countersubject is CONSONANT with the subject as
generated, and is not prefix-pinned. The entry clang is therefore NOT
CS knot-pinning -- it is introduced at the ENTRY, where `_line_for_voice`
(`entry_planner.py:337`) hands the renderer cs1's DEGREES and
pitch-levels but NOT cs1's generation rhythm. If the entry plays cs1's
degrees against the subject on a different rhythmic alignment than the
one the CS was validated under, consonant generation-frame verticals
become strong-beat clangs at the entry.

This redirects the fix away from the CS solve (this finding's title) and
toward the ENTRY alignment: confirm whether the entry applies cs1's own
durations (preserving the validated alignment) or a substitute rhythm,
and restore the generation-frame alignment. CAVEAT: the probe was hasty
(two generate_countersubject calls, n=10/n=9; confirm which is the pair's
final cs1 and re-verify the onset logic) before committing to this
redirect. The stretto clangs (#0050) are a SEPARATE mechanism --
subject-against-subject at the stretto offset (both stretto voices play
subject_degrees, `entry_planner.py:348`), fixable only via the stretto
delay, not the CS at all.

## Falsifiable fixture

A CS-knot-construction test that feeds a subject whose concurrent
strong-beat degree would force a 2nd/7th at a pinned CS knot and asserts
the knot is re-pitched to a consonant level -- plus a companion proving a
clean subject/CS pair is left untouched (the constraint must not
over-fire and distort consonant counterpoint).

## Re-disposition

#0050 (stretto CS clangs) and #0051 (entry simultaneous-attack clangs)
re-point from `blocked_by: [54]` to `blocked_by: [56]`. #0044 (episode
crossing) and #0052 (episode strong-beat) stay on #0054 (episode-side).
