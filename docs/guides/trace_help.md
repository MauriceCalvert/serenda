# Published trace messages

This guide shows one real example for each of the 86 [message prefixes](trace_help_keys.md) found in the 17 published traces of the 2026-11-30 published set. Every one of the 86 still occurs in the current set of 23 traces under `publish/`. Each "From" line names the current bundle and line where that exact example still stands; where a bundle has since been renumbered or republished and the exact line is gone, it names the 2026-11-30 snapshot instead. The traces added since (the capriccio, the device-tree prelude and others) carry further prefixes that this guide does not cover yet; see [the prefix list](trace_help_keys.md).

The [Music for Dummies trace glossary](../Tier5_Guides/music4dummies/trace_terms.html) explains the musical and Sérenda-specific terms used below.

Bar numbers start at 1 unless the line gives a plan-level placeholder. Voice IDs such as v0 usually start at 0. Bare rhythmic fractions such as 3/8 are fractions of a whole note. MIDI numbers name pitches. Plan lines describe choices, realization lines describe the resulting notes, and checker lines report findings.

## bar

```text
  bar 11: [warning] parallel_perfect -- soprano and bass: parallel fifths: D5/G2 -> C5/F2
```

The checker heard parallel fifths between soprano and bass in bar 11. Both lines descend, from D5 over G2 to C5 over F2, and both intervals are fifths across octaves. This is a warning.

From `publish/009_Essercizio_F_Major_Harpsichord/009_Essercizio_F_Major_Harpsichord.trace:257`.

## Breath report (report, never gating): q=

```text
Breath report (report, never gating): q=59; 23 stretches; longest 5.1 s = 1.2 bars = 5.0 crotchets, b1.1-b2.2; past 30 s: none; planned breaths 0, missed none
```

At 59 quarter notes per minute, the breath measurement found 23 stretches. The longest lasted about 5.1 seconds, from bar 1 beat 1 to bar 2 beat 2. None exceeded 30 seconds, and the plan contained no explicit breath points.

From `publish/007_Sonata da chiesa_D_Minor_Violin_cello/007_Sonata da chiesa_D_Minor_Violin_cello.trace:88`.

## Chromatic hinge before bar

```text
Chromatic hinge before bar 11: Ebm vii diminished -> Cm V7b9
```

Just before bar 11, the transition leads from the diminished seventh-degree chord in E-flat minor to a C-minor dominant with a flat ninth. This marks the harmonic bend between the two areas.

From `publish/005_Chromatic Fantasia_C#_Minor_Harpsichord/005_Chromatic Fantasia_C#_Minor_Harpsichord.trace:4`.

## Device:

`Device: inversion, entry, part 1, bar 10` assigns melodic inversion to the subject entry in part 1 at bar 10. Rising and falling intervals reverse direction. Use Piano roll to inspect the realized entry.

## Devices:

`Devices: 39 placed` counts 39 planned placements beyond plain subject statements. Each `Device:` line gives the location and part of one placement.

## Faults:

```text
Faults: 0 error(s), 9 warning(s) (criterion 2 counts errors; D012 tiers)
```

The checker found zero errors and nine warnings. Criterion 2 uses the error count, so these warnings do not count as errors there.

From the 2026-11-30 snapshot of `publish/001_Invention_F#_Minor_Harpsichord/001_Invention_F#_Minor_Harpsichord.trace:155`; the bundle is now `publish/025_Invention_F#_Minor_Harpsichord/025_Invention_F#_Minor_Harpsichord.trace`, and its trace no longer carries this exact line.

## Ground statement

```text
Ground statement 1: Dm T [3, 0, 11, 0, 5, 7, 7, 0] chords chordal
```

The first statement of the repeating ground in D minor is marked T for tonic function. The eight numbers are the planned chord choices in order. The delivery is chordal.

From `publish/010_Chaconne_D_Minor_Violin/010_Chaconne_D_Minor_Violin.trace:3`.

## Ground: part

```text
Ground: part 3, 8 cycles of ((Ticks(0, 1), Ticks(3, 4), 55), (Ticks(3, 4), Ticks(3, 4), 53), (Ticks(3, 2), Ticks(3, 4), 51), (Ticks(9, 4), Ticks(3, 4), 50)), exact
```

Part index 3 plays the same ground eight times. Each tuple gives the onset within one cycle, the duration, and the MIDI pitch. The pattern starts on MIDI 55 (G3) and descends to MIDI 50 (D3). `exact` calls for literal repetition.

From `publish/006_Passacaglia_G_Minor_Recorder_quartet/006_Passacaglia_G_Minor_Recorder_quartet.trace:4`.

## hard_fault_count:

```text
  hard_fault_count: 0.0000
```

The evaluation counted zero hard faults. The four decimal places are the score’s display format.

From `publish/025_Invention_F#_Minor_Harpsichord/025_Invention_F#_Minor_Harpsichord.trace:256`.

## harmonic_quality:

```text
  harmonic_quality: 0.6009
```

The score assigns 0.6009 to the consonance of the sounding intervals, weighted by where they fall in the metre. This is a metric value, rather than a count of chords.

From the 2026-11-30 snapshot of `publish/001_Invention_F#_Minor_Harpsichord/001_Invention_F#_Minor_Harpsichord.trace:169`; the bundle is now `publish/025_Invention_F#_Minor_Harpsichord/025_Invention_F#_Minor_Harpsichord.trace`, and its trace no longer carries this exact line.

## Itinerary declamation:

