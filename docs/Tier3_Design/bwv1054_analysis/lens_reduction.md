# BWV 1054/i (D major, 4/4, 174 bars) — Two-Voice Reduction Study

**Lens:** how this orchestral concerto movement projects onto strictly two-voice harpsichord
writing (two monophonic lines, RH + LH, max two simultaneous notes, no chords).

**Source:** `samples_full/bach/1256_Keyboard_Concerto_in_D_BWV1054_based_on_Vln_Concerto_BWV1042.note`
(8393 notes, 6 tracks, read in full). All bar numbers are 1-based and computed from `offset`
(bar = floor(offset)+1; beat = 4·frac+1); the file's per-track bar/beat columns were ignored.
OBSERVATION = pitch/rhythm facts read from the file; INTERPRETATION is marked as such.

The decisive fact of this piece for our lens: **Bach already solved keyboard reduction here.**
The harpsichord part is his own transcription of the orchestral texture, and it is measurably
almost strictly two-voice (§3). This report mines *his* solution.

---

## 1. Track-role table

| track | role | evidence (OBSERVATION) |
|---|---|---|
| 4597 | Violin 1 | n=1267, range G3–B5, median B4; carries the top line everywhere; rests exactly in the solo episodes (bars 13–14, 22, 41, 98, 106–115 partial, and the da-capo copies) |
| 4598 | Violin 2 | n=931, range G3–F♯5; consistently a 3rd–6th below 4597; same rest pattern |
| 4599 | Viola | n=968, range D3–B4; inner-voice filler; repeated-8th reciting tones in the B-section (e.g. bars 53–55 on B3–A3–G3, bars 110–113 on C♯4) |
| 4600 | Contrabass (string bass, sounding 8vb) | n=962, range C1–D3, median D2; slowest harmonic rhythm; rests wherever the harpsichord is alone AND in several piano bars (36–38, 84–86…) |
| 4601 | Harpsichord right hand | n=2713, range E3–D6, median C5; **never rests a full bar anywhere in 174 bars**; densest track (mean note 16th) |
| 4602 | Harpsichord left hand | n=1552, range C2–G4, median D3; never rests; tracks 4600 an octave higher in tutti, becomes the sole bass in solos |

INTERPRETATION: 4601/4602 are the solo keyboard; the strings alternate between doubling it
(tutti) and punctuating it (solo accompaniment). The harpsichord is the one continuous thread —
the movement is *already* a two-voice piece with an optional orchestral halo.

## 2. Movement map (form program)

Da-capo concerto form: **A (1–52) — B (53–122) — A′ (123–174, literal repeat of 1–52)**.
Verified: offsets 122–173.8 replay offsets 0–51.8 note-for-note (spot-checked bars 123/1,
126/4, 133/11, 135–136/13–14, 137/15, 140–142/18–20, 147/25, 157–160/35–38, 165/43, 170–174/48–52).

**A section (D major), ritornello R and solo S interlock:**
- **R-head, bars 1–3**: three quarter-note hammer chords on D (beats 1,2,3) + 16th pickup pair
  F♯4–G4 → bar 2 turn-figure bar (A4 axis: A–F♯–G–A … D5) over walking bass D–E–F♯–E → bar 3
  ascent (G–A–B figure, then scale E4→G5) over bass B1–C♯2–D2–A1.
- **Bars 4–8 (Fortspinnung)**: repeated-note 16ths on degree 5 (A5) over a stepwise-climbing bass
  F♯1→F♯2; half-bar harmonic sequence B major (D♯) → Em → A → D → G → Em/G → A7; cadence approach
  bar 8 (bass D–E–C♯–A).
- **Bars 9–11**: second phrase, ornamented descent F♯5–E5–D5 over walking bass D–F♯–G–A–B; bar 11
  a descending D-major scale D5→D4 links into
- **Bar 12**: cadence bar, texture thins (V1+V2+harpsichord only — no viola, no bass): an "echo" bar.
- **S1, bars 13–14**: harpsichord ALONE (strings tacet). Two real voices only.
- **R again, bars 15–17b2**: hammer chords + turn figure (= bars 1–2) in D.
- **S2, bars 17b3–23**: solo 16th figuration in A major over string chord-punches, then (22–23)
  nearly alone; E7 → A.
