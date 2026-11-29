# The keyboard toccatas' key journeys, above all inside the fugues (2026-10-08)

The operator asked for *"an analysis of key journeys"*. This is a study (no composing) of where the keys go in the
nine fugues of BWV 910-916, and more briefly in the other sections. toccata.md S2.2 rule 5, *"the key stays home:
every section is in the tonic"*, is a rule about SECTIONS. This study measures what happens INSIDE them.

**Verdict.** Inside every fugue the key moves, but it stays close to home and it moves in a fixed order:

1. **Tonic and dominant first.** The exposition alternates the tonic and the dominant: 9/9.
2. **Then the relative key.** The relative (III in minor, vi in major) is the first key off that tonic-dominant
   axis in 8/9 fugues.
3. **Then the flat side.** The late excursion goes to the subdominant side (iv, VI, VII) in 7/9.
4. **Then a late return.** The tonic comes back for good at a median 85% of the fugue (59-95%). Nothing announces
   it: no home cadence and no dominant pedal at the return, 9/9. It comes out of an episode in 5/9 and with a
   subject entry in the tonic in 4/9.

The fugues never go farther than four fifths from home (9/9). They spend a median 52% of their bars on the home tonic
and 24% on the dominant. The key changes are carried by the subject itself: in 58 of the 106 key changes a subject
entry in the new key stands within two bars of it, and only 11 have a cadence in the new key there. The other
sections are much tighter. The free openings, imitative builds and closes never go farther than one fifth from home
(11/11). The Adagios wander farther (up to four fifths) in less time. 916's concerto has a ritornello journey,
I-V-I-vi-iii-I.

**One section-level correction.** 915's first fugue (915/2, bars 1-50) is in **B♭ major**, the relative major of the
work's G minor. It ends on D minor, the dominant of G, straight into the G-minor Adagio. So toccata.md S2.2 rule 5
fails twice, here and in 916's E-minor Adagio. The corpus hid it: its anchored opening key area calls bars 1-5
G minor (S5).

Tool: `.venv\Scripts\python.exe tools\research\toccata_keys.py journey|fugues|entries|moves|summary`. Every number below is
its output, and the full tables are regenerable.

## 1. Method

- **Key areas** are `tKeyArea`'s, never re-derived. They come from a 5-bar duration-weighted pitch-class profile
  window, one best key per bar, with equal bars coalesced (`interpret_keyarea`). The **cadences** are `tCadence`'s
  and the **chords** `tHarmony`'s.
- **A station** is a reading of the areas, never written back. It is a run of areas in one key, counting only the
  areas held 2 bars or more by their own (unclipped) length; 2 bars is the corpus's own modulation threshold,
  `detect_modulate.MODULATE_MIN_BARS`. A shorter area is a **blip** and joins the station before it. The section's
  first area is always a station, because at a movement's start the window is half empty.
- **A subject entry** is an EXACT or VARIANT hit of the subject cut of toccata_fragments.md S6.2
  (`toccata_ideas._scan`: rhythm at least 85% equal, step classes at least 60%) in the top or bottom line. A hit
  said twice in a row at one transposition in one line is one entry (x2), and a hit in both lines at once (one
  voice sounding) is one entry.
  - Its **transposition** is the commonest pitch-class difference from the original statement, note for note. A
    tie goes to the later notes, because a tonal answer alters the head. Its agreement is the share of notes that
    carry it.
  - Its **form** is read against the key area at its first bar: **T** where the transposed subject's tonic is the
    area's tonic (a subject in that key), **D** where it is the area's dominant (an answer), **T~/D~** where that
    holds only for a later area the entry spans, and **x** where neither holds.
- **A key change** is the arrival of a station. The tool notes what stands within 2 bars of it: a cadence in the new
  key, or an entry whose subject (or answer) form is in the new key. An arrival with no entry in the 3 bars before
  it comes out of an **episode**. The episode has a **sequence** when an outer line in the 4 bars before states one
  window (4-16 strikes, step classes and rhythm, not a plain scale) three times running at changing pitch. A flip
  between parallel modes on one tonic (i ↔ I) is marked and not counted as a key change.
