# The filler of the toccata fugues (2026-10-08)

The operator asked for *"an analysis that describes the filler material"*: everything in the nine keyboard-toccata
fugues that is not the subject or the countersubject. toccata_fragments.md found that 77-91% of the outer-line
strikes in every fugue sit inside a repeated fragment, and gave the subject (S) and countersubject (C) cuts
(S6.2). This study asks what the remainder is. Every figure below is printed by `tools/research/toccata_filler.py`, which
takes about two minutes for all nine; the tables can be regenerated and are not kept beyond this page.

**Verdict.** The filler is most of the music, it is continuous, and every fugue uses the same kind. Only 15-39%
of the outer-line strikes are S or C (exact or variant); 61-85% are filler. Three quarters or more of the filler
(73-96%) falls where no idea sounds in either outer line. Those gaps of a bar or more fill 36-74% of each fugue's
bars. The filler moves in the fugue's running value. Its interval mix is nearly the same in all nine (43-60%
steps, 5-14% leaps wider than a fifth), whatever the subject's own mix is (13-96% steps). It is repetition-built:
66-87% of it lies inside an exactly repeated fragment, and sequences, bariolage and cells cut from the ideas
account for 31-77% of it. A plain scale is the main label for no more than 20%.

The surprise is derivation. The filler shares the ideas' rhythms and interval mix, and S/C cells "match" 13-71% of
it. But the same cells with their intervals rotated (same rhythm, same mix, another order) match as much in five
fugues (910/2, 911, 914/4, 915/3, 916/3). Only four fugues show derivation beyond that chance level: 913/4 (22%
against 2%, its subject head), 913/2 (13% against 4%), 910/3 (14% against 6%) and 915/2 (50% against 32%). In
most of the set the filler is the ideas' *kind* of material, not their cells.

Measured by the Giraud, Groult & Levé (2012) episode detector (§6), partial harmonic sequences in both outer
lines cover 11-71% of each fugue's bars, against about 20% in their WTC I corpus. 40-97% of what they find lies in
our gaps. They reach at least half of 42% of our gaps of a bar or more, close to their own 43% recall on WTC I.

## 1. Method

Tool: `tools/research/toccata_filler.py [--fugue 911/2 ...] [--no-miner]`. It reuses `toccata_fragments` (`_notes`,
`_lines`, `_key`, `_fragments`, `_step_class`) and `toccata_ideas` (`_cut`, `_scan`, `Template`, `Hit`).