- **R in the dominant, bars 24b3–31**: the bar-4 class restated on E5 in A major; circle
  F♯7 → B → E7 → A; cadence in A bars 29–31.
- **S3, bars 31–34**: solo scale-sweeps; C♮ never appears yet — the pivot back is by half-cadence:
  bar 34b3 A chord + descending run → bar 35 D.
- **R subdominant-tilted, bars 35–39**: D hammer chords but with C♮ in the figure (bars 35–37,
  e.g. C4 at 34.625, C5 at 35.25) = D7 leaning to G; turn-figure bars 38–39.
- **S4, bars 39–42**: figuration over sustained string pad (bar 39b3: strings hold whole-bar
  D4/A3/F♯3 while RH runs), rising drive with off-beat string interjections.
- **R closing, bars 43–52**: bars 4–12 material returns in D, heightened: bar 48b3 RH rockets
  D5–F♯–G–A–D–B5–D–C♯6–D6 (top D6 at bar 49); bars 50–52 final cadence group (see P8);
  D arrival bar 52b3.

**B section (relative minor Bm and flat-side keys), bars 53–122:**
- **E1, 53–56**: solo episode in Bm; strings: V1/V2 long unison notes, viola repeats 8ths;
  bass descends by step B–A–G–F♯ (one bar each) to a half cadence.
- **E2, 57–63**: V1 sustains a cantus (F♯5, G♯5, F♯5, E5…); RH rocks 16ths; chained dominants
  Bm → C♯7 (E♯ spelled F) → F♯m → B7 → E → C♯7 → …
- **E3, 64–69**: circle of fifths B7→Em→A→D→G→C♯ø→F♯; bars 68–69 dominant pedal on F♯ (CB F♯2/F♯1
  reiterated) preparing Bm.
- **R-minor, 70–73**: TUTTI hammer-strokes on Bm (three quarters, bar 70) + turn-figure bar 71,
  then the same hammer statement on A (bar 73) — the ritornello head now *travels*.
- **74–77**: tutti extension: unison C♮ (bar 75, strings C4 under D bass = D7) → G hammer chords
  (bar 76) + G turn-figure (77).
- **E4, 78–88**: modulating cells: repeated D5 over rising bass B2→B3 scale (bar 79); E7♭9 → Am
  (bar 80, repeated C5 over rising bass); G7 with F♮ (84–86); E/G♯ → Am (86–88).
- **E5, 89–92**: B7 (D♯ bass) → Em → C → Am: darkest flat-side dip.
- **E6, 93–101**: chromatic bass ascents (G1→G♯1, offsets 92–92.2); sweep figures over striding
  bass Em→A→D; cadences into A then D (99–101) — sharpwards retransition.
- **Tutti drive, 101–105**: V1+RH in unison, descending 16th sequence (F♯–G–A / E–F♯–G / D–E–F♯)
  over bass D–C♯–B–A; arrival bar 105b3 on a whole-bar sustained A chord (all strings dur=1.0).
- **Link, 105b3–109**: harpsichord alone, A → C♯7/E♯ (bass F2 = E♯2, bar 107) → F♯m (108).
- **Climax pedal, 110–113**: dominant pedal on C♯: CB/LH reiterate C♯ plus arpeggio, viola recites
  C♯4 in 8ths for four bars, V2 holds one long note per bar (G♯4, A4, E♯4, F♯4), RH bariolage
  (see P7). Bar 114: whole-bar diminished arrival (C♯7♭9 over E♯: F1 held 1.0); bar 115 written-out
  descent through the dim7; bar 116 F♯m.
- **Retransition, 117–122**: tonic pedal B1 (bars 118–120) under exchanged D–C♯–D / B–A–B cells;
  half-close on C♯ major (bar 120b3, E♯5 on top, C♯1 in the bass); two-bar written-out cadenza
  flourish for harpsichord alone (121–122: LH chromatic ascent C♯3→B3, RH chromatic descent
  C♯6→F♯4), settling on a quarter-note F♯-minor triad (122b3) —
