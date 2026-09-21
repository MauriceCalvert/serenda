---
id: 481
slug: episode-figuration-sounds-above-the-voices-compass
severity: medium
disposition: implemented
scope: cadence.final_seat, cadence.cadence_retrieval (the seat filter), cadence.cadence_gesture_render (the seat clamp), planner.cadence_final_draw
rules: [L003, E010]
blocked_by: []
---

# An episode's figuration sounds above the voice's compass, so the piece carries range errors

## Problem

An invention's closing episode realises its figure above the voice's own compass. `check_piece` reports `range`
(a hard error, E010), so the piece is unfit for audition. L003 makes compass a HARD bound at realisation
("born-in-compass"); the episode figure is not held to it, and it also overshoots the register frame's own planned
apex.

Measured over a 200-piece set (invention 1- and 2-bar, duetto, sinfonia, canon; keys C, G, Am, Dm; seeds 1000-1009)
on master `764aad69` with the re-swept subject library: **122 range errors in 16 pieces, 108 of them soprano, 14
bass.** In 15 of those 16 pieces `range` is the ONLY error -- they would otherwise be clean.

Worked case, `invention --home-key G --seed 1002` (1-bar subject, drawn `subject_C_7_339`):
- bars 36-38, the closing episode, voice 0 sounds a stream of G6/F#6 against its range F1-F6, 8 errors.
- The register frame plans `apex v0=85` (the trace's `R1 Register frame` line); the realised line reaches **91**.
- The same seed on the pre-re-sweep library composed clean: soprano 55-86, bass 47-71. After: soprano 62-91, bass
  38-67. The subject, the entry-octave plan (`L2d Entry ... octaves=`) and the register frame are IDENTICAL in both;
  only the drawn countersubject changed (10 notes spanning 5 steps -> 6 notes spanning 2), and with it the episode's
  chosen figure (`broken_fifth_up` -> `filled_third_up`).

So the countersubject's shape reaches the episode's figure choice and its register, and nothing clamps the result to
the compass. The class is older than the re-sweep (the same 200 seeds gave 6 range errors on the previous library);
the narrower countersubjects the span law produces (counterpoint_solver_legal_set.md sec 20) make it fire far more.

## Repro

From the checkout root (PowerShell), on master at or after `764aad69` with the re-swept library:
```
.venv\Scripts\python.exe tools\compose.py <brief: genre invention, home_key G, subject_length_bars 1> --seed 1002 --no-pdf --out output\f0481
```
The `.trace` ends with `Faults: 8 error(s)` and lists each `range` error with its bar and pitch; `R1 Register frame`
gives the planned apex it also exceeds. The whole 200-piece set is in `output\sgreg_after` (summary in
`summary.txt`), the pre-re-sweep set in `output\pruned_worktrees\sg-register-neutral\compose_before_master_76961d91`.

## Coverage

16 of 200 pieces (8%): invention 1-bar, invention 2-bar and duetto in several keys, and the sinfonia's 14 bass
errors. Canon is unaffected (it deploys no episode figuration of this kind).

## Impact

E010: a piece with any error is not fit for audition, so 15 otherwise-clean pieces are lost to one defect. Fixing it
would leave the re-swept library ahead of the old one on error-clean pieces rather than behind.

## Fix sketch

Find where the episode figure's octave is chosen (`episode.episode_planner_octaves` and the figure realiser that
seats the chosen figure) and hold it to the voice's compass AND to the register frame's planned apex, at source --
never by transposing the result afterwards (D008), and never by dropping the figure (L030: refuse rather than
degrade). Distinct from #0466 (the hands' spacing lurches between entries and episodes, same neighbourhood) and from
#0439 (the operator's ear on invention episodes); both may share the seat this one exposes.

## Resolution -- and a corrected diagnosis

**The title and scope of this finding were wrong.** The faults are in the CLOSE, not an episode.

