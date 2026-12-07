# The keyboard toccatas as repeated fragments (2026-10-08)

The operator's observation, 2026-10-08: *"bach takes small, often scalar or near scalar runs, rather like a subject
and cs. the subject is played repeatedly with transposition, the cs also, in close to lockstep rhythm."* This is the
measurement: BWV 911 first and in depth (S1-S5; `canonical.db` movements 1691 and 1692, the free opening with its
Adagio, 33 bars, and the fugue, 143 bars), then the other keyboard toccatas BWV 910 and 912-916 (S6).

**This file is the record of the whole 2026-10-08 session** (branch `s/bwv911-fragments`). In order:

| step | what | where |
|---|---|---|
| 1 | BWV 911 as repeated fragments, top and bottom lines | S1-S5 |
| 2 | the operator's reading of 911's fugue: two ideas, and a variation by relative pitch at bars 12-13 | S3.1 |
| 3 | the other six toccatas: coverage, ideas, the weave per fugue | S6.1-S6.3 |
| 4 | what varies on restatement: the pitches, not the rhythm | S6.4 |
| 5 | three papers the operator supplied, applied to the corpus | S7 |
| 6 | the companion studies he asked for: key journeys, struck chords, filler | S8; `toccata_keys.md`, `toccata_chords.md`, `toccata_filler.md` |
| 7 | the paired-ideas composer (subject + countersubject, 911's case) and its variation operator | S9; `toccata_subject.md`; `src/paired_ideas/` |
| 8 | the operator's earlier Barok fragments code, reviewed | S10 |
| 9 | corrections made along the way | S11 |
| 10 | what a toccata fugue is made of: the synthesis | S12 |
| 11 | open questions, and the tools that reproduce every number | S13, S14 |

**Verdict: confirmed in every toccata, and most strongly in the fugues.** In 911, 84% of the fugue's top-line
strikes and 83% of its bottom-line strikes lie inside a fragment that recurs three times or more under diatonic
transposition (72% and 69% under exact transposition). The fugue weaves two ideas (the operator's reading, S3.1):
an eight-note SUBJECT, said twice in a row at each entry, and a COUNTERSUBJECT that opens with one half-bar dotted
cell sequenced down by step. A 16th-note companion runs against both in lockstep, and the episodes are built from
the subject's middle cell, varied by relative pitch, and a handful of three- and four-note 16th cells. The Adagio
repeats less (55% top, 64% bottom) and what it repeats is rising scales in eighths. Across all nine toccata fugues
the same holds: 77-91% of the outer-line strikes sit inside a repeated fragment, against 28-68% in the free
sections and Adagios (S6). Inside a restatement the rhythm is fixed and the pitches move, chiefly at the leaps
(S6.4). Point-set pattern discovery over every voice finds exactly the operator's two ideas in 911 and, in every
fugue, the subject and (where there is one) the countersubject as the primary patterns (S7.2).

Tools: `tools/research/toccata_fragments.py` finds exact repeats (`--bwv`, `--match generic|semitone`, `--dump BAR_LO
BAR_HI`); `tools/research/toccata_ideas.py` traces named ideas approximately and prints a weave map (`--bwv`, `--ordinal`,
`--idea LETTER LINE START END`, `--last-bar`). Every number below is their output; the full tables are regenerable
and not kept.

## 1. Method

1. **Timesteps.** Every distinct onset tick is a timestep. At each, the notes sounding (onset to the later of the
   MIDI gate and the inter-onset interval) give a TOP and a BOTTOM pitch.
2. **Lines.** The TOP LINE is the top pitch at every timestep where it is struck; the BOTTOM LINE likewise. A held
   top note over a running inner part is one entry. Where one voice sounds alone, the two lines coincide.
3. **Fragments.** A sliding window of 4 to 64 line entries is keyed on its relative pitches and its rhythm (each
   inter-onset interval in 32nds). `generic` keys an interval by step class (R repeat, S step, 3 third, 5
   fourth/fifth, W wider, signed), so a diatonic sequence or a tonal answer matches; `semitone` keys it exactly. A
   key seen three times or more is a repeated fragment. The longest are reported first; a shorter one only where it
   recurs outside every longer fragment already reported.
4. **Lockstep.** For each occurrence of a repeated fragment, the OTHER line over the same tick span is read the same
   way; the lockstep share is the mean pairwise overlap of those shapes across the occurrences.

Caveats. Only the two outer sounding lines are read: a subject in an inner part is invisible, and a rest in the
lower part makes the upper the bottom for a beat, which is what caps most lockstep shares below 100%. Pitches in
the tables are the tool's ASCII sharps (`D#` is E♭ in this key).

## 2. Coverage

| movement | line | strikes | repeated fragments (generic) | strikes inside one, generic | exact | steps among intervals |
|---|---|---|---|---|---|---|
| 1 (free + Adagio, 33 bars) | top | 425 | 17 | 55% | 36% | 64% |
| 1 | bottom | 323 | 13 | 64% | 27% | 60% |
| 2 (fugue, 143 bars) | top | 1869 | 79 | 84% | 72% | 56% |
| 2 | bottom | 1701 | 76 | 83% | 69% | 45% |

The lines are predominantly stepwise: a step is 45-64% of every line's intervals, a repeat 1-5%, and the rest is
split between thirds and leaps.

## 3. The fugue (movement 2)

### 3.1 Two ideas (the operator's reading, 2026-10-08)

*"The first 8 notes are the subject. The cs starts with G4 in bar 4 to the end of bar 5. From then on, it's eternal
weaving of those 2 ideas."* Read off the first voice alone, bars 1-5 (`--dump 1 6`):

| idea | bars | notes | rhythm (32nds) | first heard |
|---|---|---|---|---|
| SUBJECT (S) | 1.2.5-2.1.5 | G E♭ C D E♭ G E♭ C | `4 4 2 2 4 4 4` (two eighths, two 16ths, three eighths) | twice in a row at pitch (1.2.5, 2.2.5) |
| (link) | 3.2.5-3.4.75 | G, A♭ A♭ G A♭ F | the dotted cell's first statement | -- |
| COUNTERSUBJECT (C) | 4.1-5.4.75 | G G F G E♭, F F E♭ F D, then E♭ D C D E♭ F G E♭ A♭ B C D G E♭ D C | `4 6 2 2 2` (eighth, dotted eighth, three 16ths) twice, then 16 16ths | once |

The answer enters at 6.2.5 in the top line as C B♭ G A B♭ D: tonal (the head's G is answered by C), so `generic`
matching finds it where `semitone` does not. The countersubject opens with one half-bar cell sequenced down by step.

`tools/research/toccata_ideas.py` slides the two ideas as templates over both outer lines and grades every hit EXACT
(rhythm and step classes equal), VARIANT (rhythm at least 85% equal, step classes at least 60%) or RHYTHMIC (rhythm
alone), printing a bar-by-bar weave map:

| idea | exact | variant | rhythmic only |
|---|---|---|---|
| S (8 notes) | 21 | 10 | 27 |
| C (26 notes) | 8 | 4 | 11 |

71 of the 143 bars (50%) carry S or C, exact or variant, in an outer line; 99 (69%) counting rhythm-only hits. An
inner-voice statement is invisible to this read, so that is a floor. Every entry has the same shape: S twice in a
row, the link, then C, all in one line. That happens at bars 1-5, 6-9 (the answer), 14-17, 53-56, 59-62, 65-68,
91-93, 101-104 and 121-123.

**The variation in the bass at bars 12-13.** The operator: *"lh in bars 12 and 13 are a variation on the
subject. that's why i said relative pitch."* Against the whole eight-note subject it scores 71% on rhythm and 43%
on step classes, so the exact matcher misses it. It is a variation of the subject's MIDDLE: the five notes E♭ C D
E♭ G (eighth, two 16ths, two eighths, `-3 +S +S +3`). The bass plays that cell with its two steps kept and its
thirds turned (`R +S +S -3`, `-W +S +S -3`): B♭ B♭ C D B♭ at 12.3, E♭ E♭ F G E♭ at 13.1, F F G A♭ F at 13.3, a
sequence up by step. Traced as a third idea (`--idea M TOP 1.3 1.4.5 --pitch 0.5`) the cell is heard 28 times exactly
and 42 times as a variant in the outer lines, almost always with the rhythm intact and one or both thirds changed:
bars 6-7, 11-13, 14-16, 19-25, 29-34, 44-45 are built from it in the bass or the treble. That is the weaving the
ear reports: not the eight notes whole, but their middle cell, sequenced, with its leaps free and its steps and
rhythm fixed.

### 3.2 How often the two ideas recur, exactly, in the outer lines (the exact matcher)

| fragment | line | count | where (bar.beat of the first strike) |
|---|---|---|---|
| S, 8 entries, `-3 -3 +S +S +3 -3 -3` | bottom | 12 | 1, 2, 14, 15, 43, 44, 53, 54, 65, 66, 91, 110 |
| S, 8 entries, same | top | 9 | 1, 2, 59, 60, 84, 101, 102, 121, 131 |
| S's inner six, `-3 +S +S +3 -3` | top | 15 | the nine above plus 6, 7, 32, 33, 38, 120 |
| C's cell, 6 entries, `R -S +S -3 +S` | bottom | 18 | always in a triple half a bar apart: 3-4, 16-17, 46-47, 56-57, 68-69, 92-93 |
| C then the tail, 17 entries | top | 7 | 3, 8, 34, 61, 103, 122, 132 |
| S x2, C and the tail in one line, 43 entries | bottom | 3 | 54.4, 66.4, 91.2 |

S is heard exactly 21 times in the outer lines over 143 bars, and almost always twice in a row (the pairs 1-2, 14-15,
43-44, 53-54, 65-66, 59-60, 101-102, 120-121). C's cell is never heard once: 18 occurrences in six triples. Where
`semitone` matching is used S still recurs 11 times in the bottom and 7 in the top, so most of the restatements
are real transpositions (C, G, F, B♭ ...), not only diatonic ones.

### 3.3 What runs against each idea is in lockstep, cell for cell

Bars 54-58 (`--dump 54 58`): S twice then C in the bottom line from 54.2.5, a 16th-note companion in the top line.

| against | companion, top line | restated |
|---|---|---|
| S x2 | G A B C G E♭ G C: a rising scale fourth then S's broken chord down, 8 16ths | three times at pitch, every half bar from 54.2.25 |
| C | E♭ D C F A♭ F C D / B♭ F D E♭ G E♭ B C / A♭ E♭ C D F D A B: a half-bar 16th cell | sequenced a half bar at a time, down with C's cell |

The 36-entry run of 16ths that carries this companion (`+S +S +S -5 -3 +3 -5 +3 ...`) recurs three times in the
top line, at 55.2.25, 67.2.25 and 91.4.25, each time against S x2 + C in the bottom line (54.4, 66.4, 91.2),
and its lockstep share is 78% (74% under exact transposition): the same two-line texture, transposed, three times.
The 33-entry S x2 + C run in the bottom at 3.2.5, 16.2.5, 55.4.5, 67.4.5 scores 12%, because at bars 3 and 16 the
line is alone or against free material; the companion attaches to it from bar 55.

The companion's own cells recur beyond those three places:

| cell | line | count | where |
|---|---|---|---|
| `+S +S +S -5 -3 +3 -5`, 8 16ths (G A B C G E♭ G C) | bottom | 18 | 60-61 (x3), 72-73 (x3), 84 (x2), 101-102 (x3), 110-111, 121 (x2), 130-131 (x3) |
| `+5 +S +S +S -5 -3 +3 -5 +5 +S +S +S`, 13 entries | bottom | 7 | 60.4, 73.2, 102.2, 110.1, 121.3, 130.3, 131.2 |
| `+3 -3 -5 +S +W -5 -3 +S`, 9 entries | bottom | 9 | 62-63 (x3), 74-75 (x3), 85-86 (x2), 133 |

So when the subject moves to the top line (bars 59-61, 84, 101-102, 120-121, 131) the companion's rising-fourth
cell is in the bottom under it, three times in a row again, and a 30-entry bottom run at 60.2, 72.4 and 101.4 (44%
lockstep) is that cell three times plus its continuation.

### 3.4 The episodes use the same cells

| cell | rhythm | top | bottom | where |
|---|---|---|---|---|
| three steps up, `+S +S +S` | 16ths | 57 | 48 | everywhere: 5, 10, 25, 37-41, 47, 54-55, 63-69, 83-91, 99-105, 110-117, 124, 130-134 |
| three steps down, `-S -S -S` | 16ths | 39 | 16 (4 down) | 8-13, 19-23, 31, 36, 42, 88, 94, 114 (the descending-scale episodes) |
| `+S +S -5` | 16th, 32nd, 32nd | 32 | -- | 59, 77-82, 90, 99-100, 109, 114-119, 135-136 |
| `+S +S -5` | 16ths | 27 | -- | 5, 10, 28, 47, 54-55, 58, 64-67, 76, 83-94, 106-114, 124, 138 |
| `+S -3 +S` | 16ths | 24 | -- | 3-4, 8-9, 18, 34-35, 37, 62-63, 103-104, 122-123, 132-134 |

Every one of these is a 16th-note cell of three or four notes, stepwise or with one leap, and the three-note scale
run alone starts 105 times across the two lines. The episodes do not introduce new material: they run the
subject's tail, the companion's rising fourth and the plain scale in sequence.

## 4. The free opening and the Adagio (movement 1)

| fragment | line | count | lockstep | where |
|---|---|---|---|---|
| the opening cell, 13 entries, `+2 -3 +1 +2 -3 +1 -2 -2 -1 -2 -2 -1`, 16th then 32nds | both | 3 | 100% | 2.1 C5, 2.3 C4, 3.1 C3 |
| the turn, 5 entries, `-2 +2 -3 +1`, 32nds | top | 8 | -- | 2.2.875, 2.4.875, 4.4.375, 5.1.375, 5.2.375, 5.3.375, 10.2.375, 32.3.375 |
| six 32nds down the scale | both | 5 | 90% | 2.2.25, 2.4.25, 30.3.625, 30.3.75, 30.3.875 |
| four eighths up the scale, `+S +S +S` | top | 20 | -- | 12.3-12.4.5, 16.3-16.4.5, 22.2, 27.1.5-28.3.5 |
| ten eighths up the scale | top | 3 | -- | 27.1.5 (F♯4 to G5 across 27-28) |
| five eighths up the scale in the bass, `+2 +1 +2 +2 +2` | bottom | 4 | -- | 13.3 F2, 15.1 C3, 17.3.5 F3, 25.3 G2 |

The free line (bars 1-4) is one half-bar cell -- a turn then a scale down -- restated an octave lower three times
(toccata.md S6d already records this), and its turn figure comes back inside the Adagio at bars 5, 10 and, as the
last gesture, bar 32. The Adagio's repetition is scalar and in eighths: rising runs of four to ten notes in the top
line at bars 12, 16, 22 and 27-28, and a rising fifth in the bass at bars 13, 15, 17 and 25, each time from a
different pitch. Under exact transposition the Adagio keeps 36% (top) and 27% (bottom) coverage against the fugue's
72% and 69%: its restatements are diatonic, not real.

## 5. What this says for the toccata build

toccata.md S6p found that Bach's sections are *one idea carried by one process* where ours are a mosaic of one-bar
cells. This measurement names the process for the fugue of 911:

1. **Two ideas, each already a repetition.** The subject is eight notes said twice in a row; the countersubject
   opens with one half-bar dotted cell sequenced down the scale. Every entry has that shape: S S, link, C in one line.
2. **The other line runs in lockstep.** Against S S, one 16th cell three times at pitch; against C, a half-bar 16th
   cell sequenced with it. The pair recurs as a unit, transposed, three times (78% lockstep).
3. **Variation is by relative pitch, with rhythm and steps fixed.** The subject's middle cell (eighth, two 16ths,
   two eighths) is heard 70 times in the outer lines, 42 of them with a third changed and the steps and rhythm
   kept (bars 11-13 in the bass are the operator's example). An exact-interval matcher misses most of the weave.
4. **The episodes are the same cells.** Three- and four-note 16th cells, stepwise or with one leap, in sequence; no
   fresh material. The three-note scale run alone is the commonest fragment in both lines.
5. **Restatement is mostly real transposition.** Exact-semitone coverage is 72%/69% of the fugue, against the
   Adagio's 36%/27%: a fugue restates at the fifth and the octave, an Adagio sequences within the key.

A generator that wants 911's body therefore needs two cells, a sequencing operator and a relative-pitch variation
operator that keeps rhythm and steps and frees the leaps, not a chain of unrelated one-bar ideas.

## 6. The other toccatas: BWV 910, 912-916 (2026-10-08, the operator's *"run analysis on the other toccatas"*)

### 6.1 Coverage, every stored movement

Share of outer-line strikes inside a fragment that recurs three times or more (`toccata_fragments.py`, windows 4-64
strikes). Section kinds are toccata.md S2.2's hand cuts. Four stored movements hold a fugue plus another section
(marked +), so their figures mix the two.

| movement | sections | strikes top / bottom | generic, top / bottom | exact, top / bottom |
|---|---|---|---|---|
| 910/1 | FREE + ADAGIO | 477 / 345 | 58% / 61% | 51% / 38% |
| 910/2 | FUGUE | 983 / 942 | 83% / 86% | 71% / 71% |
| 910/3 | FUGUE 3/4 + CLOSE | 483 / 501 | 73% / 72% | 54% / 61% |
| 911/1 | FREE + ADAGIO | 425 / 323 | 55% / 64% | 36% / 27% |
| 911/2 | FUGUE | 1869 / 1701 | 84% / 83% | 72% / 69% |
| 912/1 | (stored incomplete, S1 of toccata.md) | 813 / 760 | 79% / 85% | 65% / 68% |
| 912/2 | (stored incomplete) | 434 / 420 | 58% / 70% | 31% / 44% |
| 913/1 | FREE + IMIT | 366 / 313 | 60% / 65% | 32% / 24% |
| 913/2 | FUGUE | 620 / 673 | 77% / 86% | 63% / 77% |
| 913/3 | ADAGIO | 257 / 203 | 62% / 62% | 53% / 36% |
| 913/4 | FUGUE 3/4 | 917 / 932 | 85% / 88% | 70% / 72% |
| 914/1 | FREE + IMIT | 134 / 105 | 66% / 69% | 49% / 37% |
| 914/2 | IMIT | 196 / 114 | 68% / 39% | 57% / 18% |
| 914/3 | ADAGIO | 395 / 356 | 66% / 67% | 38% / 44% |
| 914/4 | FUGUE + CLOSE | 929 / 940 | 91% / 87% | 78% / 74% |
| 915/1 | FREE + ADAGIO 3/2 | 253 / 156 | 59% / 65% | 58% / 65% |
| 915/2 | FUGUE + ADAGIO | 652 / 584 | 74% / 79% | 54% / 62% |
| 915/3 | FUGUE 12/16 + CLOSE | 1157 / 1122 | 88% / 88% | 75% / 78% |
| 916/1 | CONCERTO | 747 / 685 | 91% / 92% | 77% / 78% |
| 916/2 | ADAGIO | 120 / 130 | 28% / 46% | 10% / 9% |
| 916/3 | FUGUE 3/4 | 815 / 789 | 85% / 83% | 75% / 73% |

The split is clean. Every fugue sits at 77-91% (generic) and 54-78% (exact). Every free section, imitative build
and Adagio sits at 28-69%, the one exception being 916's concerto opening (91% / 92%), whose ritornello and solo
figures return as wholes. 916's Adagio is the least repetitive movement in the set: 28% / 46%, and 10% / 9% exact.

### 6.2 The ideas, fugue by fugue

The cuts below are MINE, read off the opening bars (`--dump 1 9`), following the operator's 911 reading: a
subject's recurring head where the subject is long, and as countersubject the line the first voice plays against
the answer. They are offered for him to correct, as he corrected 911's. Hits are EXACT / VARIANT; the bar shares are
the fugue's bars carrying an idea exactly or as a variant in an outer line, then counting rhythm-only hits too
(`toccata_ideas.py`, rhythm at least 85% equal, step classes at least 60% for a variant).

| fugue | subject cut (S) | countersubject cut (C) | S hits | C hits | bars, strict / with rhythm |
|---|---|---|---|---|---|
| 910/2 | top 1.2.5-2.3: C♯ D C♯ B A G♯ F♯ F E♭ C♯, ten eighths falling chromatically | bottom 3.2.5-4.2.75: falling 16th pairs, A G♯ A G♯ F♯ E ... | 10 / 3 | 1 / 9 | 36% / 62% of 88 |
| 910/3 | top 1.1.5-2.2.75: F♯ F♯ F E E E♭ D D C♯ B, eighths falling chromatically with repeats | bottom 2.3-4.1: C♯ E♭ E C♯ E♭ G♯ F♯ G♯ C♯ F♯ F F♯ | 3 / 10 | 3 / 2 | 45% / 57% of 56 |
| 911/2 | top 1.2.5-2.1.5 (the operator's) | top 4.1-5.4.75 (the operator's) | 21 / 10 | 8 / 4 | 50% / 69% of 143 |
| 913/2 | top 1.2.5-2.1.5: D E F G A G F D | top 3.2-4.4: B♭ A G F in half notes | 22 / 14 | 7 / 0 | 65% / 73% of 88 |
| 913/4 | top 1.1.5-3.1: A G F D D, C♯ C♯ D | bottom 1.3.5-3.1: D E A A G A E F, leaping eighths, entering WITH the subject | 12 / 0 | 20 / 0 | 36% / 73% of 151 |
| 914/4 | top bar 1: B A B G A F♯ G E, E B E G B E C, 15 16ths; plus B, bar 2's bariolage D♯ C D♯ C ... | bottom 5.1-5.3: D B♭ B C♯ D | 8 / 4 (B: 20 / 1) | 2 / 5 | 57% / 100% of 65 |
| 915/2 | bottom 1.1.5-2.1: B♭ A G F G F E♭ D E♭ F G, a scale run | top 1.1.5-1.3: B♭ F F B♭, leaping eighths, entering WITH the subject | 10 / 9 | 11 / 21 | 90% / 100% of 50 |
| 915/3 | top 1.2.6-3.1: D G G C C A A D D B♭ B♭ E♭ E♭, long-short pairs; plus T, 3.2.6-4.4.7, the oscillation F♯ G A G F♯ ... | bottom 5.2.6-7.1: rising chromatic turns in triplets | 9 / 3 (T: 9 / 4) | 2 / 10 | 56% / 97% of 111 |
| 916/3 | top 1.3.5-2.3.75: D B C D G G F♯ E D C, its head | top 4.3.5-6.3.75 | 15 / 8 | 1 / 0 | 42% / 62% of 97 |

Commands: `--bwv B --ordinal N --idea S TOP|BOTTOM START END --idea C ... [--last-bar L]`, with `--last-bar` 56 for
910/3, 65 for 914/4, 50 for 915/2 and 111 for 915/3 so the close or the Adagio after the fugue is not counted.

Rhythm-only hits matter only where an idea is a plain run of equal notes: 914/4's 16ths and 915/3's triplets
match almost anywhere on rhythm alone, which is why those two read 97-100% loose. The strict figure is the one to
trust there.

### 6.3 What the nine fugues share

1. **Every fugue is woven from a few ideas, not a chain of new ones.** 77-91% of the outer-line strikes sit inside
   a repeated fragment in every fugue (S6.1), and in each the longest repeated fragments are the subject itself:
   914/4's whole four-bar subject (55 strikes) recurs seven times in the bottom line with every step class intact;
   916/3's (26 strikes) six times; 911's eight notes 21 times exactly in the outer lines.
2. **The subject is itself a repetition in most.** 911's head is said twice in a row at every entry; 910's two
   subjects are one chromatic descent; 914/4's second bar is a bariolage figure restated a step lower in bar 3;
   915/3's subject is one long-short pair (a fourth down, a fifth up) sequenced four times, then an oscillation
   restated; 916/3's subject is a five-note scale run down, restated a fifth higher (`-S -S -S -S -S +5 -S -S -S -S -S`,
   13 times in the bottom line).
3. **Three are double fugues, and there the countersubject is locked to the subject.** In 913/4 and 915/2 the
   countersubject enters with the subject in the first bar, and the pair recurs together: in 913/4 the
   countersubject's leaping figure recurs seven times in 100% lockstep with the other line; in 915/2 the scale
   cell recurs seven times at 96% and the leap `-W -S -S +W` twelve times at 100%. 911 is the third: its 16th
   companion returns with the subject three times at 78%. In 910/2, 913/2 and 916/3 the countersubject is not
   kept (1-7 exact returns); there the weave is the subject against free running lines built from scale cells.
   **Corrected 2026-10-08** (`tools/research/toccata_countersubject.py`, every middle entry's companion graded;
   toccata_implement.md S4c): LOCKED in 4 (913/4, 915/2, and 910/2 and 915/3 pitch-varied: 910/2 keeps its falling
   16th pairs at b18, 22, 27, 48, 53), NOT KEPT in 5 (910/3, 911/2, 913/2, 914/4, 916/3). 911's operator-cut C never
   returns against a middle entry: what returns is a NEW 16th companion (the 78% run above).
4. **Episodes restate one cell three or four times, and the whole sequence returns.** 910/2 bars 67-76 restate a
   one-bar two-line cell through ten bars (40-100% lockstep); 913/4 bars 63-65 say one bar three times (100%), and
   its three-bar sequence at bar 20 returns at bar 110; 913/2's five-note cell said three times at bar 43 returns
   at bar 60; 914/4 bars 20-21 run the bariolage; 915/3's 33-strike sequence at bar 17 returns twice, last at bar
   82; 911's 36-strike companion run comes at bars 55, 67 and 91 (78%).
5. **The commonest fragment in every fugue is a three- or four-note scale run in the running value:** 916/3
   `-S -S -S` in 16ths 147 times in the bottom line, 911 57 times, 910/2 50, 915/3 40 (triplets), 913/2 19.
6. **Rhythmic cells recur across the toccatas, not only within one.** 913/2's subject has exactly 911's subject
   rhythm (eighth, eighth, two 16ths, three eighths: `4 4 2 2 4 4 4`); 916/3's subject opens with 911's
   countersubject cell rhythm (eighth, dotted eighth, 16th: `4 6 2`).

For a generator this widens S5's conclusion from 911 to the set. A toccata fugue is a subject of one or two short
cells, often already repeated inside itself, a countersubject that is either locked to it (a double fugue) or free
running scale cells, and episodes that sequence one two-line bar three or four times. The variation operator keeps
rhythm and steps and changes leaps; the restatement is mostly real transposition (54-78% exact coverage).

**What this read cannot see.** Only the outer lines are read, so an inner-voice entry is invisible and every
coverage figure is a floor. Pitches are as the corpus spells them in ASCII sharps, rendered here as the key would
spell them. The cuts in S6.2 are a first reading, to be corrected by ear.

### 6.4 What varies on restatement: the pitches, not the rhythm

The operator, 2026-10-08: *"i get the impression that the pitches can vary but the rhythm can't"*. Measured
(`tools/research/toccata_variation.py`) symmetrically: for every idea of S6.2, every outer-line window that resembles it
(mean of rhythm share and step-class share at least 0.75, neither below 0.5), the best kept where they overlap, is
IDENTICAL, PITCH-VARIED (rhythm equal, pitch not), RHYTHM-VARIED or BOTH-VARIED. Pooled over the ideas whose rhythm
holds two values or more (an idea in even notes matches any run on rhythm alone, so it is left out of the pool):

| kind | windows |
|---|---|
| IDENTICAL | 141 |
| PITCH-VARIED | 89 |
| RHYTHM-VARIED | 8 |
| BOTH-VARIED | 37 |

**Confirmed: the rhythm holds inside a restatement, the pitches move.** Of the inter-onset values, the inner ones
changed 17 times in 1,740 (1%); the FIRST changed in 18 of 275 windows (7%), mostly an eighth shortened to a 16th,
and the LAST in 21 (8%). Where the pitches move, they move at the leaps: steps were kept 258 times in 318 (81%) and
leaps changed 151 times in 233 (65%), most often a third turned over, widened or flattened to a step or a repeat.
Two scaled restatements stand out: 911's middle cell in DIMINUTION (16ths and 32nds) 33 times from bar 64 to the end,
and 910/2's countersubject in AUGMENTATION at bar 43.

**The literature agrees, independently.** Giraud, Groult & Levé, *Subject and counter-subject detection for analysis
of the Well-Tempered Clavier fugues* (CMMR 2012), match fugue patterns with "a diatonic similarity between pitch
intervals combined with a strict length matching for all notes, except for the first and the last one" -- the rule
measured here -- and with it retrieve 85% of the subject occurrences of WTC I with almost no false positives. Their
episode paper (*Detecting Episodes with Harmonic Sequences for Fugue Analysis*, ISMIR 2012) uses the same length rule
with up/down interval classes for sequences.

These counts are mined into `data/mined/manualiter_toccata/fugue_ideas.yaml` (`variation`) by `tools/research/mine_toccata_ideas.py`,
and the variation operator (`src/paired_ideas/paired_vary.py`, `toccata_subject.md`) draws from them.

## 7. Three papers applied (the operator supplied them, 2026-10-08)

### 7.1 Where the subject ends (Giraud, Groult & Levé, CMMR 2012)

`tools/research/toccata_subject_ends.py` runs their subject-end search on our two outer lines: the first voice sounds alone
until the lines first differ (the second entry); candidate subjects end 8 notes before to 6 after it; each is matched
over both lines by substitution only, strict lengths except the first and last note, intervals within a semitone
similar, threshold 0.9 z - 3 (z the first voice's notes up to the entry); the candidate with the most matched
intervals over all its occurrences wins.

| fugue | their subject | its occurrences | the hand cut (S6.2) |
|---|---|---|---|
| 910/2 | 1.2.5-3.2.5, 23 notes | 3 | 10 notes, the chromatic descent |
| 910/3 | 1.1.5-2.2.5, 9 notes | 12 | 10 notes: agrees |
| 911/2 | 1.2.5-6.3.5, 55 notes | 2 | the operator's 8-note subject |
| 913/2 | 1.2.5-2.2, 9 notes | 28 | 8 notes: agrees |
| 913/4 | 4 notes, 122 occurrences | -- | double fugue: both ideas start together, the method's premise fails |
| 914/4 | 1.1.25-4.4, 60 notes | 10 | bar 1 only (15 notes) |
| 915/2 | 5 notes, 140 occurrences | -- | double fugue: as 913/4 |
| 915/3 | 1.2.67-5.3, 33 notes | 2 | the pairs + the oscillation, cut as two ideas |
| 916/3 | 1.3.5-4.2.5, 25 notes | 13 | the 10-note head |

Where a fugue's subject is short, their end and the hand cut agree (910/3, 913/2). Where it is long (914/4, 916/3)
the whole subject recurs, 10 and 13 times, and the hand cut took only its head. In 911 and 915/3 the whole first
voice before the entry recurs only twice: their algorithm, scoring the total of matched intervals, prefers the long
unit, while the operator's reading (911) and SIATEC below split it into the two ideas that recur far more often.
Their countersubject cut fails on two lines: after the entry the first voice is not tied to one line.

### 7.2 Salient repetition with every voice (Forth & Wiggins 2009, SIATEC)

`tools/research/toccata_siatec.py` treats every note as a point (onset, diatonic pitch), finds every set of points that recurs
under one translation (exact rhythm, diatonic transposition), keeps the compact pieces, and takes their weighted set
cover (compression ratio times compactness, times the share of points not yet covered), stopping when no pattern
covers a further 5% (their range is 5-20%). It needs no voices, so inner-voice entries count.

| fugue | primary patterns | what they are (occurrences) |
|---|---|---|
| 911/2 | **2** | the subject's second statement + link + countersubject cell x3 + run's start, 33 notes (13); the 16th companion G A B C G E♭ G C (30) |
| 914/4 | **2** | the whole 4-bar subject, 56 notes (8); its 7-note bariolage/scale cell (44) |
| 913/4 | 5 | the subject (17) and the leaping countersubject (22), as cut by hand; three episode sequences |
| 916/3 | 3 | the 25-note subject (11); its 12-note run-and-leap sequence (25); a 10-note eighth-and-16th figure (14) |
| 915/3 | 5 | the oscillation T (29); the subject's long-short pairs rising (55) and falling (49); the 43-note triplet countersubject (7); a cell |
| 910/3 | 3 | the repeated-note chromatic head (25); a 16th cell (21); an eighth-and-16th cell (14) |
| 913/2 | 3 | the subject head (35), with its half-note-tailed form; a sequence |
| 915/2 | 5 | the scalar subject (13); the leaping countersubject (6); three cells |
| 910/2 | 6 | the episode sequences of bars 61-81 lead (20, 9, 9); the 16th-pair countersubject (11); the chromatic descent (11); the dotted cell (13) |

At a 2% floor the covers reach 50-100% of the notes in 12-58 primaries: the count of IDEAS is a property of the
floor, and 5% is the floor where the subject-level units stand alone. There, **911 has exactly two primary patterns,
the operator's two ideas**, found with no template; and in every fugue the subject (or its head) and, where the
fugue has one, the countersubject are primary, with the remaining primaries cells and sequences cut from them.

### 7.3 Episodes as harmonic sequences (Giraud, Groult & Levé, ISMIR 2012)

Applied by the filler study (`toccata_filler.md` S6): a pattern of p strikes repeated consecutively 2-4 times in one
line, lengths strict except the first and last note, up/down interval classes overlapping ("QPI"), threshold half
the pattern's intervals, periods of a quarter, half a bar, a bar and two bars, reported where BOTH outer lines hold
such a repeat at the same onset. On the toccata fugues it labels 11-71% of the bars (their WTC I: about 20%), touches
78 of our 107 gaps of a bar or more and half-covers 42% of them (their recall on WTC I: 43%). It over-labels the
subject in 8/9 fugues because these subjects are sequences themselves.

## 8. The companion studies (the operator asked for them, 2026-10-08)

Three studies ran in parallel off the same corpus and the same idea cuts; each is its own file, with its tool, its
per-fugue tables and its limits. Their verdicts and rules, in brief:

### 8.1 Key journeys (`toccata_keys.md`, `tools/research/toccata_keys.py`)

- **The order is fixed and the radius small.** Every fugue opens on the tonic (9/9) and alternates tonic and
  dominant through the exposition (9/9); the relative key is the first station off that axis (8/9); the flat side
  (iv, VI, VII) comes after the relative (6/6 where both occur); the chain III, VII, iv, i is literal in 910/3 and
  911. No fugue goes farther than four fifths from home (9/9). Median bars: 52% on the tonic, 24% on the dominant.
- **The subject carries the modulation, not the cadence.** 58 of 106 key changes have a subject entry in the new
  key within two bars, 11 a cadence there. A middle entry is a SUBJECT in its local key (74%), rarely an answer (12%).
  The first off-axis entry is in the relative (6/9); the last entry is in the tonic (9/9).
- **The return is late and unannounced:** at a median 85% of the fugue, with no home cadence and no dominant pedal
  within two bars (9/9); the home PAC comes later.
- **A section-level correction:** 915/2 (bars 1-50) is in B♭ major, the relative of the work's G minor; the corpus
  had forced its opening key area to the catalogue key. toccata.md S2.2 rule 5 is corrected accordingly.
- **The free sections stay within one fifth of home (11/11); the Adagios go further in less time.**

### 8.2 How, why and when chords are struck (`toccata_chords.md`, `tools/research/toccata_chords.py`)

A struck chord is three or more attacks at one onset across all parts, a rolled chord (onsets 20 ticks apart, every
note still sounding) counting once.

- **Four ways of striking:** as a chordal BODY (the Adagio, about 2 a bar; the concerto, 6-note chords in chains of
  8ths); at the SEAMS (73 of 111 stated cadence arrivals are struck; a fugue's PAC 28/35); where a RUN lands on or
  runs over a chord; and in the FUGUE, where the parts coincide and its sequential episodes hammer.
- **The free line strikes nothing of its own** (4/5 openings strike none); **a chord is never struck out of
  silence** (4 of 2,394); **the fugue's exposition does not strike** (19 of 1,759 chords in 76 of 850 bars).
- **The fugue's chords are NOT confined to cadences** (164 of 1,759 are cadential; 0/7 fugues confine their 4-note
  strikes to cadences): they sit in the sequential episodes (910/2 bars 61-86, 913/4, 915/2, 915/3).
- **Free, slow music lays its chords; strict music strikes them.** The recitative 914/3 lays 12 chords as held
  arpeggios and strikes 4; the work's last chord is spread in 3/6. The root is doubled first; where an octave gap
  splits a chord, the bass stands alone under the rest.

### 8.3 The filler (`toccata_filler.md`, `tools/research/toccata_filler.py`)

Everything in the outer lines of a fugue that is not S or C (or their variants, or 911's M, 914's B, 915/3's T).

- **Filler is most of the music:** 61-85% of the outer-line strikes (9/9), and 73-96% of it lies where no idea
  sounds in either outer line; gaps of a bar or more cover 36-74% of each fugue's bars.
- **One kind in every fugue:** in the running value (9/9), with nearly the same interval mix in all nine (43-60%
  steps, 5-14% leaps wider than a fifth), whatever the subject's own mix; 74-84% chord tones, at most 4% suspensions.
- **Repetition-built:** 66-87% of it lies inside an exactly repeated fragment; sequence, bariolage and idea-derived
  cells take 31-77%; sequence is the commonest label in 30 of the 75 gaps of two bars or more.
- **Mostly NOT literally derived:** the S/C cells match as much filler when their intervals are rotated (same
  rhythm, same mix, another order) in 5/9 fugues; only 913/4, 913/2, 910/3 and 915/2 derive beyond that chance
  level. In most of the set the filler is the ideas' KIND of material, not their cells.
- **Against an entry the filler stands far off:** a median 15-19 semitones away, within an octave only 12-34% of
  the time.

## 9. The paired-ideas composer and its variation operator (`toccata_subject.md`)

Asked for on 2026-10-08: *"a subject+cs generator for this specific case"* and *"a function that can generate
variations on the subject/cs"*. Built in `src/paired_ideas/` (named for the technique, M009), additive, reading only
`data/mined/manualiter_toccata/fugue_ideas.yaml` (mined by `tools/research/mine_toccata_ideas.py` from S6.2's cuts and S6.4's counts,
each fugue read in its own key), never a Bach piece (R10).

- **The line (911's case):** a head drawn on a mined head's rhythm, its intervals drawn by what they join (a short
  note or a long one), first degree and tonic-triad ending drawn from the heads; the head again a bar later at
  pitch; then the countersubject: a mined cell sequenced by its mined step, with fresh intervals, then its mined run
  onto the tonic. Every part and the whole line pass the subject composers' single-line legality
  (`counterpoint.gesture_legal`); a refused draw is redrawn, never patched; a seed with no legal line is refused by
  assertion.
- **The variation operator** `paired_vary.vary` keeps every inner value, halves the first at the measured odds
  (moving the half into a lead), and redraws intervals at the measured odds (a step changes 60 times in 318, a leap
  151 in 233) into classes drawn from the measured changes, the same class turning the interval over.
- **One rule learnt at the first run:** a line keeps one subdivision and one metre, so heads and cells are drawn on
  the head's grid and intervals counted from those heads alone (S11).
- **Tested** (`tests/paired_ideas_test.py`, 25 checks, falsifiable fixtures included); **six demos** in C minor
  rendered to `d:\downloads\serenda\paired_ideas\` (`tools/paired_ideas_demo.py --key Cm --seeds 1 2 3 4 5 6`), not
  yet heard.
- **Narrow by construction:** on the binary 4/4 grid the pools hold three head rhythms (911/913/915-2) and one
  countersubject cell (911's). The countersubject follows the subject in one voice and is not certified against an
  answer.

## 10. The operator's earlier work, reviewed (`D:\projects\Barok\BarokV4\source\fragments`)

He pointed to it on 2026-10-08. What it is, and what of it serves here:

- **`siatec.py`** is not the point-set SIATEC of the papers: it finds exact repeats of PITCH-INTERVAL STRINGS on one
  extracted melody line, keeps the left/right-maximal ones, and selects greedily by occurrences and length with a
  minimum of new positions covered. Rhythm is ignored, which S6.4 shows is the invariant, and inner voices are lost.
  Its greedy selection is the same idea as Forth & Wiggins' cover (S7.2), now done on every voice.
- **`sequitur.py`** builds a Sequitur grammar over the sequence of selected fragments: fragments of fragments. Not
  applied here; run on the sequence of IDEA labels per fugue (S S link C ...), it would give the weave's grammar.
- **`pattern_stats.py` / `pattern_scheduler.py`** gather fragment co-occurrence, positions and transitions, and
  schedule fragments to generate. That is the generative counterpart of weaving, and a candidate shape for the
  episode planner (S13).

## 11. Corrections made along the way

1. **911's countersubject cut.** The first template ran 3.2.5-4.4.75; the operator placed the countersubject from
   the G4 at bar 4 to the end of bar 5. Every 911 figure was redone on 4.1-5.4.75 (S3.1).
2. **The exact matcher's window cap** was raised from 16 to 64 strikes: with 16, one long repeat printed as a comb of
   shifted windows.
3. **Lockstep** was first the largest group of identical other-line shapes; it is now the mean pairwise overlap of
   the shapes as sets, so one extra note costs one element, not the match.
4. **Rhythm-only hits inflate coverage** where an idea is a run of equal notes (914/4, 915/3 read 97-100%): the
   weave map now reports the strict figure (exact and variant) beside the loose one.
5. **Pooling idioms broke the first composer run:** 915/3's triplet head (that 12/16 fugue is stored as 4/4)
   overran its bar, its triplet cell followed a duple head, and the repeated-note heads of 910/3 and 915/3 filled the
   interval table with repeats. Fixed by one rule, one grid and one metre per line (S9, `toccata_subject.md` S2).
6. **915/2 is in B♭ major,** found by the key study. The miner now reads each fugue in its own key (moving 915/2's
   head to first degree 1, last 6), and toccata.md S2.2 rule 5 is corrected.
7. **The subject-end threshold** was first computed from each candidate's own length, which let 4-note scale
   fragments win with hundreds of matches; the paper's tau is fixed per fugue from the notes before the second entry.
8. **The package was renamed** from `toccata_subject` to `paired_ideas`: code may not be named for a genre (M009).
9. **Process slips, recorded:** the worktree was first created in a folder belonging to another session and was
   undone at once; one heredoc was used against the rule (it changed nothing).

## 12. What a toccata fugue is made of: the synthesis

1. **A few ideas, each already a repetition.** A subject of one or two short cells, often said twice (911) or
   sequenced inside itself (914/4's bariolage, 915/3's pairs, 916/3's run restated a fifth higher); a long subject
   recurs whole (914/4, 916/3). Point-set discovery over every voice finds the subject, and the countersubject where
   there is one, as the primary patterns, and in 911 exactly the operator's two ideas (S7.2).
2. **A countersubject is either locked to the subject or not kept.** Locked in the double fugues (913/4, 915/2,
   96-100% lockstep) and in 911's companion (78%); not kept in 910/2, 913/2, 916/3, where the subject runs against
   free running lines.
3. **Restatement keeps the rhythm and moves the pitches.** Inner values fixed (1% change), first and last free (7%,
   8%); steps kept (81%), leaps changed (65%), a third most often turned over; restatement mostly real transposition
   at entries, diatonic in sequences; occasional diminution (911's middle cell, 33 times from bar 64) and
   augmentation (910/2 bar 43).
4. **Keys: tonic-dominant, relative, flat side, a late unannounced return,** within four fifths, carried by subject
   entries; episodes modulate too (45 of 106 changes come out of one, 29 of those with a three-fold sequence).
5. **Episodes and filler are sequences in the running value,** 61-85% of the music, one interval mix across all
   nine fugues, built from repetition but mostly not from the ideas' literal cells; an episode restates one
   two-line bar three or four times, and the whole sequence returns later.
6. **Chords:** none in the exposition; struck at cadence arrivals; hammered in sequential episodes; the last chord
   spread. Free sections lay chords as arpeggios; strict sections strike them.
7. **For our build:** S5's conclusion holds across the set. Bach's sections are one idea carried by one process
   (toccata.md S6p); this record names the process: two cells, a sequencing operator, a rhythm-keeping variation
   operator, a fixed key order, and episodes that sequence one two-line bar in the running value.

## 13. Open questions (for the next session)

- **The non-911 cuts are provisional** (S6.2). S7.1 and S7.2 give objective alternatives; the operator's ear, or a
  rule choosing between them, decides.
- **Inner voices.** Every outer-line figure is a floor; SIATEC (S7.2) is the only read that sees every voice.
- **The composer is narrow and unheard** (S9): three head rhythms, one countersubject cell; the countersubject not
  certified against an answer; the double-fugue case (subject and countersubject sounding together) not built.
- **The weave's grammar** (S10's Sequitur over idea labels) is not measured.
- **How to implement all of this in the toccata build:** `toccata_implement.md` (2026-10-08) measures our fugue with
  these tools, maps each finding to the engine and stages the changes, for his word.

## 14. Tools: every number above is one of these

All run with the checkout's `.venv\Scripts\python.exe` and read `D:\projects\serenda\corpus\canonical.db` read-only.
All but `toccata_subject_ends` and the two writers also read one of OUR 4/4 `.note` files with the same eyes
(`--note`, or `ours` in `toccata_keys` and `toccata_chords`; `tools/research/note_movement.py`, `tools/research/note_plan.py`;
`toccata_implement.md` S1).

| tool | what it prints | the command |
|---|---|---|
| `tools/research/toccata_fragments.py` | exact repeated fragments of both outer lines, per movement; or the lines over a bar range | `--bwv 911 [--match generic\|semitone] [--dump 1 6]` |
| `tools/research/toccata_ideas.py` | named ideas traced approximately, graded hits, the weave map | `--bwv 911 --ordinal 2 --idea S TOP 1.2.5 2.1.5 --idea C TOP 4.1 5.4.75 [--last-bar N]` |
| `tools/research/toccata_variation.py` | what varies on restatement, per idea and pooled | `[--fugue 911/2 ...]` |
| `tools/research/toccata_subject_ends.py` | the CMMR 2012 subject and countersubject ends | `[--fugue ...]` |
| `tools/research/toccata_siatec.py` | the SIATEC set cover over every voice | `[--fugue ...] [--cover-min 0.05] [--pitch diatonic\|semitone]` (minutes per fugue) |
| `tools/research/toccata_keys.py` | the key journeys | `journey\|fugues\|entries\|moves\|summary` |
| `tools/research/toccata_chords.py` | the struck chords | `summary\|fugue\|strikes --section 913/3` |
| `tools/research/toccata_filler.py` | the filler, its labels and the episode detector | (about two minutes for all nine) |
| `tools/research/mine_toccata_ideas.py` | writes `data/mined/manualiter_toccata/fugue_ideas.yaml`, the composer's rules | `[--out ...]` |
| `tools/research/toccata_countersubject.py` | each fugue's countersubject against its middle entries: LOCKED or NOT KEPT | `[--db ...]` |
| `tools/research/toccata_links.py` | how sequence chains restate, vary and break; whole sequences returning; writes `data/mined/manualiter_toccata/sequence_links.yaml` | `[--chains] [--out ...]` |
| `tools/research/toccata_entry_pairs.py` | middle entries followed at once by an entry in the same key | `[--db ...]` |
| `tools/paired_ideas_demo.py` | composes subject + countersubject lines and their variations to `.mid`/`.note` | `--key Cm --seeds 1 2 3 [--variations 3]` |
