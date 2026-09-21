---
id: 496
slug: the-invention-can-only-stamp-its-subject-block-never-develop-it
severity: high
scope: the invention's DCP subject frame (4-4_{1,2}bar_bar_2v_line) and what the W2 exhibition ledger can therefore owe
disposition: open
rules: []
blocked_by: [500, 509, 511]
---

# The invention's subject is welded to its countersubject as a two-bar block it can only transpose and stamp

## Problem

Blind Bob, on `invention C/1000` (2-bar subject) after #0490's carried arrivals landed, asked for
the single biggest obstacle to the piece being worth hearing (`output/bob_release_invention_C_1000.md`,
2026-09-20):

> **The subject is welded to its countersubject as a two-bar block that the piece can only
> transpose and stamp down whole.** Seven statements, never inverted, never in stretto, never
> re-counterpointed, fragmented exactly once in 37 bars.
>
> Everything above is downstream of that. The episodes are anonymous because there is no motivic
> residue to sequence. The recapitulation is literal because a piece with no developmental
> vocabulary has no other way to return. The punctuation is uniform because the joints are all the
> same joint -- the end of the same tile.

And explicitly, on the work that had just been done:

> **Do not treat this as a cadence problem.** Inserting rests or varying the beat-four octaves
> would give you a better-ventilated version of the same inert object. The fix is upstream.

His measurement: the head bar appears seven times, its consequent follows every single time, and
its countersubject accompanies every statement after the first -- **14 of the 37 bars, 38 % of the
piece, only ever transposed and laid down whole.** Entry spacings 2, 2, 4, 12, 7, 4 -- never under
two, so never in stretto.

## The root is the FRAME, not the planner

The trace's exhibition line for that piece is the whole story:

```
L1 Exhibition: [inversion@None bar 13]
```

One combination. W2 built a ledger that exhibits every certified device once, in order -- and for
this genre the ledger has almost nothing to exhibit, because `data/genres/invention.yaml` draws
from the DCP **line frame** (`4-4_{1,2}bar_bar_2v_line`, `invertible: false`), promoted 2026-09-16
after the operator's blind ear preferred its countersubject 11-4. A line-frame row certifies no
invertible counterpoint and, on these draws, no stretto offsets -- so `stretto: optional` and
`pile_floor() == 1` are not a planner choice, they are the frame reporting that it has nothing.

So the engine is working as built and the material it is given cannot be developed. That is why
the episodes fall back on generic scale-and-arpeggio work: there is no motivic residue to sequence
because the subject has never been taken apart.

## Two of Bob's sub-faults are already owned elsewhere

- *"Never inverted"* is perceptually true and mechanically false: there IS an inversion, at bar 13,
  and Bob said in his previous report that it is *"the one place a listener most needs to hear the
  line ... the bar where the two voices collapse into each other"*. The inversion is inaudible
  because the register fuses -- **#0466**.
- The literal reprints (bars 28-29 and 32-33 against 5-6 and 9-10, note for note in both voices)
  are **#0466** too, measured there: the seat search has one to four real choices of thirty-six.

What is left over, and is this finding's, is the absence of a developmental vocabulary at all.

## Also observed, unowned, and worth its own look

> Six times -- bars 4, 6, 10, 22, 29 and 33 -- the piece does the identical thing: both voices
> strike a bare octave, a quarter long, on *beat four*, and then the sixteenths resume on the next
> downbeat. A bare octave is the thinnest sonority available and it is being used as the recurring
> full stop. It does not land. It clears its throat. Six times.

Nothing in the campaign names that gesture; it is not a planned cadence (the piece has exactly
three) and it is not the carried arrival. Whatever places it is placing one thing six times.

## Why this is filed rather than fixed

It lands in **W7** (the subject frame -- "ruling first" in the campaign) and in what **W2**'s ledger
can be given to exhibit. The campaign's own order has W7 late, and its ruling names the real fork:
deeper sweeps and the double gate on the numbers, a declared rung per frame, or stay where we are.
Choosing between an invertible frame (which the ear ranked BELOW the line frame in 2026-09-16's
blind test, 11-4) and a developable one is exactly an operator ruling, not a session's call.

**It also reframes the campaign's binding constraint.** #0466 blocks the audition; this blocks the
music being worth auditioning. A better-ventilated inert object is still inert -- Bob's words, and
he said them about work that had just landed.

## Repro

```
genre: invention
home_key: C
subject_length_bars: 2
```

```
.venv\Scripts\python.exe tools\compose.py <brief> --seed 1000 --out output\f0493 --no-pdf --mechanical
```

37 bars, 0 errors. `L1 Exhibition` names one combination; the head bar recurs at bars 1, 3, 5, 9,
21, 28 and 32 with its consequent and countersubject each time.

## The material half of this finding has an answer, and it is not the material (2026-09-20)

This finding has been read as a MATERIAL problem for three sessions: #0497 measured which rows can
stretto and swept for better ones, #0503 measured that the harmonic span is the frame's and swept a
frame that gives a 1-bar subject two chords. That frame was built, three duetti were composed off it
and blind Bob refused every one -- see #0503 for the full result, and do not promote the frame.

Two roots came out of it, both in the certifier rather than the library:

- **#0511**: `subject_dcp_stretto._check_verdict` rejects any offset whose overlap sounds a 2nd,
  4th, 7th or tritone on a STRONG beat, so no certified stretto in any frame can contain a
  suspension -- the one figure that makes the device audible as counterpoint. The system's own
  `checker.piece_checker_dissonance` admits exactly that figure, so the two halves disagree.
- **#0509**: the same gate compares semitone classes, so a chain of diatonic tenths (a scalar head
  delayed by a whole number of its own note values) certifies as perfect counterpoint.

So "the invention can only stamp its subject, never develop it" is not going to be fixed by a deeper
sweep or a better screen over rows. The exhibition ledger's devices are drawn from a certified set
that is selected for frictionlessness, and #0500 then truncates what does fire.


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
