---
id: 503
slug: a-single-triad-subject-cannot-stretto-and-the-certifier-prefers-it
severity: high
disposition: superseded
scope: subject_generator.subject_dcp_stretto (the stretto viability criterion), the committed library's ranking
rules: []
blocked_by: []
---

# A subject that outlines one triad cannot stretto, and the viability test prefers exactly that

## Problem

Blind Bob on duetto C/1000 (2026-09-20), a piece whose two strettos BOTH sound their full lines
(the #0500 work had completed them at the time he read it):

> **The root cause.** The subject outlines a single triad for its entire length -- tonic,
> neighbour, passing note, tonic. So does the countersubject. ... Stacked against itself at the
> octave, the subject can only yield thirds, sixths, tenths and octaves. Bar 44's overlap gives
> 8ve, 9th, 10th, 10th, 7th, 8ve, 6th -- all over C. Bar 29's gives 8ve, compound 7th, compound
> 9th, 10th -- all over D minor. **No suspension is possible, because there is no dissonance to
> prepare.** A stretto subject needs successive notes that imply *different* harmonies; this one
> implies one.

and, on the realised device:

> Two voices arpeggiating the same chord a beat apart is **doubling with a delay, not
> counterpoint**.

## Why the library cannot see it, and actively prefers it

`subject_dcp_stretto` admits an offset when the overlap is at least half the subject and the
quality is at least 0.6, where quality is a CONSONANCE reading of the realised vertical. A subject
whose every note belongs to one triad is **trivially consonant against a delayed copy of itself at
every offset** -- so it certifies easily, at many offsets, with high quality.

That is the same trap #0497 found one level down. There the rungs rewarded a static TAIL, because
a pedal is consonant against anything. Here the viability test rewards a static HARMONY, because a
triad is consonant against itself. In both cases the measure of a device's viability is maximised
by the property that makes the device inaudible when it fires.

**So this is not a ranking tweak.** The stretto criterion is asking "can these two lines sound
together without clashing?" when the musical question is "do these two lines, sounding together,
produce counterpoint the ear can follow?" -- which needs dissonance that resolves, not its absence.

## What must be measured before any fix

1. **Bach.** Take the strettos in the corpus (the fugues and the inventions that have them) and
   measure the harmonic span of the subject: how many distinct chords do its notes imply, and what
   dissonances does the overlap produce and resolve? The claim to test is Bob's -- that a
   strettable subject's successive notes imply DIFFERENT harmonies.
2. **The committed library.** How many rows carry a subject confined to one triad, and what is
   their stretto quality relative to the rest? If the correlation is what this finding predicts,
   the number is the evidence.
3. Only then: whether the answer is a screen over the rows, a change to the viability criterion,
   or a constraint on the subject COMPOSER (`counterpoint.gesture_compose`) so single-triad
   subjects are not built in the first place.

Do not turn Bob's sentence into a ratio target (operator, 2026-09-19). The measurement decides
WHERE the fix goes, not what to optimise.

## Related

- #0497: the same trap at the tail (a pedal certifies easily and sounds like nothing).
- #0498: the pair stalling together; that is about RHYTHM standing still, this is about HARMONY
  standing still. They are siblings, not duplicates.
- #0500: the deployment defect. Completing the follower is necessary and, on this evidence, not
  sufficient -- Bob refused a piece in which both strettos sounded in full.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre duetto --home-key C --seed 1000 --out output\f0503
```

Drawn subject `prize_C_21_20`: degrees [1, 1, 7, 1, 2, 3, 3, 1] over pitch levels
[0, 7, 6, 7, 8, 9, 9, 7] -- C, C, B, C, D, E, E, C, which is the tonic triad with a lower
neighbour and a passing note. Bars 29 and 44 are its two strettos.


## MEASURED (2026-09-20 drain): the harmonic span is the FRAME's, not the row's

The finding's step 2 -- "how many rows carry a subject confined to one triad, and what is their
stretto quality relative to the rest?" -- is answered by the library's own data, and the answer is
not a ranking result. **Every committed row records its implied harmony in `harmonic_skeleton`, and
its length is fixed by the frame**: one bar at `bar` harmonic rhythm is ONE chord, by construction.

| frame | rows | distinct chords in the skeleton | rows with a certified stretto | mean stretto quality |
|---|---|---|---|---|
| `4-4_1bar_bar_2v` | 533 | **1 for all 533** | 126 (24%) | 0.903 |
| `4-4_1bar_bar_2v_line` | 513 | **1 for all 513** | 27 (5%) | 0.927 |
| `4-4_1bar_bar_3v` | 417 | **1 for all 417** | 92 (22%) | 0.894 |
| `4-4_2bar_bar_2v` | 500 | **2 for all 500** | **3 (0.6%)** | 0.760 |
| `4-4_2bar_bar_2v_line` | 500 | **2 for all 500** | **0** | -- |
| `4-4_2bar_bar_3v` | 199 | **2 for all 199** | **2 (1%)** | 0.700 |

**So there is no variation to screen for.** Bob's "a stretto subject needs successive notes that
imply DIFFERENT harmonies" cannot be satisfied by ANY row of a 1-bar frame: the frame gives the
subject one bar and the harmonic rhythm gives that bar one chord, so every subject in it implies
exactly one harmony. A screen over rows, a change to the ranking, and a constraint on the subject
composer are all equally powerless inside these frames -- they can only reorder rows that share the
property.

**And the anti-correlation is exactly as this finding predicted, at frame granularity.** The 1-bar
frames certify strettos 24 to 40 times more often than the 2-bar frames and at markedly higher
quality (0.89-0.93 against 0.70-0.76). That is the consonance test doing what Bob described: a
subject confined to one triad is trivially consonant against a delayed copy of itself, and a subject
that moves between two harmonies is not.

It also explains #0497's dead end from the other side. That finding measured "no committed 2-bar
frame holds a single `grail`" and read it as a sweep depth problem. It is not: `tour_de_force` and
`grail` both require a viable stretto, and a 2-bar subject at bar harmonic rhythm almost never
certifies one -- 5 certified stretto offsets across 1,199 two-bar rows. The rungs are unreachable
there for the same reason the music is better there.

### What this points at, and what it rules out

RULED OUT: any fix confined to choosing among the committed rows. The property is upstream of the
row.

POINTED AT: **a frame whose harmonic rhythm is finer than its bar.** `subject_dcp_frame.
frame_dirname`'s own docstring example is `4-4_2bar_half_bar_2v`, so the shape is supported and has
simply never been swept -- every committed frame is `bar`. A 1-bar subject at HALF-BAR harmonic
rhythm would carry two chords in the length that certifies strettos freely, which is precisely the
combination the engine has never had: the shortness that makes the device fire and the harmonic
motion that makes it audible.

That is a sweep and a ruling, not a session's own call, and it is the same fork #0497 and #0496
already put to the operator. This measurement narrows it to one concrete experiment: sweep
`4-4_1bar_half_bar_2v` and count how many rows certify a stretto at what quality. If the count
survives the finer harmonic rhythm, the whole cluster (#0496, #0497, #0498, #0503) has its answer;
if it collapses, the anti-correlation is intrinsic and the genre must choose.

**No ratio here is a target** (operator, 2026-09-19). The quality numbers are how the certifier
scores today, quoted to show what it rewards -- not a dial to turn.


## THE EXPERIMENT WAS RUN, and the anti-correlation is NOT intrinsic (2026-09-20 drain)

The fork above ends "if the count collapses, the anti-correlation is intrinsic and the genre must
choose". It does not collapse. `4-4_1bar_half_bar_2v` -- the frame `frame_dirname` has always
supported and nobody had swept -- was swept to a scratch root, 96 units, **0 failed**:

```
.venv\Scripts\python.exe tools\dcp_subject_search.py --length-bars 1 --harmonic-rhythm half_bar
    --mode both --voices 2 --seeds 24 --demos 0 --out <dir> --workers 4
```

| | 1bar / **bar** (the invention's) | **1bar / half_bar** (swept here) | 2bar / bar |
|---|---|---|---|
| distinct chords per subject | **1** | **2** | 2 |
| pairs collected | -- | 22,228 | -- |
| invertible subjects | -- | 1,106 (1,100 at all three) | -- |
| rows with a certified STRETTO | 126 of 533 | **46** | 3 of 500 |
| rows with a certified MIRROR stretto | -- | **109** | -- |
| certified stretto offsets / mean quality | 128 / 0.903 | **65 / 0.877** | 3 / 0.760 |
| certified mirror offsets / mean quality | 117 / 0.820 | **78 / 0.798** | 4 / 0.782 |
| prizes | 33 | **16** | 0 |

**So a subject CAN span two harmonies and still certify strettos in quantity, at a quality the
committed single-harmony frames barely beat (0.877 against 0.903).** What was anti-correlated with
stretto viability was never the harmonic motion -- it was the LENGTH that the 2-bar frames were
using to get that motion. Shorten the subject to one bar and refine the harmonic rhythm instead, and
the two properties stop fighting.

The mirror count is the one that matters for the rungs: `grail` needs a viable MIRROR stretto, and
this frame certifies 109 rows' worth against the 2-bar frames' seven offsets in total. It is also
why #0497's "no 2-bar subject reaches tour_de_force" cannot be fixed by sweeping those frames
deeper, and can be by sweeping this one.

### What this does NOT show, stated plainly

**Certified is not audible.** This frame's rows pass the consonance test that #0503 says asks the
wrong question; nothing here shows that their strettos produce counterpoint the ear can follow. Bob
refused `prize_C_21_20` on a piece whose two strettos both sounded in full. The only thing that
settles that is a piece: install this frame under the `imported` library root, pin one of its 16
prizes with `--subject`, compose, and let Bob read it blind.

The sweep manifest is kept at `output/f0503_halfbar/subject_prizes.yaml` (gitignored, main checkout)
so the numbers can be re-read without a 20-minute re-run.

**Nothing was promoted or committed.** Adding a frame to `data/counterpoint/subjects/` changes what
every imitative genre can draw, and the campaign's own W7 ruling ("ruling first") is the operator's.
This is the measurement that ruling was missing, not the ruling.


## THE PIECES WERE COMPOSED AND BOB READ THEM BLIND, THREE TIMES. This finding's fix is refuted (2026-09-20)

The section above ends "the only thing that settles that is a piece". Three were composed off the
swept frame -- one genre, one key, one seed, changing only the pinned row -- and blind Bob refused
every one. The frame was installed under the PIN-ONLY `imported` root
(`data/counterpoint/imported/4-4_1bar_half_bar_2v/`, documented in that tree's readme), so no blind
seed draw in any genre can reach it and nothing else the engine composes moved.

`harmonic_rhythm: half_bar` turns out to be a genuine single variable on the imitative path. The
imitative Form owns no `figuration` spans, so `harmonic_planner_clock._splits` never fires -- the
trace carries no CLOCK node and the grid is planned exactly as a bar-clock duetto's -- and an entry
bar is already cut into half-bar windows whose chord is read off what the lines sound (#0462).

| | run 1 `prize_C_16_12` | run 2 `prize_C_3_04` | run 3 `prize_C_17_00` |
|---|---|---|---|
| head | `scale(0,1,2,3,4)` | `resolved_leap(0,-4,-2,0)` | `scale(0,-1,-2,-3)`, odd offset |
| subject | C D E F G \| B D | G C E G \| G D | G F E D C \| A B |
| non-chord-tone share | 0.25 | **0.00** | **0.38**, one held across the midpoint |
| compose | 0 errors, 3 warnings | 0 errors, **0 warnings** | 0 errors, 1 warning |
| parallel motion in the stretto | **0.40** | 0.00 | 0.00 |
| blind Bob | refused | refused | refused |

### What the frame DID deliver, and it is not nothing

All three times Bob read the harmony off the notes, unprompted and correctly. Run 1: *"one bar, I
then V, with the tipping point exactly at the crotchet."* Run 2: *"**I for half a bar, V for half a
bar.**"* Run 3: *"Implied harmony: tonic under the whole descent, dominant under the last two
notes."* On the realised grid, **12 or 13 of each piece's 13 entry bars carry two different chords**.
So the measurement above stands, the sweep was correct, and a one-bar subject at half-bar harmonic
rhythm does imply two harmonies audibly. That is simply not the property that was missing.

### Why each was refused, and none of it is the harmonic span

*Run 1 -- the lines move together.* "The two statements never rub against each other, they fuse into
one thickened line." Measured afterwards: a scalar head plus a delay that is a whole number of its
own note values gives parallel motion whatever the harmony, and the certifier compares SEMITONE
classes so a chain of diatonic tenths is invisible to it. Filed as **#0509**. Run 1 pinned the one
subject in the frame that cannot stretto for reasons of contour -- my selection error.

*Run 2 -- the subject cannot disagree with itself.* Parallels gone, truncation down to one note, 0
warnings, and still refused: "a tonic arpeggio followed by a dominant tail. Set it against itself at
any displacement and you get tonic-over-tonic, tonic-over-dominant, or dominant-over-tonic -- **all
consonant by construction**." He is describing a pure CHORD-TONE LINE, and `prize_C_3_04` is exactly
that: 0.00 of its sounding duration is a non-chord tone. Only 4 of the 16 prizes are, and the screen
I picked it with had selected for the fault -- a note that distinguishes I from V is by definition a
chord tone of one of them.

*Run 3 -- the dissonance is there and the gate will not let it be prepared.* Pinned the highest
non-chord-tone content in the frame (0.38), a C held from the tonic half across the midpoint into
the dominant half. Bob confirmed the contour fix -- *"oblique then contrary throughout, **no
parallels at all**: this is the better of the two"* -- and refused it anyway:

> in 48 bars of two-part counterpoint there is, so far as I can find, **exactly one dissonance that
> is prepared and resolved at a duration you could hear** ... [bar 44's compound major seventh] is
> the only dissonance of real duration in the piece, **and it is unprepared**.
>
> **Root cause, one sentence:** the piece ... denies itself both engines of forward pull -- it never
> displaces an entry and **it never lets a dissonance last long enough to need resolving** -- so it
> fills the resulting vacuum by repeating bars.

That is **#0511**, found independently by an ear that knows nothing about the gate, down to the
detail. `subject_dcp_stretto._check_verdict` REJECTS an offset outright for any 2nd, 4th, 7th or
tritone on a strong beat, and merely COSTS one on a weak beat. A suspension's dissonance falls on
the strong beat, by definition. So the only dissonances that can survive into a certified stretto
are weak-beat ones -- which is to say unprepared ones -- and that is precisely what Bob found: the
one seventh with any duration sits on beat 4, and it is unprepared.

### The result, stated plainly

**A one-bar subject spanning two harmonies is real, audible, and not the fix.** This finding's
diagnosis was that the subject could not disagree with itself; the true constraint is that the
CERTIFIER refuses every offset in which it would. Give the subject two harmonies and the gate still
throws away every stretto that would make anything of them.

That unifies the cluster, and #0511 holds the mechanism: `quality = consonant / total` plus a hard
strong-beat consonance gate means every property that removes friction survives -- a chord-tone line
(this finding), a static tail (#0497), a stalled pair (#0498), a parallel chain (#0509) -- and the one
figure that creates friction legitimately is refused before it can be scored.

### Consequences for the operator's queue

- **The frame fork is settled and needs no ruling.** `4-4_1bar_half_bar_2v` should NOT be promoted
  into `data/counterpoint/subjects/`: it would change what every imitative genre draws and buy none
  of what it was swept for. The manifest stays pin-only, reachable only by `--subject-library
  imported`, so all three pieces are reproducible and nothing is at risk. **One fewer ruling owed.**
- **#0497's "no 2-bar frame holds a grail" needs no deeper sweep**, for the same reason.
- **#0500 remains necessary and is not sufficient.** On this frame the follower structurally cannot
  sound its dominant half; Bob on run 3: *"The part that gets dropped is precisely the part that
  makes the subject a subject ... What overlaps is a descending scale."*
- **The next experiment is #0511's measurement**, not another sweep: how often Bach's strettos sound
  a PREPARED strong-beat dissonance. If the answer is "routinely", the gate gains the preparation
  test the checker already implements, every frame is re-swept, and this experiment is worth running
  again on the frame it produces.

**No ratio here is a target** (operator, 2026-09-19).


## Resolution — SUPERSEDED by #0511 (2026-09-21)

No code. This finding's hypothesis was tested to destruction by its own experiment and its
work is relocated, which is what `superseded` is for.

The hypothesis was that a subject confined to one triad cannot stretto and that the certifier
prefers exactly that. `4-4_1bar_half_bar_2v` was swept (96 units, 0 failed, 46 rows with a
certified stretto, 16 prizes), three pieces were composed off it changing only the pinned row,
and blind Bob refused all three. A one-bar subject spanning two harmonies is real and audible
-- he read the harmony off the notes unprompted all three times -- and it is not the fix.

Every consequence this finding reached is either settled here or owned elsewhere:
the frame fork needs no ruling (do not promote `4-4_1bar_half_bar_2v`); #0497 needs no deeper
sweep; #0500 stays necessary and insufficient; and the live question -- what the certifier
must admit -- is #0511's.

Body kept verbatim as the record of the experiment and its negative result, so neither the
frame nor the single-triad screen is re-proposed (`way_of_working.md`: write the negative
result into the data).