- **The return** is the first bar of the last run of stations on the home tonic (either mode).
- **Section keys.** Romans are read against the section's own key. That is the work's key except for 915/2 (B♭
  major), 916/2 (E minor) and 912/2 (F♯ minor). Each exception is measured; see the tool's `_SECTION_HOME`.
- Degrees in the entry columns are the transposition above the home tonic: 1 at pitch, 5 the dominant, ♭3 the
  relative major in minor, 6 the relative minor in major, and so on.
- Bars are 1-based (`analysis.io.canonical_grid`). 912 is stored incomplete and is reported apart (S4.3), never
  pooled.

## 2. The fugues, one by one

Entries are written `bar line: degree form`, with t for the top line, b for the bottom and tb for both. A cadence
in another key than its station's is named.

### 910/2, bars 1-88, F♯ minor

| station | key | bars | share | entries | cadences |
|---|---|---|---|---|---|
| i | F♯ minor | 1 | 1% | 1tb: 1 T | - |
| v | C♯ minor | 2-3 | 2% | 3t: 5 T | - |
| i | F♯ minor | 4-15 | 14% | 7b: 5 D, 12t: 1 T | 10 PAC |
| III | A major | 16-19 | 5% | 18b: ♭3 T | - |
| v | C♯ minor | 20-25 | 7% | 22t: 5 T | 24 PAC |
| i | F♯ minor | 26-30 | 6% | 27t: 1 T | - |
| iv | B minor | 31-32 | 2% | 31b: 4 T | - |
| i | F♯ minor | 33-37 | 6% | - | - |
| v | C♯ minor | 38-39 | 2% | - | - |
| ii (v of v) | G♯ minor | 40-47 | 9% | 41b: 2 T, 44b: 6 D | - |
| v | C♯ minor | 48-50 | 3% | 48t: 5 T | - |
| IV | B major | 51-52 | 2% | - | - |
| i | F♯ minor | 53-56 | 5% | 53b: 1 T | 55 Phrygian |
| I | F♯ major | 57-63 | 8% | - | 58 HC, IAC; 60 HC, IAC |
| i | F♯ minor | 64-68 | 6% | - | 68 plagal IV |
| I | F♯ major | 69-70 | 2% | - | 70 IAC |
| IV | B major | 71-74 | 5% | - | 72 IAC |
| VII | E major | 75-80 | 7% | - | 75 IAC, 77 IAC i |
| i | F♯ minor | 81-86 | 7% | - | 84 PAC |
| I | F♯ major | 87-88 | 2% | - | 87 IAC i (final) |

Far point: III (3 fifths). This fugue alone reaches the SHARP side, G♯ minor, with two exact entries (b41 on G♯,
b44 on D♯). After bar 53 no subject entry is found in an outer line, so the last 35 bars (40%) carry the
journey in episodes alone, IV-VII-i, cadence after cadence. Return: b81 (91%), out of an episode from VII.

### 910/3, bars 1-56 (3/4), F♯ minor

| station | key | bars | share | entries | cadences |
|---|---|---|---|---|---|
| i | F♯ minor | 1-7 | 12% | 1tb: 1 T, 2t: 5 D, 4b: 1 T | - |
| v | C♯ minor | 8-11 | 7% | - | - |
| i | F♯ minor | 12-27 | 29% | 13t: 1 T, 16b: 5 D, 20t: 5 D, 21b: 1 T | - |
| v | C♯ minor | 28-33 | 11% | - | 33 PAC |
| III | A major | 34-37 | 7% | 34b: ♭3 T | - |
| VII | E major | 38-42 | 9% | 42b: 4 D | - |
| iv | B minor | 43-48 | 11% | - | 47 PAC |
| i | F♯ minor | 49-56 | 14% | 52b: 1 T, 53t: 1 T | - |

An exposition (bars 1-4) and a counter-exposition (13-21), both on 1 and 5, then **III → VII → iv → i**, a
descending chain of fifths. Return: b49 (86%), out of a sequence (10 strikes x3 from b48).

### 911/2, bars 1-143, C minor