```text
Itinerary declamation: [(1, 'sweep', 'C#m'), (5, 'recitative', 'C#m'), (11, 'cascade', 'Cm'), (20, 'reply', 'C#m'), (28, 'sweep', 'C#m')]
```

The free declamatory passage opens with a sweep in C-sharp minor at bar 1, shifts to recitative at bar 5, and makes a cascade in C minor at bar 11. The reply at bar 20 and sweep at bar 28 restore C-sharp minor.

From `publish/005_Chromatic Fantasia_C#_Minor_Harpsichord/005_Chromatic Fantasia_C#_Minor_Harpsichord.trace:6`.

## key_correlation:

```text
  key_correlation: 0.8831
```

The observed pitch-class distribution correlates 0.8831 with the home key’s reference profile. This measures overall tonal resemblance, including passages that move to other keys.

From the 2026-11-30 snapshot of `publish/001_Invention_F#_Minor_Harpsichord/001_Invention_F#_Minor_Harpsichord.trace:170`; the bundle is now `publish/025_Invention_F#_Minor_Harpsichord/025_Invention_F#_Minor_Harpsichord.trace`, and its trace no longer carries this exact line.

## L1 Canon: subject admitted at draw

```text
L1 Canon: subject admitted at draw 1/8 (distance 4 bars, interval -12 semitones)
```

The subject passed on the first of eight allowed draws. Its canonic answer begins four bars later and sounds an octave below the original, as shown by −12 semitones.

From `publish/004_Canon_F_Major_Harp/004_Canon_F_Major_Harp.trace:2`.

## L1 Development blocks=

```text
L1 Development blocks=[D.trade:3@4, D.trade:3@8, D.sequence.up:5@11, D.trade:8@17, D.trade:4@25]
```

The development trades material for three bars starting at bar 4, trades again from bar 8, then sequences upward for five bars from bar 11. The last two trades begin at bars 17 and 25. Read `D.trade:3@4` as activity, length, then start bar.

From the 2026-11-30 snapshot of `publish/001_Invention_F#_Minor_Harpsichord/001_Invention_F#_Minor_Harpsichord.trace:6`; the bundle is now `publish/025_Invention_F#_Minor_Harpsichord/025_Invention_F#_Minor_Harpsichord.trace`, and its trace no longer carries this exact line.

## L1 Development: walk=

```text
L1 Development: walk=[D.trade, D.sequence.down] attempts=1 rejected={} spans=[D.sequence.down:3] quota=[0, 0, 1, 0] links=[BWV 779 0.22, BWV 781 0.42, BWV 783 0.36] pile=0@bar - waves=[] travel=[] ruler=W1 1/2 journey 2
```

The development walk chose a trade followed by a three-bar descending sequence, on its first attempt with no rejections. No pile or travel was drawn. The BWV labels and decimals are reference weights for links in the planner.

From `publish/013_Trio_E_Minor_Organ/013_Trio_E_Minor_Organ.trace:5`.

## L1 Exhibition:

```text
L1 Exhibition: [inversion@None bar 10]
```

The plan schedules an inverted subject at bar 10. `None` occupies the extra device-parameter field because this inversion has no delayed-entry offset.

From `publish/007_Sonata da chiesa_D_Minor_Violin_cello/007_Sonata da chiesa_D_Minor_Violin_cello.trace:109`.

## L1 Frame draw:

```text
L1 Frame draw: cello_prelude seed 8675 minor, 3/4, timing early, head 2; head 2 | statement 5 | M1 2 | M2 5 | M3 2 | M4 2 | approach 3 | summit 1 | arrival 2 | return 2 | final 1; 27 bars
```

Seed 8675 selected a 27-bar minor cello-prelude frame in 3/4, with early timing and a two-bar head. A five-bar statement follows, then four middle sections and the approach, peak, arrival, return and final.

From `publish/003_Cello Prelude_C_Minor_Cello/003_Cello Prelude_C_Minor_Cello.trace:2`.

## L1 Frame keys:

```text
L1 Frame keys: i Cm bars 1-7 | III Eb bars 8-14 | iv Fm bars 15-16 | bVI Ab bars 17-18 | i Cm bars 19-27
```

The cello frame starts in C minor, spends bars 8–14 in E-flat major, moves through F minor and A-flat major, then returns to C minor at bar 19 for the rest of the piece.

From `publish/003_Cello Prelude_C_Minor_Cello/003_Cello Prelude_C_Minor_Cello.trace:4`.

## L1 Frame passages:

```text
L1 Frame passages: statement bars 3-7 fall over C2 | M1 bars 8-9 fall over a free bass | M2 bars 10-14 pin stopped D#3, walker below A#2 G#2 G2 F2 D#2 | M3 bars 15-16 fall over a free bass | M4 bars 17-18 fall over a free bass | approach bars 19-21 fall over G2 | arrival bars 23-24 fall over C2
```

In bars 3–7 the cello line descends over C2. In bars 8–9 the bass is free to move. In bars 10–14 the plan fixes D-sharp3 as an anchor and gives the moving bass pitches below it. Bars 19–21 approach over G2, with C2 returning at the arrival.

From `publish/003_Cello Prelude_C_Minor_Cello/003_Cello Prelude_C_Minor_Cello.trace:6`.

## L1 Frame pedals:

```text
L1 Frame pedals: I bars 3-7 | V bars 19-22 block apex | I bars 23-24
```

The frame holds a tonic pedal in bars 3–7, a dominant pedal in bars 19–22 across the peak, and the tonic again in bars 23–24.

