---
id: 439
slug: invention-episodes-hole-pivot-clash-and-register-dip-heard
severity: medium
disposition: implemented
scope: episode.render_repetition_solve (transform reps), episode Phase F figuration, the confirm_key_seams pivot
rules: [D003, D012, R015]
blocked_by: []
---

# The operator hears three faults in the invention episodes: a hole, a clashing pivot and a register dip

Filed 2026-09-16 from the operator's listening to three pieces of the gesture floor's composed set
(`docs/Tier3_Design/gesture_floor.md` §8; master `e038dd8e`). His verdict on the three was "they are all very
pleasant". What he singled out is below, in his words, with what the `.note` and `.trace` show. The fourth thing he
heard (invention Eb/1084 bar 2) is #0408's exposition plunge, fixed on master (`d2e9e51d`) after the set was composed.
None of the three is root-caused here.

## 1. A hole in an episode repetition (invention F/1168, bar 17)

The operator: "stuttered rest after e5 bar 17".

The piece is local C major at this point; bar 17 is the second bar of the episode at bars 16-17. The upper voice
plays E5 as a single sixteenth on the downbeat, then nothing for seven sixteenths, until the pivot figure starts at
beat 3. The bass only holds: C3 through beat 2, then A2 for a crotchet. The checker sees the same hole harmonically:

```
bar 17: [warning] chord_not_stated -- both voices: the IV of C major plans C F A, but F never sounds in bar 17 beats 1-2
```

The trace: "Episode bar 16 (rep 1, kopfmotiv skeleton, 3 of 6 skeleton notes): realised by transform
diminish_two/diminish_two (scheduled)". No rep line exists for bar 17 itself, so the hole sits in rep 1's span, or
between it and the pivot. The trace never prints a rep's onset and end, so which cannot be read without the code
(D003). A diminution halves note values, and a rep that keeps half its skeleton could fill half its span. That is a
hypothesis to test, not a finding.

## 2. The pivot into A minor clashes on the beats (invention C/1336, bar 17)

The operator: "strange chord last 4 soprano notes of bar 17".

Local G major. The trace: "imitative seam bar 17 elides a pivot into Am (V/ii -> I at bar 18, carried by the episode
figure, no cadence)"; the harmony plan gives G V for beats 1-2 and V/ii (E G# B) for beats 3-4. Phase F figures:
`cambiata_up`, `cambiata_up` (upper) and `lower_neighbor_up` (bass).

