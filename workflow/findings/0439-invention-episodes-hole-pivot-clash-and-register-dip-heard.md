---
id: 439
slug: invention-episodes-hole-pivot-clash-and-register-dip-heard
severity: medium
disposition: open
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
