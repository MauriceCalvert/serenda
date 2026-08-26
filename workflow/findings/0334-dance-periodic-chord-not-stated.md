---
id: 0334
slug: dance-periodic-chord-not-stated
severity: medium
disposition: wontfix
scope: src/composition_model/periodic.py
rules: []
blocked_by: []
---

# The dance (periodic) render path still throws `chord_not_stated` / `unrooted_arrival` — the
# RootPin guarantee never reached it

The RootPin work (`root_pin.md`, landed @e6b2b157) makes the chord root and its quality tones
**stated by construction** on the PRELUDE path (`device_schedule` / `prelude_arch`), driving
`chord_not_stated` to 0 there. The DANCE path renders through a different model
(`composition_model/periodic.py`, the `SeedForm`/`KeyJourney` shape), and that path never got the
guarantee, so the same class survives on dances. Filed now (thorny-issues handoff, mechanical
debris item: "verify the dance interior `chord_not_stated` died with #0314/#0329; if not, file it —
it currently has no owner"). It did NOT die.

## Repro (`compose`, 2026-08-26, `master` @36fcede5)

```
compose --genre bourree  --seed 50   # bourree / A  / 16 bars
compose --genre sarabande --seed 55  # sarabande / Cm / 32 bars
```

| piece | bar | fault |
|---|---|---|
| bourree A/50   | 14 b3 | `chord_not_stated` — ii of A: plans D F# B, D F# B never sound in b14 b3-4 |
| bourree A/50   | 15    | `chord_not_stated` — V of A: plans E G# B, E G# never sound in b15 b1-2 |
| sarabande Cm/55| 25    | `chord_not_stated` — ii of Cm: plans D F G#, D F never sound in b25 |
| sarabande Cm/55| 32    | `chord_not_stated` — V of Cm: plans D G B, D G B never sound in b32 b1-1.5 |
| sarabande Cm/55| 32    | `unrooted_arrival` — structural V arrival, lowest note is C not the root G (inverted) |

## Root cause (to trace)

Same shape as the pre-RootPin prelude/invention defect: a fixed melodic/figural cell is laid
against a moving planned harmony, and the moving chord's root and quality tones are not guaranteed
to sound within their span. The RootPin states them by construction on the prelude path; the
periodic model's realisation does not carry that construction. The `unrooted_arrival` at
sarabande b32 is the arrival-specific face of the same gap — the structural dominant is planted
inverted (bass C, not root G).

## Not a fix target

Do NOT add a checker exemption (the corpus refuted statement exemptions: Bach states the root
100%, the essentials within the same quarter-note span). The fix ports the RootPin construction
(or an equivalent stated-by-construction guarantee) onto the periodic/dance realisation. Design
against the corpus first; it is a texture change on the dance path → ear-gated (E003). Its own
session.

## Resolution

WONTFIX — operator ruling 2026-08-26. After two days of diminishing-returns whack-a-mole
toward error-free pieces, the operator closed the entire open-findings queue and demoted the
harmonic-plan checks (`chord_not_stated` / `unrooted_arrival`) from error to warning:
"perfection is not reachable." No code change for this finding. Reopen only on an explicit
operator decision to resume this specific problem.