Root-causing the finding's own worked case (`invention G/1002`, drawn `subject_C_7_339`): the piece
plans `38 bars (36 body + 2 close)`, its last episode ends at bar 36, and every one of its 12 range
errors is in bars 37-38 -- the appended final cadence, whose 23 v0 notes the trace attributes to
`L3 Cadence bar 38`. The register plan shows both voices TACET across those bars, because the close
is appended past the body. The G6/F#6 "stream of figuration" is the retrieved Bach final's own
soprano.

### The root

A retrieved final is Bach's own pitches, so it is never respelled -- it is transposed by a pitch-class
delta and shifted by WHOLE OCTAVES, which is what keeps his spacing and internal chromatic intervals
intact. `cadence_gesture_render._octave_shift` chose that shift on musical grounds and then applied
three safeties, each SINGLE-ENDED: raise until the bass clears its floor, raise until the soprano
clears the top voice's floor (#0316), lower while the soprano is over its ceiling *and* the bass
would stay above its floor. Where two of them disagree the loop simply exits with the gesture still
out of compass.

That is exactly G/1002. The gesture sat at soprano 79-91, bass 38-50, against compasses of 29-89:

| | |
|---|---|
| soprano needs 12k | in [29-79, 89-91] = [-50, -2] -> -12, -24, -36, -48 |
| bass needs 12k | in [29-38, 89-50] = [-9, 39] -> 0, +12, +24, +36 |
| intersection | **empty** |

No whole-octave placement seats it -- although the gesture (53 semitones) is narrower than the
compass (60). The ceiling safety was blocked because dropping 12 would have put the bass at C#1
under an F1 floor. The renderer had no move left; the only place an alternative still existed was
the DRAW.

### The fix

`src/cadence/final_seat.py` is the new authority for where a gesture may sit: the whole-octave
shifts that put every line inside its own voice's compass, read two ways -- one SHARED shift for the
two-voice frame (which moves as one body, and can be stuck where each line alone would fit), an
independent shift per voice for an N-voice draw.

* **The draw filters on it.** `FinalCadenceRequest` carries `compasses` (top to bottom, the per-BODY
  range `voice_compass()` gives -- the bound the CHECKER measures a `range` fault against, not the
  narrower per-hand band), and `_draw_outer_frame` / `draw_voices` pass over an unseatable final and
  walk to the next. Certify what you deploy (L030).
* **The renderer clamps into it.** `_octave_shift` and `_seat_to_compass` keep their musical choice
  -- the gather target, the top voice's floor, #0316, the per-hand band -- and then take the legal
  seat nearest it. A shift already legal is returned unchanged, which is why a close that seats
  cleanly today is not moved.
* `voice_layout.body_compasses` pairs the ordering with the compass in one place (L017).

**Why the pool is not emptied** (measured before coding, over the real vocabulary, harpsichord
compasses): of the fit two-voice finals, **1 of 31** is unseatable in G major and 0 in C, Am, Dm;
**no** three-voice final is unseatable in any of the four. `close_coverage_guarantee_test` now
carries the seat as a dimension and holds it over the whole roster x every affect x both modes x
every offered metre x 4 seeds.

### The measurement

Predicted, then run once: the draw rejects the unseatable final, walks to the next, range errors go
to zero. `invention G/1002` went from **12 errors** to **0** at the same 38 bars and the same 5
warnings, its close seated at v0 66-69 / v1 38-64, both inside 29-89.

