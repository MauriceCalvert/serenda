---
id: 0237
slug: compound-ornaments-are-refused-by-the-collapse-so-six-parallels-survive
severity: medium
disposition: open
scope: src/analysis/io/ornament_collapse.py
rules: [E007, S001]
blocked_by: []
---

# The collapse cannot name a COMPOUND ornament, so six parallels over real Bach survive

#0235's pass reduces a sub-floor group to the note it decorates. It anchors on the pitch the
group BEGINS on, which is right for every simple ornament measured -- BWV 772's `72 71 72 71`
resolving to 72, BWV 783's `69 68` mordent, BWV 778's `47 48 ...` beginning and ending on 47.

The corpus also holds COMPOUND ornaments: an approach figure (a slide / Anschlag) running into
an alternation. There the main note is one the group ARRIVES at, not one it starts from, so
the anchor is wrong and the group is refused rather than guessed at:

```
BWV 774 actuator 6615 @ 25/6   [73, 71, 69, 71, 73, 71, 73, 71, 73]   reaches 4 semitones
BWV 780 actuator 29   @ 23/2   [72, 74, 75, 74, 75, 74, 75, 74, 75, 74, 75, 74]
BWV 783 actuator 6633 @ 9/4    [69, 71, 73, 71, 73, 71, 73, ... ]     33 notes
BWV 786 actuator 6631 @ 43/4   [74, 76, 77, 76, 77]
```

Each is an approach of one or two notes followed by a two-pitch alternation. The pass leaves
them whole and reports each one (`UNCOLLAPSED ...` in the R6 driver), so the movement is never
silently half-spoken-for.

## Cost, measured

Six `parallel_perfect` errors survive that a correct naming would clear, because the trilling
voice never becomes oblique:

```
BWV 773 @ 7/2, 47/2, 51/2      BWV 780 @ 93/8      BWV 786 @ 11/4, 15
```

R6 therefore reads 10 errors over the 15 Inventions rather than the 4 that are genuinely
about the checker (#0236).

## Why it was refused rather than solved

Two candidate rules were rejected as guesses:

* **widen the reach** from a step to a third. A third is arpeggio distance -- BWV 783's
  `76 80 76 73` figure sits inside it -- so this trades six false negatives for an unknown
  number of destroyed figures, which is the over-collapse failure #0235 is built to avoid;
* **anchor on the alternating pair instead of the first pitch**, treating the leading notes as
  approach. This needs a rule for WHICH of the two alternating pitches is the written note,
  and the measured groups do not settle it: `[72, 74, 75, 74, 75 ...]` ends on 74 while
  `[69, 71, 73, 71, 73 ...]` ends on 73.

Both were reached for immediately after a failed prediction (the pass was predicted to leave
4 errors and left 10), which is exactly when `way_of_working.md` says to stop and re-analyse
rather than turn a knob.

## Resolution path (D014)

The question is musicological before it is mechanical: what does a Baroque source write over
an approach-plus-trill, and which note carries the sign? Settle that against the repertoire
-- not against the surviving error count -- then extend `ornament_collapse` with the fixtures
that pin it, including a reject fixture holding an arpeggio the widened rule must still spare.
