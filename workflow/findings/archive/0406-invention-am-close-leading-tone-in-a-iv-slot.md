---
id: 406
slug: invention-am-close-leading-tone-in-a-iv-slot
severity: medium
disposition: implemented
scope: cadence / planner.harmonic_planner (the close's grid slots)
rules: [E010, R014]
blocked_by: []
---

**Blocked by #0425 (revised 2026-09-16).** #0346 has landed.
- **#0394 settles the splice half.** It landed on master at `ce5e8b71` (closed `9b71e7b1`, on principle
  after an inconclusive blind A/B).
- **What remains is one error:** the G#2 at bar 35 beat 2.5.
- **#0425 is a candidate root of that error.** BWV 543's stored window is half a bar off the corpus
  barline. Re-read the grid half only after both land.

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

## Update 2026-09-16 -- #0394 settles the splice half; the grid half remains

**The splice half is settled, confirmed on the branch.** On `s/f0394-close-strata` a two-voice close reads
Bach's landing voices (`finals_geometry.landing_voice_lines`), not the n=2 strata. BWV 543's bass is then the
pedal's own line: F2, D3 (held 3/16), B2, G#2, B2, A1.
- Composed once on each side (`output\f0394\A` and `B` of the since-pruned worktree, kept in the main checkout at
  `output\pruned_worktrees\f0394-close-strata\f0394\`), invention Am/1003 changes only in bar 35.
- The G#4 at beat 2 is gone, and so is its error: **2 errors become 1.**

**The grid half remains: the G#2 at beat 2.5.** It is Bach's own pedal G#, the dominant's leading tone,
judged against the planned iv half of bar 35. The #0394 analysis adds a fact to the second root named above.
- **BWV 543's stored window starts half a bar off the corpus barline** (#0425: the window is cut back from
  the restored final chord, not from a barline).
- **So Bach's metre sits half a bar late against ours.** His dominant beat, the G#2 and B2, falls in our
  bar 35's first half, and his pedal A1 arrives on our beat 3. The fixed half-bar annotation
  (iv | V V | i) is set against a gesture displaced by half a bar.

**Two candidate roots now stand for the remaining error.** Either can explain it:
- the retrieved final's grid ignores the gesture's own harmonic rhythm (the analysis above);
- the window phase (#0425).

Re-running the repro after #0425 re-anchors the window will tell them apart. Until then this finding is
blocked on #0394 (to land) and #0425.

## Update 2026-09-17 -- a second key: invention Em/1105

Once #0464 let invention Em/1105 through its exposition (branch `s/exposition-seat`), its only checker error is this
class: `bar 36 beat 2: unwarranted_chromatic (soprano) -- D#5 in the iv (PD) slot of E minor`. The trace plans bar 36
as `iv | V` and bar 37 as `V | i`; the close's upper line sounds the leading tone D#5 at beat 2 of the iv half, over a
bass C3 that moves to D#3 at beat 4. Same shape as Am/1003: a dominant tone of the retrieved gesture judged against the
fixed half-bar iv annotation. Repro (after #0464 lands):

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key Em --seed 1105 --out output\f0406_em1105 --no-pdf --mechanical
```


## Resolution (2026-09-21) -- closed by #0425's re-cut; both seats compose error-clean

#0425 landed on `s/f0425-finals`: all 405 stored endings are re-cut ON THE BARLINE, off the
movement's own bar grid. BWV 543's window was one of the 584 that opened off one, and its stored
gesture moved (17 verticals to 25). Re-running both of this finding's named repros on that branch:

| repro | before | after |
|---|---|---|
| `invention --home-key Am --seed 1003` | 2 errors, then 1 once #0394 landed | **36 bars, 0 errors**, 4 warnings |
| `invention --home-key Em --seed 1105` | 1 error (`D#5 in the iv (PD) slot`) | **37 bars, 0 errors**, 5 warnings |

**And the fault class is absent from the population.** A 48-piece census across every genre that
borrows a Bach close (invention, duetto, prelude, toccata_prelude, sinfonia and canon, at C and Am,
seeds 1000-1003) carries **zero** `unwarranted_chromatic` of any severity in its traces, on either
side of the re-cut. Run both ways on the same code, it goes from **42 error-clean to 47 of 48** --
invention Am/1003 is one of the five that flip -- and the single remaining error is a pre-existing
`literal_repeat` in invention C/1001's last body bar, byte-identical on both sides.
(`canon_engine` is not in the census: one compose exceeds a 15-minute budget, and the closed canon
family's retrieved-close path is covered by `canon`.)

**Which of the two candidate roots it was is no longer separable, and that is recorded rather than
guessed.** The finding named two: the window PHASE (#0425) and the retrieved final's fixed
half-bar grid annotation ignoring the gesture's own harmonic rhythm. The re-cut renumbers the draw
pool as well as moving every window -- #0425 predicted that every retrieved-final piece could draw
a different Bach close from the renumbering alone -- so Am/1003's close is no longer BWV 543's. The
error is gone at both named seats and nowhere in the population, so there is no live case left to
tell the two apart. Closed on the fault, not on a preserved draw: if the grid-annotation root is
real it has no observable seat today, and it would be re-found as a fresh error rather than
inherited from here.
