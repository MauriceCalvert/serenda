---
id: 0242
slug: origin-tick-does-not-skip-a-midi-count-in-bar
severity: high
disposition: implemented
scope: src/corpus/tools/canonical/plan_metre.py, src/corpus/tools/canonical/canonical_quantise.py, src/corpus/tools/canonical/certify_fields.py
rules: [E007, D008]
blocked_by: []
---

# `origin_tick` anchors on the FILE's start, so a MIDI count-in bar is absorbed into the music and 541 movements are numbered a bar late

This is **not** #0225 regressing. #0225 moved the grid anchor off `MIN(onset_tick)` and onto
the notated bar line, and that fix is holding -- it is why BWV 772's subject now reports on
the second semiquaver of its bar instead of being rotated onto beat 1. What follows is the
adjacent case that fix does not reach.

## Repro -- the same music, encoded twice, one of them a bar late

BWV 775 (Invention No. 4 in D minor, 3/8) is in the corpus twice. Both encodings open on the
same pitch, D4 = 62. One of them holds an extra bar of nothing:

```sql
SELECT m.ID, m.origin_tick, f.ppq, f.path,
       (SELECT MIN(n.onset_tick) FROM tNote n JOIN tActuator a ON a.ID = n.actuator
        WHERE a.movement = m.ID)
FROM tMovement m JOIN tFile f ON f.ID = m.file JOIN tWork w ON w.ID = f.work
WHERE w.catalog_number = '775'
```

| movement | ppq | origin_tick | 1st onset | bar ticks | bars in | first pitch |
|---|---|---|---|---|---|---|
| 13 (preferred) | 240 | 0 | 0 | 360 | **0.000** | 62 |
| 1388 | 480 | 0 | 720 | 720 | **1.000** | 62 |

Identical music, identical opening pitch, and encoding 1388 places it one whole bar later.
No appeal to the printed score is needed: the corpus falsifies itself.

BWV 772 has only the ppq-480 encoding, so there is no clean twin to fall back on and the
defect is simply live: its subject is reported at bar 2 when Bach writes it in bar 1.

## Scale -- 541 of 1242 metred movements, and 426 of them land on the bar exactly

```
metred movements with a note:                          1242
  first onset >= ONE FULL BAR after origin:             541  (43.6%)
  of those, lead == exactly 1.000 bars:                 426
  remainder: 1.062 (22), 1.125 (37), 1.167 (14), 1.25 (13), ...
```

426 movements whose first note falls on **precisely** the second bar line is not a population
of opening rests -- it is an encoder writing a count-in. The fractional remainder is the same
artefact plus a genuine upbeat: BWV 772's 1.062 is one bar + one semiquaver, and one semiquaver
is exactly the rest Bach writes.

Across the 15 two-part Inventions the split is by encoder, not by piece:

```
ppq 480 family -- 776, 777, 781, 782, 783, 786 -> exactly 1.000 bars
                  772 (1.062)  773 (1.125)  779 (1.167)  774 (0.667)
ppq 240 family -- 775, 778, 780, 784, 785     -> 0.000
```

## Root cause -- the contract is right and too narrow

`plan_metre.notated_origin` returns *the greatest bar line at or before `tick_lo`*, and
`tick_lo` is the movement's window start. For a single-movement file that window starts at the
FILE's tick 0. The time signature also sits at tick 0, so the walk returns on its first
comparison without ever stepping:

```python
cursor: int = events[0].at_tick          # 0
...
if cursor + step > tick_lo:              # 0 + 1920 > 0
    return cursor                        # 0
```

The function does exactly what its docstring promises. The promise covers an upbeat **shorter
than a bar** -- walk back from the first note to the bar line before it. It cannot cover a
count-in bar, because there the correct origin is one bar line *after* `tick_lo`, and nothing
in the movement window says which. `origin_tick` is otherwise populated from catalogue
anacrusis data (190 of 1976 movements carry a non-zero value); everywhere else it defaults to
the file start, and for 43.6% of metred movements the file starts before the music does.

## Why certify cannot see it (E007)

`certify_fields`' origin rule tests that **no note precedes its movement's origin**. That rule
is satisfied by this defect in the strongest possible way: with `origin_tick = 0` no note can
possibly precede it, so the check passes vacuously on every affected movement. The verification
recorded at the 2026-08-01 rebuild -- "0 notes precede their movement origin across 3.53M
notes" -- is true and says nothing. A rule that only looks *backwards* from the origin cannot
detect a whole bar of silence *forwards* of it.

The falsifiable checker this wants is the opposite direction: **no movement's first note may
fall a full bar or more after its origin**, with the 426 exact-bar cases as the fixtures it
must reject.

## What is and is not affected

- **Not affected:** pitch, interval, duration, and every onset *difference*. A subject read off
  the notes is correct; imitation intervals and entry distances measured between notes are
  correct. The grid is displaced as a whole, not distorted.
