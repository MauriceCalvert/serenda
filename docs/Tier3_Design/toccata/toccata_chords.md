# Tier3_Design — How, why and when the toccatas strike chords (study, 2026-10-08)

The operator asked for *"an analysis that discovers how, why and when chords are struck"*. This is a STUDY: it measures,
it composes nothing. Reproduce:

    .venv\Scripts\python.exe tools\research\toccata_chords.py summary     (where, when, how, why, per section kind)
    .venv\Scripts\python.exe tools\research\toccata_chords.py fugue       (question 5: the fugues)
    .venv\Scripts\python.exe tools\research\toccata_chords.py strikes --section 913/3   (one line per strike of one section)

It reads `corpus/canonical.db` of the main checkout, read-only, as fixed on 2026-10-06 (toccata.md §8).

## Verdict

**A toccata strikes chords in four ways, and only one of them is the Adagio's body.**

1. **Chords as the BODY (the Adagio, the concerto, 912/2).** The parts strike together on the beat and the half beat,
   and move between strikes. The Adagio does this about 2 times a bar, and two in five of those strikes have 4 notes
   or more. The concerto strikes 6-note chords in chains of 8ths. Both are §6a/§6h's findings, re-measured here.
2. **Chords at the SEAMS: cadence arrivals, closes, the last chord.** 73 of 111 stated cadence arrivals are struck as
   chords, in every kind. The work's last chord is SPREAD in 3 of 6 works: rolled (910, 915) or laid as a held
   arpeggio (914).
3. **Chords where a RUN ends or runs over them.** The free line strikes 4 chords in 36 bars, and all 4 are bound to a
   run. 58 of the slice's 184 runs land on a chord. The concerto's 13 solo runs land on none.
4. **Chords as a FUGUE's coincidence and its HAMMER.** By the ≥ 3-attack definition a fugue strikes as often as an
   Adagio (2.07 against 1.95 a bar), because its three parts attack together. **Its chords are not confined to the
   cadences and the final bars:** 164 of 1,759 are cadential. Its FULL strikes, four notes or more, are not confined
   either: 61 of 373 are cadential, and 0 of the 7 fugues that strike them keep them to cadences. They mark
   SEQUENTIAL EPISODES instead: 910/2 b61-86, 913/4's episodes, and 915's hammered repeated chords.

**The surprise is the recitative, which does not strike.** 914/3 strikes 4 chords in 29 bars and LAYS 12: a chord
written out as a held arpeggio in 16ths, each note held under the next. 915's 3/2 Adagio lays 3 chords and 911's
Adagio lays its last. **Free and slow music spreads its chords. Strict music strikes them.**

## Definitions

- **Strike.** One moment of attack on the merged surface: every actuator, since an actuator is MIDI order, not a voice
  or a hand. Onsets are merged exactly.
- **Roll.** Gathered into one strike: consecutive onsets each at most **20 ticks** (ppq 480, 1/96 of a whole note)
  after the one before, with every note of them still sounding at the last.
  - **Why 20.** It is the stagger of every roll the MIDI spells (910/3 b65, 911/2 b141, 912/1 b10 and b67, 912/2 b8,
    914/3 b29, 915/3 b115). Each note's gate shrinks by 20 so that all release together.
  - **Why the overlap test.** A written trill at the same 20-tick grid (911/1 b1, 911/2 b141) releases each note before
    the next, and stays a line. 10-tick offsets between two parts (910/2) are gathered too, which merges a few pairs.
  - **Why not wider.** At 60 ticks the gathering would swallow 915/1's notated broken chords in 32nds. Those are counted
    separately as LAID chords.
- **Size.** The strike's distinct pitches. An octave doubling counts twice, a unison once.
- **Struck chord.** A strike of 3 or more, `toccata_t2_study._CHORD_MIN`. A **double stop** is a strike of exactly 2.
- **Laid chord.** 3 or more single attacks in a row, each at most a 16th after the one before and all still sounding at
  the next: a chord written out as a held arpeggio, slower than a roll.
- **Sections.** `toccata_measure.SECTIONS`, the hand cuts of toccata.md §2.2. 912/1 and 912/2 are each read as their
  own row and never pooled: they are stored incomplete, 111 bars of the work.
  - A movement is read whole (`toccata_t2_study._load`, bars 1 to the last), so a run, rest or pedal crossing a cut is
    seen from both sides.
  - Bars are 1-based off `movement_grid`, through `load_sections`. Every movement here is one metre segment.