| station | key | bars | share | entries | cadences |
|---|---|---|---|---|---|
| i | C minor | 1-4 | 3% | 1tb: 1x2 T | - |
| v | G minor | 5-11 | 5% | 6t: 5x2 T | - |
| i | C minor | 12-20 | 6% | 14b: 1x2 T | - |
| III | E♭ major | 21-28 | 6% | - | 24 PAC, 28 PAC |
| VII | B♭ major | 29-30 | 1% | - | - |
| v | G minor | 31-38 | 6% | 32t: 5 T, 33t: 5 T, 37b: 1 x, 38t: 1 T~ | 37 PAC |
| i | C minor | 39-50 | 8% | 43b: 1x2 T | 48 PAC |
| v | G minor | 51-54 | 3% | 53b: 1 T, 54b: 1 T~ | 51 IAC |
| i | C minor | 55-58 | 3% | - | - |
| v | G minor | 59-65 | 5% | 59t: 5 T, 60t: 5 T, 65b: 1 T~ | - |
| i | C minor | 66-69 | 3% | 66b: 1 T | - |
| v | G minor | 70-78 | 6% | - | 72 PAC, 76 IAC, 77 PAC |
| III | E♭ major | 79-80 | 1% | - | 80 PAC |
| i | C minor | 81-98 | 13% | 83b, 84t, 90b, 91b: 1 T | 83 PAC, 87 IAC, 90 PAC |
| III | E♭ major | 99-108 | 7% | 101t: ♭3 T, 102t: ♭3 T | - |
| VII | B♭ major | 109-117 | 6% | 109t: ♭7 T, 110b: ♭7 T | 110 PAC, 113 PAC |
| iv | F minor | 118-126 | 6% | 120t: 4 T, 121t: 4 T | - |
| i | C minor | 127-143 | 12% | 131t: 1 T | 130 PAC, 135 HC, 141 Phrygian + PAC, 143 IAC (final) |

The same chain twice, **III → VII**: first through episodes (bars 21-30, two PACs in E♭, no entry), then with the
subject stated in each key (101 E♭, 109 B♭, 120 F) and on to iv → i. Between the two, bars 31-78 visit v
four times, the subject always at 1 or 5. Return: b127 (88%) from iv, out of an episode; the next tonic entry is at
b131 and the first home PAC at b130.

### 913/2, bars 1-88, D minor

| station | key | bars | share | entries | cadences |
|---|---|---|---|---|---|
| i | D minor | 1-4 | 5% | 1tb: 1x2 T, 3b: 5 D, 4t: 1 T | - |
| v | A minor | 5-12 | 9% | 5b, 6t, 9t, 10b, 12b: 5 T; 8b, 11t: 2 D | - |
| i | D minor | 13-25 | 15% | 13b: ♭3 x, 14b, 16t, 19b, 23t: 1 T; 21t: 5 D | - |
| III | F major | 26-29 | 5% | 26t: ♭3x2 T, 29b: ♭3 T | - |
| i | D minor | 30-36 | 8% | 30b: 5 D, 32t: 1 T, 34b: 1 T | - |
| iv | G minor | 37-52 | 18% | 45b, 47b, 50t: 4 T; 46t, 52b: 1 D; 49b: ♭7 x | - |
| i | D minor | 53-85 | 38% | 56b, 57t (x2), 73b, 74t, 77b: 1 T | 80 HC |
| I | D major | 86-88 | 3% | - | 86 IAC, 88 PAC i (final) |

The densest subject (32 entries in 88 bars). The plan is the simplest: i-v-i, III, i, iv, then i for the last 41%.
The subject is the modulating agent here: every key change but one (b37) has a subject entry in the new key at it,
and no cadence at all is stated before b80. Return: b53 (59%), with a subject entry at b52.

### 913/4, bars 1-151 (3/4), D minor