| beat | upper | bass | against the planned E major |
|---|---|---|---|
| 3 | C5 | F#4 | a tritone; neither note is in the chord |
| 3.5 | D5 | E4 | D, the seventh over E |
| 4 | F#5 | G#4 | a seventh; F# is not in the chord |
| 4.25 | G#5 | (G#4 held) | chord tone |
| 4.5 | F#5 | (G#4 held) | not in the chord |
| 4.75 | E5 | (G#4 held) | chord tone |

The E major the pivot exists to sound is stated only on weak sixteenths. Both beats carry notes outside it, and the
bass sits at G#4, ten semitones under the upper voice, so the dissonances are close-spaced. The checker reports
nothing here.

## 3. The upper voice dips into the bass and clashes a semitone (invention C/1336, bar 29)

The operator: "strange soprano f3 bar 29".

Local C major; beats 1-2 plan IV, beats 3-4 plan V. The episode at bars 28-29 lists two reps at bar 28, both realised
by the plain certified arpeggio; bar 29 carries Phase F figures `cambiata_down` and `broken_third_up` in the upper
voice. The upper voice runs C4, then F3 on beat 3 (a leap down of a fifth), then E4 (a leap up of a major seventh). F3 lands a semitone above the bass's E3. The
voice returns to A3 at beat 4.75, against the bass's G3. The checker reports both clashes, as warnings (D012):

```
bar 29 beat 3: [warning] exposed_second_over_sustain -- soprano and bass: F3 against E3
bar 29 beat 4.75: [warning] exposed_second -- soprano and bass: exposed vertical 2nd (A3 against G3) on a weak beat
```

## Repro

Observed on `e038dd8e`, the set's build. Master has since changed the exposition's octave dodge (`d2e9e51d`, #0408),
not the episodes, so re-run these on master first. Each goes into its own `--out`; read the `.note` bars and the
`.trace` lines quoted above:

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key F --seed 1168 --no-pdf --mechanical --out <dir>
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key C --seed 1336 --no-pdf --mechanical --out <dir>
```

The heard files are preserved in `serenda-wt\sg-ruler-floor\output\gesture_floor\compose\` (after pruning, under the
main checkout's `output\pruned_worktrees\sg-ruler-floor\`).

## Not measured

- **How often each class recurs** across the 18 composed pieces or the invention pool. The checker's own warnings
  (`chord_not_stated` for holes, `exposed_second*` for dips) would count classes 1 and 3 without an ear. Class 2 is
  invisible to the checker.
- **Whether classes 2 and 3 share a root** in how Phase F figures place non-chord tones.
- **Whether class 1 is #0413's path** (transform-realised reps). #0413 is a literal loop, not a hole, so it is not
  assumed.

## Fix sketch

Trace each passage to its producing site first. For class 1, make the rep's span printable (D003), then read what
fills it. For class 2, find whether the pivot figure is chosen against the V/ii slot, or carried over from the
previous slot's figure. For class 3, find what lets the figure's low note leave the upper voice's register band. No
checker change: warnings stay warnings (D012), and class 2 needs a producer fix, not a new rule.

## RE-RUN ON MASTER AND MEASURED (2026-09-21) -- one class located, one quantified, one gone

Both named pieces were re-composed on master first, as this finding's own repro section
instructs. **Neither named passage survives**: the plans have moved. `invention F/1168` is now 37
bars with an episode at bars **15-17** (not 16-17) and bar 17 is filled end to end -- ten
upper-voice notes across the bar, no seven-sixteenth silence after the downbeat. `invention
C/1336` is now 35 bars, its pivot is at bar **10** into G (not bar 17 into Am), and bar 29 carries
no warning at all. So the three classes had to be measured as classes, on pieces the operator
never heard.

### Class 1 -- the HOLE. Recurs, and its root is now located exactly.

Measured as: inside an episode bar, a voice silent for >= 7 sixteenths (onset to onset, minus the
sounding duration), the bar not the piece's last. Twelve inventions (C/G/Am/Dm x seeds
1000-1002) plus the two named pieces: **6 holes** -- `Dm/1001` bar 22 v1 (7/16), `G/1001` bar 30
v0 (8/16), `C/1336` bars 13, 14, 23 and 30 (8/16 each, half a bar of silence).

**All six are TRANSFORM reps, and every one of them is both FRAGMENTED and DIMINISHED:**

| piece | bar | rep | skeleton notes kept | transform |
|---|---|---|---|---|
| Dm/1001 | 22 | 1 | 4 of 9 | `diminish_one` |
| G/1001 | 30 | 1 | 3 of 7 | `diminish_two` |
| C/1336 | 13 | 2 | 2 of 5 | `diminish_two` |
| C/1336 | 14 | 3 | 2 of 5 | `diminish_aggressive` |
| C/1336 | 23 | 4 | 2 of 5 | `diminish_aggressive` |
| C/1336 | 30 | 3 | 2 of 5 | `diminish_aggressive` |

That is this finding's own hypothesis, confirmed: *"A diminution halves note values, and a rep
that keeps half its skeleton could fill half its span."* It keeps a fraction of the skeleton AND
halves what is left, so the rep sounds a fraction of a fraction of the span it advances over. No
arpeggio, exchange or compound rep produces a hole anywhere in the fourteen pieces. **The root is
the `fragmentation_schedule` x `transform_schedule` product, not either factor.**

The spec for the repair is the operator's 2026-09-19 ruling, which is about interior arrivals but
states the principle exactly: **the motor should THIN, not HALT.** A voice silent for half a bar
is a halt.

### Class 2 -- the PIVOT clash. Recurs, is checker-blind, and is now quantified.

Read against `plan.harmonic_grid` (the SLOT is the authority, never the trace prose). The two
pieces carry three elided pivots between them:

| piece | pivot bar | half-bar | slot | notes outside the slot |
|---|---|---|---|---|
| C/1336 | 10 -> G | beats 1-2 | D-F-A | **4 of 8** |
| C/1336 | 10 -> G | beats 3-4 | D-F#-A | **5 of 11** |
| F/1168 | 12 -> C | beats 1-2 | D-G-A# | **6 of 12** |
| F/1168 | 12 -> C | beats 3-4 | D-G-B | 0 of 11 |
| F/1168 | 17 -> Am | beats 1-2 | D-G-B | 0 of 10 |
| F/1168 | 17 -> Am | beats 3-4 | E-G#-B | 1 of 10 |

Three of the six pivot half-bars sound **40-55%** of their notes outside the chord the pivot
exists to state, and **the checker reports nothing at any of these bars** -- C/1336's warnings
are at bars 8, 9, 15, 27 and 32, F/1168's at 3 and 35. So the finding's *"invisible to the
checker"* is confirmed and the class now has a falsifiable number: the share of a pivot
half-bar's notes outside its own slot.

### Class 3 -- the REGISTER DIP. No longer occurs inside an episode at all.

The checker's own `exposed_second` / `exposed_second_over_sustain` counted per bar and split by
whether the bar lies in an episode: over the same fourteen pieces, **12 bars carry the warning
and 0 of them are inside an episode**. C/1336's three (bars 8, 15, 27) are all ENTRY bars. The
class as this finding framed it -- a Phase F figure leaving the upper voice's band inside an
episode -- is not reproducible on the current pool. It should be re-scoped to the entry bars or
closed on the next pass; it is not episode figuration any more.

### Why nothing is fixed here

Every producer is outside this session's territory, and one of them by name. Class 1 is
`episode.render_repetition_solve` (the transform reps), which was rewritten and landed recently
and is explicitly off limits to this session. Class 2 is the Phase F figure selection and the
`confirm_key_seams` pivot. Class 3 has moved out of the episodes. The finding stays open with its
classes located; it needs a session that owns the transform-rep and figuration paths.

## CLASS 1 IS FIXED AT ITS ROOT (2026-09-21, `s/f0439-ep3`). Classes 2 and 3 below are unchanged.

### The root, one level below where the last pass left it

The last pass named the `fragmentation_schedule` x `transform_schedule` product. It is narrower
than that, and it is one gate:

`render_grids_extend._follower_rep_grid` extended the follower's grid to the repetition's end only
when `extend=frame.is_last_rep and not frame.has_free_tail` -- when the repetition happened to
CLOSE the episode. The LEADER's grid is extended unconditionally
(`render_repetition_lines._leader_line` calls `_extend_grid` on every repetition), and its own
docstring already gave the reason: *"a truncate-only follower runs out of material there,
collapsing the texture to a bars-long solo"*. The gate asked the wrong question. The question is
not *does this repetition close the episode* but *is this repetition's material shorter than its
span*, and a FRAGMENTED repetition is that case at every index:

- a rep keeping `n` of the skeleton's notes carries only those notes' durations
  (`_build_rep_slice`: `upper_durations[:n_notes]`, and `_slice_lower_to_span` cuts the lower line
  to the SAME span), while
- `_finalise_repetition` advances the cumulative offset by a WHOLE statement span whatever
  fragment was stated, and `_build_rep_frame` sets `rep_end = rep_onset + statement_span`.

So the follower had no grid over `statement_span - fragment_span` and simply stopped. The
diminution is a passenger, not a cause: `apply_transform`'s diminish SUBDIVIDES, so it preserves
total duration exactly -- the six measured holes were all diminished because that is what those
schedules drew, not because halving shortens anything. Fragmentation alone is the cause, and the
identical hole was measured on an `original/original` rep (3/16, below the last pass's 7/16
detection cut).

### The fix

`_follower_rep_grid` extends unconditionally and the `extend` parameter is deleted -- the
follower now obeys the leader's own rule. The truncation to `rep_end` is untouched, so a lower
line longer than its span still ends at it. The added positions are beat-aligned and FREE, so the
solver writes a line against the leader over them rather than the skeleton being stamped again:
the motor THINS (sixteenths give way to crotchets), it does not HALT -- the operator's 2026-09-19
ruling, which is what this class was always owed.

Nothing was widened, reseated or re-weighted. No planner value moved; the repetition count, the
spans and the bar layout are identical piece for piece.

### Measured: 13 -> 0, and the instrument is committed

`tools/probe_episode_hole.py` measures the longest silence in each voice inside each repetition's
own SPAN, attributed to the realiser the trace names. The span is now printed on the `L2e Episode
bar N (rep R, ... span A-B)` line (D003, this finding's own fix sketch item 1) -- without it a
hole cannot be attributed to the repetition that owns it, because a statement span is NOT a bar
(here 3/4 of one), which is why the last pass could only count bars.

Eight pieces, 218 repetitions: `invention` C/1336, C/1000, F/1168, Dm/1001, G/1001 and
`duetto`/`sinfonia`/`prelude` C/1000.

| realiser | rep-voices silent >= a beat, before | after | worst hole before |
|---|---|---|---|
| transform, diminish/diminish | 12 | **0** | **8/16** |
| transform, original/original | 0 (3/16 residual) | **0** | 3/16 |
| transform (duetto) | 1 | **0** | 4/16 |
| certified arpeggio / exchange / compound / pedal | 0 | 0 | 0 |

Every certified path was already clean, exactly as the last pass found; every hole in the system
was on the transform path and every one is gone.

### What it costs, read not guessed

| piece | notes | errors | warnings |
|---|---|---|---|
| invention C/1336 | 488 -> 496 | 0 -> 0 | 3 -> 4 |
| invention C/1000 | 591 -> 601 | 0 -> 0 | 7 -> 4 |
| invention G/1001 | 562 -> 567 | 0 -> 0 | 16 -> 16 |
| invention F/1168, Dm/1001 | unchanged | 1 -> 1 (pre-existing `literal_repeat`), 0 -> 0 | unchanged |
| duetto C/1000 | 827 -> 828 | 0 -> 0 | 5 -> 4 |
| sinfonia C/1000, prelude C/1000 | unchanged | 0 | unchanged |

F/1168 and Dm/1001 are byte-identical because on this master neither plans a fragmented transform
rep -- their named passages had already moved, as the last pass recorded. The sinfonia is woven
and the prelude does not take this path at all.

**One warning appeared and it is named rather than buried**: invention C/1336 bar 13 beats 3-4 now
reads `chord_not_stated -- the ii of G plans C E A, but A never sounds`. The joint solve
re-optimises BOTH lines over the fuller grid, and the leader's free tail position moved A3 -> E3 --
still a chord tone, no longer the root. It is not a new class and not a trade: over the same five
inventions `chord_not_stated` falls **24 -> 22** and no other fault class moves at all
(`parallel_perfect` 6, `monotone_pitch_field` 2, one `literal_repeat` error, all unchanged). The
class redistributes downward; nothing was swapped for the holes.

### Falsifiable

`tests/episode_rep_fill_test.py` pins the three properties: a fragment shorter than its repetition
still reaches the repetition's end (re-gate the extension on position and it fails), an overlong
follower is still cut at that end (drop the truncation and it fails), and every added position is
FREE rather than a knot (make them knots -- restating the skeleton instead of thinning -- and it
fails). `tests/episode_infeasible_fallback_test.py` now pins the span field on the trace line.

### Class 3, measured a second time and now retired from this finding

Over the same eight pieces, before and after, `exposed_second` and `exposed_second_over_sustain`
appear **zero times in total** -- not merely zero inside an episode. The last pass found 12 such
bars over fourteen pieces and none of them in an episode. Two independent measurements now say the
class as this finding framed it (a Phase F figure leaving the upper voice's band INSIDE an
episode) is not reproducible. It is not episode figuration and it is not to be chased here.

### Class 2 is the only live class left, and it is NOT reachable from the episode renderer

The pivot half-bar's notes are written by the episode's free tail and its Phase F figures, both in
`src/episode/` -- but the SLOT they are measured against is planned by the elided-pivot seam
(`confirm_key_seams`, resolved in `src/brief/brief_resolver.py` and applied in
`src/composition_model/imitative.py`), and the fault is a disagreement between the two, not a
defect in either alone. Worse, the statistic the last pass produced -- 40-55% of a pivot half-bar's
notes outside its slot -- has no target to be judged against: in a running sixteenth texture a
large share of non-chord tones is ordinary passing motion, and nothing yet says what share Bach's
own pivot half-bars carry. That measurement is the work, it needs the corpus, and it is what this
finding still exists for. `disposition` stays `open` on class 2 alone.

### One neighbouring hazard found while reading, NOT reached and NOT to be attempted blind

Recorded here rather than filed, because it is the same module and the same shape of defect -- a
repetition given less WRITE window than the territory it advances over -- and because it has no
observed instance to predict against.

`_build_rep_frame` sets `rep_end = rep_onset + statement_span` for every non-last repetition,
while `_finalise_repetition` advances the cumulative offset by `statement_span * 2` when the
repetition's scheduled LEADER transform is an augment. So an augment repetition occupies two
statement spans of territory and its follower is truncated at one: a full statement span with
nothing in it, in the follower, which the repair above does not reach because `rep_end` is the
wrong number, not the grid. The same doubling is already derived independently in three places
(`render_repetition`'s underfill assert, `render_repetition_boundary`'s next-onset, and
`_finalise_repetition`), which is the tell.

It is bounded: `rhythm_transform_select` admits an augment only when `scope == "extended"` and the
episode has >= 4 repetitions, and **`duetto` is the only genre with `scope: extended`** (every
other live genre is `medium` or `short`). Duetto C/1000 reaches rep 9 and still draws no augment,
so the case is rare rather than unreachable.

Two reasons not to touch it inside this change: `rep_end` also feeds the dominant-prep detection
window, the leader's own extension target and the cross-repetition boundary, so moving it moves
notes in every augment-drawing duetto; and the advance reads the SCHEDULED transform while the
back-off may have won on the `original/original` fallback pair, in which case BOTH voices write
one span against a two-span advance. Whoever takes this must first produce a seed that actually
schedules an augment and read it, not reason about it.

## CLASS 2 IS REFUTED BY THE CORPUS (2026-09-21, `s/f0439-pivot`). The finding CLOSES.

The last pass left class 2 alive on one condition, in its own words: *"the statistic the last pass
produced -- 40-55% of a pivot half-bar's notes outside its slot -- has no target to be judged
against ... That measurement is the work, it needs the corpus, and it is what this finding still
exists for."* The measurement is made. It does not support the class.

`tools/probe_pivot_slot.py` measures BOTH sides with ONE instrument, so the two numbers are
comparable. On each side the chord is the one `_apply_seam_applied_dominant_imitative` stamps --
the DOMINANT TRIAD OF THE INCOMING KEY -- over the SECOND HALF-BAR of the last outgoing bar.
Corpus seams come from `tKeyArea`; composed pivots from `result.plan.harmonic_grid` (the SLOT is
the authority, never the trace prose). Population: the `inventions` slice, restricted to the nine
movements whose metre HAS a half-bar (`theory.metre.has_half_bar`) -- BWV 774, 775, 777 (3/8),
779, 780 (3/4) and 781 (9/8) are excluded by name, because a triple bar's midpoint falls inside a
beat and the slot being measured cannot exist there. `invention.yaml` fixes 4/4, so our own
pieces are always inside the measured population.

### Ours states the slot THREE TIMES better than Bach states the same chord

| population | half-bars | notes outside the slot | on BEAT onsets | incoming leading tone sounds |
|---|---|---|---|---|
| **ours -- every elided pivot slot** | 7 | **13/66 = 0.20** | **5/25 = 0.20** | **7/7** |
| ours -- every planned slot (own baseline) | 443 | 1069/3604 = 0.30 | 316/1397 = 0.23 | n/a |
| **Bach -- every interior key seam** | 57 | **472/736 = 0.64** | **152/243 = 0.63** | **18/57** |
| Bach -- non-seam bars of the same area, SAME chord | 118 | 1012/1457 = 0.69 | 310/448 = 0.69 | 33/118 |
| Bach -- the FLOOR: every half-bar vs its OWN analysed chord | 173 | 836/2287 = 0.37 | 225/687 = 0.33 | n/a |

Six inventions composed and read: C/1336, F/1168, C/1000, G/1001, Dm/1001, Am/1000. One was not
enough because a piece carries one to two pivots, and a class stated as a share needs more than
one denominator; six gives seven, against Bach's fifty-seven.

Read the rows against each other:

- A pivot slot is the **best-stated slot in our output**, not the worst: 0.20 against our own
  all-slot baseline of 0.30.
- It is **better than Bach's FLOOR** (0.37) -- the share a half-bar of this texture leaves
  outside the chord the corpus's OWN analysis puts at its opening instant. That floor is our
  planner's operation (one chord asked to describe one half-bar) performed on Bach with Bach's
  own chord, and 0.37 is what it costs him. No half-bar slot can do much better than that.
- Bach's seam half-bar is **not distinguishable from any other bar of the same area** measured
  against the same chord: 0.64 against a control of 0.69, 0.63 against 0.69 on the beats.

### The deeper negative result: Bach does not voice a key seam as the incoming dominant

The corpus's own harmonic reading (`tHarmony`), asked what chord ENDS each approach as a degree
of the INCOMING key, answers **I in 16/57** seams and **V in only 8/57**. The incoming key's
raised leading tone -- the elided pivot's one chromatic signature -- sounds in **18/57**.

Three framings, in case the segmentation is at fault, and all three agree:

| framing | half-bars | outside V/incoming | last chord of the approach = V |
|---|---|---|---|
| every interior seam | 57 | 0.64 | 8/57 |
| SETTLED seams only (both areas >= 2 bars) | 29 | 0.69 | 3/29 |
| one bar EARLIER (a detector declares a key late) | 39 | 0.71 | 6/39 |

The one-bar-earlier row exists to refuse the one confound that could have hidden the device: a
key-area detector needs evidence before it declares a key, so a boundary can fall a bar late. It
does not hide anything -- the shifted bar is WORSE (0.71) and its degrees scatter further (V ties
with I and VII at 6/39).

So the elided pivot is **authored, not mined** -- which `interior_cadence_confirmation.md` already
says of the elision *mechanism* and now says of the applied-dominant voicing too (corrected in
this commit). That is not a fault: the design is landed and its ear gate was closed by operator
ruling 2026-09-15. It is the reason the class's statistic cannot carry a verdict.

### The checker's silence is CORRECT, and the rule that would have objected must not exist

The silence reproduces exactly: the checker says **nothing at 7 of 7** pivot slots, including the
worst (`Am/1000` bar 12, 5/8 outside). The reason is not an oversight. `check_chord_stated` is a
PRESENCE test -- *"the root, and any quality-naming tone, must SOUND"* -- and at every one of the
seven the root sounds, so there is nothing to report. It is doing what it was built to do.

The rule that would have objected is a SHARE test: *a pivot slot stated by too few of its own
notes is a fault*. It must not exist, and the corpus says so in one number. Calibrated to catch
the 40-55% this finding reported, it rejects **53 of Bach's 57** seam half-bars at a 0.40 cut and
**44 of 57** at 0.55. A positional variant fares no better: Bach's seam half-bars are 0.63 outside
ON THE BEATS. There is no threshold on this statistic that puts us on one side and Bach on the
other -- every threshold puts Bach on the wrong side of it.

This is the same argument, with the number attached, that the operator already accepted once: the
2026-08-24 ruling that retired `chord_not_stated`'s third-requirement for one rule -- the root is
essential, the third is implied -- *"if Bach does it, so can we"*.

### The original six rows, re-read

Two of the three 40-55% rows were never pivot slots. The pivot slot is the SECOND half-bar (the
table's own chord column shows it: `D-F#-A` is the dominant triad of G, `D-F-A` is not); the
beats 1-2 rows are the ordinary slot before it. Of the three rows that ARE pivot slots, one was
in the band (`C/1336` bar 10, 5/11) and two were not (0/11 and 1/10). On current master the band
is empty: `C/1336` bar 10 now reads **2/10**, `F/1168` bar 12 **0/11** and bar 17 **1/10**. The
plans moved again -- this finding's own class-1 fix landed today and took `C/1336` from 488 notes
to 496.

### Nothing was changed in the generator, and that is the finding

No slot was re-timed, no chord re-stamped, no weight moved. The measurement says the pivot slot
is stated better than the surrounding music and better than Bach's own floor, so there is nothing
here to repair; reaching for a knob to improve a number that is already ahead of the corpus is the
hard stop this project's way of working names by name. What the operator heard in
`invention C/1336` bar 17 was real, but the bar is gone, the class it was generalised into is
refuted, and any remaining question about whether a half-bar of applied dominant is the right
device is a question for the EAR, not for this statistic.

## Resolution

Closed `implemented` at `s/f0439-pivot`. Its three classes ended as three different things and the
disposition names the one that took code:

1. **The HOLE -- FIXED IN CODE** and landed (the section above, `s/f0439-ep3`):
   `render_grids_extend._follower_rep_grid` now extends the follower's grid unconditionally, so a
   fragmented repetition's follower reaches the repetition's end. Rep-voices silent for a beat or
   more: **13 -> 0** over eight pieces and 218 repetitions.
2. **The PIVOT CLASH -- REFUTED BY THE CORPUS**, this commit. Measured with one instrument on both
   sides: our pivot half-bars sound **13/66 = 0.20** of their notes outside their own slot, Bach's
   seam half-bars **472/736 = 0.64** outside the same chord, and Bach's FLOOR for any single chord
   over a half-bar is **836/2287 = 0.37**. The checker's silence is correct: the share rule that
   would have objected rejects **53 of Bach's 57** seam half-bars at the threshold that would catch
   ours, so it must not be built.
3. **The REGISTER DIP -- RETIRED**, on two independent measurements: 0 of 12 warned bars inside an
   episode over fourteen pieces, then `exposed_second*` absent entirely over eight.

Shipped with the close: `tools/probe_pivot_slot.py` (the instrument, corpus and composed sides in
one run) and `tools/probe_pivot_slot_test.py` (its pure core pinned, including the key-area
collapse that would otherwise invent a seam per corpus segment).
`docs/Tier3_Design/interior_cadence_confirmation.md` is corrected in the same commit: its
"exactly what BWV 772 does" now carries the measurement, and the applied-dominant VOICING joins
the elision mechanism in the section that says what is authored rather than mined.