From `publish/003_Cello Prelude_C_Minor_Cello/003_Cello Prelude_C_Minor_Cello.trace:5`.

## L1 Frame placed:

```text
L1 Frame placed: cello_prelude seed 8675 in Cm, T C2 D G2 apex D#4; candidate #5 (4 skipped on an empty bar)
```

The fifth placement candidate for seed 8675 gave C2 as the tonic bass, G2 as the dominant bass, and D-sharp4 as the high point. Four earlier candidates were skipped because a bar had no material.

From `publish/003_Cello Prelude_C_Minor_Cello/003_Cello Prelude_C_Minor_Cello.trace:3`.

## L1 Grips: RH row (stay

```text
L1 Grips: RH row (stay 0.75, enter 0.03, share 0.11) -> 40 grip onsets in 10 passages over 58 chain bars, 0 redraws (class bars: third 21 sixth 0 octave 0); LH row (stay 0.57, enter 0.08, share 0.15) -> 26 grip onsets in 6 passages over 71 chain bars, 0 redraws
```

The right-hand grip plan produced 40 chord attacks across 10 passages, and the left-hand plan produced 26 across six passages. `stay`, `enter`, and `share` summarize the grip model’s continuation, entry, and prevalence values. Neither hand needed a redraw.

From `publish/009_Essercizio_F_Major_Harpsichord/009_Essercizio_F_Major_Harpsichord.trace:6`.

## L1 Head: the subject's Kopfmotiv, intervals

```text
L1 Head: the subject's Kopfmotiv, intervals [0, 2]
```

The opening motif is represented by two successive changes: first a repeated pitch (`0`), then a rise of two diatonic steps (`2`).

From `publish/009_Essercizio_F_Major_Harpsichord/009_Essercizio_F_Major_Harpsichord.trace:5`.

## L1 Heads:

```text
L1 Heads: 1-16<-1[0, 2] 18-24<-18[1, 1] 26-29<-26[0, 2, 0] 31-31<-31[1, 1] 33-33<-31[1, 1] 35-41<-35[1, 0, 1] 43-43<-31[1, 1] 45-45<-45[1, -1, -1, -1] 47-47<-47[1, 1, 1] 49-52<-49[1, 1, 1, 1, 1] 54-66<-54[-1, -1] 68-74<-18[1, 1] 76-82<-76[1, 1, 1, 1] 84-87<-26[0, 2, 0] 89-92<-89[0, -1, -1] 94-97<-89[0, -1, -1] 99-99<-31[1, 1] 101-101<-31[1, 1] 103-103<-45[1, -1, -1, -1] 105-104<-105[-1, -1, -1, -1, -1] 106-106<-47[1, 1, 1]
```

`1-16<-1[0, 2]` says bars 1–16 use the head sourced at bar 1, whose interval pattern begins with a repeated pitch and then rises two steps. `33-33<-31` indicates that bar 33 reuses the head from bar 31.

From `publish/009_Essercizio_F_Major_Harpsichord/009_Essercizio_F_Major_Harpsichord.trace:7`.

## L1 KeyJourney:

```text
L1 KeyJourney: F@1
```

The trace names F major at bar 1. It records no later key-area change for this sample.

From `publish/004_Canon_F_Major_Harp/004_Canon_F_Major_Harp.trace:5`.

## L1 Phrase material:

```text
L1 Phrase material: 33-33<-31 43-43<-31 68-74<-18 84-87<-26 94-97<-89 99-99<-31 101-101<-33 103-103<-45 106-106<-47
```

`33-33<-31` means bar 33 reuses material from the phrase starting at bar 31. Likewise, bars 68–74 return to the material introduced at bar 18.

From `publish/009_Essercizio_F_Major_Harpsichord/009_Essercizio_F_Major_Harpsichord.trace:10`.

## L1 Phrases:

```text
L1 Phrases: 19 interior closes 17HC(C) 25HC(C) 30HC(C) 32IAC(C) 34IAC(C) 42PAC(C) 44IAC(C) 46PAC(C) 53HC(C) 67HC(C) 75HC(C) 83IAC(C) 88HC(C) 93PAC(F) 98PAC(F) 100IAC(F) 102IAC(F) 104PAC(F) 105PAC(F)
```

The planner records 19 interior closes. `17HC(C)` is a half cadence in C at bar 17, `25HC(C)` another at bar 25, and `30HC(C)` another at bar 30. `IAC` and `PAC` mean imperfect and perfect authentic cadence.

From `publish/009_Essercizio_F_Major_Harpsichord/009_Essercizio_F_Major_Harpsichord.trace:3`.

## L1 Plan:

```text
L1 Plan: 27 bars (27 body + 0 close) | 0 entries | 0 episodes | 0 cadences | 3/4 | tempo=59
```

The movement has 27 bars of body in 3/4 at tempo 59. There are no separately counted closing bars, subject entries, episodes or cadence objects in this plan summary.

From `publish/003_Cello Prelude_C_Minor_Cello/003_Cello Prelude_C_Minor_Cello.trace:38`.

## L1 SeamGrades

```text
L1 SeamGrades inventions: Am@10 approach (middle), F@20 approach (far_point), Dm@27 approach (return)
```

The invention seam draw chooses approach-style arrivals into A minor at bar 10, F major at the far point in bar 20, and the return to D minor in bar 27.

