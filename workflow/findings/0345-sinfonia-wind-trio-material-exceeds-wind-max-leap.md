---
id: 345
slug: sinfonia-wind-trio-material-exceeds-wind-max-leap
severity: medium
disposition: implemented
scope: subject_generator, playability
rules: [E010]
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

## Progress — Tier-1 static gate landed (`s/consort-admits`)

`src/subject_source_admits.py::consort_admits(row, instruments, mode)` computes the STATIC
(closed-form) half of consort validity: each subject/CS/CS2 line's largest **internal** leap
must fit the consort's strictest actuator `max_leap`, and its **span** must fit the narrowest
compass. Wired into `_select_row` (`subject_source_dcp.py`): when the brief binds a real
per-voice consort (`brief.instrumentation is not None` -- a keyboard consort is a no-op, so
2-voice/harpsichord draws stay byte-identical), the seed pool is filtered to consort-playable
rows before the `seed % len(pool)` index, so the seed never lands on an internally-unplayable
subject. Measured effect on the wind trio: seed 7 went 3 physical_leap errors -> 0 (its lone
remaining error is an unrelated `span_boundary`); seed 1 went 7 -> 3.

This is NECESSARY, not sufficient. STILL OPEN, and what keeps this finding open:
- **Seam leaps** (statement->statement, entry->entry): arrangement-dependent (the exordium
  dodge octave-shifts to reduce them, `seam_max_leap` #0150), NOT a pure subject property, so
  deliberately excluded from the necessary filter. Some `physical_leap` faults remain from these.
- **Developability** (Tier 3): the episode two-voice solve is a search, not a formula; the
  filter cannot pre-empt it (e.g. seed 42 still fails, at a different subject/bar).
- A proper `max_leap <= 12` **re-sweep** of the 3-voice library (so the library itself only
  holds wind-playable rows) rather than filtering an existing harpsichord-swept pool.

## Context

Filed on operator ruling (2026-08-30): land the register-overlap fix + the stepped-trio
voicing, and carry the wind-playability / E010-clean audition as separate work. The register
fix and voicing are on `s/nvoice-register-bands`. The alternative keyboard voicing
(`harpsichord3`) remains available but needs the N-voice register authority
(`register_authority.md` 6.8) instead.

## Resolution — retired by excision (operator ruling 2026-08-31, `s/excise-max-leap`)

The operator ruled the physical per-instrument leap ceiling a mistake and excised the whole
concept: `actuators[].max_leap`, `Instrument.physical_max_leap`, `VoiceCapability.max_leap`,
the checker's `physical_leap` fault (and its counterpoint-solver law), and every reseat/filter
keyed to them are gone. The wind trio's "harpsichord-shaped" leaps are therefore no longer
faults — the E010-clean-for-winds concern under this criterion is void, and every symptom this
finding lists (`bar 2: physical_leap ... exceeds ... 12`, etc.) is a fault kind that no longer
exists.

The **span/compass** half of `consort_admits` (the "Progress" section's landed gate) **survives**:
`consort_admits` is now compass-only and still filters rows whose span exceeds the narrowest
consort actuator, so the register-overlap fix and the stepped-trio voicing are unaffected. The
residual `span_boundary` error the "Progress" section mentions for seed 7 is a **different** fault
kind, out of scope here — if it still blocks audition it needs its own finding.

Closed as **retired-by-excision**, not fixed.