| station | key | bars | share | entries | cadences |
|---|---|---|---|---|---|
| i | D minor | 1-6 | 4% | 1t: 1 T, 3b: 1 T | - |
| III | F major | 7-8 | 1% | - | - |
| i | D minor | 9-14 | 4% | 12t: 1 T | - |
| v | A minor | 15-17 | 2% | 15b: 5 T | - |
| i | D minor | 18-29 | 8% | - | - |
| v | A minor | 30-45 | 11% | - | - |
| i | D minor | 46-58 | 9% | 54b: 1 T | - |
| v | A minor | 59-63 | 3% | - | - |
| i | D minor | 64-73 | 7% | 70b: 4 T, 72t: 4 T | - |
| iv | G minor | 74-83 | 7% | - | 80 PAC |
| i | D minor | 84-95 | 8% | 84b, 86t, 88b: 1 T | - |
| iv | G minor | 96-111 | 11% | - | - |
| VI | B♭ major | 112-119 | 5% | 114t: ♭6 T | - |
| i | D minor | 120-148 | 19% | 137b: 1 T | 133 PAC |
| I | D major | 149-151 | 2% | - | 151 IAC i (final) |

A double fugue. Subject and countersubject enter together, so the opening pair is 1 and 1, and the answer comes at
b15. The relative major is only a two-bar area at b7-8 with no entry. The real excursion is to the flat side,
iv → i → iv → VI → i, and four of those five moves (b84, b96, b112, b120) come out of an episode. Return: b120 (79%) from VI, out of an
episode; the next tonic entry is at b137. Only 12 entries are found in 151 bars, with none in bars 18-53: this
fugue's entries sit mostly in an inner voice (S5).

### 914/4, bars 1-65, E minor

| station | key | bars | share | entries | cadences |
|---|---|---|---|---|---|
| i | E minor | 1-2 | 3% | 1tb: 1 T | - |
| v | B minor | 3-7 | 8% | 5t: 5 T | - |
| i | E minor | 8-15 | 12% | 10b: 1 T, 15b: 4 x (agreement 0.27: a false hit) | - |
| v | B minor | 16-22 | 11% | 17b: 5 T | - |
| i | E minor | 23-29 | 11% | 26b: 1 T | - |
| I | E major | 30-31 | 3% | 31b: 5 D | - |
| v | B minor | 32-36 | 8% | - | - |
| i | E minor | 37-38 | 3% | - | - |
| v | B minor | 39-46 | 12% | 41t: 5 T | - |
| III | G major | 47-51 | 8% | - | 49 PAC |
| i | E minor | 52-64 | 20% | 53b, 55b, 63b: 1 T | 55 PAC |
| V | B major | 65 | 2% | - | - |

The plainest journey: i ↔ v four times (the subject only ever at 1 or 5), one excursion to III through an episode
sequence with a PAC (b47-51), then i. It ends on V, straight into the CLOSE (b66). Dominant: 40% of the bars, the
most of any fugue. Return: b52 (78%) from III, with a subject entry at b53.

### 915/2, bars 1-50, B♭ major (III of the work's G minor)

| station | key | bars | share | entries | cadences |
|---|---|---|---|---|---|
| (I, misread vi) | (G minor, anchored) | 1-5 | 10% | 1b: 1, 3t: 1 (x against the misread area) | - |
| V | F major | 6-21 | 32% | 6b, 8t, 15t: 5 T; 12b: 1x2 x; 20b: 1x2 T~ | 18 PAC, 20 PAC |
| I | B♭ major | 22-28 | 14% | 22t: 1 T, 28b: 6 T~ | 26 PAC, 28 PAC |
| vi | G minor | 29-31 | 6% | 30t: 6 T | - |
| iii | D minor | 32-39 | 16% | 36b: 3 T, 38t: 2 x, 39b: 5 x | 36 PAC, 38 PAC |
| vi | G minor | 40-42 | 6% | 40t: 5 x | - |
| I | B♭ major | 43-49 | 14% | 43b: 1 T, 45t: 1 T, 46t: ♭7 x | - |
| iii | D minor | 50 | 2% | - | - |

A double fugue in the relative major of the work. It runs I-V-I, vi, iii, vi, I, and then iii, which is G minor's
dominant, for the bar before the G-minor Adagio. 7 of its 17 entries read x. Two are the anchored misreading at bars
1-5. The others (12, 38-40, 46) are entries a fifth away from the 5-bar area, in a fugue that moves every few bars.
Return: b43 (84%) with subject entries at b43 and b45.

### 915/3, bars 1-111 (12/16), G minor