- **Da capo, bar 123**: D major hammer chords re-enter directly after the F♯m sonority
  (mediant juxtaposition, two common tones F♯/A). A′ = bars 1–52 verbatim; final D, bar 174b3.

## 3. The load-bearing quantitative fact

OBSERVATION (counted over the whole file):

| hand | onsets | single notes | dyads | 3-note chords |
|---|---|---|---|---|
| RH (4601) | 2570 | 2447 (95.2%) | 103 | 20 |
| LH (4602) | 1552 | 1552 (**100%**) | 0 | 0 |

The RH chords cluster **only** at the hammer-stroke tutti bars (1–2, 15–16, 20–21, 35, 38, 70,
and their da-capo copies at 123–124, 137–138, 142–143, 157, 160, plus the single pre-da-capo
F♯m triad at 122b3). Everywhere else Bach's own transcription **is** a two-voice piece.

INTERPRETATION: the two-voice constraint costs almost nothing for 95% of the movement; the entire
reduction problem concentrates in one texture state — the chordal hammer-stroke — and Bach's own
RH there shows what he considered non-negotiable (top voice + attack rhythm; the inner notes are
grabbed only because his hand could).

---

## 4. Eight passages: skeleton, loss, ranking

Loss ranking: **identity-critical** (skeleton must keep it) / **evocable** (recoverable by a
2-voice device) / **droppable** (pure orchestral upholstery).

### P1 — Opening tutti, bars 1–3 (hammer-strokes + turn + ascent)

OBSERVATION (bar 1): five-octave D chord stack on beats 1, 2, 3 — V1 D4→F♯4→A4, V2 A3→D4→F♯4,
Va F♯3→A3→D4, CB D2/D1 alternating, RH plays the 3-note stack D4+A3+F♯3 then F♯4+D4+A3 then
A4+F♯4+D4, LH D3–D2–D3; beat 4.5 pickup 16ths F♯4–G4 (V1+RH). Bar 2: A4-axis turn figure
(A–F♯–G–A, leaping to D5) in V1 doubled by RH (with one inner note); LH/CB walk D–E–F♯–E–D in
even 8ths. Bar 3: figure G4–A4–B4 then scale E4→G5 into A5; bass B–C♯–D–D1–A1.

Two-voice skeleton:
```
bar 1:  RH  D4  F♯4  A4 | (16ths) F♯4 G4      — chord tops, i.e. an ASCENDING D arpeggio
        LH  D2  D2   D2 |                       (Bach: D3–D2–D3 octave alternation)
bar 2:  RH  A4 (F♯G A) A (F♯G A) D5 A (G) F♯ E–D
        LH  D3 E3 F♯3 E3 D3 E3 F♯3 E3 D3 C♯3
bar 3:  RH  G4 A B G | F♯ G A F♯ | E … scale up to G5
        LH  B2 C♯3 D3 D2 A2
```
Lost: the vertical mass (5 octaves, 6–8 simultaneous notes) — **evocable**: the attack rhythm +
outer-voice spread (D2 under A4) + the fact that the three chord tops themselves spell the rising
D triad carry the gesture. Inner voices V2/Va — **droppable** (they only double chord tones).
The octave-doubled bass D2/D1 — **evocable** by LH octave alternation (Bach's own device).
Identity-critical: the 3-attacks-then-pickup rhythm, the rising-triad top line, the low bass register.

### P2 — Repeated-note Fortspinnung, bar 4 (and class-mates 25, 79, 80)

OBSERVATION: V1 hammers A5 in 16ths (nine of them); V2/Va hammer C♯5/F♯4 likewise; CB climbs
F♯1–G1–A1–B1–C♯2–D2–E2–F♯2 in even steps; **RH plays A5–A4–A5–A4… (octave alternation)**;
LH doubles the CB climb an octave up (F♯2→F♯3). At beat 3 the harmony snaps to B major
(D♯4 in Va) and RH arpeggiates down A5–F♯5–D♯5–B4 with LH mirroring B2–D♯3–F♯3–B3.

Two-voice skeleton = **exactly Bach's RH+LH**; nothing else is needed:
```
RH: A5 A4 A5 A4 A5 A4 A5 A4 | A5 F♯5 D♯5 B4 | B4 D♯5 F♯5 A5
LH: F♯2 G2 A2 B2 C♯3 D3 E3 F♯3 | B2 D♯3 F♯3 B3 | B3 F♯3 D♯3 B2
```
Lost: the sustained inner chord (C♯5/F♯4) — **droppable**: the ear reconstructs the harmony from
the bass walk + the reiterated degree-5. This class is *the* tutti-continuation texture and it is
already two-voice in Bach's hands. **Class**: reciting-tone treble (one chord tone hammered,
octave-alternated) over a conjunct climbing bass filling an octave, harmony changing at the
half-bar; length 1–2 bars; sits mid-phrase in a ritornello.

