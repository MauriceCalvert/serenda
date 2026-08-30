---
id: 345
slug: sinfonia-wind-trio-material-exceeds-wind-max-leap
severity: medium
disposition: open
scope: subject_generator, playability
rules: [E010, L003]
blocked_by: []
---

## Problem

The sinfonia is now voiced as a stepped wind trio (`data/consorts/sinfonia_trio.yaml`:
flute / bass-recorder-as-middle / bassoon), which fixed the register-overlap crash
(`s/nvoice-register-bands`). But the composed pieces are **not E010-clean**: the checker
reports `physical_leap` errors on every audition-candidate seed.

Root cause: the 3-voice subject library (`data/counterpoint/subjects/4-4_1bar_bar_3v/`) was
swept for the **harpsichord** (`data/instruments/harpsichord.yaml` `max_leap: 24`), so its
material carries leaps up to a major-tenth-plus. The **winds** cap at `max_leap: 12`
(`flute_concert` / `recorder_bass` / `bassoon`), so those leaps are physical-playability
faults on the trio. This is structural, not seed-specific.

### Repro

From the worktree (BLAS caps per runbook §0):

```
.venv\Scripts\python.exe tools\compose.py --genre sinfonia --seed 7 --out output\lab
```

Composes 18 bars, but the checker reports (e.g.):

- `bar 2: physical_leap (soprano) -- leap E4 -> F#5 = 14 semitones exceeds the instrument's
  physical ceiling of 12`
- `bar 10: physical_leap (voice 2) -- leap G2 -> D4 = 19 semitones exceeds ... 12`
- `bar 13: physical_leap (voice 2) -- leap C3 -> F#4 = 18 semitones exceeds ... 12`

Seeds 1, 3, 1000, 1001, 1005 all compose but carry 3-14 such errors; the material is
harpsichord-shaped.

## First step (own session)

Diagnose whether the >12 leaps are **subject-internal** (the certified triple itself leaps
>12 -> needs a wind-playable re-sweep of the 3-voice library with a `max_leap <= 12` constraint
in `dcp_subject_search`) or **seam/development artefacts** (the exposition octave stack or the
episode transposition open a >12 seam -> tighten the placement to respect the carrying
actuator's `max_leap`, which the exordium collision dodge already half-does via
`seam_max_leap`, #0150). That diagnosis decides the fix.

Only when the surface is error-clean (E010) does the sinfonia proceed to Bob -> Chaz -> ear.

## Context

Filed on operator ruling (2026-08-30): land the register-overlap fix + the stepped-trio
voicing, and carry the wind-playability / E010-clean audition as separate work. The register
fix and voicing are on `s/nvoice-register-bands`. The alternative keyboard voicing
(`harpsichord3`) remains available but needs the N-voice register authority
(`register_authority.md` 6.8) instead.