| station | key | bars | share | entries | cadences |
|---|---|---|---|---|---|
| i | G minor | 1-4 | 4% | 1tb: 1 T | - |
| I | G major | 5-6 | 2% | 5t: 5 D | - |
| v | D minor | 7-9 | 3% | 9b: 1 T~ | - |
| i | G minor | 10-12 | 3% | - | - |
| I | G major | 13-18 | 5% | 13t: 5 D | - |
| i | G minor | 19-22 | 4% | - | - |
| v | D minor | 23-24 | 2% | - | - |
| i | G minor | 25-30 | 5% | 26t: ♭7 x (agreement 0.29: a false hit) | - |
| v | D minor | 31-37 | 6% | 36b: 1 T | - |
| I | G major | 38-40 | 3% | - | - |
| v | D minor | 41-51 | 10% | 51t: 1 T~ | - |
| i | G minor | 52-55 | 4% | - | - |
| iv | C minor | 56-68 | 12% | 63b: 4 T | 56 PAC |
| VI | E♭ major | 69-80 | 11% | 79t: 2 x (agreement 0.36) | 69 PAC |
| vii | F minor | 81-88 | 7% | 82b: ♭7 T | 86 PAC |
| iv | C minor | 89-94 | 5% | - | 93 PAC |
| i | G minor | 95-101 | 6% | 97b: 1 T | 98 PAC |
| v | D minor | 102-106 | 5% | - | - |
| i | G minor | 107-111 | 5% | - | 111 PAC |

The first half (to b55) stays on the tonic-dominant axis. Its "I" areas at b5-6 and b13-18 are the answer's
entries read as G major (S5). The second half is the one excursion that is confirmed by a cadence at every key: iv
(PAC 56), VI (PAC 69), vii (PAC 86), iv (PAC 93), i (PAC 98). The relative major (B♭) is never a station, the one
fugue of nine that skips it. The tonic is back at b95 (86%), with an entry at b97 and a PAC at b98; a 5-bar
dominant area (b102-106) then precedes the final tonic at b107 (95%, the return as the tool reads it).

### 916/3, bars 1-98 (3/4), G major

| station | key | bars | share | entries | cadences |
|---|---|---|---|---|---|
| I | G major | 1-3 | 3% | 1tb: 1 T | - |
| V | D major | 4-6 | 3% | 4b: 5 T | - |
| I | G major | 7-12 | 6% | 8b: 1 T, 12t: 1 T | - |
| V | D major | 13-19 | 7% | - | 17 IAC |
| I | G major | 20-23 | 4% | 20t: 1 T | - |
| V | D major | 24-26 | 3% | - | - |
| I | G major | 27-33 | 7% | 28b: 1 T, 33b: 1 T | - |
| vi | E minor | 34-37 | 4% | 34t: 6 T | - |
| iii | B minor | 38-40 | 3% | 38b: 3 T | - |
| vi | E minor | 41-44 | 4% | 43t: 1 x | - |
| V | D major | 45-57 | 13% | 46b: 2 D, 47b: 5 T, 55b: 2 D | - |
| I | G major | 58-60 | 3% | - | - |
| ii | A minor | 61-68 | 8% | 62b: 2 T, 63t: 2 T | - |
| IV | C major | 69-73 | 5% | 70b: 4 T | - |
| I | G major | 74-81 | 8% | 74t, 75b, 78b: 1 T; 80t: 2 D | - |
| V | D major | 82-83 | 2% | - | - |
| I | G major | 84-98 | 15% | 84t: 1 T, 95t: 1 T | 98 IAC (final) |

The major-key mirror of the minor plan. The tonic-dominant axis to b33 carries six entries at 1 and one at 5, which
reads as an exposition with redundant entries. Then vi → iii → vi (the relative and ITS dominant, each with an
entry), V, and the subdominant side ii → IV, each with an entry. The fugue moves its key by entry here: 11 of its
16 key changes have the subject in the new key at them, and it states only two cadences in 98 bars. Return: b84
(85%) from V, with a tonic entry at b84.

## 3. Rules (n/n over the nine fugues)

**The journey**

