---
id: 497
slug: the-line-frames-curated-prizes-are-unreachable-by-any-draw
severity: high
scope: data/counterpoint/subjects/4-4_1bar_bar_2v_line (promotion), subject_source_dcp_select._select_row
disposition: open
rules: []
blocked_by: []
---

# Twelve of the invention frame's thirteen best subjects are in a list the draw never reads

## Problem

`_select_row` draws from `manifest["subjects"]` (the 500 ranked rows). A PINNED stem searches
`manifest["prizes"] + manifest["subjects"]` -- both. So the curated `prizes` list is reachable only
by `--subject`, never by any seed.

In the invention's own frame that is not a nuance, it is the whole developability of the genre:

| frame | prizes | also in `subjects` | **unreachable by any draw** |
|---|---|---|---|
| `4-4_1bar_bar_2v_line` (the invention's) | 13 | 1 | **12** |
| `4-4_1bar_bar_2v` (invertible) | 33 | 33 | 0 |
| `4-4_2bar_bar_2v_line` | 0 | 0 | 0 |

The invertible frame promoted consistently -- every prize is also a drawable subject. **The line
frame did not**, so its thirteen best rows sit outside the draw.

## Why it matters: the genre cannot develop its subject without them

`_meets_intricacy` is an ordered query over each row's stamped profile -- `rich` wants double
counterpoint at the tenth and twelfth, `tour_de_force` that plus a viable stretto, `grail` that
plus a viable MIRROR stretto. Counted over the DRAWABLE `subjects` of each frame:

| frame | mode | ordinary | rich | tour_de_force | grail |
|---|---|---|---|---|---|
| `4-4_1bar_bar_2v_line` | major | 272 | 145 | **6** | **0** |
| `4-4_1bar_bar_2v_line` | minor | 228 | 114 | **3** | **1** |
| `4-4_2bar_bar_2v_line` | major | 243 | 70 | **0** | **0** |
| `4-4_2bar_bar_2v_line` | minor | 257 | 105 | **0** | **0** |
| `4-4_1bar_bar_2v` (invertible) | major | 290 | 290 | 44 | 15 |
| `4-4_1bar_bar_2v` (invertible) | minor | 210 | 210 | 49 | 18 |

So for the invention as shipped -- line frame, `intricacy: ordinary` -- a seed draws from 500 rows
of which **none** in major can mirror-stretto and **six** can stretto at all. The thirteen rows
that can are the unreachable prizes. **And no 2-bar subject in ANY committed frame reaches
`tour_de_force`**: 2-bar development is a dead end until a frame is swept for it.

That is the mechanical cause of #0496 (the subject welded to its block, never in stretto, which
blind Bob called the single biggest obstacle to the piece being worth hearing). It is not a
planner defect and not W2's ledger: the ledger exhibits what the row certifies, and the row
certifies nothing because the draw cannot see the rows that do.

## Evidence that the material fixes the music

Pinning a prize costs nothing and changes what the piece can say. Five prizes, invention seed 1000,
1-bar, each `--subject`-pinned:

| subject | bars | errors | warnings | exhibition |
|---|---|---|---|---|
| `prize_C_10_555` | 37 | 0 | 2 | `[inversion@None bar 13, stretto@1/4 bar 33]` |
| `prize_Am_3_732` | 37 | 0 | 5 | `[inversion@None bar 13, stretto@1/4 bar 33]` |
| `prize_C_24_1000` | 37 | 0 | 4 | `[inversion@None bar 13, stretto@1/2 bar 33]` |
| `prize_Am_15_1023` | 37 | 0 | 11 | `[inversion@None bar 13, stretto@1/2 bar 33]` |
| `prize_C_74_2161` | 37 | 0 | 12 | `[inversion@None bar 13, stretto@3/8 bar 33]` |

Against the drawn subject's `[inversion@None bar 13]` -- one combination -- every prize gives the
exhibition a STRETTO as well, at no cost in errors, and `prize_C_10_555` halves the warnings.

## Fix sketch

The narrow repair is the promotion: the line frame's prizes must also be listed in `subjects`, as
the invertible frame's are, so a draw can reach them (`tools/dcp_promote_subjects.py`). Whether a
prize should additionally be WEIGHTED in the draw, and whether the invention should raise its
`intricacy` rung from `ordinary` so the draw is restricted to developable rows at all, are the
operator's -- raising the rung to `tour_de_force` would leave major with six subjects until the
frame is swept deeper.

