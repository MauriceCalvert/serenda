---
id: 509
slug: the-stretto-certifier-cannot-see-diatonic-parallel-motion
severity: high
disposition: open
scope: subject_generator.subject_dcp_stretto (evaluate_stretto_offset, detect_parallel_faults); every frame's certified stretto and mirror-stretto offsets
rules: []
blocked_by: []
---

# A chain of parallel tenths certifies as a perfect stretto, because the test compares semitones

## Problem

Blind Bob on a duetto whose stretto fires in full at bar 44 (2026-09-20), subject
`prize_C_16_12` -- a certified grail, self-stretto at 1/4, quality 0.83:

> the two lines move in lockstep, same steps, same distance apart, all the way up. It does not
> sound like two voices arguing. **It sounds like one melody that has grown thicker.** ... Delay a
> stepwise rising line by exactly one beat and offset it by an octave, and the arithmetic hands
> you a chain of tenths -- it cannot do anything else.

He is right about the notes. The overlap's diatonic intervals, read off the row's own
`subject_pitch_levels`:

| onset | leader level | follower level | apart |
|---|---|---|---|
| 1/4 | +2 | 0 | 3 steps |
| 3/8 | +3 | +1 | 3 steps |
| 1/2 | +4 | +2 | 3 steps |
| 5/8 | +4 | +3 | 2 steps |
| 3/4 | -1 | +4 | -4 steps |
| 7/8 | +1 | +4 | -2 steps |

Three tenths in a row, both voices rising: **two parallel motions out of five**, 40% of the
overlap, in the device the piece exists to exhibit.

## Why the certifier cannot see it

`evaluate_stretto_offset` judges every check point by `p.interval_st % 12` -- the SEMITONE class,
which the module docstring defends as register-invariant. A chain of diatonic tenths is not
constant in semitones: it alternates M10 and m10, 16 and 15 semitones, as the scale's tone/semitone
pattern dictates. The certifier therefore sees three DIFFERENT intervals where the ear hears one.

`detect_parallel_faults` does not close the gap, and cannot. It is not an interval-equality test at
all -- it flags a check point whose interval class is PERFECT and which is reached by similar motion
(`p_curr.interval_st % 12 in PERFECT_INTERVALS_MOD12 and p_curr.dir_a == p_curr.dir_b != 0`), never
comparing the previous interval. So it is stricter than "parallel perfects" (it takes direct fifths
too) and, for this defect, entirely beside the point: the gate keys on the interval class being
perfect, so an IMPERFECT consonance reached by similar motion is never flagged however long the
chain runs. A single parallel third is no fault in baroque counterpoint; a chain of them across a
whole overlap is doubling rather than counterpoint, and nothing here can say so.

Both readings of this piece agree on the interval classes (4, 3, 3, 2, 4, 7), so this is not a
realisation artefact. The certifier and the ear look at the same verticals and disagree about what
they are.

## Measured: it is the HEAD SHAPE and the OFFSET together, not the certifier's bias (2026-09-20)

Diatonic parallel motion, per certified stretto offset, over the three committed 1-bar frames and
the swept `4-4_1bar_half_bar_2v` (a pair of consecutive check points is parallel when the diatonic
interval is unchanged AND both voices moved):