- **Gate.** The MIDI release, read in beats. It is not notation: the files gate every note 10 ticks short of its value,
  so 23/48 of a beat is an 8th and 47/48 a quarter. `durationDoubt` concerns `Duration`, the IOI, which is not read.
  `tNoteReleaseDoubt` is empty for the slice, and `tNoteJunk` holds no rows for it (it is excluded all the same).
- **Hand split.** At the widest gap between neighbouring notes, when that gap is an octave or more. Otherwise "no
  octave gap", and the hands are not inferred.
- **Spacing.** CLOSE when everything above the bass lies within an octave.
- **Degrees.** Semitones above the tonic of the `tHarmony` span's local key at the strike (`1 b2 2 b3 3 4 #4 5 b6 6 b7
  7`, the code's ASCII; read ♭/♯).

### The tags, and the FUNCTION each strike is given (the first tag in this order)

| tag | meaning |
|---|---|
| END | in the section's last 2 bars (`toccata_measure._CLOSE_BARS`) |
| START | in the section's first bar |
| ARRIVAL | at a `tCadence` arrival onset |
| APPROACH | within half a bar before an arrival: the penultimate dominant, the pre-dominant |
| LANDING | a run flows straight into it. A run is 6 or more single attacks at an IOI of a 16th or less (`toccata_t2_study._RUN_MIN`, `_RUN_IOI`) |
| UNDER | a run starts within a beat after it while 2 or more of its notes still sound: the chord held under a recitative line or a solo |
| PEDAL | its bass is the lowest pitch at every multi-note strike through a bar or more; single attacks above it are passed over |
| CHAIN | one of 2 or more consecutive strikes, with no other onset between: a homorhythmic block |
| BODY | in a bar striking 2 chords or more (t2's CHORDAL bar): a beat of a chordal body, the parts moving between strikes |
| ISOLATED | none of the above |

The fugue's regions:
- **FINAL:** its last 2 bars.
- **EXPOSITION:** up to the bar where the fugue first attacks as many actuators as its median bar does.
- **ENTRY / EPISODE:** inside a `tTheme` subject, answer or head window (confidence ≥ 0.5), or an episode window.
- **OTHER:** everything else.

**THICK:** one actuator attacks 2 or more notes at once, a part splitting into a chord. In the fugue files an actuator
is a part (one note per actuator at 1,576 of 1,759 strikes), so this is the fugue's added chord tone.

## WHERE (question 1)

Already measured, and cited rather than redone:
- **§2.5:** the sounding stacks per kind.
- **§6a:** the struck chords per kind (305 in the Adagio, 1,768 in the fugue by exact onsets; the roll gathering here
  gives 308 and 1,759).
- **§6h:** the Adagio's CHORDAL bars, 2 to 4 struck chords a bar in its body.

| kind | sections | bars | chords | a bar | 4+ a bar | share of strikes | double stops a bar |
|---|---|---|---|---|---|---|---|
| FREE | 5 | 36 | 4 | 0.11 | 0.06 | 0.01 | 0.28 |
| IMIT | 3 | 62 | 90 | 1.45 | 0.24 | 0.10 | 3.02 |
| ADAGIO | 7 | 158 | 308 | 1.95 | **0.86** | 0.14 | 1.85 |
| FUGUE | 9 | 850 | 1,759 | **2.07** | 0.44 | 0.16 | 4.19 |
| CLOSE | 3 | 20 | 44 | 2.20 | 0.95 | 0.15 | 1.30 |
| CONCERTO | 1 | 56 | 189 | **3.38** | **1.84** | 0.23 | 1.14 |
| 912/1 (stored) | 1 | 67 | 103 | 1.54 | 0.75 | 0.11 | 4.58 |
| 912/2 (stored) | 1 | 44 | 129 | 2.93 | 0.48 | 0.20 | 3.66 |

**Per section** (chords a bar, 4+ in brackets):

| section | chords a bar (4+) |
|---|---|
| 910/1 FREE | 0.22 (2) |
| 910 ADAGIO | 2.32 (16) |
| 910/2 | 2.50 (43) |
| 910/3 | 2.29 (26) |
| 910 CLOSE | 1.11 (5) |
| 911 ADAGIO | 2.79 (33) |
| 911/2 | 1.43 (8) |
| 913 IMIT | 2.04 (9) |
| 913/2 | 1.22 (14) |
| 913/3 | 3.00 (41) |
| 913/4 | 1.25 (56) |
| 914/1 IMIT | 0.12 (0) |
| 914/2 | 1.29 (6) |
| **914/3, the recitative** | **0.14 (4)** |
| 914/4 | 0.98 (0) |
| 914 CLOSE | 4.43 (11) |
| 915 ADAGIO 3/2 | 1.54 (14) |
| **915/2** | **4.22 (139)** |
| 915/2 ADAGIO | 1.31 (17) |
| **915/3** | **4.45 (87)** |
| 915 CLOSE | 0.75 (3) |
| 916/1 | 3.38 (103) |
| 916/2 | 2.33 (11) |
| 916/3 | 1.45 (0) |

The free openings of 911, 913, 914 and 915 strike nothing.

**Inside a fugue** (`fugue`), the 1,759 chords fall:
- **EXPOSITION: 19, in 76 of its 850 bars** (0.25 a bar against 2.07). A fugue strikes almost nothing until all its
  parts are in.
- **FINAL: 44, in 18 bars** (2.4 a bar, the fugue's ordinary rate). 916/3's last two bars strike none: it ends on
  `B2 G3`, then `G2` held 3 beats.
- **ENTRY: 568. EPISODE: 860. OTHER: 268.** The `tTheme` windows are head restatements, not whole entries (see Limits),
  so the entry/episode split is indicative only.
- **The FULL strikes (4+) gather in sequential episodes:**
  - 910/2 b61-86, the one bar sequenced, then inverted, of §6p.1;
  - 913/4 b79-84 and b122-125;
  - 913/2 episodes;
  - 915/2 b12-16, b22-24, b28-37 and b40-48, its hammered chords;
  - 915/3 b13-15, b63-64, b82-85, b98-100 and b106-109.

## WHEN (question 2), struck chords

| kind | downbeat | ½ bar | other beat | ½ beat | finer | anacrusis | after a rest | isolated | chains (strikes in chains of n) | in-chain IOI (beats) |
|---|---|---|---|---|---|---|---|---|---|---|
| FREE | 2 | 2 | 0 | 0 | 0 | 0/4 | 0/4 | 4/4 | — | — |
| IMIT | 24 | 21 | 39 | 6 | 0 | 12/90 | 1/90 | 82/90 | 2: 8 | ½ |
| ADAGIO | 86 | 71 | 66 | 85 | 0 | 54/308 | 3/308 | 261/308 | 2: 32, 3: 15 | ½ (20 of 26) |
| FUGUE | 331 | 230 | 384 | 544 | 270 | 270/1759 | 0/1759 | 910/1759 | 2: 698, 3: 81, 4: 24, 6+: 46 | ⅓ (245), ½ (192) |
| CLOSE | 7 | 4 | 12 | 20 | 1 | 4/44 | 0/44 | 40/44 | 2: 4 | — |
| CONCERTO | 26 | 27 | 48 | 88 | 0 | 21/189 | 0/189 | 122/189 | 6+: 48 | ½ (53 of 53) |
| 912/2 | 14 | 17 | 15 | 64 | 19 | 11/129 | 3/129 | 65/129 | 6+: 27 | ⅛ (21): a 32nd batterie, b1-3 |

- **On the strong beats in the Adagio, against the beat elsewhere.**
  - The Adagio strikes on the downbeat or the half bar 157/308 (0.51); the fugue 561/1759 (0.32); the concerto 53/189
    (0.28).
  - The Adagio's other strong figure is the half-beat chord before a beat (85), an anacrusis to the downbeat 54 times.
    913/3 shows the pattern in every bar: a 4-note chord on beats 1 and 3, held a quarter, and a 3-note 8th on the
    "and" of 2 and of 4.
- **A chord is struck into sound, never out of silence:** 4 of 2,394 chords follow a 32nd or more of silence (912: 5 of
  232). Something is always held or running into it.
- **Chains are the concerto's and the fugue's, not the Adagio's.**
  - In the Adagio 261/308 strikes are isolated: other parts move between them. Its chains are at most 3 long, at the 8th.
  - The concerto strikes 6+ chains of 6-note chords in 8ths (48 strikes, b3-4 and b10).
  - The fugue's long chains are 915's hammer: 915/3 in triplet 16ths (⅓ of a beat), 915/2 in 8ths.

## HOW (question 3), struck chords

| kind | size 3 / 4 / 5 / 6+ | span median (max) | split at an octave gap | doubled (member) | spacing close / open | bass degree | top degree | gate (beats) | rolled |
|---|---|---|---|---|---|---|---|---|---|
| FREE | 2 / 2 / 0 / 0 | 20 (28) | 1/4 | 2/4 (5th) | 1 / 3 | 1: 4/4 | ♭6, ♭3, 3 | a quarter | 0 |
| IMIT | 75 / 14 / 1 / 0 | 18 (44) | 51/90, mostly 1+2 | 59/90 (root 25) | 71 / 19 | 1, 5, 4 | ♭3, 5, 4 | ½-1 | 0 |
| ADAGIO | 172 / 116 / 17 / 3 | 18 (34) | 131/308: 1+2 41, 1+3 35, 2+1 35, 1+4 9 | 155/308 (root 81, 3rd 30, 5th 21, 7th 7) | 232 / 76 | 1, 5, 4, 6 | 1, 4, 5, ♭7 | a quarter (8th-quarter) | 3 |
| FUGUE | 1386 / 363 / 9 / 1 | 19 (44) | 1038/1759: 1+2 660 | 769/1759 (root 370, 5th 114, 3rd 107) | 1496 / 263 | 1, 5, 4, 2 | 1, 5, 2, 4 | an 8th | 4 |
| CLOSE | 25 / 15 / 2 / 2 | 21 (29) | 24/44, 1+2 | 10/44 | 40 / 4 | ♭6, 5, 1 | 4, 3, ♭7 | an 8th; the last 2-3 beats | 4 |
| CONCERTO | 86 / 62 / 3 / 38 | 19 (31) | 59/189 | 94/189 (root 50) | 107 / 82 | 5, 1, 4 | 1, 2, 5 | an 8th | 0 |
| 912/1 | 53 / 41 / 8 / 1 | 16 (36) | 31/103 | 55/103 | 89 / 14 | 5, 1, 3 | 1, 5 | an 8th | 2 |
| 912/2 | 108 / 8 / 9 / 4 | 18 (36) | 68/129 | 48/129 | 97 / 32 | ♭6, 1 | 1, ♭3 | an 8th | 1 |

- **Three notes is the norm; the full chords are the Adagio's and the concerto's.** 4+ notes is 136/308 in the Adagio
  and 103/189 in the concerto, against 373/1759 in the fugue. 6 notes, three in each hand, is the concerto's (38) and
  very rare elsewhere (Adagio 3).
- **The hands:**
  - Where an octave gap splits the chord, the bass stands alone under the rest: 1+2, 1+3 and 1+4 lead in every kind but
    the concerto, which splits 2+1 and 3+1 as often. Its 6-note chains are octave-doubled 6/3 chords, 3+3.
  - The Adagio's chords without such a gap (177/308) are close chords in or near one hand (span median 18 semitones).
- **The root is doubled first,** as §6a found: 81 of the Adagio's 166 doubled members, 370 of the fugue's 780.
- **Rolls are rare and sit at ends.** 14 rolled strikes in the slice:
  - final chords: 910/3 b65, 914/3 b29, 915/3 b115 (three in a row), 912/1 b67;
  - the chord before the fugue's closing run: 911/2 b141 (8 notes);
  - 912/1 b10 (3 notes);
  - 915/3's PAC: b111;
  - 912/2 b8, 914/3 b12, 915/2 b51 (the second Adagio's first chord);
  - two 10-tick pairs in 910/2, an encoding artefact.
- **LAID chords** (held arpeggios), 25:
  - **914/3, the recitative, 12** (4-7 notes in 16ths), against 4 struck;
  - 915's 3/2 Adagio, 3 (in 32nds);
  - 911's Adagio, 2 (its last bar);
  - 914's CLOSE b71, 8 notes: the work's last chord, built up from E2 in 16ths and held;
  - 913's IMIT, 3; the fugues, 3; 912/1, 1.

## WHY (question 4)

**The harmony** at a struck chord, read by `tHarmony`:
- **Read at all:** at 246/308 of the Adagio's chords, 1481/1759 of the fugue's and 129/189 of the concerto's. The
  rest fall in its gaps.
- **Seventh chords:** 164 of the 246 Adagio chords read, 34/40 in the closes. The commonest Adagio harmonies are V7
  (40), I7 (32) and ii°7 (13).
- **Inversion:** root position in 129/246 of the Adagio's read chords; third inversion (a 4/2 over a falling bass) 45.
  The fugue is root 592/1481, first inversion 491.
- **Function:** tonic 86, pre-dominant 59 and dominant 52 in the Adagio; tonic 664/1481 in the fugue.

**Primary FUNCTION per kind, struck chords** (from `summary`):

| kind | END | START | ARRIVAL | APPROACH | LANDING | UNDER | PEDAL | CHAIN | BODY | ISOLATED |
|---|---|---|---|---|---|---|---|---|---|---|
| FREE (4) | | | | | 3 | 1 | | | | |
| IMIT (90) | 5 | 2 | 9 | 8 | 8 | 6 | | 6 | 44 | 2 |
| ADAGIO (308) | 19 | 11 | 13 | 23 | 8 | 5 | 22 | 34 | **161** | 12 |
| FUGUE (1759) | 44 | | 31 | 89 | 22 | 21 | 3 | **767** | **716** | 66 |
| CLOSE (44) | 6 | 7 | 1 | 6 | | | 4 | 2 | 18 | |
| CONCERTO (189) | | | 6 | 30 | | | | 48 | **105** | |
| 912/1 (103) | 2 | 2 | 1 | | 1 | 1 | 1 | 2 | 81 | 12 |
| 912/2 (129) | 2 | 9 | 6 | 16 | | | 10 | 36 | 47 | 3 |

**Every stated cadence arrival, and what is attacked at its onset:**

| kind | arrivals | struck (3+) | double | single | none |
|---|---|---|---|---|---|
| IMIT | 18 | 12 | 4 | 2 | 0 |
| ADAGIO | 23 | 16 | 2 | 4 | 1 |
| FUGUE | 57 | 35 (PAC 28/35) | 19 | 3 | 0 |
| CLOSE | 5 | 4 | 0 | 1 | 0 |
| CONCERTO | 8 | 6 | 2 | 0 | 0 |
| 912/1, 912/2 | 5, 13 | 1, 9 | 3, 3 | 1, 1 | 0 |

**Every run, and what it lands on** (6+ single attacks at a 16th or faster):

| kind | runs | onto a chord (by step) | a double stop | a single note |
|---|---|---|---|---|
| FREE | 12 | 3 (3) | 7 | 2 |
| IMIT | 23 | 10 (4) | 11 | 2 |
| ADAGIO | 43 | 14 (9) | 16 | 13 |
| FUGUE | 90 | 29 (15) | 51 | 10 |
| CLOSE | 3 | 2 (1) | 0 | 1 |
| CONCERTO | 13 | **0** | 5 | 8 |

## Rules, n/n

1. **The free line strikes no chord of its own: 4/5 free openings strike none.** 910/1's 4 are all bound to its run:
   landed on (3) or held under it (1), b9-12. Its runs land on a double stop 7/12 times. This agrees with §6a's landing
   rule, which reads the passage's end.
2. **A stated cadence arrival is struck as a chord: 73/111** (IMIT 12/18, ADAGIO 16/23, FUGUE 35/57, CLOSE 4/5, CONCERTO
   6/8). It is a double stop in 27 and something is attacked in 110/111. In the fugue a PAC is struck as a chord 28/35;
   an IAC only 5/15.
3. **A chord is struck into sound, never out of silence: 4/2,394** follow a 32nd of silence.
4. **The Adagio strikes on the strong beats and the 8th before them:** downbeat or half bar 157/308. Its strikes are
   isolated 261/308: the parts move between them. Chains of three are its longest.
5. **The fugue's exposition does not strike: 19/1,759 chords in 76/850 bars.** Chords arrive with the last part.
6. **The fugue's chords are not only at its cadences and final bars: 164/1,759 are** (END, ARRIVAL or APPROACH).
   - Its FULL strikes (4+) are cadential in 61/373, and confined to cadences in **0/7** of the fugues that strike them.
     The other two, 914/4 and 916/3, strike no 4-note chord at all.
   - Its THICK strikes (a part splitting into a chord) are cadential in 29/183, and confined in 0/4 of the fugues that
     have them.
   - Where they are not cadential, they are SEQUENTIAL EPISODES: 910/2 b61-86, 913/4, 915/2 and 915/3.
7. **The concerto strikes the fullest and the fastest:** 1.84 four-plus strikes a bar, octave-doubled 6/3 chains in 8ths
   (6+ long: 48 strikes). Its solo runs land on no chord: 0/13.
8. **The last chord of a work is spread in 3/6:**
   - rolled: 910 b65, 915 b115;
   - laid: 914 b71.
   - 913 strikes its last chord plain (5 notes, held 3 beats).
   - 911 rolls an 8-note chord at b141, strikes a plain 4-note C chord at b143, and ends on its run down to C2.
   - 916 ends on a double stop and a single held G2.
9. **The recitative lays its chords: 914/3 lays 12 and strikes 4,** the rolled final chord among them. Laid chords
   elsewhere: 915's 3/2 Adagio 3, 911's Adagio 2. An Adagio that is a chordal body strikes; one that is a line over
   chords lays.
10. **The root is doubled first** in every kind that doubles (Adagio 81/166 doubled members, fugue 370/780). The bass
    stands apart from the hand above it, 1+n, wherever an octave gap splits the chord.
11. **Closes strike on a pedal, then spread:**
    - 910's close strikes tonic-seventh, ii°7 and iv7 chords over an F♯ pedal (b63-64), then rolls its final
      5-note tonic;
    - 914's close re-strikes two alternating chords in 8ths over a B pedal (b66-69; 31 chords in its 7 bars), then
      lays its last;
    - 915's close rolls three chords, iv6/4, ii°4/2, I (b115).

## Limits (what could not be measured, and why)

- **Hands are not in the data.** An actuator is MIDI order (CLAUDE.md), so the hand split is inferred from an octave gap
  (or not at all). The THICK reading is trustworthy only where a file stores one part per actuator, as the fugue files
  do (1,576/1,759 strikes are one note per actuator).
- **Rolls are what the MIDI spells.** A player's arpeggiation of a plain-notated chord is invisible: the files are
  score-quantised, every onset on a 5-tick grid. The 20-tick roll and the laid chord are the file's notation. Whether
  Bach wrote "arpeggio" or the encoder spread it cannot be told from the corpus.
- **The gate is not the notated value.** It is the value minus 10 ticks, and a tie or a fermata is unseen: the "held 3
  beats" of a final chord is the file's.
- **Rests are what the gates leave.** Every note is gated 10 ticks short, so "after a rest" needs a 32nd of silence.
  A notated 16th rest under a held note in another part is no rest of the surface.
- **`tHarmony` errors.**
  - It reads 20% of the Adagio's chords, 16% of the fugue's and 32% of the concerto's as no span (`?`).
  - It labels seventh chords liberally: the concerto's parallel 6/3 chains read as major sevenths, passing tones taken
    in.
  - It names local keys that miss the tonic pedal: 914's close over B reads in "B major", hence its ♭6 bass.
  - Root, quality and inversion figures are Tier-2's reading, not the score's.
- **`tCadence` states only some seams** (§2.3), so ARRIVAL and APPROACH under-count. A struck close the cadence pass
  missed is counted as END or BODY.
- **The fugue's regions are approximate.**
  - `tTheme` lists head restatements: a part's first entry sits beside its own sequential repeats, and the windows cover
    the head, not the whole subject. So ENTRY counts are indicative, and 914/4's 461 windows make almost everything an
    entry.
  - The exposition is read from texture (the first bar attacking the median bar's number of actuators), not from the
    entries. Its 76 bars are an estimate.
- **The section cuts are hand cuts** not yet checked against a score (§2.2). The bar numbers are the corpus grid's.
- **912 is half the work.** It is reported, never pooled.
- **Not asked of the data:**
  - whether a fugue's chord coincides with an entry's END: `tTheme` has no entry ends, and `toccata_ideas.py` needs a
    hand template per fugue;
  - the relation of a chord to the preceding chord: §6a's parallel-perfects reading covers the motion.
