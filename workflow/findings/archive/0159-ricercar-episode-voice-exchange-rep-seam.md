---
id: 0159
slug: ricercar-episode-voice-exchange-rep-seam
severity: medium
scope: composition_model/imitative / episode
rules: [L003]
disposition: wontfix
blocked_by: []
---

> **Shelved 2026-07-12 (operator): ricercar abandoned — "tried hard but failed."**
> The episode rep-seam reseat below DID ship (`reseat_rep_seams`), but ricercar as
> a genre is off the operator publish path and is not being pursued further, so this
> finding is closed `wontfix` (its residual register bug #0160 likewise). The shipped
> fix stays in the tree; nothing more is owed here. Reopen only if ricercar revives.

# ricercar overshoots the physical leap ceiling at an episode voice-exchange rep seam

Sibling of #0150 (which fixed the exposition and final-cadence seams). After that
fix `ricercar` still carried one `physical_leap` error at an EPISODE-INTERNAL seam
-- a different seam class in a third renderer, flagged out-of-scope in #0150's
Resolution and fixed here.

## Repro

```
python tools/compose.py --genre ricercar --home-key Dm --seed 42
```

Before the fix, at bar 33 (voice 1):

```
[error] physical_leap at 33/4 voices=(1,): leap 46->76 = 30 semitones exceeds the
        instrument's physical ceiling 24 on voice 1
```

## Cause

The episode renders its texture as a series of repetitions. A voice that alternates
LEADER (its upper line, high register) and FOLLOWER (its lower line, pushed down by
the uncross shift) across repetitions -- the voice-exchange device -- has its octave
chosen per repetition from the arc register plus the uncross shift, with **no
continuity across the repetition boundary**. So a voice swinging between the two
roles can jump more than the actuator's physical leap ceiling at a rep seam (L003,
the checker's `physical_leap` fault), stranding its actuator.

## Resolution

New pass `reseat_rep_seams` (`src/episode/render_rep_reseat.py`), wired into
`render_episode` (`src/episode/episode_renderer.py`) after the repetitions are built
and before finalise. It walks each structural voice across the completed reps and,
wherever the voice's first note in a rep leaps past the ceiling from its last note in
the previous rep, shifts that rep's **whole line** by whole octaves to bring the seam
within reach -- register continuity (#0015), preserving the line's internal intervals
(L025). It re-renders from the shifted opening octave, never a patched pitch (D008).

Consistent with #0150's principle and its `driver_cadence_reseat` sibling:

- Gated by the SAME `VoiceCapability.max_leap` the checker enforces (read from
  `scoring.voice_capability(voice)`, never a hardcoded `24`, L017).
- Fires ONLY on a breach, so an episode with no over-leaping rep seam is
  byte-identical.
- Where no whole-octave shift both fits the voice compass AND closes the seam, it
  leaves the seam for the checker to report rather than faking a fix (no silent
  fallback).

## Verification

On the true master base (measured after de-contaminating the worktree -- see the
incident note below), `ricercar --home-key Dm` `physical_leap` errors drop from the
baseline: seed 42 **2 -> 0**, seed 1000 **2 -> 1**. It is 0 `physical_leap` on the
valid renders {42, 3331, 7, 1001}. `canzona --home-key Dm --seed 42` is a second
instance of the SAME rep-seam class (voice 1, `74->48 = 26`) and is also closed
(1 -> 0). The four other imitative genres -- `fughetta`, `fantaisie_canon`, `fugue`,
`invention` -- remain 0 `physical_leap` at Dm/42, byte-identical (the reseat is a
no-op on a clean episode). Falsifiable regression coverage in
`tests/imitative_seam_leap_test.py` (`check_ricercar_rep_seam_within_ceiling`, seeds
{42, 3331}): pre-fix the ricercar/42 case FAILS with the `leap 46->76 = 30` above.

## Known residuals (NOT this seam class -- a pre-existing register bug, see #0160)

The residual `physical_leap`s on `ricercar --seed 1000` (voice 0, `81->53 = 28`) and
`--seed 13` (voice 1, `79->53 = 26`) are NOT more of this rep-seam class: they sit
INSIDE a pre-existing voice-0 register bug -- voice 0 wanders out of the harpsichord
range (e.g. seed 1000 puts voice 0 at pitch 91, above the 89 ceiling; seed 13 carries
344 `range` faults). The leap and the `range` faults share that root cause, so a
post-hoc reseat cannot honestly clear them (it would leave out-of-range notes). Filed
as the OPEN root-cause finding **#0160**. `fugue --seed 1000` overshoots at an
episode -> development-entry boundary (the entry gate is blind to the preceding
episode and to `voice_max_leap`); a #0150 sibling, also tracked under #0160's scope.

## Incident note

During isolation testing an agent ran `git stash push -- <untracked>` (which silently
created no stash) then `git stash pop`, wrongly applying the preserved
`s/idiom-chromatic` stash into the worktree (conflict markers + foreign staged
changes). The stash was left intact; the fix was reconstructed clean on a fresh
worktree off master. An earlier "ricercar clean on {13,42,3331}" reading was taken in
the polluted tree and was wrong -- corrected above.