### P3 — First solo episode, bars 13–14 (harpsichord alone)

OBSERVATION: strings fully tacet. RH: B4–C♯5–D5–B4–A4(–B4–A4)… then sequence
G5–F♯–E–G–F♯–E–D–F♯ –E… descending; LH sparse: G3 … F♯3–E3–D3 | G3 … F♯3–E3–C♯3–D3–D2–A2.
Harmony: G–D/F♯–Em–D → G–A7–D (one chord per half/quarter bar).

Two-voice skeleton = the passage itself, verbatim class. Lost: **nothing**. This is the proof
that the "solo" state of the genre is natively 2-voice: an 8-to-16-note melodic cell rising by
step (up a 4th: B→D→ back), then spun down a falling-3rds sequence, over a bass that states one
functional root per harmony, placed off the melody's attacks. **Identity-critical**: the
*entrance out of silence* — one bar of cadence-echo (bar 12, reduced texture) precedes it.

### P4 — Solo figuration over accompaniment, bars 18–19 (class covers 17b3–23, 140–142)

OBSERVATION: RH continuous 16ths in A major: G4♮?→ no — G♯ region: (bar 18) G4[♯ in key]–A4–C♯5–E5–G5–F♯5–E5–D5 |
C♯5–D5–E5–C♯5 | A4–C♯5–B4–A4 — arpeggio-ascent + turning descent, twice per bar. Strings play
**quarter-note arpeggiated chord punches** (V2 A3–C♯4–E4, V1 C♯4–E4–A4, Va E4…A3–C♯4, staggered).
CB tacet. LH: A3 A2 A3 | A3 A2 A3 … a one-pitch pedal in octave registers, sounding on the
string attack points.

Two-voice skeleton = RH verbatim + LH as is. Lost: the strings' staggered chord-punch halo —
**evocable**: its function (marking the harmonic pulse *piano*) is already performed by the LH
octave-pedal; at most, move the LH note to every string attack. **Droppable**: the individual
inner pitches of the punches. **Class**: mono-harmonic figuration bar (one chord, RH arpeggio-
up-then-neighbor-down filling the bar in 16ths) over an octave-rocking pedal bass; repeatable
2–4 bars, then bass starts moving by step and the figure sequences.

### P5 — Minor episode, bars 53–55 (B-section opening)

OBSERVATION: bass B1 | A1 | G1 (one whole-bar step each, CB) with viola reciting the same pitch
class in even 8ths (B3×8, A3×8, G3×8) and V1/V2 stating a rising triad in long notes each bar
(B3–D4–F♯4 | A3–C♯4–F♯4 | G3–B3–E4). RH: turn-and-leap 16th cell per bar: F♯5 B4–A♯4–B4 F♯4 …
C♯5–D5 | C♯5 F♯5–E♯5–F♯5 C♯5 … G♯5 | B4–A♯4–B4–E5 F♯5 D♯5–E5 … (E♯ appears as F5, A♯ as 58).
LH: broken-chord 8ths under it (B2–D3–F♯3–E3–D3–C♯3–D3–B2 | A2–F♯3–C♯4… | G2–D3–G3–F♯3–E3…).

Two-voice skeleton: RH verbatim; LH = fuse CB's bar-long root with its own broken-chord walk —
keep the root on beat 1 low (B2), let the line arpeggiate above it inside the bar.
Lost: the viola's reciting 8ths (**evocable**: the LH broken chord already ticks the pulse; or
give RH figure an internal reciting tone) and the strings' rising long-note triad (**evocable**:
it is the chord the LH arpeggiates; partially **droppable**). Identity-critical: the whole-bar
lament descent B–A–G–F♯ in the bass and the minor turn-cell with its raised-7th (A♯) bite.