From the 2026-11-30 snapshot of `publish/007_Sonata da chiesa_D_Minor_Violin_cello/007_Sonata da chiesa_D_Minor_Violin_cello.trace:108`; the republished trace no longer carries this exact line.

## L1 SeamTable

```text
L1 SeamTable inventions: exposition=floor middle=approach:7 far_point=approach:1 return=approach:1,deceptive:1
```

The invention model uses a floor for the exposition. Its middle has seven approach cases, its far point one, and its return has one approach and one deceptive case. These counts describe the seam vocabulary, rather than seven actual events in this piece.

From `publish/025_Invention_F#_Minor_Harpsichord/025_Invention_F#_Minor_Harpsichord.trace:18`.

## L1 SeedForm: bars=

```text
L1 SeedForm: bars=55 close=0 journey=D jitter=on
```

The seed-derived form calls for 55 body bars with no separate closing allowance, a journey staying in D major, and timing or length jitter enabled.

From `publish/015_Voluntary_D_Major_Trumpet_organ/015_Voluntary_D_Major_Trumpet_organ.trace:2`.

## L1 Spans:

```text
L1 Spans: 1-2 Cm head | 3-7 Cm statement | 8-9 Eb M1 | 10-14 Eb M2 | 15-16 Fm M3 | 17-18 Ab M4 | 19-21 Cm approach | 22 Cm summit | 23-24 Cm arrival | 25-26 Cm return | 27 Cm final
```

The 27-bar cello frame starts with a two-bar head and a statement in C minor. It lists the middle blocks M1–M4, the approach and summit, then the C-minor return in bars 25–26 and the final in bar 27.

From `publish/003_Cello Prelude_C_Minor_Cello/003_Cello Prelude_C_Minor_Cello.trace:8`.

## L1 Subject: composed on demand (no library row), sounding in

```text
L1 Subject: composed on demand (no library row), sounding in F
```

Composer generated a subject during this F-major run. There is no stored library row to look up for it.

From `publish/009_Essercizio_F_Major_Harpsichord/009_Essercizio_F_Major_Harpsichord.trace:2`.

## L1 Subject: gesture

```text
L1 Subject: gesture neighbour(0, -1, 0, 1)+arp(3)+close(1/16,1/8)
```

The subject recipe starts with a neighbour-note figure, continues with an arpeggio operation, and closes with a sixteenth followed by an eighth. The parentheses record the parameters used by each operation.

From `publish/008_Duetto_G_Minor_Clavichord/008_Duetto_G_Minor_Clavichord.trace:2`.

## L1 Subject: library row

```text
L1 Subject: library row subject_C_2_160 (seed draw), sounding in F
```

The seed selected library row `subject_C_2_160`. The run sounds it in F, so the C in the row’s name is its library identifier and does not give the performance key.

From the 2026-11-30 snapshot of `publish/004_Canon_F_Major_Harp/004_Canon_F_Major_Harp.trace:3`; the republished trace no longer carries this exact line.

## L1 Subject: the tune

```text
L1 Subject: the tune scarborough read from its source (no library row), sounding in Am
```

Composer read the named tune Scarborough from its source and used it in A minor as the given material for the piece. No subject-library row was used.

From `publish/017_Scarborough_D_Minor_Harpsichord/017_Scarborough_D_Minor_Harpsichord.trace:3`.

## L1 Subject: tune

```text
L1 Subject: tune scarborough, pick-up of 0 note(s)
```

The Scarborough input has zero pickup notes, so its source melody starts at the first full bar.

From `publish/017_Scarborough_D_Minor_Harpsichord/017_Scarborough_D_Minor_Harpsichord.trace:2`.

## L1 Surface:

```text
L1 Surface: 3 C2-G2-C3-D#3 | 4 C2-G2-B2-D3 | 5 C2-G2-C3-D#3 | 6 C2-G2-B2-D3 | 7 C2-G#2-D3-F3 | 8 D2-A#2-F3-G#3 | 9 D#2-A#2-D#3-G3 | 10 G3 | 11 F3 | 12 A#3 | 13 A#3 | 14 A#3 | 15 E2-C3-G3-A#3 | 16 F2-C3-F3-G#3 | 17 G2-D#3-A#3-C#4 | 18 G#2-D#3-G#3-C4 | 19 G2-D3-G3-B3 | 20 G2-D#3-G3-C4 | 21 G2-D3-G3-B3 | 23 C2-G2-D#3-C4 | 24 C2-G2-D3-B3
```

This summarizes the pitches sounding in selected cello bars. Bar 3 lists C2, G2, C3 and D-sharp3; bar 10 lists only G3. The dashes separate pitch names in the summary.

From `publish/003_Cello Prelude_C_Minor_Cello/003_Cello Prelude_C_Minor_Cello.trace:9`.

## L1 Two tunes:

```text
L1 Two tunes: 3:arpeggio* 4:arpeggio~+0 5:arpeggio~+1 13:pair_sequence* 14:pair_sequence~-4 18:arpeggio* 19:arpeggio~+2 20:arpeggio~+2 21:arpeggio~+0 26:arpeggio* 27:arpeggio~+0 39:pair_sequence* 40:pair_sequence 68:arpeggio* 69:arpeggio~+2 70:arpeggio~+2 71:arpeggio~+0 80:arpeggio* 84:arpeggio* 85:arpeggio~+0
```

At bar 3 the planner introduces an arpeggio figure (`*`). It reuses that figure at bar 4 without transposition (`~+0`) and shifts it one step at bar 5 (`~+1`). A new paired sequence begins at bar 13.

