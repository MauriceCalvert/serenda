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