1. **Ideas and filler.** The ideas are the S6.2 cuts, scanned over both outer lines by `_scan` (rhythm ≥ 0.85).
   Three fugues get a third idea: 911 adds its middle cell M (1.3-1.4.5), 914/4 adds its bariolage B (2.1-2.4.75,
   which reproduces S6.2's 20 exact and 1 variant hits), and 915/3 adds its oscillation T. A strike inside an
   EXACT or VARIANT hit, in either line, is IDEA. Every other strike in the fugue's bars is FILLER. A strike is a
   (tick, pitch). Where one voice sounds alone it is in both lines but is counted once. Rhythm-only hits are not
   ideas, because a run of even notes matches them almost anywhere (S6.2).
2. **Figures.** A RUN is a maximal stretch of consecutive filler strikes in one line. Runs turned out long and
   mixed (§2.2), so each filler strike gets one label, the first of these that claims it:
   - **held**: its inter-onset interval in the line is a beat or more;
   - **bariolage**: one pitch struck every other note, three times running;
   - **sequence**: a cell of 3-8 strikes stated three times back to back, compared on step classes and rhythm
     (`_key`, generic) with the links between statements left free, and not a plain scale;
   - **derived**: a window of five strikes or more that matches a proper sub-cell of an idea (head, middle or
     tail), with the rhythm equal and at least 60% of the step classes equal. A sub-cell that is a plain run (one
     step class, one note value) does not count, because any scale would match it;
   - **broken chord**: three strikes or more, every interval a third to a fifth, and all pitch classes inside one
     triad or seventh chord;
   - **scale**: four strikes or more, every interval a step;
   - **stub**: a run of one or two strikes that is not held;
   - **other**: none of the above.

   Table 2.1b also gives every detector's claims without the priority, so a strike can count under several labels.
3. **Surface.**
   - Note values: the inter-onset interval in the line.
   - Interval classes: R repeat, S step, 3 third, 5 fourth/fifth, W wider.
   - Register: measured where the other line's latest strike is an idea strike.
   - Harmonic role: `tNoteRole`, counted only for strikes under a `tHarmony` span. Outside a span every note reads
     `chord` by default (all of 911's bars 1-5, for example).
4. **Place.** A filler strike is ALONGSIDE an idea when an idea hit in either line spans its tick. Otherwise it is
   in a GAP: a stretch with no idea sounding in either outer line.
5. **Derivation.** This counts the filler inside a derived window, whatever label won. Two controls:
   - **rotated**: the fugue's own cells with their step classes rotated one and two places, rhythm kept;
   - **cross**: the other eight fugues' cells.
6. **Giraud-Groult-Levé episodes** (§6).

Bars are 1-based (`movement_grid`). The fugue spans are 910/2 1-88, 910/3 1-56, 911/2 1-143, 913/2 1-88, 913/4
1-151, 914/4 1-65, 915/2 1-50, 915/3 1-111 and 916/3 1-97. 915/3 is stored in 4/4 with triplets (its notated
12/16), so its "16ths" read as 8th triplets.

## 2. Idea and filler, and what the filler is made of

### 2.1 Shares

| fugue | notes | in the outer lines | top filler | bottom filler | distinct strikes | filler |
|---|---|---|---|---|---|---|
| 910/2 | 2271 | 76% | 88% | 79% | 1728 | 83% |
| 910/3 | 1097 | 71% | 81% | 75% | 777 | 78% |
| 911/2 | 3813 | 86% | 85% | 80% | 3278 | 83% |
| 913/2 | 1561 | 78% | 74% | 75% | 1218 | 75% |
| 913/4 | 2048 | 84% | 86% | 81% | 1720 | 84% |
| 914/4 | 1599 | 94% | 71% | 53% | 1511 | 67% |
| 915/2 | 1263 | 68% | 61% | 61% | 862 | 61% |
| 915/3 | 2749 | 74% | 71% | 73% | 2021 | 73% |
| 916/3 | 1809 | 87% | 85% | 84% | 1563 | 85% |

The outer lines hold 68-94% of every fugue's notes. The rest, 6-32%, is inner-part material this read cannot see.

### 2.1b Figures: the winning label (exclusive), then each detector's claim (not exclusive)

| fugue | held | bariolage | sequence | derived | broken chord | scale | stub | other |
|---|---|---|---|---|---|---|---|---|
| 910/2 | 8% | 22% | 10% | 14% | 10% | 10% | 0% | 25% |
| 910/3 | 10% | 6% | 14% | 11% | 25% | 20% | 0% | 13% |
| 911/2 | 3% | 12% | 24% | 21% | 13% | 13% | 0% | 14% |
| 913/2 | 18% | 8% | 24% | 7% | 11% | 18% | 1% | 13% |
| 913/4 | 11% | 12% | 29% | 14% | 8% | 7% | 0% | 18% |
| 914/4 | 5% | 25% | 21% | 31% | 2% | 6% | 1% | 10% |
| 915/2 | 1% | 9% | 6% | 35% | 11% | 5% | 2% | 32% |
| 915/3 | 5% | 12% | 28% | 33% | 3% | 4% | 1% | 14% |
| 916/3 | 5% | 3% | 17% | 33% | 21% | 8% | 0% | 11% |

| fugue | held | bariolage | sequence | derived | broken chord | scale | no detector |
|---|---|---|---|---|---|---|---|
| 910/2 | 8% | 23% | 16% | 22% | 27% | 40% | 25% |
| 910/3 | 10% | 7% | 14% | 14% | 30% | 43% | 13% |
| 911/2 | 3% | 12% | 27% | 31% | 33% | 41% | 15% |
| 913/2 | 18% | 10% | 27% | 13% | 23% | 47% | 14% |
| 913/4 | 11% | 13% | 43% | 22% | 35% | 20% | 18% |
| 914/4 | 5% | 25% | 31% | 66% | 25% | 29% | 11% |
| 915/2 | 1% | 9% | 8% | 50% | 12% | 45% | 34% |
| 915/3 | 5% | 12% | 34% | 71% | 7% | 47% | 14% |
| 916/3 | 5% | 3% | 18% | 53% | 29% | 53% | 11% |

Scale steps are everywhere (20-53% of the filler sits in a stepwise stretch of four strikes or more), but they are
mostly *inside* a sequence or a derived cell. A plain scale is the winning label for only 4-20%.

### 2.2 Runs

| fugue | runs | median strikes | longest | runs by majority label |
|---|---|---|---|---|
| 910/2 | 24 | 34 | 397 | mixed 12, bariolage 3, derived 3, other 2, sequence 2 ... |
| 910/3 | 17 | 19 | 132 | mixed 7, broken chord 2, held 2, scale 2 ... |
| 911/2 | 53 | 28 | 386 | mixed 23, derived 12, other 8, stub 7 ... |
| 913/2 | 44 | 5.5 | 115 | mixed 17, held 12, stub 9 ... |
| 913/4 | 25 | 49 | 208 | mixed 13, sequence 4 ... |
| 914/4 | 36 | 12 | 124 | mixed 8, other 7, derived 6, stub 6, bariolage 5 ... |
| 915/2 | 48 | 9 | 53 | other 14, mixed 9, stub 9, derived 8 ... |
| 915/3 | 34 | 30 | 218 | mixed 14, sequence 7, stub 6 ... |
| 916/3 | 24 | 50 | 175 | mixed 16, derived 5 ... |

A filler run is typically dozens of strikes long and changes figure inside itself. In 911 one run lasts 386
strikes. This is why the labels are given per strike rather than per run.

## 3. Its surface

### 3.1 Note values (share of inter-onset intervals)

| fugue | filler | idea |
|---|---|---|
| 910/2 | 16th 60%, 8th 20%, 32nd 6% | 16th 58%, 8th 40% |
| 910/3 | 16th 63%, 8th 19%, quarter 6% | 8th 66%, 16th 29% |
| 911/2 | 16th 63%, 8th 15%, 32nd 11% | 16th 58%, 8th 37%, dotted 8th 4% |
| 913/2 | 16th 49%, 8th 30%, quarter 11% | 8th 66%, 16th 25%, half 8% |
| 913/4 | 8th 47%, 16th 41%, quarter 8% | 8th 74%, quarter 12%, 16th 9% |
| 914/4 | 16th 76%, 8th 18%, quarter 4% | 16th 93%, 8th 7% |
| 915/2 | 8th 60%, 16th 39% | 8th 64%, 16th 36% |
| 915/3 | 8th triplet 78%, quarter triplet 16% | 8th triplet 73%, quarter triplet 25% |
| 916/3 | 16th 71%, 8th 20%, quarter 4% | 16th 70%, 8th 21%, dotted 8th 9% |

### 3.2 Interval classes, repeat / step / third / fourth-fifth / wider

| fugue | filler (inside a run) | idea (inside a hit) |
|---|---|---|
| 910/2 | 6 / 52 / 16 / 17 / 8 | 0 / 96 / 1 / 1 / 1 |
| 910/3 | 6 / 52 / 19 / 18 / 5 | 22 / 60 / 3 / 13 / 3 |
| 911/2 | 3 / 52 / 18 / 17 / 10 | 5 / 50 / 35 / 5 / 5 |
| 913/2 | 2 / 58 / 10 / 19 / 11 | 0 / 83 / 12 / 2 / 2 |
| 913/4 | 5 / 43 / 20 / 18 / 14 | 8 / 52 / 6 / 16 / 17 |
| 914/4 | 1 / 51 / 20 / 14 / 14 | 0 / 13 / 21 / 21 / 45 |
| 915/2 | 3 / 60 / 7 / 19 / 11 | 0 / 64 / 4 / 20 / 12 |
| 915/3 | 7 / 54 / 15 / 11 / 14 | 15 / 62 / 7 / 10 / 7 |
| 916/3 | 3 / 57 / 17 / 16 / 7 | 2 / 68 / 9 / 10 / 11 |

### 3.3 Register against a concurrent idea in the other line

| fugue | filler with an idea sounding in the other line | of it above the idea | median distance (semitones) | within an octave | beyond two octaves |
|---|---|---|---|---|---|
| 910/2 | 9% | 76% | 19 | 25% | 28% |
| 910/3 | 12% | 65% | 16 | 30% | 9% |
| 911/2 | 21% | 55% | 15 | 33% | 9% |
| 913/2 | 23% | 26% | 18 | 31% | 16% |
| 913/4 | 4% | 80% | 16 | 28% | 9% |
| 914/4 | 19% | 76% | 15 | 34% | 17% |
| 915/2 | 27% | 56% | 19 | 12% | 21% |
| 915/3 | 22% | 46% | 18 | 29% | 24% |
| 916/3 | 14% | 50% | 16 | 32% | 18% |

Which side the filler is on follows from the line: filler in the top line is above an idea in the bottom. "Above"
is therefore the share of concurrent filler that sits over a bass entry.

### 3.4 Harmonic role (strikes under a `tHarmony` span; 70-86% of strikes are)

| fugue | filler: chord / passing / neighbour / suspension / appoggiatura / escape | idea: same |
|---|---|---|
| 910/2 | 82 / 6 / 6 / 2 / 3 / 1 | 80 / 14 / 5 / 0 / 0 / 1 |
| 910/3 | 78 / 8 / 6 / 0 / 5 / 2 | 71 / 17 / 4 / 0 / 3 / 5 |
| 911/2 | 79 / 11 / 4 / 0 / 4 / 2 | 76 / 13 / 5 / 0 / 5 / 0 |
| 913/2 | 79 / 11 / 2 / 4 / 2 / 1 | 77 / 13 / 1 / 9 / 0 / 0 |
| 913/4 | 84 / 8 / 1 / 1 / 2 / 3 | 86 / 5 / 0 / 3 / 6 / 1 |
| 914/4 | 79 / 4 / 6 / 0 / 8 / 4 | 87 / 1 / 0 / 0 / 10 / 2 |
| 915/2 | 76 / 19 / 2 / 0 / 3 / 0 | 76 / 17 / 5 / 0 / 1 / 0 |
| 915/3 | 74 / 12 / 7 / 0 / 3 / 3 | 79 / 3 / 18 / 0 / 0 / 0 |
| 916/3 | 77 / 14 / 2 / 0 / 5 / 1 | 77 / 20 / 0 / 0 / 2 / 1 |

Anticipations are 0% everywhere and are left out.

## 4. Where it sits

| fugue | filler alongside an idea | in a gap | gaps ≥ 1 bar | their bars (share of the fugue) | longest gap (bars) | derived, alongside / in gaps |
|---|---|---|---|---|---|---|
| 910/2 | 9% | 91% | 10 | 65.5 (74%) | 32.1 | 40% / 20% |
| 910/3 | 12% | 88% | 8 | 36.2 (65%) | 11.3 | 18% / 14% |
| 911/2 | 21% | 79% | 15 | 80.2 (56%) | 12.9 | 53% / 26% |
| 913/2 | 23% | 77% | 13 | 43.8 (50%) | 10.2 | 19% / 11% |
| 913/4 | 4% | 96% | 13 | 111.5 (74%) | 23.8 | 31% / 21% |
| 914/4 | 19% | 81% | 9 | 32.1 (49%) | 8.6 | 53% / 69% |
| 915/2 | 27% | 73% | 10 | 17.8 (36%) | 3.0 | 29% / 57% |
| 915/3 | 22% | 78% | 12 | 58.5 (53%) | 12.0 | 77% / 70% |
| 916/3 | 14% | 86% | 17 | 71.1 (73%) | 9.3 | 68% / 50% |

There are 75 gaps of two bars or more (the tool lists each with its three commonest labels). The commonest label
in each is a sequence in 30 of them, derived in 21, broken chord in 8, other in 7, bariolage in 4, scale in 4 and
held in 1. Examples:
- 913/4's gaps at 20-30 and 139-151 are 54-60% sequence.
- 913/4's gap at 118-133 is 48% bariolage.
- 914/4's gaps at 21-26 and 36-41 are about 50% bariolage, its subject's own second bar.
- 915/3's gaps at 56-63 and 100-106 are about 60% derived (its countersubject's turn).
- 916/3's gaps are built on its subject tail, the five-step descent (`+W -S -S -S -S`, 393 filler strikes).

## 5. Does the filler derive from the ideas?

| fugue | cells | own cells | own cells rotated | other fugues' cells, mean | (max) | inside a repeated fragment | commonest own cells, filler strikes |
|---|---|---|---|---|---|---|---|
| 910/2 | 54 | 22% | 24% | 12% | 36% (911/2) | 82% | C3-9 `-S +S -S -S -S +S` 36; C3-13 34 |
| 910/3 | 52 | **14%** | 6% | 16% | 40% (910/2) | 66% | C1-5 head `+S +S -3 +S` 25; C5-12 tail `+5 -S +S -5 +5 -S +S` 24 |
| 911/2 | 257 | 31% | 33% | 10% | 26% (914/4) | 81% | C12-18 `-S +S +S +S +S -3` 151; C13-19 57; C1-5 head `R -S +S -3` 50 |
| 913/2 | 9 | **13%** | 4% | 15% | 29% (916/3) | 77% | S1-5 head `+S +S +S +S` (eighth, eighth, 16th, 16th) 59 |
| 913/4 | 23 | **22%** | 2% | 10% | 19% (914/4) | 85% | S1-5 head `-S -S -3 +W` 183; S1-6 91 |
| 914/4 | 135 | 66% | 66% | 20% | 55% (911/2) | 87% | S1-9 head `-S +S -3 +S -3 +S -3 +W` 189 |
| 915/2 | 27 | **50%** | 32% | 4% | 16% (910/3) | 82% | S1-6 head `-S -S -S +S -S` 103 |
| 915/3 | 172 | 71% | 70% | 0% | 0% | 85% | C1-11 head `+3 -S +S +S -S +S +S -S +S +S` 208 |
| 916/3 | 108 | 53% | 50% | 15% | 49% (910/2) | 83% | S5-10 tail `+W -S -S -S -S` 393 |

How to read the controls:
- The **rotated** control keeps a cell's rhythm and its mix of steps and leaps and changes only their order. Where
  it matches as much filler as the true cell, the match says "same rhythm, same interval mix", not "this cell".
  That holds for five fugues. Four exceed it (bold).
- The **cross** control mostly fails on rhythm: 915/3's triplets meet no other fugue's cells. Its maxima show a
  shared 16th vocabulary: 911's cells match 55% of 914/4's filler and 910/2's cells match 49% of 916/3's.
- 911's middle cell M is itself an idea, so its many variants count as idea, not filler. That is why 911's derived
  share is no higher.

## 6. Episodes as partial harmonic sequences (Giraud, Groult & Levé, ISMIR 2012)

The coordinator asked for this measurement after the operator asked us to read the paper. It is adapted to the two
outer lines (`_ggl_line`, `_report_ggl`):

- **Pattern and occurrences.** In one line, a pattern is the p strikes in one period starting at strike e. It is
  compared with occurrence r (strikes e+(r−1)p .. e+rp−1) for r = 2, 3, 4, stopping at the first failure.
- **Matching an interval.** Interval i runs from strike i to i+1. It matches when its LENGTH is equal and its pitch
  is QPI-similar. The length is that of the strike it arrives on: the inter-onset interval and the rest before it.
  So the first strike's length is never checked, and the last interval, which arrives on the next occurrence's
  first strike, is matched on pitch alone. Any other length mismatch fails the occurrence outright.
- **QPI.** Unison only matches unison. Otherwise two intervals match when they go the same way and one class holds
  both sizes: short 1-3, medium 3-7, large 6 or more semitones (the classes overlap).
- **Threshold.** score ≥ 0.5 p.
- **Starts and periods.** A candidate start is the first strike at or after each quarter beat. The periods are a
  quarter, half a bar, a bar and two bars.
- **Episode.** Both outer lines hold a repeat starting at the same onset with the same period. Overlapping
  detections of one period merge.

| fugue | episodes (quarter / half bar / bar / two bars) | bars detected (share) | of it in our gaps | of it over an idea | our gaps ≥ 1 bar: touched / at least half covered | our gap time found |
|---|---|---|---|---|---|---|
| 910/2 | 45 (22 / 16 / 5 / 2) | 48.7 (55%) | 73% | 27% | 9/10 / 6/10 | 54% |
| 910/3 | 22 (7 / 13 / 2 / 0) | 19.3 (35%) | 64% | 36% | 4/8 / 2/8 | 34% |
| 911/2 | 47 (11 / 30 / 6 / 0) | 56.9 (40%) | 68% | 32% | 12/15 / 6/15 | 41% |
| 913/2 | 14 (1 / 6 / 7 / 0) | 22.5 (26%) | 65% | 35% | 7/13 / 2/13 | 32% |
| 913/4 | 36 (13 / 3 / 16 / 4) | 67.4 (45%) | 97% | 3% | 12/13 / 9/13 | 59% |
| 914/4 | 62 (39 / 14 / 9 / 0) | 46.0 (71%) | 48% | 52% | 9/9 / 8/9 | 67% |
| 915/2 | 31 (11 / 18 / 1 / 1) | 31.0 (62%) | 40% | 60% | 6/10 / 4/10 | 47% |
| 915/3 | 63 (19 / 41 / 3 / 0) | 63.2 (57%) | 45% | 55% | 11/12 / 7/12 | 47% |
| 916/3 | 13 (6 / 6 / 1 / 0) | 11.0 (11%) | 80% | 20% | 8/17 / 1/17 | 12% |

Over all nine, 78 of our 107 gaps of a bar or more are touched by a detection and 45 (42%) are at least half
covered. Their WTC I figures are about 20% of bars labelled, 43% of ground-truth episodes found, and under 5%
overlap with subject entries.

- **Where it agrees.** The detector is a sequence finder, and the filler's gaps are mostly sequences (§4). It
  recovers the long sequences toccata_fragments.md had found by hand, for example 913/4's one bar said three times
  at 63-68 and its sequence at 109-114, both reaching r = 4 with a one-bar period.
- **Where it disagrees.** It labels far more than 20% of the bars, and 3-60% of what it labels lies over an idea.
  Only 913/4 stays under 5%. The cause is that these subjects are themselves sequences:
  - 911's S is said twice in a row;
  - 914/4's B is a bariolage;
  - 915/2's S is a scale;
  - 915/3's S is one long-short pair sequenced four times.

  A solo exposition also passes the both-lines test trivially, because there both outer lines are the one voice.
- **916/3** is the opposite case: 11% of bars, 12% of our gap time. Its gaps are built on the subject tail's
  five-step descent (§4). The likely reason (not measured) is that the other line runs free against it, which the
  both-lines test rejects.

The detected spans are listed by the tool (417 in all) and not reproduced here.

## 7. Rules

1. **9/9: filler is most of the outer-line music**, 61-85% of the distinct strikes (S, C and their variants, plus
   M/B/T, are 15-39%).
2. **9/9: the filler sits mostly where no idea sounds in an outer line**, 73-96% of it. Gaps of a bar or more cover
   36-74% of the bars, and at least 49% in 8/9 (915/2 is the exception at 36%). Filler against an entry, the free
   part, is only 4-27% of the filler.
3. **9/9: the filler's interval mix is the same fugue to fugue**: 43-60% steps, 7-20% thirds, 11-19%
   fourths/fifths, 5-14% wider, 1-7% repeats. The ideas range from 13% steps (914/4) to 96% (910/2).
4. **9/9: the filler moves in the running value.** Its commonest value is the 16th in 6/9, the 8th in 2/9 (913/4,
   915/2) and the 8th triplet in 915/3. It is faster than the subject in 3/9 (910/3, 913/2, 913/4: 24-34 points
   more 16ths than the ideas), level within 5 points in 5/9, and slower in 914/4, whose subject is all 16ths.
5. **9/9: filler is repetition-built.** 66-87% lies inside an exactly repeated fragment. Sequence, bariolage and
   derived cells together take 31-77% (46% or more in 7/9). A plain scale is the winning label for at most 20%,
   although 20-53% lies inside a stepwise stretch.
6. **8/9: a filler run is a mixture**, not one figure ("mixed" is the commonest run class; 915/2 is the
   exception). Median runs are 5.5-50 strikes and the longest 53-397.
7. **Across the set, sequence comes first in the gaps.** It is the commonest label in 30 of the 75 gaps of two
   bars or more, derived cells in 21.
8. **9/9: against an idea, the filler is far from it**: median 15-19 semitones, within an octave only 12-34% of the
   time. It is above a bass entry at least half the time in 7/9; 913/2 (26%) and 915/3 (46%) put it
   below.
9. **9/9: the filler is no more dissonant than the ideas**: 74-84% chord tones, within 8 points of the ideas' share,
   and suspensions are at most 4% of the filler.
10. **4/9: the filler derives from the ideas beyond chance**: 913/4 (subject head `-S -S -3 +W`), 913/2 (subject
    head), 910/3 (countersubject head and tail) and 915/2 (subject head). In 5/9 the true cells match no more
    filler than the same cells rotated: the filler shares the ideas' rhythm and interval mix, not their order.
11. **9/9: the Giraud-Groult-Levé detector finds the gaps' sequences** (it touches 78 of 107 gaps of a bar or more
    and half-covers 42%). It over-labels the ideas in 8/9 (over 5% of its detections lie over an idea), because
    these subjects are sequences themselves.