| frame | certified stretto offsets in its manifest | mean parallel share |
|---|---|---|
| `4-4_1bar_half_bar_2v` (swept, #0503) | 48 | 0.07 |
| `4-4_1bar_bar_2v` (the duetto's) | 94 | 0.07 |
| `4-4_1bar_bar_2v_line` (the invention's) | 26 | 0.09 |

So the certifier is **not** systematically biased toward parallel motion -- the generalisation
Bob's sentence invites is false, and is recorded here refuted. Quality 1.00 offsets average 0.01-0.02
parallel; offsets below 0.85 average 0.12-0.27, i.e. parallel motion through a scale produces the
passing dissonances that COST quality.

The correlation is with the subject's HEAD GESTURE, and it is one-directional. Over the half-bar
frame's sixteen prizes, at each row's own certified stretto offset:

| head gesture | rows | parallel share |
|---|---|---|
| `scale(...)` | 6 | 0.40, 0.33, 0.33, 0.25, **0.00, 0.00** |
| `arpeggio`, `hammer`, `neighbour`, `octave_frame`, `resolved_leap` | 10 | **0.00, every one** |

So a scalar head is NECESSARY and not sufficient: all four parallel rows have one, and no non-scalar
row is parallel at all, but two scalar rows are clean. The second condition is the OFFSET. A scale
strettoed against itself cannot do anything but move in parallel wherever the follower's onsets fall
ON the leader's -- at check point *k* the follower sounds note *k* and the leader note *k+n* of the
same run, so the interval is n scale steps throughout. The two clean scalar rows are the two whose
offset is incommensurate with their own note values (`prize_C_17_00` at 5/16 against a 1/4-and-1/16
rhythm, `prize_Am_8_06` at 1/2 against two crotchets then semiquavers), which staggers the onsets and
breaks the chain.

The rule is therefore **a scalar head plus a delay that is a whole number of its own note values**,
and it is arithmetic rather than luck. It holds whatever the subject's harmony, which is why it is a
separate defect from #0503 and survives that finding's fix.

## What this is NOT

Not #0503 (the subject's harmonic span) and not #0497 (the static tail): a scalar head is the
liveliest thing in the library and moves throughout. It is also not #0500 -- the truncation removes
the overlap's END, and this ruins its BEGINNING.

## Repro

Write this brief -- the frame is reachable only from a brief, because `harmonic_rhythm` has no
CLI switch and the frame folder is named from it:

```yaml
genre:            duetto
home_key:         C
seed:             1000
harmonic_rhythm:  half_bar
subject_library:  imported
subject_stem:     prize_C_16_12
```

```
.venv\Scripts\python.exe tools\compose.py <that file> --out output\f0509
```

48 bars, 0 errors. Read bar 44 of the `.note`: upper `C5 D5 E5 F5 G5 B4 D5`, lower from beat 2
`C4 D4 E4 F4 G4`. Any `scale(...)`-headed prize whose certified offset is a whole number of its
own note values shows the same shape, in any 1-bar frame.

## Where the fix goes, and what must be decided first

The measurement says the defect is reachable from either end, and they are not equivalent:

1. **A diatonic parallel-chain gate in the certifier.** `evaluate_stretto_offset` already receives
   the degrees and durations of both voices, so the diatonic interval is available without a new
   input; the chain length that counts as doubling is the open question, and it is a musical one.
   This rejects offsets, so it shrinks every frame's certified set -- the half-bar frame's 48
   offsets would lose the 1 that is half-parallel and thin the rest.
2. **A screen on the head gesture.** Cheaper and blunter: `scale(...)` heads are 6 of 16 prizes
   here, and refusing them costs the library its most singable subjects for the sake of one device
   that most genres do not deploy (`stretto: optional` on the invention and the sinfonia; only the
   duetto makes it `expected`).

(2) is wrong as stated -- it would refuse a fine invention subject for a fugal reason. (1) is the
right home, and it needs the chain length. **No ratio above is a target** (operator, 2026-09-19):
they locate the defect, they do not set a dial.

## Related

- #0503: the harmonic span. Its experiment is what surfaced this; the two are independent and both
  must hold.
- #0497 / #0498: the static tail and the joint stall -- the same class of defect (a property the
  consonance test is blind to or rewards), at the tail and in the pair.
- #0500: the follower's truncation, which hides this by shortening the overlap.
- #0511: the same module's strong-beat gate, which refuses every suspension. That is an active
  refusal and this is a blind spot; both live in `subject_dcp_stretto` and a re-sweep should carry
  both fixes or neither, since each changes the certified set.


## STATUS 2026-09-21 -- the alignment gate's TAIL clause is fixed, and it was the largest rejector

Measured gate-by-gate over the committed frames' own rows (`tools/probe_stretto_gate.py`,
verified against the live certifier on 8,000+ offsets with zero disagreements, its prize counts
reproducing each manifest's own `prize_count`):

| refusal | `4-4_1bar_bar_2v` (2,514 delays) | `4-4_2bar_bar_2v` (4,621 delays) |
|---|---|---|
| align: straddle | 693 (27.6%) | **3,091 (66.9%)** |
| align: past_last_onset | **1,532 (60.9%)** | 1,399 (30.3%) |
| parallel | 27 | 70 |
| strong dissonance | 99 | 50 |
| viable | 157 (6.2%) | **8 (0.17%)** |

`_follower_onsets_aligned` refused 88.5% and **97.2%** of all candidate delays before a single
vertical was judged, so every gate this cluster names saw at most 3% of them. The TAIL branch
(`nxt is None` -- a follower onset past the leader's LAST onset, refused although no attack
remains there to be straddled) was never the rule the gate's docstring stated, and it is now
relaxed by operator ruling. The straddle rule and the half-span bound are untouched.

Effect on the committed rows, no re-sweep: prizes **33 / 13 / 0 / 0 / 0 -> 94 / 48 / 4 / 1 / 1**
across the five frames. **Every 2-bar frame is off zero**, which is W7's founding problem.
Corroborated on the corpus: Bach's own duetto subjects went from 2 of 23 self-delays admitted to
14 of 23, and all three now admit one (`data/mined/duetti/stretto_alignment.yaml`).

The manifests are now STALE -- they record certified sets the old gate produced -- so a re-sweep
and promotion is owed, and that is ear-gated (blind Bob on the `.note`, then the operator's blind
ranking). Full analysis: `docs/Tier3_Design/algorithmic_fingerprints.md` section 4, W7.

## Operator ruling 2026-09-21

**REFUSE AT THREE.** A run of THREE consecutive check points where both voices move in the same
direction and the DIATONIC interval between them does not change is doubling, not counterpoint, and
the certifier refuses that offset.

Three is the exact shape Bob heard -- the duetto he refused ran three tenths in a row, and he named
it: *"the two lines move in lockstep ... It does not sound like one melody that has grown thicker."*
Four was refused because it misses that very piece and would refuse almost nothing.

Ranking it last instead of refusing it was also refused: a lockstep stretto could still be drawn
whenever a piece had nothing better, which is precisely when it would be heard.

Note for the session: the test must be DIATONIC. The certifier compares semitone classes today, so
a chain of tenths alternating 15 and 16 semitones reads as three different intervals -- which is
why it is invisible. Measured cost is small (mean lockstep share 0.07 across frames), and the
re-sweep it forces is already owed from the tail-clause relax, so pay it once.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.