1. **It opens and closes on the home tonic.** It opens there 9/9. It closes there in the 7 fugues that end a work
   or run into a CLOSE in the same key. The two others end on the key of the next section's dominant: 914/4 on V
   into its CLOSE, and 915/2 on iii (G minor's dominant) into the G-minor Adagio.
2. **The dominant is visited 9/9, the relative key 8/9 (all but 915/3), the subdominant (iv/IV) 7/9 (all but 914/4
   and 915/2).** Off the home tonic, the keys visited as stations, counted per fugue, are v 7, iv 6, III 6, VII 3,
   V 3, IV 2, ii 2, VI 2, iii 2, vi 2 and vii 1.
3. **Never farther than four fifths: 9/9.** The far point is III in minor (3 fifths) in 5/9. Four fifths is reached
   by VI (913/4, 915/3) or by the major key's iii (915/2, 916/3). The sharp side beyond the dominant (ii, v of v) is
   rare: 910/2's G♯ minor and 916/3's A minor.
4. **Most of the time is home.** Bars on the home tonic run 28-68% (median 52%), on the dominant 9-40% (median 24%),
   elsewhere 8-40% (median 27%).
5. **The order is fixed: tonic-dominant, then the relative, then the flat side, then home.** The relative key is
   the first station off the tonic-dominant axis in 8/9 (915/3 goes straight to iv). Where both are visited, the
   first flat-side station (iv, IV, VI, VII) comes after the first relative station in 6/6: 910/2 (III b16, iv
   b31), 910/3, 911, 913/2, 913/4 (whose relative is a two-bar III at b7) and 916/3 (vi b34, IV b69). The descending
   chain **III → VII → iv → i** is literal in 910/3 (b34-49) and in 911 (b99-127).
6. **The station before the final return** is on the flat side in 5/9 (VII 910/2, iv 910/3, 911 and 913/2, VI
   913/4), the relative in 2/9 (914/4, 915/2) and the dominant in 2/9 (915/3, 916/3).

**The entries**

7. **The exposition is tonic and dominant: 9/9.** Before the first station off the axis, the outer lines find
   entries only at 1 and 5: 910/2 [1 5 5 1], 910/3 [1 5 1, then 1 5 5 1], 911 [1 5 1], 913/2 [1 5 1 5 5],
   913/4 [1 1, answer at b15], 914/4 [1 5 1], 915/2 [1 1 5 5 ...], 915/3 [1 5 1 5], 916/3 [1 5 1 1 1 1 1]. In the
   two double fugues with locked pairs (913/4, 915/2) the first two entries are both at 1.
8. **A middle entry is a SUBJECT in the key it stands in, not an answer.** Of 153 entries, 113 (74%) are T against
   the area at their first bar and 7 more (5%) against the next area; 19 (12%) are D; 14 (9%) are x. Off the axis
   (42 entries at a degree other than 1 or 5), the subject is transposed so that its own tonic is the new key's.
   Caution: the area is a 5-bar window that contains the entry, so part of this agreement is the detector hearing
   the subject (S5).
9. **The first off-axis entry is in the relative key in 6/9** (910/2 b18, 910/3 b34, 911 b101, 913/2 b13, 915/2
   b28, 916/3 b34). 913/2's E entries at b8 and b11 come earlier, but they are answers inside its A-minor area.
   The first off-axis entry is on iv in 913/4 (b70) and 915/3 (b63), and 914/4 has none.
10. **Entries in a new key come in pairs or chains.** 911's middle entries are paired 1+1 in each key (101/102 E♭,
    109/110 B♭, 120/121 F). 913/2 states three entries in iv (45-50). 916/3 states one entry in each of vi, iii, ii
    and IV.
11. **The last entry is in the tonic: 9/9.** The last reliable entry of 915/2 is at b45; its b46 hit has an
    agreement of 0.45.

**How the key changes** (106 key changes, mode flips excluded)

12. **By the subject, not by a cadence.** 58/106 key changes have a subject entry in the new key within two bars;
    11/106 have a cadence in the new key there. 45/106 come out of an episode (no entry in the 3 bars before), and
    29 of those 45 have a three-statement sequence in the 4 bars before. 18/106 have none of these. Entry-driven
    fugues (the subject in the new key at most key changes) are 6/9: 910/2 8/15, 911 11/17, 913/2 5/6, 914/4
    6/10, 915/2 4/7, 916/3 11/16. Episode-driven are 2/9: 913/4 8/13 and 910/3 4/7. 915/3 is mixed (6 entries and
    6 episodes of 15).