## 8. Limits

- **Outer lines only.** 6-32% of each fugue's notes are inner. An inner-voice entry is invisible, so a gap may be
  an inner entry rather than an episode, and the "alongside" shares are floors. Voice separation is refused work
  (CLAUDE.md), so this cannot be fixed by reading the actuators as voices.
- **910/2 bars 57-88** carry no S or C hit, not even a rhythm-only one, in 32 bars. Either the fugue cut (last bar
  88) runs into a free close, or the late entries are inner or transformed. The 910/2 figures should be read with
  that in mind until the operator rules on the cut.
- **The cuts are provisional** outside 911 (S6.2), and every share moves with them. 913/2's and 915/2's
  countersubjects are only four strikes, so they give no sub-cells and their derivation rests on the subject alone.
- **The labels are a priority order.** The exclusive table depends on it, which is why the non-exclusive claims
  are given too. The 60% step-class rule for "derived" is generous for short cells, and the rotated control is
  what makes it readable.
- **Harmonic role** comes from the beat-window identifier (`tHarmony` 3.0.0). A short note is weighed by its
  duration and absorbed into its beat's chord, so passing motion inside a beat is undercounted, and 14-30% of the
  strikes have no span at all. The ~80% chord-tone share is a property of that labelling as much as of the music.
- **The Giraud-Groult-Levé adaptation reads strikes, not voices.** "Both outer lines" stands in for their voice
  pairs, our gaps stand in for their hand-labelled ground truth, and rests are read from MIDI gates (seldom
  present). The figures are comparable in kind with theirs, not in detail.