The 2-bar dead end is separate and larger: no committed 2-bar frame has a single `grail` and at
most two `tour_de_force` rows, so a 2-bar invention cannot develop its subject whatever is drawn.
That is a sweep, and it is W7's.

## Repro

```
.venv\Scripts\python.exe -c "import yaml,pathlib; d=yaml.safe_load(pathlib.Path('data/counterpoint/subjects/4-4_1bar_bar_2v_line/subject_prizes.yaml').read_text(encoding='utf-8')); p={r['stem'] for r in d['prizes']}; s={r['stem'] for r in d['subjects']}; print(len(p), len(p&s), len(p-s))"
```

prints `13 1 12`.

## And the prize RANKING is blind to the one thing that makes the devices audible

Blind Bob on `prize_C_10_555` -- the highest-ranked C-major prize, pinned into invention C/1000
(`output/bob_grail_invention_C_1000.md`, 2026-09-20). He confirms the toolkit fires:

> bar 4 takes the first four notes alone and immediately repeats the shape a step higher ... bar 13
> states the subject genuinely inverted, with a free line above it ... bar 33 overlaps the subject
> with itself a crotchet apart at the octave; bars 3 and 7 are the same two lines with the hands
> exchanged -- double counterpoint at the octave, properly done. **That is a real toolkit and I
> will not pretend otherwise.**

And then refuses the SUBJECT:

> Four notes of shape plus two beats of a restruck unison -- half of it is padding, and the padded
> half is undevelopable. ... It kills the stretto. At bar 33 the entries are a crotchet apart at
> the octave. Against a subject with a moving tail that yields real contention; against this one it
> yields the head over a pedal E. **The device fires and produces no audible counterpoint.**

**He is exactly right, and it is measurable.** Over the thirteen prizes, the fraction of the
subject's duration spent in its trailing NON-MOVING run:

| stem | static tail | last two notes | final degree repeated | grail_quality |
|---|---|---|---|---|
| `prize_Am_15_1023` | **0.12** | 0.25 | no | 0.430 |
| `prize_Am_5_325` | 0.25 | 0.31 | no | 0.390 |
| `prize_C_67_2641` | 0.25 | 0.31 | no | 0.350 |
| `prize_C_74_2161` | 0.25 | 0.31 | no | 0.430 |
| `prize_Am_3_732` | 0.25 | 0.50 | no | **0.510** |
| ... | | | | |
| `prize_C_24_1000` | 0.38 | 0.31 | yes | 0.430 |
| **`prize_C_10_555`** | **0.62** | 0.50 | **yes** | 0.470 |

**The row I picked by grail_quality has the worst tail of all thirteen.** That is not bad luck:
`_meets_intricacy` and the grail rank score CERTIFIED CAPABILITY -- invertible at the tenth and
twelfth, a viable stretto, a viable mirror stretto -- and **a static tail makes those capabilities
EASIER to certify**, because a pedal is consonant against anything. The ranking therefore rewards
the very property that makes the devices inaudible when they fire. Bob's sentence is the test the
ranking does not apply.

Composed at seed 1000, all four moving-tailed prizes are error-clean and exhibit both devices, and
two are as clean as the static one:

| stem | bars | errors | warnings | exhibition |
|---|---|---|---|---|
| `prize_C_67_2641` | 37 | 0 | **2** | `[inversion@None bar 13, stretto@1/2 bar 33]` |
| `prize_Am_5_325` | 37 | 0 | **2** | `[inversion@None bar 13, stretto@1/2 bar 33]` |
| `prize_Am_15_1023` | 37 | 0 | 11 | `[inversion@None bar 13, stretto@1/2 bar 33]` |
| `prize_C_74_2161` | 37 | 0 | 12 | `[inversion@None bar 13, stretto@3/8 bar 33]` |

So a developable subject is available at no cost in faults: **`prize_C_67_2641`** for C major
(`scale(0, 1, 2)+seq(x2)+leap_fill+close(1/4)` -- it does not end on a hold at all) and
**`prize_Am_5_325`** for A minor.

**The selection criterion this yields, in Bob's terms and not a ratio:** a subject whose last half
does not stop moving. The static-tail fraction above is how to read that off a committed row; it is
a screen for choosing among rows, never a target to optimise.