From `publish/009_Essercizio_F_Major_Harpsichord/009_Essercizio_F_Major_Harpsichord.trace:9`.

## L1 Two-tune spans:

```text
L1 Two-tune spans: 1-16 18-24 26-29 31-31 33-33R 35-41 43-43R 45-45 47-47 49-52 54-66 68-74R 76-82 84-87R 89-92 94-97R 99-99R 101-101R 103-103R 106-106R
```

The two-tune plan assigns spans including bars 1–16 and 18–24. The `R` after bar 33 marks a return to earlier material, as does the `R` after bars 68–74.

From `publish/009_Essercizio_F_Major_Harpsichord/009_Essercizio_F_Major_Harpsichord.trace:8`.

## L1 Variation

```text
L1 Variation 1: tune top, quaver, i III V i i i V i)
```

In variation 1 the tune is in the upper voice and the accompanying motion uses quavers. The chord-degree plan begins i–III–V–i.

From `publish/017_Scarborough_D_Minor_Harpsichord/017_Scarborough_D_Minor_Harpsichord.trace:5`.

## L2 Cadence bar

```text
L2 Cadence bar 50 Am PAC [final s5 None tells=-]
```

The plan puts a final perfect authentic cadence in A minor at bar 50, using the template identified as `s5`. The record contains no additional `tells`.

From `publish/018_Korobeinki_A_Minor_Harpsichord/018_Korobeinki_A_Minor_Harpsichord.trace:128`.

## L2 Canon form D022: bar

```text
L2 Canon form D022: bar 12 beat 1 voice 1 holds MIDI 76 for 3/4 whole notes (usual opening attack lasts 1/8); answer bar 16 beat 1 voice 2 holds MIDI 64 for 3/4 whole notes
```

The first canon voice sustains MIDI 76 (E5) for three quarters of a whole note at bar 12 beat 1, whereas the usual opening attack lasts an eighth. Four bars later the answer mirrors the long attack on MIDI 64 (E4).

From `publish/004_Canon_F_Major_Harp/004_Canon_F_Major_Harp.trace:37`.

## L2 Cause bar

```text
L2 Cause bar 4 trade block=0 D.trade station=middle
```

The lead changes hands at bar 4 because development block 0 is a `D.trade` in the middle station. The block index is zero-based.

From `publish/011_Trio Sonata_D_Minor_Flute_pair_cello/011_Trio Sonata_D_Minor_Flute_pair_cello.trace:8`.

## L2 Entry bar

```text
L2 Entry   bar 21 A stretto voice=2 cause=pile
```

A stretto entry begins at bar 21 in A, with voice index 2 taking the subject. `cause=pile` places it in the cluster of closely spaced entries.

From the 2026-11-30 snapshot of `publish/001_Invention_F#_Minor_Harpsichord/001_Invention_F#_Minor_Harpsichord.trace:91`; the bundle is now `publish/025_Invention_F#_Minor_Harpsichord/025_Invention_F#_Minor_Harpsichord.trace`, and its trace no longer carries this exact line.

## L2 Episode bars

```text
L2 Episode bars 21-25 F -> F device=link band v0=(63,87) v1=(44,66)
```

Bars 21–25 are a linking episode that stays in F. The planned pitch band runs from MIDI 63 to 87 for voice 0 and 44 to 66 for voice 1.

From the 2026-11-30 snapshot of `publish/007_Sonata da chiesa_D_Minor_Violin_cello/007_Sonata da chiesa_D_Minor_Violin_cello.trace:206`; the republished trace no longer carries this exact line.

## L2 Mark bar

```text
L2 Mark bar 34: entry -- part 2 rests the beat before its turn (Bach's trio share 0.05)
```

Part index 2 rests for a beat before taking its turn at bar 34. That rest is the audible mark that announces the handoff. The recorded trio share used for selecting such marks is 0.05.

From `publish/011_Trio Sonata_D_Minor_Flute_pair_cello/011_Trio Sonata_D_Minor_Flute_pair_cello.trace:16`.

## L2a Fidelity BREACH

```text
L2a Fidelity BREACH UNRECORDED unrecorded: P1 bar 2 part 1: entry statement S tops at 86, 1 above the planned apex 85
```

At bar 2, part 1 reached pitch 86, one semitone above its planned apex of 85. The fidelity checker found no recorded decision to account for the difference.

From `publish/011_Trio Sonata_D_Minor_Flute_pair_cello/011_Trio Sonata_D_Minor_Flute_pair_cello.trace:134`.

## L2a Fidelity REPORT:

```text
L2a Fidelity REPORT: Q3 bar 0 part -: answer_interval 8 with an exposition answer out of the home key: pending R12
```

Check Q3 reports that the octave answer (`answer_interval 8`) is assigned outside the home key in the exposition. `pending R12` identified the open ruling under which this was reported. Bar 0 and part `-` indicate a plan-level report. Since 2026-12-15 the octave answer is bound (the subject source plays it), so this line no longer appears: Q3 now traces as `L2a Fidelity BREACH UNRECORDED` with the detail `the octave answer is bound`, and a plan that raises it is a bug.

From the 2026-11-30 snapshot of `publish/001_Invention_F#_Minor_Harpsichord/001_Invention_F#_Minor_Harpsichord.trace:139`; the bundle is now `publish/025_Invention_F#_Minor_Harpsichord/025_Invention_F#_Minor_Harpsichord.trace`, and its trace no longer carries this exact line.