13. **Cadences confirm a key after it is reached; they rarely make the move.** Where cadences are dense (911: 19,
    910/2: 14) they fall inside stations, usually a PAC 2-4 bars after the arrival (911: E♭ PAC 24 after the
    arrival at 21, B♭ PAC 110 at 109). 915/3's flat-side excursion is the one journey confirmed by a cadence at
    every station.
14. **The return is late and unannounced.** It comes at 59-95% (median 85%; 8/9 at 78% or later, the exception
    913/2 at 59%, which then holds the tonic for 33 bars with six entries). No home cadence stands within two bars
    of it: 9/9. The bottom line spends at most 22% of the two bars before on the home dominant, so there is no
    dominant pedal: 9/9. It comes out of an episode in 5/9 (910/2, 910/3, 911, 913/4, 915/3) and with a tonic entry
    in 4/9 (913/2 b52, 914/4 b53, 915/2 b43, 916/3 b84). The home PAC follows later: 911 b130, 913/4 b133, 910/2
    b84, 914/4 b55, 915/3 b98.

## 4. The other sections, for contrast

### 4.1 Free openings, imitative builds, closes, Adagios, concerto

| section | stations (held) | farthest | ends |
|---|---|---|---|
| 910/1 FREE 1-18 | i V i I | 1 | - |
| 911/1, 913/1, 914/1, 915/1 FREE | i | 0 | - |
| 913/1 IMIT 7-32 | i v i | 1 | IAC i |
| 914/1 IMIT 6-13 | i I | 0 | PAC i |
| 914/2 IMIT 1-28 | i v i iv i v i I | 1 | IAC i |
| 910/3 CLOSE 57-65 | i I | 0 | IAC i |
| 914/4 CLOSE 66-72 | V I | 1 | PAC i |
| 915/3 CLOSE 112-115 | i | 0 | IAC i |
| 910/1 ADAGIO 19-40 | V I VII I IV i | 2 | IAC i |
| 911/1 ADAGIO 5-33 | i v III v V | 3 | IAC i at b30, then a V area b31-33 |
| 913/3 ADAGIO 1-25 | i iv III VI iv I i | 4 | IAC i |
| 914/3 ADAGIO 1-29 | i iv I i VII i I | 2 | PAC i |
| 915/1 ADAGIO 4-16 | i IV i V | 1 | HC (into the B♭ fugue) |
| 915/2 ADAGIO 51-66 | v I iv i I | 1 | IAC i |
| 916/2 ADAGIO 1-24 | G major (b1-11) → E minor (b12-24) | 3 from G | PAC E minor b22 |
| 916/1 CONCERTO 1-56 | I V I vi iii I | 4 | PAC I |

### 4.2 What the contrast shows

15. **The free line, the imitative builds and the closes stay within one fifth of home: 11/11.** The free openings
    sit on the tonic in 4/5 (910/1's 18 bars visit V). The closes are tonic, or V → I.
16. **The Adagios travel farther in less time.** They reach 1-4 fifths in 13-29 bars. 913/3 goes i iv III VI iv I i
    in 25 bars, the same flat-side chain as the fugues' late excursions, compressed. They also hold the most short
    areas: 4/10, 6/12 and 5/12 of their areas last one bar in 910/1, 913/3 and 914/3.
17. **The Adagio before a fugue leads into it.** 911/1 ends on a V area (b31-33). 915/1 ends HC, on D, before a
    fugue in B♭. 916/2 moves from G to E minor and closes there before the G-major fugue. The others (910/1, 913/3,
    914/3) close on i.
18. **916's concerto has a ritornello's plan**, not a fugue's: few stations, each confirmed by a PAC (V b7, b15; I
    b18; vi b27; iii b29-39; I b53). The relative and its dominant (vi, iii) hold 39% of its bars. In the fugues the
    relative and its dominant hold 1-21% (913/4 1%, 911 21%), and 30% only in 915/2, which is itself in the
    relative major of its work.

### 4.3 912, stored incomplete (never pooled)