### P6 — Tutti return in the relative minor, bars 70–73

OBSERVATION: bar 70 = the bar-1 class on Bm: three quarter chords (B4/F♯4/D4 over B2, B1), RH
grabs all three notes at once, LH B3–B2–B3; bar 71 = bar-2 turn class on B (F♯5 axis, D5–E5–F♯5,
leap to B5) over LH walk B–C♯–D–C♯; bar 72: E harmony (G♯5 in RH); bar 73 = hammer chords again
one step down the circle, on A (A4/E4/C♯4 over A2/A1). So: OBS — the ritornello head is restated
on Bm then A within four bars.

Two-voice skeleton (same recipe as P1, minor):
```
b70: RH B4 D5 F♯5 (+pickup D5–E5) | LH B2 B1 B2   ← chord tops again ascend the triad
b71: RH F♯5 (D5–E5–F♯5) B5 F♯5 … C♯5–B4 | LH B3 C♯4 D4 C♯4 B3 … E3
b73: RH A4 C♯5 E5 … | LH A2 A1 A2
```
Lost: as P1 (mass) — **evocable**. Identity-critical: hammer rhythm ON A NEW DEGREE — the
listener's cue that the ritornello is travelling; the recipe must transpose intact.

### P7 — Dominant-pedal bariolage climax, bars 110–113

OBSERVATION: viola repeats C♯4 every 8th for 4 bars; CB and LH play identical lines an octave
apart: C♯ + rising arpeggio per bar (C♯–E♯–G♯ | C♯–F♯–A | C♯–E♯–G♯–B | C♯–F♯–A–C♯; E♯ spelled F).
V2 holds one whole/half note per bar: G♯4–B4, A4, E♯4, F♯4. V1 silent except one C♯5. RH
bariolage: two alternating streams — a fixed lower reciting tone and an upper tone that steps up
bar by bar: (b110) E♯5/G♯5 against B4; (b111) F♯5/A5 against A4; (b112) G♯5/B5 against C♯5;
(b113) A5/C♯6 against C♯5. Bar 114: whole-bar arrival, every string holds (D5/G♯4/B3 over F1=E♯1,
dur 1.0), RH cascades down the diminished 7th (B5–A5–B5–G♯5–F♯5–G♯5–E♯5…).

Two-voice skeleton: **RH + LH verbatim** (they already carry pedal, harmony and climax-line).
Lost: viola's C♯ reciting 8ths — **evocable**: the RH bariolage's lower alternating tone IS a
reciting tone; when it sits on C♯5 (bars 112–113) the pedal is literally inside the RH. V2's
held dissonance — **evocable**: it is always the top of the LH arpeggio (E♯/F♯/A). Nothing
identity-critical is lost. **Class**: dominant pedal, LH = root+arpeggio oscillating between
dominant-7♭9 and tonic-6-4 forms, RH = two-stream alternation (fixed tone vs. line climbing one
scale degree per bar), 3–5 bars, released onto a whole-bar diminished arrival then a written-out
falling flourish.

### P8 — Drive to the final cadence of A, bars 48b3–52

OBSERVATION: (a) bar 48b3: full D chord held by strings; RH rockets D5–F♯5–G5–A5–D5–B5–D5–C♯6–D5–D6
(the D5 re-struck between each higher note = pedal-point bariolage inside the run), LH climbs
D3–F♯3–G3–A3–B3…; bar 49: D6–C♯6–B5–A5… descent while strings punch A4/B4/C♯5-D5 doubled 16ths.
(b) bars 50b3–52: V1+V2 in unison hammer paired 16ths rising A4A4–B4B4–C♯5C♯5–D5 while CB does the
same on F♯1F♯1–G1G1–A1A1–B1: parallel 10ths, each note doubled; **LH renders the doubled-16th bass
as octave leaps F♯2–F♯3, G2–G3, A2–A3, B2–B3**; RH rests, then re-enters with a scale rocket
E4–F♯4–G4–A4–B4–C♯5–D5 (32nds) into the closing formula G5–F♯5–E5–D5 | F♯5–E5–D5–C♯5 | D5 over
bass B–G–A–D (bar 52).