## L2d Entry bar

```text
L2d Entry bar 28: treatment=stretto cause=pile combination=5 delay=3/8 octaves={0: 5, 1: 4}
```

At bar 28, the stretto in the pile uses combination 5 and a follower delay of three eighths of a whole note. The two voices use octave anchors 5 and 4.

From `publish/008_Duetto_G_Minor_Clavichord/008_Duetto_G_Minor_Clavichord.trace:173`.

## L2e Episode bar

```text
L2e Episode bar 5: v0 figures ['turn_down'] (Phase F)
```

During the episode at bar 5, Phase F added a downward turn to voice 0. This line describes a particular ornament that was realized.

From the 2026-11-30 snapshot of `publish/007_Sonata da chiesa_D_Minor_Violin_cello/007_Sonata da chiesa_D_Minor_Violin_cello.trace:239`; the republished trace no longer carries this exact line.

## L2g grips bars

```text
L2g grips bars 18-24: RH planned 0 struck 0 (), none 0 (); LH planned 0 struck 0 (), none 0 (), targets 0 (chain-kept 0, band-row 0)
```

Neither hand had a planned or struck grip in bars 18–24. There were also zero targets, including zero from either the retained chain or the register-band row.

From `publish/009_Essercizio_F_Major_Harpsichord/009_Essercizio_F_Major_Harpsichord.trace:148`.

## L2h Harmony bar

```text
L2h Harmony bar 5 F I T
```

At bar 5 the local key is F major and the plan calls for its I chord, F major, with tonic function (`T`).

From `publish/004_Canon_F_Major_Harp/004_Canon_F_Major_Harp.trace:10`.

## L2h Harmony:

```text
L2h Harmony: IAC at bar 33 is self-prepared (final_ninth) -- dominant prep skipped (would deflate V -> IV, #0053)
```

The imperfect authentic cadence at bar 33 uses `final_ninth` and supplies its own approach. The separate dominant preparation is skipped because adding it would produce the unwanted dominant-to-subdominant move described as V → IV.

From the 2026-11-30 snapshot of `publish/001_Invention_F#_Minor_Harpsichord/001_Invention_F#_Minor_Harpsichord.trace:18`; the bundle is now `publish/025_Invention_F#_Minor_Harpsichord/025_Invention_F#_Minor_Harpsichord.trace`, and its trace no longer carries this exact line.

## L2h Harmony: imitative seam bar

```text
L2h Harmony: imitative seam bar 17 into C at bar 18: the comma_puntata cadence in F on the bar before is the joint; drawn light (middle), not stamped
```

The planner drew a light arrival into C at bar 18. The `comma_puntata` cadence in F already supplies the connection at bar 17, so the planner adds no seam stamp there.

From the 2026-11-30 snapshot of `publish/011_Trio Sonata_D_Minor_Flute_pair_cello/011_Trio Sonata_D_Minor_Flute_pair_cello.trace:21`; the republished trace no longer carries this exact line.

## L2h Harmony: no episode bar before

```text
L2h Harmony: no episode bar before PAC at bar 36 (or an authored arc owns it, #0527) -- dominant prep skipped
```

The bar ahead of the perfect authentic cadence at bar 36 is unavailable for the regular dominant-preparation pass. The message allows two reasons: the bar is no eligible episode bar, or an authored arc owns it.

From `publish/005_Chromatic Fantasia_C#_Minor_Harpsichord/005_Chromatic Fantasia_C#_Minor_Harpsichord.trace:3`.

## L2s Organ body phrase

```text
L2s Organ body phrase lower_sequence: (1, 4, 2, 5)
```

The organ phrase `lower_sequence` follows scale degrees 1, 4, 2 and 5 in order.

From `publish/001_Toccata_D_Minor_Organ/001_Toccata_D_Minor_Organ.trace:11`.

## L2s Organ call from

```text
L2s Organ call from prize_Am_1510_316: intervals (-1,), rhythm (Fraction(1, 8), Fraction(3, 16))
```

The organ call borrows its motif from library row `prize_Am_1510_316`: one downward interval of a diatonic step and two durations, an eighth and a dotted eighth.

From `publish/001_Toccata_D_Minor_Organ/001_Toccata_D_Minor_Organ.trace:26`.

## L2s Organ certified excursion bar

```text
L2s Organ certified excursion bar 41: Am, order (0, 1), augmentation 2, upper first, trade at 41
```

An excursion in A minor begins at bar 41. It uses the upper line first, doubles the note values (`augmentation 2`), and schedules the trade at bar 41.

From `publish/001_Toccata_D_Minor_Organ/001_Toccata_D_Minor_Organ.trace:20`.

## L2s Organ harmony phrases:

```text
L2s Organ harmony phrases: [(1, 'authentic'), (6, 'terminal')]
```

The organ harmony assigns an authentic phrase starting at bar 1 and a terminal phrase starting at bar 6.

From `publish/001_Toccata_D_Minor_Organ/001_Toccata_D_Minor_Organ.trace:6`.

## L2s Organ opening handoff:

```text
L2s Organ opening handoff: solo_arpeggiation_then_pedal, continuation arpeggiation, arrival degree drawn, release all; pedal_fragment_run on degree 1, lead pedal, companions none; chordal_reply on degree 5, lead upper, companions inner, lower, pedal
```

The organ starts with manual arpeggiation. The pedal then takes the tonic-degree fragment alone. The upper voice takes the chordal reply on degree 5, with inner, lower and pedal parts accompanying.

