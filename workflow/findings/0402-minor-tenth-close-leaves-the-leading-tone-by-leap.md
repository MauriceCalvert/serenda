---
id: 402
slug: minor-tenth-close-leaves-the-leading-tone-by-leap
severity: medium
disposition: open
scope: cadence templates (data/cadences/templates.yaml, final_neighbour / final_ninth tenth voicing)
rules: [D012, R014, D010]
blocked_by: []
---

# The minor tenth close leaves its leading tone by a leap

Filed 2026-09-15 by operator ruling ("file it, own session"), from the #0393 Bob -> Chaz checkpoint
on sarabande Am/1003.

## Problem

In every minor tenth close, the soprano leaves its leading tone 7 by a LEAP up to the third 3. It
does not resolve to the tonic.

- **Under a minor third** the leap is a diminished fourth (A minor: G#4 -> C5).
- **Under a Picardy major third** it is a perfect fourth (G#4 -> C#5).

**Where it comes from.**
- `final_family.yaml` `land_3` draws the tenth close (`close: tenth`) on the `final_neighbour`
  template, whose soprano is 1-7-1.
- `cadence_render_pipeline._substitute_degrees_octaves` replaces an IAC's final soprano degree with
  3. So the degree-7 note is always followed by a leap to degree 3.
- `final_ninth`, the other `land_3` template, reaches its 3 from 5. It is in scope as the tenth
  close's other voicing, not as a second carrier of the leap.

**Exposure.**
- **4/4 already did this.** Bourrée Am/1003 sounds G#4 -> C5 identically before and after #0393.
- **#0393 brings it to triple metres.** The grid's dominant now starts on the template bass's degree-5
  onset, so the triple-metre tenth closes spell the raised 7 too. Replaying the minor `authentic`
  final draw over seeds 1000-1999: 84 of 1000 minor dance draws carry the diminished fourth (the tenth
  with a minor third), and 98 of 1000 the Picardy perfect fourth.
- Before #0393 those triple-metre closes had no leading tone at all, which was #0393's defect.

**Not flagged.** The checker reports 0 errors, and no rule reads a melodic diminished interval.
D012 requires leading-tone resolution at an authentic cadence; R014 ranks a diminished leap as an
ugly melodic interval.

## Repro

After #0393:

```
.venv\Scripts\python.exe tools\compose.py --genre sarabande --home-key Am --seed 1003 --no-pdf --out <dir>
```

- **Sarabande Am/1003** (minor tenth): the soprano's G#4 at bar 20 beat 2, over E2, leaps a
  diminished fourth to C5 over A2 at bar 21 (bass D2 E2 at bar 20).
- **Sarabande Am/1022** (Picardy tenth): bar 23 G#4 -> bar 24 C#5, a perfect fourth.
- **Bourrée Am/1003** (4/4 minor tenth): the final tenth close sounds G#4 -> C5, unchanged by #0393.

## Fix sketch

1. **Measure first** how Bach's two-voice tenth finals approach the tonic third. Read `data/mined`
   first, `canonical.db` only as the fallback. Establish which soprano lines reach 3 over the bass's
   5 -> 1, and whether the 7 resolves to 1 before the third arrives.
2. **Fix the template at source**, not the checker (D010: generators prevent, guards detect). That
   means the tenth voicing of `final_neighbour` / `final_ninth` in `data/cadences/templates.yaml`,
   together with the IAC substitution that turns 1-7-1 into 1-7-3.
3. **Respect the constraint already recorded** in the `land_3` comment in `final_family.yaml`: a
   bespoke 1-2-3 soprano parallels the bass 4 -> 5 in fifths, and `cadenza_composta` throws an
   unprepared dissonance as a suspension-less final.

## Why its own session

The operator ruled it its own session on 2026-09-15.
- **It needs a corpus measurement before any design.**
- **It changes the final soprano line** of every tenth close drawn from the template, in every metre.
- **It is outside #0393's scope.** #0393 only moved the harmonic rhythm; this is the `land_3` soprano
  clausula's own design.
