# Form features across four Bach genres

## Cohorts and method

This is a comparison pilot over preferred movements in the October canonical corpus.
The two WTC cohorts share catalogue numbers, which holds the works and home-key spellings
as steady as the preferred source readings allow. BWV 846/1 is the database's preferred short
version. The toccatas include two organ movements and one keyboard movement so the evidence
can distinguish organ pedal practice from keyboard sectional contrast.

| Slice | Movements profiled |
| --- | --- |
| Inventions | BWV 780/1, 783/1, 784/1. The same deterministic sample from the 15-invention slice as the earlier run. |
| WTC I fugues | BWV 846/2, 847/2, 850/2 |
| WTC I preludes | BWV 846/1, 847/1, 850/1 |
| Toccatas | BWV 538/1, 540/1, 830/1 |

The engine ran all twelve phases for every slice. Both model workflows used low reasoning
effort and three per-movement profiles. They retained their genre-aware lenses. The opening
prompt treats the encoded tracks as actuators. The width of the source encoding alone does
not identify musical voices, organ manuals, or pedal roles. The two-stream gesture miner
produced vectors for 15 inventions and two preludes, with none for the selected fugues or
toccatas. That difference describes the miner's admission scope.

The exact comparisons below use preferred source note attacks and trustworthy MIDI releases.
All twelve selected movements carry a fixed canonical signature. Integer ticks are relative
to the movement origin. Rhetorical labels in the profiles and Tier-2 themes remain candidates
to interpret against this evidence.

## Density correction

The denominator now matches the bars printed in a window, including its shorter final window.
The earlier digest divided every note count by four. Here are the ending rates from the
corrected invention sample. An attack counts once per pitch even when pitches begin together.

| Invention | Previous window attacks per bar | Final window attacks per bar |
| --- | ---: | ---: |
| BWV 780 | 18.25 in bars 29–32 | 11 in bars 33–34 |
| BWV 783 | 47.5 in bars 17–20 | 33 in bar 21 |
| BWV 784 | 23.25 in bars 21–24 | 18 in bar 25 |

The earlier BWV 784 output printed 4.5 in bar 25. Its corrected digest prints 18.0. The
lighter ending survives in this sample and its measured drop is smaller.

## Evidence for genre distinctions

### Fugues deploy an opening subject through delayed first entries

The first attacks of the final entering actuator are at bar 5 in BWV 846/2 and 850/2 and
bar 7 in BWV 847/2. At every delayed first attack, at least one previously introduced
stream has a reliably sounding note. Each fugue has a later actuator whose first attacks match the opening
stream under one constant pitch shift and one time shift for at least 13 successive
attacks. The longest such prefixes are 22, 28, and 13, respectively. Other entries may adjust
the subject's pitches or timing. Both streams in the profiled inventions have begun by one
sixteenth after the origin. In BWV 780 the later event is an exchange of the two existing
lines from bars 1–3 into opposite parts in bars 5–7, with exact onset patterns and 50 of the
51 attacks following the respective octave shifts. Theme recurrence therefore participates
in different opening arrangements in these samples.

### Preludes keep the distribution of attacks between parts through pitch changes

For each occupied bar, take the set of pairs (exact onset position within the bar, actuator
ordinal). Count how many bars have the movement's most common set. Pitch and sounding
duration are free to vary. The pulse-only column drops the actuator from the pair.

| Movement | Occupied bars | Bars with the most common pulse grid | Bars with the most common actuator-and-onset grid |
| --- | ---: | ---: | ---: |
| Invention BWV 780 | 34 | 30 | 5 |
| Invention BWV 783 | 21 | 10 | 3 |
| Invention BWV 784 | 25 | 24 | 4 |
| Fugue BWV 846/2 | 27 | 3 | 1 |
| Fugue BWV 847/2 | 31 | 9 | 3 |
| Fugue BWV 850/2 | 27 | 6 | 3 |
| Prelude BWV 846/1 | 35 | 34 | 32 |
| Prelude BWV 847/1 | 39 | 36 | 28 |
| Prelude BWV 850/1 | 35 | 32 | 27 |
| Toccata BWV 538 | 99 | 90 | 7 |
| Toccata BWV 540 | 438 | 362 | 56 |
| Toccata BWV 830 | 108 | 40 | 16 |

On the matching prelude bars, the three pieces use 17, 20, and 18 different pitch-class
collections, respectively. The stable distribution of attacks coexists with changing pitches.
The invariant-cell miner found a recurring rhythm-and-contour cell in all three preludes.
It also found one in both organ toccatas and in three of the full 15-invention roster,
outside the three-invention profile sample. A prelude hypothesis for this set is sustained
figure and role allocation through pitch changes. The pulse and the existence of a recurring
cell are shared across genres.

### Toccata contrast changes the job of a line or the way a section moves

In BWV 538 the figure that opens in a manual stream appears four bars later in the pedal
line. The first 17 attacks match at a shift of two octaves down. There are also 12 note attacks in the manual streams during those
first 17 pedal attacks. The known encoded pedal doublings refer to that one musical line.
In BWV 540 the opening F pedal lasts just under 54 bars on the exact time axis.
There are 585 note attacks in the three upper encoding streams before its release. The
piece can keep an even pulse while changing the role of the pedal and returning to earlier
material. The keyboard BWV 830 gives a different case. Its first four-bar window has
homorhythm 0.00 and the bar 33–36 window reaches 0.71 as the figuration and texture change.
In bar 89, all 16 of bar 1's attacks return in their original streams at exactly their
original within-bar times, five semitones lower. The match ties the freer framing to the
same opening material on either side of the more coordinated middle. The earlier organ study documents pedal identity and the longer
sequence of returning blocks.

[Organ toccata study](../toccata/study_2026-10-08/R5_organ_538_540_565.md)

## Model review

| Cohort | Form verdicts | Opening verdicts |
| --- | --- | --- |
| Inventions | 3 partial | 3 partial |
| WTC I fugues | 2 partial | 3 partial |
| WTC I preludes | 2 partial | 3 partial |
| Toccatas | 2 partial, 1 confirmed | 3 partial |

The confirmed form reading is BWV 830's freer opening, coordinated middle and varied return.
The partial verdicts preserve uncertainty about exact section boundaries and whether the
opening archetypes are distinct. The exact timing and pitch checks above give specific
relationships an analysis can reuse independently of those broader labels.

The pilot measures possible genre-conditioned forms of ordering, coordination, and
reappearance. Instrument and actuator count vary across these particular samples, and
every low-effort profile knows its slice. Held-out labelled movements would measure how
far the distinctions carry.