Two-voice skeleton:
```
build:  RH A4 A4 B4 B4 C♯5 C♯5 D5 …            (melody = paired-16th ascent, degree 5→1)
        LH F♯2 F♯3 G2 G3 A2 A3 B2 B3            (bass = same contour a 10th below, octave-leaped)
close:  RH (32nd scale A→D5) G5 F♯ E D | F♯ E D C♯ | D5
        LH B2 … G2 … A2 … D2                    (degrees 6–4–5–1)
```
Lost: unison mass of both violins — **evocable** (the doubling is a *rhythm*, kept by the paired
16ths); string chord punches under the bar-49 descent — **droppable**. Identity-critical: parallel-
10th outer frame, the doubled-note (ta-da) rhythm, the pre-cadence RH silence then rocket.

---

## 5. Tutti evocation with two voices — recipes (classes)

The hammer-stroke problem: 6–8 notes per attack, ours allow 2. Mining P1/P6 and Bach's own RH:

1. **Outer-voice dyads on the attack rhythm.** At each hammer attack sound exactly bass (LH, low
   octave, degree 1) + top chord tone (RH). Make the RH tops themselves *ascend the triad* across
   the three attacks (D4→F♯4→A4 class) — Bach's chord tops do this; the arpeggio-across-attacks
   substitutes for vertical mass.
2. **Registral spread.** Keep ≥ 2 octaves between the hands at the attacks (A4 over D2). The gap
   *is* the "orchestra".
3. **Bass octave displacement.** Where the orchestra doubles the bass at the octave (D2+D1), the
   LH alternates registers attack-by-attack (D3–D2–D3, B3–B2–B3). Never repeat the same pitch at
   the same register twice in a hammer group.
4. **Repeated-chord mass → octave alternation.** Any reiterated-16th chordal surface becomes a
   single line alternating octaves: treble form A5–A4–A5–A4 (P2), bass form F♯2–F♯3–G2–G3 (P8b).
   This is Bach's own, systematic device — it reads as "orchestral tremolo" on two voices.
5. **Rhythmic unison.** In tutti both hands attack together on the metric grid (8ths/quarters);
   suspensions and off-beat bass are banned inside the hammer group. Homorhythm = tutti.
6. **Turn-figure bar** (bar-2 class): RH single line on a reciting axis (degree 5 of the local
   key: A over D; F♯5 over B) with lower-neighbor turn and one octave-register leap; LH walks
   degree 1–2–3–2 in even 8ths. This bar *always follows* the hammer bar; the pair (hammer + turn)
   is the ritornello signature and both members are natively 2-voice-able.
7. **Travelling restatement.** To say "tutti returns elsewhere", transpose the hammer+turn pair
   intact to the new degree (Bm bar 70, A bar 73, G bar 76). Keep the low bass octave and the
   attack rhythm; change nothing else.

## 6. Solo evocation — classes that transfer verbatim (already 2-voice)

- **Alone-cell (P3)**: 2-bar melodic sentence (step-rise cell, then falling-3rds spin-down) over
  sparse root-per-harmony bass. Zero loss.
- **Mono-harmonic figuration bar (P4)**: RH 16th arpeggio-up/neighbor-down; LH octave-rocking
  pedal on the local root, striking on the (virtual) accompaniment pulse. Zero loss.
- **Minor turn-cell episode (P5)**: RH turn+leap cell with raised 7th; LH = root low on beat 1
  then broken-chord 8ths; bass descends one step per bar (lament class B–A–G–F♯).
- **Sequence cell over circle of fifths (E3, bars 64–68)**: 1-bar RH cell restated on each chord
  of B7→Em→A→D→G→C♯ø→F♯; LH states roots + one passing tone. Zero loss.