From `publish/001_Toccata_D_Minor_Organ/001_Toccata_D_Minor_Organ.trace:4`.

## L2s Organ opening register targets:

```text
L2s Organ opening register targets: (8, -7, 8, -8, 0)
```

The organ opening’s five register targets are `8, −7, 8, −8, 0`. Positive values place a target higher in its reference frame, negative values place it lower, and zero keeps the reference target.

From the 2026-11-30 snapshot of `publish/002_Toccata_D_Minor_Organ/002_Toccata_D_Minor_Organ.trace:27`; the bundle is now `publish/001_Toccata_D_Minor_Organ/001_Toccata_D_Minor_Organ.trace`, and its trace no longer carries this exact line.

## L2s Organ section lengths:

```text
L2s Organ section lengths: (5, 3, 5); harmony: (('manual opening', (1, 1, 7, 5, 1)), ('pedal entry and sequence', (1, 5, 3)), ('runs and chordal replies', (1, 7, 7, 5, 6)))
```

The organ opening budgets five bars for manual playing, three for the pedal entry and sequence, and five for runs and chordal replies. The corresponding lists give the degrees of the planned harmony in each section.

From the 2026-11-30 snapshot of `publish/002_Toccata_D_Minor_Organ/002_Toccata_D_Minor_Organ.trace:5`; the bundle is now `publish/001_Toccata_D_Minor_Organ/001_Toccata_D_Minor_Organ.trace`, and its trace no longer carries this exact line.

## L2s Organ sequence

```text
L2s Organ sequence descending_pedal: unit 1 bar(s), step 3, roots (1, 4, 7)
```

The descending pedal sequence uses one bar per unit, a sequence step of three, and planned roots on degrees 1, 4 and 7.

From `publish/001_Toccata_D_Minor_Organ/001_Toccata_D_Minor_Organ.trace:7`.

## L2s surface bars

```text
L2s surface bars 1-16 in F: register=two_voice rhythm=figure_cells deploy=sequence_head accompany=beat_bass voicing=voice_led_veto
```

In F, bars 1–16 use two-voice register spacing, rhythm from figure cells, a sequenced head, and a bass on the beat. A voice-leading check limits the voicing.

From `publish/009_Essercizio_F_Major_Harpsichord/009_Essercizio_F_Major_Harpsichord.trace:146`.

## L2v chordal bars

```text
L2v chordal bars 54-55 in D (close): 18 notes, suspensions none
```

The closing chordal span in D occupies bars 54–55 and contains 18 rendered notes. The suspension list is empty.

From `publish/015_Voluntary_D_Major_Trumpet_organ/015_Voluntary_D_Major_Trumpet_organ.trace:174`.

## L2w Home part

```text
L2w Home part 0: centre 72, window (67, 77) (drawn)
```

Part index 0 was assigned a home register centered on MIDI 72 (C5), with a window from MIDI 67 to 77 (G4 to F5). `drawn` indicates a selected home.

From `publish/011_Trio Sonata_D_Minor_Flute_pair_cello/011_Trio Sonata_D_Minor_Flute_pair_cello.trace:112`.

## L2w Stretto bar

```text
L2w Stretto bar 18: the subject sounded in v1 and, 1/2 later, in v2
```

The score contains an actual stretto at bar 18: voice 1 starts the subject and voice 2 follows half a whole note later.

From the 2026-11-30 snapshot of `publish/001_Invention_F#_Minor_Harpsichord/001_Invention_F#_Minor_Harpsichord.trace:99`; the bundle is now `publish/025_Invention_F#_Minor_Harpsichord/025_Invention_F#_Minor_Harpsichord.trace`, and its trace no longer carries this exact line.

## L2x bars

```text
L2x   bars 51-51 strain 2 trumpet_turn in A: roots [1, 5], carriers upper/upper
```

Bar 51 belongs to the second strain of the voluntary. Its trumpet-turn figure is in A, the harmonic roots are degrees 1 and 5, and the upper part carries the figure in both slots.

From `publish/015_Voluntary_D_Major_Trumpet_organ/015_Voluntary_D_Major_Trumpet_organ.trace:30`.

## L2x departure pause (

```text
L2x departure pause (strong): every part breaks off 1 sixteenths before the dialogue, at the end of bar 4
```

Every part stops one sixteenth before the end of bar 4. The planner labels this shared rest a strong departure pause before the dialogue.

From `publish/007_Sonata da chiesa_D_Minor_Violin_cello/007_Sonata da chiesa_D_Minor_Violin_cello.trace:11`.

## L2x phrase exchange [

```text
L2x phrase exchange [voluntary] D: plan 1, 2 strains, call trumpet_call, 1 departure(s)
```

The voluntary is in D and uses phrase-exchange plan 1. It has two strains, begins with a trumpet call, and includes one planned departure.

From `publish/015_Voluntary_D_Major_Trumpet_organ/015_Voluntary_D_Major_Trumpet_organ.trace:3`.

## L3 Cadence bar

```text
L3 Cadence bar 53 -> 2 notes v0 | 1 notes v1
```

The rendered cadence at bar 53 contains two notes in voice 0 and one in voice 1.

From `publish/009_Essercizio_F_Major_Harpsichord/009_Essercizio_F_Major_Harpsichord.trace:214`.

## L3 Entry bar

```text
L3 Entry   bar 2 -> 9 notes v0 | 9 notes v1
```

The entry at bar 2 produced nine notes in each of its two voices.