A 160-piece sweep (invention, duetto, sinfonia, canon x C, G, Am, Dm x seeds 1000-1009 -- the
finding's own set, less the 1-bar/2-bar split, which #0468 now draws per seed):

| | before (this finding) | after |
|---|---|---|
| range errors | 122 | **1** |
| pieces carrying one | 16 of 200 | **1 of 160** |
| sinfonia bass range errors | 14 | **0** |
| fully error-clean pieces | -- | 144 of 160 |

The sinfonia's 14 bass errors were the SAME class, not episode figuration: the N-voice per-voice
seat, fixed by the same clamp.

### What is left, and where it went

The single surviving error -- `invention C/1009` bar 36, one F#6 a semitone over an F6 ceiling in a
`plain certified arpeggio` -- IS the episode-figuration class this finding described, at 1/122 of
the rate. It is filed as **#0504** rather than kept here, because it is a different subsystem and a
different root, and because leaving it inside a finding whose diagnosis has been corrected would
bury both.

### Tests

`tests/final_seat_test.py` (13 cases). Must-reject fixtures: a line wider than its compass; a line
NARROWER than its compass whose window falls between two octaves (the case the module exists for);
two lines each individually seatable with no shared shift (the G/1002 shape); a mismatched compass
count; clamping with no legal seat. The guarantee is end to end over the real vocabulary and the
real renderer -- 9 keys x 5 variants x both voice counts, every rendered note inside the compass the
checker gates on -- plus a check that at least one real final IS unseatable and is never drawn, so
the guarantee cannot pass vacuously.

Docs updated in the same commit: `unified_close.md` (seatability as a draw filter, the clamp),
`Tier4_Specs/cadence_renderer.md` (what `scoring` now supplies), `src/cadence/_readme.md`.

## CORRECTION, same day: a follow-on fault in the fix, and two wrong numbers

The commit above (`082c2f60`) carried a defect of its own and two misreported figures. Both are
corrected here rather than quietly; the commit message on `082c2f60` still has the wrong numbers
and cannot be rewritten (it is on `master`), so **this section supersedes it**.

### The follow-on fault

`render_retrieved` computed the SHARED seat clamp for every draw, including the N-voice path that
never reads it. An N-voice gesture seats each voice independently, so the draw only requires that no
single line is stuck -- it never requires one shift legal for all lines at once, and 18 (key, final)
pairs on the sinfonia's own consort have no such shared shift. `sinfonia C` seeds **1003 and 1008**
therefore aborted on the clamp's own refusal: a final the draw had already approved.

Fixed by passing `compasses` to `_octave_shift` only for the two-voice frame. Both seeds now compose
(25 bars / 475 notes / 0 errors and 32 bars / 554 notes / 0 errors). `_seat_to_compass`'s
`if seat else shift` -- a silent fallback I had introduced on the N-voice path -- is now an assert,
and `seat` is a required argument so no caller can omit it.

**Why the tests missed it, and what changed.** They built their scoring with `keyboard_scoring`,
whose two hands union into ONE body compass (29-89) so wide that a shared seat almost always exists:
on it, **zero** three-voice finals lack one. The sinfonia composes on `sinfonia_trio`, seated
(60, 91) / (53, 76) / (34, 69), where **18** do. The end-to-end checks now resolve the ROSTER's own
scorings through `driver_pipeline._resolve_scoring`, one per distinct compass shape, and walk every
distinct start of the seeded pool. Re-introducing the bug now fails them on `sinfonia`, which was
verified rather than assumed.

### The two wrong numbers

| claimed | actual |
|---|---|
| "144 of 160 fully error-clean" | **128 of the 144 produced pieces** are error-clean |
| (silently) 160 pieces swept | **144 produced; 16 refused** |

The first sweep was tallied over `.trace` files, and a REFUSED seed still writes one (#0377 writes
the brief and trace at the subject draw), so 18 refusals were counted as clean pieces. The corrected
sweep, on the fixed build:

| genre | produced | refused | range errors | error-clean |
|---|---|---|---|---|
| invention | 40 | 0 | **1** | 28 |
| duetto | 24 | **16** | 0 | 20 |
| sinfonia | 40 | 0 | 0 | 40 |
| canon | 40 | 0 | 0 | 40 |

**The headline stands and is unchanged**: 122 range errors in 16 of 200 pieces became **1 in 1 of
144 produced**, and the sinfonia's 14 bass range errors are still 0.

**None of the 16 duetto refusals is caused by this fix.** Checked directly rather than assumed: for
every one of the 18 refusing seeds the seat filter is a NO-OP -- the same BWV and the same bar count
is drawn with and without it. They are three pre-existing refusal classes (the far-point pile
against its block, #0499's episode underfill, and a message-less assert in the seam reader), now
measured and filed as **#0505** at a rate of 16 of 40 duetto seeds.