- **912/1** (67 bars, D major): I V I vi I V vi V I V iii vi I. It reaches 4 fifths at iii (F♯ minor) and has PACs
  at I 35, vi 51, I 58, 63.
- **912/2** (44 bars) is in **F♯ minor**, iii of the work's D. Its anchored first row calls bar 1 D major. Reading
  it in F♯ minor: i IV i I v III VII v i, with PACs at i 17, 19; III 27, 29; v 35; i 37.

## 5. Where the Tier-2 key areas are unreliable (reported, not repaired)

1. **The anchored opening row misnames a section that is not in its work's key.** `anchor_home` relabels a
   movement's first area to the catalogue key.
   - 915/2's bars 1-5 read "G minor, anchored, confidence 0.05". Over bars 1-50, F and B♭ weigh 28.8 and 22.8 whole
     notes and F♯ 1.5. The subject runs B♭ A G F G F E♭ D, and the answer enters on F (6.1.5) in an F-major area.
   - 912/2's bar 1 reads D major in an F♯-minor movement.
   - 916/2's anchored G major (b1-6) is borne out: the detector itself reads G major at b7-11.

   That anchored row is how S2.2 rule 5 ("every section in the tonic") came to stand for 915/2.
2. **A third of the fugues' areas last one bar:** 68 of 205. In 913/4, 17/35 do: b68-73 alternate IV I IV I iv I. In
   910/2, 13/33 do: b62-80 hold thirteen areas in 19 bars. Stations (S1) read past them, but every station boundary is
   still fuzzy by the window's two bars each side.
3. **Parallel-major areas inside minor fugues are mostly something else.**
   - 915/3's "G major" at b5-6 and b13-18 sits exactly on the answer's entries (5 D). The answer's raised
     leading-tone degrees read as a major tonic.
   - 910/2's F♯ major (b57-63, 69-70) lies among B-major areas, with HC/IAC "I" cadences: plausibly V of IV, not a
     key.
   - 911/2's G major (b65) is one bar.
4. **The area echoes the entry, and lags it.** The 5-bar window contains the subject it is asked to judge, so
   "entry = tonic of its area" (rule 8) is partly circular. The independent fact is the entry's own transposition.
   Where the two disagree, the window has not caught up: 911 b37 (C entry, area v to b38), 916/3 b43 (G entry,
   area vi to b44), 915/2 b12 and b38-40.
5. **Cadence and area cannot disagree in the interior, by construction.** `interpret_cadences` classifies an
   interior cadence in the LOCAL area's key, so their agreement (0 interior disagreements) is not evidence. The four
   disagreements are final cadences: 910/2 b87, 911 b143, 913/2 b88, 913/4 b151. These are classified in the home
   minor where the last area hears the Picardy major.
6. **Cadences are too sparse to judge the modulations in 5 of the 9 fugues:** 910/3 2, 913/2 3, 913/4 3, 914/4 2,
   916/3 2, in 56-151 bars. 913/2 states none before b80. Rule 12's "11/106 at a cadence" is a floor. Rules 13-14's
   cadence facts rest mostly on 911, 910/2 and 915/3.
7. **`tHarmony` never sounds the area's own tonic triad in 65 of the 205 fugue areas.** 55 of these 65 last two
   bars or less. The rest are mostly the openings, where one voice states the subject alone and the harmony layer
   names no triad: 910/3 b1-7, 911 b1-4, 913/2 b1-4, 915/2 b1-5, 915/3 b1-4.

**What this read cannot see.**
- **Inner voices.** Entries are found in the two outer lines only, so an inner-voice entry is invisible. The counts
  are floors. 913/4 (no entry in bars 18-53) and 910/2 (none after b53) lose most.
- **False hits.** 11 hits carry a transposition agreement of 0.5 or less, and some are false: 914/4 b15 (0.27),
  915/3 b26 (0.29) and b79 (0.36), 915/2 b20 (0.36) and b46 (0.45). They are kept in the counts and named here.
- **The key changes at expositions.** The i ↔ v changes of an exposition are counted as key changes, though they
  are the answer itself.
- **A real cadence-before-key reading** needs a cadence pass over the interior arrests the corpus does not state
  (toccata.md S2.3).
- **The hand cuts** of S2.2 are still unchecked against a score.