- **Bariolage pedal climax (P7)**: two-stream RH alternation over LH pedal-arpeggio. Zero loss.
- **Cadenza flourish (bars 121–122)**: both hands in contrary chromatic motion, no accompaniment.
  Zero loss (Bach's one 3-note chord at 122b3 reduces to top+bass F♯4/F♯2).
- **Repeated-note over rising scale bass (bars 79–80)**: identical to P2 but at solo dynamic:
  reciting D5 (then C5) over a bass climbing a full octave B2→B3 — the *same class* serves tutti
  and solo; register and the octave-alternation switch decide which it reads as.

## 7. The seam problem — texture verbs and transition grammar

OBSERVATION of Bach's seams: R→S at 12→13: one *reduced* bar (no viola/CB, treble echo of the
cadence) then keyboard alone. S→R at 14→15: solo line runs its scale down to E4 and the hammer
chords cut in on the next downbeat — no transition at all, the *downbeat interruption* is the
seam. R→S at 17: the tutti's third bar halts on a half-bar chord (A at 16.5) and the figuration
takes off from inside it. B-section pedal→tutti at 69→70: pedal resolves directly into hammer bar.

INTERPRETATION — the minimal texture-verb set needed to fake a concerto on two voices
(each verb is a (RH-behaviour, LH-behaviour, grid) triple):

| verb | RH | LH | reads as |
|---|---|---|---|
| **HAMMER** | top chord tone per attack, tops arpeggiate up | root, octave-alternated, low | tutti chords |
| **TURN** | reciting-axis turn figure, one octave leap | conjunct walk in even 8ths, mid-low | tutti melody bar |
| **RECITE** | one chord tone hammered in 16ths, octave-alternating | conjunct climbing bass (or vice-versa: paired-16th bass under melody ascent) | tutti drive / cadence build |
| **SPIN** | continuous 16th figuration (arpeggio+neighbor cell, sequenced) | root-per-harmony, sparse, off the RH attacks | solo over continuo |
| **PAD-SPIN** | as SPIN | octave-rocking one-pitch pedal on the accompaniment pulse | solo over string pad |
| **DIALOGUE** | cell | answering cell in the other hand (LH takes the figure, RH holds/rests) | interjection / echo |
| **PEDAL-BARIOLAGE** | two-stream alternation (fixed tone vs climbing line) | pedal root + oscillating arpeggio | climax over pedal |
| **CADENZA** | free flourish, chromatic runs | contrary-motion line or silence | written-out cadenza |

Seam rules (decision grammar):
1. A seam is heard when **≥ 3 of {attack density, register spread, bass behaviour, homorhythm}
   flip at a downbeat**. Bach never fades; he cuts on beat 1.
2. Into a solo: precede with one *reduced* cadence-echo bar (drop the low octave, thin the grid)
   — the "orchestra leaves the stage" bar (bar 12 class); or cut directly after a half-bar chord.
3. Into a tutti: no preparation; the solo line must land on a scale degree adjacent to the coming
   hammer top (E4 → D-chord bar 15; C♯5 → D bar 43) so the interruption connects linearly.
4. Alternation budget from the piece: tutti blocks 2–4 bars, solo blocks 2–7 bars in section A;
   the B section stretches solo blocks and makes tutti statements 1–2 bars (travelling hammer).
5. The two hands **never both change behaviour except at a seam** — inside a block the verbs are
   frozen. This freeze is what makes the flip audible on only two voices.

## 8. Verification against Bach's own reduction

**Test 1 — bar 4 (P2).** My proposed 2-voice skeleton before looking at the harpsichord track
would be: "keep V1's repeated A5 + CB's climb F♯1→F♯2, drop V2/Va." Bach's actual RH/LH:
- RH: A5 A4 A5 A4 A5 A4 A5 A4 A5 — he does **not** keep the literal repeated A5: he octave-
  alternates it (keyboard tone-decay compensation + implied second voice).
- LH: F♯2 G2 A2 B2 C♯3 D3 E3 F♯3 — the CB line lifted one octave into hand range, contour intact.
- At the harmony snap (beat 3, B major) both hands abandon their patterns and arpeggiate the new
  chord in contrary motion (RH down A5→B4, LH up B2→B3).
Mined rules: (i) repeated note → octave alternation; (ii) string bass → same line, registered
into the hand, contour never simplified; (iii) at a harmonic hinge, both hands mark it by
switching to contrary-motion arpeggiation of the new chord.

