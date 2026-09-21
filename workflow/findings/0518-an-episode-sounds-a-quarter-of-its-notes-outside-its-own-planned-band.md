---
id: 518
slug: an-episode-sounds-a-quarter-of-its-notes-outside-its-own-planned-band
severity: medium
disposition: open
scope: episode.render_certified_arpeggio (_register_frame / _interpolated_centre), driver_pipeline (the seam pitches it is handed), register_authority.md S3 and S7 item 5
rules: [L025]
blocked_by: []
---

# An episode's carrier takes its register from REALISED notes, which is the one seating the register design rejects by name

## What this finding first said, and why it was wrong

Filed as *"27% of an episode's notes fall outside the register band its own planner handed it"*,
calling that an overflow. **The premise is wrong: the carrier is not handed that band.**

`render_certified_arpeggio._register_frame` says so in place, and it is a deliberate decision with
an ear behind it:

> It is the voice's register at the episode's boundaries, interpolated across the episode by the
> rep's position: from the ARRIVAL pitch (the voice's own last note before the episode) to the
> DEPARTURE pitch (its own first note in the next stamp) ... **And not the episode's own register
> centre alone: that is one number per episode, predecessor-blind, and pinning every episode to it
> flattens the register's travel and opens cliffs where the surrounding entries sit high** (Bob,
> 2026-09-02).

`EpisodeSpec.register` is only the FALLBACK, for a voice absent from both seams. The band the
carrier actually voices its chords in is `_interpolated_centre(arrival, departure, ...)` plus or
minus `_BAND_REACH_SEMITONES = 6`, held inside the voice's COMPASS -- not inside the band.

So the 26% is not an overflow. It is the carrier correctly doing what it was built to do.

## The real defect

`driver_pipeline` builds those endpoints from **`all_notes`**:

```python
arrival=_voice_pitches_before(notes=all_notes, boundary=ep_start),
departure=_voice_pitches_within(notes=all_notes, start=next_stamp.start, end=next_stamp.end),
```

They are REALISED pitches, read back out of the rendered stream. That is
`register_authority.md` S7's rejected alternative **5, "Realized-feedback seating"**, verbatim:

> *(renderer reads the predecessor's notes and adapts its seat). Harm: re-imports render-time
> decision-making (R2/A005 breach), and it is `_thread_bar_octave` again -- the deleted repair
> whose tombstone names the pattern. The plan must own the octave (L025); the renderer proves,
> never chooses.*

That rejection was registered 2026-08-27; this seating landed 2026-09-02, five days later, on its
own ear evidence, and nothing noticed the two met. The code's own L028 justification calls them
"two **planned** seam pitches" -- they are not planned, and that word is corrected in this commit.

**The ear is not the thing in dispute.** Bob's 2026-09-02 verdict was about the RESULT -- a
register that travels with the music instead of sitting on one number per episode -- and that
result is right. What is wrong is the MECHANISM: the same interpolation can be stated from the
PLAN's own seats, which the register DP's span chain already holds, and then the octave is
authored rather than read back (L025).

## Measured

Twelve pieces, `invention` x C, G, Am, Dm x seeds 1000-1002 on master `23761dcc`; each episode bar
attributed to the realiser the trace names for its reps, against the episode's own planned band:

| realiser | bar-voices | notes outside the episode's own band |
|---|---|---|
| **certified arpeggio** | 330 | **29%** |
| transform rep | 26 | 10% |
| all episode bar-voices | 440 | **26%** (84 of them in mixed-realiser bars) |

The arpeggio is 330 of the 356 apportioned bar-voices and carries the whole effect, exactly as its
own docstring predicts. The transform reps' 10% is a separate, much smaller question.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key C --seed 1000 --out output\f0518 --no-pdf --mechanical
```

The `.trace`'s `L2 Episode` lines now carry the planned band (`band v0=(62,74) v1=(48,58)`) --
added in this commit, because the one register bound the episode planner produces was written
nowhere a reader could hold it against the notes, which is half of why this went unmeasured. The
`L2e Episode bar N (rep R, ...): realised by ...` lines name each rep's realiser.

## What this changes about S3

`register_authority.md` S3 says the episode's register is "planned per-span from the script". This
measurement says what that has to mean, and it is not what this finding first assumed:

- **Not "place the band better".** The band is not what the carrier follows, so a better-placed
  band would move the fallback and nothing else.
- **State the INTERPOLATION in the plan.** The carrier's band should run from the previous span's
  planned seat to the next span's, by the rep's position -- the same shape it has today, with the
  endpoints taken from the DP's chain instead of from `all_notes`. That removes the S7 breach,
  keeps the behaviour the ear approved, and makes an episode's window statable at plan time, which
  is what #0515's remaining half needs.
- **The plan-time window then follows for free**, and the residual against it is the honest measure
  of the carrier's own spread rather than of a bound nobody was using.

## Why its own session

It changes where every episode's register comes from, so it moves notes in every imitative genre
and goes to Bob and then the ear. And it needs one design decision first: the DP's window is
per-candidate while an interpolated band is per-TRANSITION (it depends on both neighbours' seats),
so either the window becomes transition-dependent or the episode takes the union of its endpoints'
bands. That is a real choice with a measurement behind it, not a detail.
