---
id: 406
slug: invention-am-close-leading-tone-in-a-iv-slot
severity: medium
disposition: open
scope: cadence / planner.harmonic_planner (the close's grid slots)
rules: [E010, R014]
blocked_by: [346]
---

**Blocked by #0346 (2026-09-16).** `s/f0346-exact-bars` (`c572e9d3`, committed, due to land next) rewrites how every
genre's close is planned (`cadence_planner`, `cadence_final_draw`, `formal_planner`, `genre_length`). Bar 35 of this
36-bar piece sits in that close, so its errors may move or vanish once #0346 lands, and a fix made before then would
collide with it. Re-run the repro on master after #0346 first.

## Problem

The plain invention in A minor at seed 1003 carries two checker ERRORS near its close, so it is not fit for
audition (E010). Both are `unwarranted_chromatic` in the bass at bar 35:

- beat 2: "the chromatic G#4 is unwarranted in the iv (PD) slot of A minor";
- beat 2.5: the same G#, an octave lower (G#2).

The rendered bass plays the leading tone where the harmonic grid still plans iv.

## Analysis (2026-09-16, read from the result object; worktree `f0384-invention-chord-quality`,
`output\f0406_probe\read_close_grid.py`)

**The close is a RETRIEVED final:** `plan.cadences[0].retrieved` is BWV 543, a 2-bar window, reduced to 2 lines for
this two-voice piece, resolving at bar 36.

**The bottom line is spliced.** The retrieved bottom line reads midi [41, 50, 68, 47, 44, 47, 33]. The rendered bass at
bar 35 is F (beat 1), D (1.5), G#4 (2, a 16th, midi 68), B2 (2.25), G#2 (2.5), B2 (2.75), then A1 from beat 3, held 3/2.
The G#4, two octaves above the D before it, is not a bass note. It is an upper voice's note that the two-voice strata
reduction (`finals_geometry.strata_from_window`, n=2: top and bottom sounding pitch per attack) took as the lowest
sounding pitch where Bach's lower part rests. That is exactly #0394's first layer, found on invention C/1000 with
BWV 990: this is a second seat of it.

**The grid judges the gesture against the wrong harmony.** The planned slots are iv (A D F) at bar 35 beats 1-2, V
(B E G#) from bar 35 beat 3 through bar 36 beat 2, and i from bar 36 beat 3. The gesture states the dominant inside the
planned iv half and arrives on the tonic (the held A) a bar and a half before the planned i. `c7ada6da` (#0393) made a
STAMPED cadence's grid follow its template bass, and deliberately kept a retrieved final's fixed half-bar annotation.
So the checker reads Bach's leading tone against a planned iv and reports `unwarranted_chromatic`. #0394 does not name
this layer: even an unspliced retrieved bass would be judged against the half-bar annotation.

**So two roots, both upstream of this piece:** the strata splice (#0394, layer 1) and the retrieved final's grid
annotation, which ignores the gesture's own harmonic rhythm. Neither is #0393's triple-metre template bass.

## Repro

On master `a7a0b4ff`, identically with and without #0384's chord-quality draw:

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key Am --seed 1003 --out output\invention_am_1003
```

The `.trace` dashboard reports `Faults: 2 error(s)` with the two lines above.

## Coverage

Found 2026-09-16 while composing #0384's A/B (invention A minor, seeds 1000-1004). Of those five convention seeds on
master, 1000 and 1001 compose clean, 1003 carries these errors, and 1002 and 1004 are refused in their episodes (#0377's
class). Other keys, seeds and genres sharing the close are unmeasured.

## Why its own session

It is an error-level fault in a shipped genre's close, probably one of #0393's family in duple metre. It needs its own
reading of the grid against the template and its own confirming composes, apart from #0384's harmony A/B.