From `publish/008_Duetto_G_Minor_Clavichord/008_Duetto_G_Minor_Clavichord.trace:159`.

## L3 Episode bars

```text
L3 Episode bars 4-5 -> 22 notes v0 | 14 notes v1
```

The linking span over bars 4–5 realized 22 notes in voice 0 and 14 in voice 1.

From the 2026-11-30 snapshot of `publish/007_Sonata da chiesa_D_Minor_Violin_cello/007_Sonata da chiesa_D_Minor_Violin_cello.trace:241`; the republished trace no longer carries this exact line.

## L3 Figuration bars

```text
L3 Figuration bars 1-4 -> 40 notes v0 | 0 notes v1
```

The figuration over bars 1–4 contains 40 notes in voice 0. Voice 1 is silent in this span.

From `publish/004_Canon_F_Major_Harp/004_Canon_F_Major_Harp.trace:38`.

## L3 Total:

```text
L3 Total: 618 notes
```

The renderer produced 618 notes in total for this trace section.

From the 2026-11-30 snapshot of `publish/001_Invention_F#_Minor_Harpsichord/001_Invention_F#_Minor_Harpsichord.trace:103`; the bundle is now `publish/025_Invention_F#_Minor_Harpsichord/025_Invention_F#_Minor_Harpsichord.trace`, and its trace no longer carries this exact line.

## mean_interval_st:

```text
  mean_interval_st: 3.1618
```

The mean melodic interval is about 3.16 semitones. This summarizes interval size across the sounding lines.

From the 2026-11-30 snapshot of `publish/001_Invention_F#_Minor_Harpsichord/001_Invention_F#_Minor_Harpsichord.trace:168`; the bundle is now `publish/025_Invention_F#_Minor_Harpsichord/025_Invention_F#_Minor_Harpsichord.trace`, and its trace no longer carries this exact line.

## Optional ornament:

```text
Optional ornament: turn, part 1, onset 13/2
```

The optional ornament pass placed a turn in part index 1 at offset 13/2 whole notes from the start. That fraction is an onset, rather than a beat number.

From `publish/009_Essercizio_F_Major_Harpsichord/009_Essercizio_F_Major_Harpsichord.trace:231`.

## Optional ornaments:

```text
Optional ornaments: ornate, 0 placed
```

The `ornate` setting was active, but the optional ornament pass placed zero ornaments in this run.

From `publish/004_Canon_F_Major_Harp/004_Canon_F_Major_Harp.trace:47`.

## R1 Register frame [

```text
R1 Register frame [legacy]: home v0=71.0+/-6 v1=71.0+/-6 | apex v0=77 v1=77 @bars 1-30 | shape {0: 'flat', 1: 'flat'} | gather {0: 71, 1: 71} | events 0 | final refusals 0
```

The legacy register frame gives each voice a home near MIDI 71 with a half-width of six semitones. Both are assigned an apex of 77 over bars 1–30 and gather back at 71; no events or final refusals were recorded.

From `publish/004_Canon_F_Major_Harp/004_Canon_F_Major_Harp.trace:63`.

## R2 Register bar

```text
R2 Register bar 1: v0=(71,65,77) v1=(71,65,77)
```

At bar 1 both voices get register center 71, low bound 65, and high bound 77, all in MIDI pitches.

From `publish/004_Canon_F_Major_Harp/004_Canon_F_Major_Harp.trace:64`.

## REGISTER (S1, dark)

```text
REGISTER (S1, dark)
```

This heading opens the S1 register diagnostics in the trace version labelled `dark`. The register frame and bar rows beneath it hold the actual register values.

From `publish/004_Canon_F_Major_Harp/004_Canon_F_Major_Harp.trace:62`.

## Scores:

```text
Scores:
```

This heading introduces the numerical evaluation rows that follow.

From `publish/025_Invention_F#_Minor_Harpsichord/025_Invention_F#_Minor_Harpsichord.trace:255`.

## smoothness:

```text
  smoothness: 0.6503
```

The score gives the whole surface a melodic smoothness value of 0.6503. It summarizes stepwise motion across sounding parts.

From the 2026-11-30 snapshot of `publish/001_Invention_F#_Minor_Harpsichord/001_Invention_F#_Minor_Harpsichord.trace:167`; the bundle is now `publish/025_Invention_F#_Minor_Harpsichord/025_Invention_F#_Minor_Harpsichord.trace`, and its trace no longer carries this exact line.

## smoothness_v

```text
  smoothness_v0: 0.6870
```

The first sounding part, `v0`, has smoothness 0.6870. The voice suffix identifies which part the stepwise-motion measure describes.

From the 2026-11-30 snapshot of `publish/001_Invention_F#_Minor_Harpsichord/001_Invention_F#_Minor_Harpsichord.trace:172`; the bundle is now `publish/025_Invention_F#_Minor_Harpsichord/025_Invention_F#_Minor_Harpsichord.trace`, and its trace no longer carries this exact line.

## tension_dtw:

```text
  tension_dtw: 3.4502
```

The realized tension shape differs from the planned arc by 3.4502 on the dynamic time warping measure. Smaller distances indicate a closer shape match.

From the 2026-11-30 snapshot of `publish/001_Invention_F#_Minor_Harpsichord/001_Invention_F#_Minor_Harpsichord.trace:171`; the bundle is now `publish/025_Invention_F#_Minor_Harpsichord/025_Invention_F#_Minor_Harpsichord.trace`, and its trace no longer carries this exact line.
