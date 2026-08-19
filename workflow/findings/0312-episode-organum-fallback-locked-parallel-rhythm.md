---
id: 0312
slug: episode-organum-fallback-locked-parallel-rhythm
severity: medium
disposition: superseded
scope: src/episode/render_repetition_solve.py, src/episode/episode_planner_build.py, src/episode/episode_planner_register.py
rules: []
blocked_by: []
---

# The episode organum fallback renders locked-parallel-rhythm cells with repeated unisons

Operator ear verdict (2026-08-19, audition of the invertibility-reframe demos): *"tdf_1000
has parallel rhythm bars 7-8."* Confirmed and root-caused; **pre-existing** (the reframe is a
selection/recording change and never touches the episode renderer).

## Repro

```bash
python tools/compose.py --genre invention --home-key C --seed 1000 --subject prize_C_0_255 \
  --out output/dbg/organum
```

(`prize_C_0_255` is the subject the `--intricacy tour_de_force` draw picked at seed 1000;
pinning it reproduces the same episodes independent of the ladder.) Bars 7-8 of the MIDI:

- **Bar 7** — both voices lock to the *same* onset pattern (attacks at every beat and its
  second 16th) and the two-note cell repeats **identically 4 times**: v0 = A4·B4, v1 = C3·B2,
  per beat, unchanged.
- **Bar 8** — v0 oscillates C4↔B3, v1 oscillates A3↔B3, hitting a **repeated B3/B3 unison** on
  every beat's second 16th, rhythm still locked.

The compose log names it directly at bars 8/20/33:

```
ERROR episode.render_repetition_solve: Episode bar 8: could not be realised as a clean
two-voice texture. ... The follower was rendered as a leader-shadowing organum line so the
piece still renders for audition (D015); any residual parallel is reported separately by the
checker (#0069/#0054).
```

## Root cause

When `render_repetition_solve` cannot seat the developed subject fragment against its own
leader without a parallel-perfect or an unprepared strong-beat dissonance, it falls back
(D015) to a leader-shadowing organum line. That fallback produces exactly the ear-flagged
symptom: locked/parallel rhythm, a static repeated cell, and repeated unisons. The renderer's
own diagnosis is that the fault is upstream: *"the subject fragment developed at this bar is
not two-voice-developable against its own leader at this register; fix at source (subject
generation / register seat), not the episode renderer."* It is the same "seat the developed
material cleanly" family as the known bar-21 unrooted-arrival residual.

## Why a separate session

This is texture/musicality realisation, ear-gated, in the episode-development subsystem — a
distinct workstream from the invertibility reframe (which only selects and labels subjects).
It needs its own analysis: whether the fragment is un-developable at the drawn register (a
seating/planner fix), or whether the fallback itself should degrade more musically than
organum. It overlaps the D3 voice-exchange-episode deployment work (both must seat a developed
fragment cleanly), so it may be folded there rather than fixed in isolation.

## Superseded — folded into D3 (operator ruling 2026-08-19)

Root-caused with #0313 as **one** fault (the compose-hot-path episode realiser is the legacy
approximate mod-7/strong-beat solver), and folded into the D3 episode-deployment workstream —
**not** fixed in isolation. The unified diagnosis and the D3 acceptance criteria that now carry
this fault are `docs/Tier3_Design/counterpoint_solver_legal_set.md` §13.

Two corrections to the record above:

- **The organum-bar ordinals are volatile.** On the current tip the pinned `prize_C_0_255`
  compose fires the D015 organum ERROR at development bars **16/22/25/28**, not the 8/20/33 first
  recorded, and its bar 16 is not the locked-cell/repeated-unison shape described for bars 7–8 —
  that shape was the *separate* `tdf_1000` ladder audition the operator actually heard, a
  different compose from this pinned subject. Read the mechanism, not the bar number.
- **Both tactical fixes are inadmissible in isolation.** Making the fallback "degrade more
  musically" is forbidden by ruling 2026-07-19 / #0172 (the fallback stays a loud error, never
  cleaned). Tightening the realiser to seat fragments more strictly only *raises* the organum
  rate. The fix is at source: D3 develops episodes from certified two-voice-developable material,
  which makes the fallback unreachable (§13 acceptance criterion 1).