**Test 2 — bars 50b3–52 final cadence (P8b).** My proposal: melody = the violins' paired-16th
ascent, bass = CB's paired-16th ascent a 10th below. Bach's actual hands:
- RH **rests** through the first ascent (50b3–51a) — he lets the strings own it, re-enters with
  the 32nd scale-rocket B4→D5 region and takes the closing formula G5–F♯5–E5–D5 / F♯5–E5–D5–C♯5 / D5.
- LH renders the doubled 16ths F♯1F♯1–G1G1–A1A1 as **octave leaps** F♯2–F♯3 / G2–G3 / A2–A3 —
  the "ta-da" rhythm survives as registral oscillation, again the octave-alternation verb.
- In a solo (strings absent) 2-voice setting, the RH must additionally absorb the paired-16th
  ascent itself (A4A4–B4B4–C♯5C♯5–D5) before the rocket — this is exactly what the outer-voice
  pair keeps: parallel 10ths with doubled notes, then rocket, then 3–2–1 over 6–4–5–1.
Mined rules: (iv) when a doubled-note rhythm matters, keep the rhythm and pay for it with octave
leaps, not literal repetition; (v) the keyboard may *omit* what the texture states and spend its
two voices on the layer that will vanish (here: the cadential descent + bass) — priority order:
functional bass > identity line > everything else.

**Cross-check (chord-tone selection, bars 9–10):** V1's line carries 32nd-note ornaments
(late-onset turns at offsets 8.219, 8.281…); RH plays the plain structural tones on the 8th/16th
grid. Rule (vi): the reduction keeps the structural tone grid and treats ornament as performance,
not text.

## 9. Grammar for a two-voice concerto-allegro (machine-restatable)

- **State machine over texture verbs** (§7). Piece = sequence of blocks, each block = (verb, key
  region, length in bars). Section A program: HAMMER+TURN, RECITE(build), cadence, echo, SPIN-alone,
  HAMMER+TURN, PAD-SPIN(dominant-ward), HAMMER+TURN@dominant, RECITE, cadence@dominant, SPIN,
  HAMMER+TURN@tonic(♭7-tilted), PAD-SPIN, RECITE-close with rocket-cadence.
- **B program**: SPIN@relative-minor with lament bass; chained-dominants episode; circle-of-fifths
  sequence; dominant pedal → HAMMER@relative-minor; travelling HAMMER (down one circle step per
  statement); modulating RECITE cells; darkest-key dip; retransition cadences; PEDAL-BARIOLAGE
  climax → dim7 arrival → CADENZA; half-close; literal (or in a new work: varied) return of A.
- **Two-voice invariants**: LH 100% monophonic always; RH monophonic except optional attack-dyads
  in HAMMER; ≥2-octave spread in tutti verbs, ≤2 octaves in solo verbs; homorhythm ⇔ tutti;
  octave alternation replaces every repetition (pitch or chord); bass line = real contour of a
  string bass, registered into C2–G3.
- **Cadence order** (per the house no-interior-cadence rule, adapt): Bach cadences at block seams;
  a new genre may keep only the final rocket-cadence class and replace interior ones with
  half-bar-chord cuts (his R→S seam already models this).

## 10. The plagiarism line

Everything above the line is **class**: verb definitions, the hammer+turn pair as a signature
unit, octave-alternation, reciting-tone-over-climbing-bass, lament-step bass, two-stream
bariolage over a pedal, paired-16th parallel-10th cadence build, rocket + 3–2–1 close, the seam
rules, the block program shapes. A generator instantiates these with fresh pitch material, fresh
cell shapes, fresh keys/lengths.

Below the line — **instances, quoted here only as evidence, never to be copied**: the specific
D-major hammer pitches of bar 1; the A4 turn-figure of bar 2; the exact cell B4–C♯5–D5–B4–A4 of
bar 13; the E♯/G♯-over-B4 bariolage pitches of bars 110–113; the G5–F♯5–E5–D5 close of bar 52.
Reusing any of these literal pitch strings (at any transposition, with matching rhythm) is
plagiarism of BWV 1042/1054; reusing the verbs and the program is grammar.