- **Affected:** every absolute `bar` number and every `Offset` from the movement start on the
  541 movements -- each one too high by a bar. Anything comparing a corpus bar number against a
  printed score, a catalogue bar count, or another encoding of the same work is off by one.

## Fix direction

Fix at the loader, never in a reader (D008 -- nothing downstream repairs). `notated_origin`
itself needs no change; its **input** does. The origin must be derived from where the music is
notated to begin rather than from where the file begins, and the count-in has to be identified
at load from evidence the file carries -- a leading bar empty of notes across every actuator
being the obvious candidate, given 426 of them land on the bar line exactly.

Deciding that rule is corpus work and wants its own measurement: an empty leading bar is
overwhelmingly a count-in here, but "a movement that genuinely opens with a bar of rest" is a
real thing elsewhere in the corpus and must be counted before the rule is written, not assumed
away. Ship the reject-fixture checker above in the same change, or the next rebuild proves
nothing again.

## Resolution

Rebuilt corpus, `certify: GREEN (0 violations)`, live at `corpus/canonical.db`. The previous
build is kept beside it as `canonical_pre0242.db` and can simply be renamed back.

### The rule, and the measurement that chose it

`plan_metre.music_origin` returns the bar line of the bar the movement's FIRST NOTE falls in,
which skips every whole leading bar that sounds nothing. `notated_origin` is unchanged and
still answers the question it always answered -- where the WINDOW starts; `music_origin` is
layered on it.

This finding demanded that the genuine-opening-rest case be counted before the rule was
written rather than assumed away. It was, and the corpus answers for itself: of 463
`(work, ordinal)` groups holding several readings, **269 have one reading leading a full bar
while a sibling does not**, and 228 of those open on the SAME PITCH -- the same music encoded
twice, one a bar late. Applying the rule takes those 228 from **0 agreeing on the lead to
182**. The residue is edition difference (one score writes a pickup the other absorbs), not
something the rule causes.

The counter-evidence was looked for too: 83 groups have two source families BOTH writing a
leading bar. They mostly disagree about the sub-bar remainder while agreeing about the whole
bar -- the signature of a shared export convention rather than of shared music -- and a
keyboard piece opening on a bar of total silence is not something the repertoire does.

### Why it is not #0225 in reverse

#0225's defect was anchoring ON the first note, which rotates the grid by an arbitrary
fraction of a bar so a note notated on beat 2 is stored as beat 1. This advances by WHOLE
BARS only, so every note keeps its position within its bar and only the bar's NUMBER changes.
BWV 772's "one bar + one semiquaver" becomes "one semiquaver": the count-in goes, the upbeat
Bach writes survives. `check_the_position_within_the_bar_never_moves` sweeps a bar's worth of
onsets at every leading-bar count and pins that invariance.

### The three predicted outcomes, all confirmed on the rebuild

* **BWV 855's fugue reports bars 1..42**, matching the hand-measured oracle in
  `bwv855_analysis.md`. It read 2..43 before.
* **BWV 775's two encodings agree at last** -- ppq 240 and ppq 480 both lead 0.000 bars. The
  corpus no longer contradicts itself, which is the repro this finding opens with.
* `tests/analysis` is **215 green with `piece_digest_test` UNTOUCHED** -- exactly the property
  [#0238](0238-piece-digest-test-is-red-again-on-master-after-the-0225-rebuild.md) was rebuilt
  to have. Had it needed an edit, its assertions were still absolute.

### The checker, and the defect the checker itself had

certify's origin rule gained the clause it was missing. Its three existing clauses all reason
BACKWARDS from the origin, and an origin a bar too EARLY satisfies every one of them in the
strongest possible way -- so "0 notes precede their movement origin across 3.53M notes" was
true and said nothing about the 541. The new clause looks forward: no movement's first note
may fall a full bar or more after its origin. Verified to reject **762** movements (541
preferred) on the un-fixed corpus and **0** on the rebuilt one.

The first cut of that clause was itself wrong, and the gate caught it. It measured the bar in
`tMovement.time_num`/`time_den`, which record the metre at the movement's WINDOW start. BWV
995's Gavotte II changes metre to 4/4 at the very bar line its origin lands on, so its
450-tick lead -- 0.94 of a 4/4 bar -- read as 2.5 bars of 3/8 and surfaced as the one
surviving violation. The rule now measures in the metre in force AT the origin, from
`tMovementMetre`. That is the error class
[#0204](0204-device-schedule-grammars-stale-metre.md) already named: a single `bar_len` is
wrong by construction wherever a metre-change row exists.

### Consequence for consumers

Every absolute `bar` and `Offset` on the 541 affected movements moved down by a bar, and they
are now right. Anything holding a pinned bar number from a previous build is stale --
including the frozen mined artefacts, which
[#0201](0201-mined-artefacts-derived-from-unrepaired-bach-db.md) already tracks.
