# The consort intrada

The Intrada is for four parts. The source study supplies its strain plans, calls, replies, phrase rhythms and cadences. The `phrase_exchange` Form reads the resulting rules from the intrada grammar.

The intrada is an early-Baroque genre for four parts: soprano, alto and bass recorder over a bass viol (the
`recorders_viol` consort). It composes on the `phrase_exchange` Form from the rule slice `data/grammars/intrada/`.
It was built 2026-11-25 at the operator's request. The study came first, the rules second and the composer third
(the R10 discipline). Composing reads only the rules; no source score enters the pipeline.

## S1 What the genre is

An intrada is a short piece in C: two or three strains, each closing on a chord held a semibreve in every part.
It opens with a distinctive call. Contrasting replies follow, and the parts trade short figures. The bass viol
holds the harmony and sometimes takes the running figure itself. Each piece also plans one or more departures from
these norms (S5), drawn by seed and named in the trace.

## S2 The comparative corpus, kept apart from the intrada evidence

No intrada exists in the local corpus. The corpus informs two things only, articulation and part exchange, and
every rule that rests on it carries `basis: corpus` in the slice.

**S2.1 Courantes.** `canonical.db` has 43 movements tagged `courante`. Their metres are 3/4 (19), 3/2 (15), 6/4 (4),
3/8 (2) and one each of 2/8, 9/8 and 4/4. All 43 begin off the barline. Of 222 cadences, 137 are PAC, 40 IAC, 28 HC
and 6 plagal; 5 are evaded and 2 deceptive. The commonest span between cadences is four bars (33 spans), then six
(23) and five (22). Quavers carry 47% of note values. The legacy courantes agree: Handel's HWV 426, 430, 437, 443,
450 and 454, Rameau's A-minor suite and Vivaldi's RV 57 corrente are all running-quaver surfaces. Among minor-key
courantes, the first cadence away from home is on III in 4 of 9, v in 3 and V in 2. These numbers ground the
`relative` goal's second witness, the off-beat `syncopated` cell and the `deceptive` departure.

**S2.2 Canzonas.** Bach's Canzona BWV 588 (`canonical.db`, four actuators) is a fugal exposition: bass, tenor, alto
and soprano enter in turn seven bars apart, alternating the tonic and dominant levels (MIDI 50, 57, 62, 69). The
subject's head is an upbeat, a leap of a fifth and a repeated note. Its cadences fall at bars 22, 31, 38, 101, 110,
147, 194, 207 and 218.

The four Purcell files whose titles name a canzona were checked for boundaries and scoring before use:

- *Sonata No. 1* (9364) and *The Golden Sonata* (9384) are whole multi-movement sonatas in one file. They have five
  tracks: two violins, the bass viol and a two-track continuo realisation. The MIDI marks no movement boundary (no
  silence of a bar, one metre for the file), so neither canzona can be cut out reliably. Neither is used.
- *Trio Sonata No. 9, "2.Canzona"* (9386) is 9 bars in 3/2. Its opening matches the material at bar 8.3 of 9384,
  so the file holds the sonata's second movement under the canzona's title. It is not used.
- *The Fairy Queen*, Overture "Grave and Canzona" (9377), has 11 tracks, several of them doublings. Its canzona
  section opens at about bar 4.7: four entries of a head beginning with a repeated note follow one another at a
  single constant distance. This is the usable canzona evidence.

From BWV 588 and the Fairy Queen comes the `exchange` kind: a short figure taken up by each recorder in turn, one
window apart, each at its own chord's level. The two `point_` cells come from them too. The intrada sources show
no point of imitation (S3), so this exchange is the one corpus-informed texture in the genre.

## S3 The intrada sources and the rules they give

Seven Posch intradas and one Schein intrada were read note by note from modern typeset scores. The Posch editions
are Gil Garty's (IMSLP file 97516, CC BY 3.0) of the *Musicalische Tafelfreudt* (Nuremberg 1621), Nos. 19, 21, 23,
25, 27, 33 and 41. The Schein edition is Ulrich Alpers's (CC BY-NC-SA 3.0; the 1617 print is public domain) of the
*Banchetto musicale*, No. 21. Posch prints each intrada as a standalone movement, followed at once by its *Couranta
à 4*. Schein's is a single movement. All are for four parts in treble, treble, octave-treble and bass clefs; Schein
names Zinck, violin, flute and bass. Scheidt's *Ludi musici* (1621) was the second named source, but its one
intrada (SSWV 60) is for five parts, so it lies outside a four-part genre.

| Piece | Bars | Strains, and where each closes | Opening |
|---|---|---|---|
| Posch I (No. 19), D | 26 | 1-10 on V; 11-25 on I | four parts in one rhythm, repeated notes: crotchet, two quavers, two crotchets, then a dotted minim |
| Posch II (No. 21), D | 24 | 1-12 on I; 13-23 on I | upper pair in thirds, dotted crotchet and quaver, falling |
| Posch III (No. 23), G minor | 27 | 1-13 on III; 14-26 on I | florid soprano over slower parts |
| Posch IV (No. 25), G minor | 28 | 1-14 on V; 15-27 on I | florid soprano over a bass falling in minims |
| Posch V (No. 27), A minor | 25 | 1-9 on I; 10-15 on V; 16-25 on I | as Posch II |
| Posch VIII (No. 33), F | 30 | 1-14 on I; 15-21 on V of V; 22-30 on I | near-block chords, dotted rhythm |
| Posch XII (No. 41), D | 25 | 1-9 on I; 10-17 on V; 18-24 on I | block homophony in long values |
| Schein No. 21, D minor | 48 | 1-14 on I; 15-26 on V; 27-48 on I | four parts in one rhythm: four repeated quavers and two crotchets, on V |

The rules, each held by two or more pieces:

1. **Metre.** All 8 are in C. None starts in triple time.
2. **Length.** Seven run 24-30 bars; Schein runs 48.
3. **Strains.** All 8 repeat their strains. Four have two strains of 10-14 and 11-15 bars; four have three, of 9-14,
   6-8 and 7-10 bars, the middle one shortest.
4. **Final chord.** All 8 end on a major tonic triad. The minor pieces raise the third.
5. **Where strains close.** The first strain closes on I or V in 7 of 8 (Posch III closes on III). Every middle
   strain of a three-strain piece closes away from the tonic: on V in three, on V of V in Posch VIII.
6. **Openings.** There are four types: a homophonic repeated-note call in all four parts (Posch I, Schein); the
   upper pair in thirds (Posch II, V); a florid soprano over slow parts (Posch III, IV); block homophony (Posch VIII,
   XII). No piece opens with imitation.
7. **Texture.** Chords change in crotchets and minims. Running quavers pass between the soprano and the bass in five
   pieces (Posch I, III, IV, V, VIII). Short figures swap between an inner part and the bass in Posch II, and
   between the upper pair in Schein.
8. **Triple time.** One piece, Schein, inserts two short triple sections. Posch leaves triple time to the courante
   that follows.
9. **Cadences.** Every strain ends on a semibreve in all four parts. The bass leaps 5-1 into the final in five of
   the pieces checked (Posch II, V, VIII, XII and Schein).

How the slice states them:

- **Metre, window and pulse (1, 7).** `metre: [4, 4]` in the genre file; one harmonic window per half bar
  (`rhythm.yaml window_units`).
- **Strain plans (3, 5).** `form.yaml plans`, three per home mode. A minor home may close its first strain on
  III (Posch III, and the courantes, S2.1) or stop a strain on V (`half_close`; Posch V, Schein).
- **Calls (6).** `call_struck` (Posch I), `call_quaver` (Schein), `call_thirds` (Posch II, V) and `call_florid`
  (Posch III, IV). The seed draws one. A later strain that names `call` restates it.
- **Replies and texture (7).** `reply` hands the lead to the inner recorders. `run` passes running quavers between
  the soprano and the bass viol. `echo_swap` swaps a short figure between the alto and the viol.
- **Closes (4, 9).** `cadence` closes a strain: approach, V, then the tonic held a semibreve in every part over the
  bass's 5-1. The piece's last `cadence` is its final, and `final_third: major` raises the minor tonic's third.
- **Not taken.** Written-out strain repeats are left to performance, as elsewhere in the repository (A004). The
  sources' triple insertion (8, one piece) needs a metre change inside a piece, which this Form does not write.

## S4 The slice

`data/grammars/intrada/` holds four files. `rhythm.yaml` has the cells. `phrases.yaml` has the calls and phrase
kinds: each kind is a run of windows, each row naming its carrier, the cell pool, what the other recorders do and
what the viol does. `form.yaml` has the goals, plans, related keys and final third. `departures.yaml` has the
departures and their count alternatives.

Every record carries `source: {basis, witnesses}`. The basis is `sources` (the intradas of S3), `corpus` (S2) or
`ruling` (an operator ruling). A measured basis needs two witnesses; a ruling needs its words. The loader
(`composition_model.phrase_exchange_rules`) refuses a malformed record, an unknown name, a phrase kind of an odd
number of windows, and a plan whose last phrase does not hold the tonic. `tests/phrase_exchange_rules_test.py`
holds the fixtures it must refuse.

## S5 Departures

The operator asked for at least one clearly audible departure or several subtler ones, varied by seed and
documented in the trace. The seed draws one of six count alternatives:

| Strong | Subtle |
|---|---|
| 1 | 0 |
| 0 | 2 |
| 1 | 1 |
| 0 | 3 |
| 2 | 0 |
| 1 | 2 |

It then places that many departures of each strength, each on a phrase that can take it and that no other
departure has taken.

| Departure | Strength | What a listener hears |
|---|---|---|
| `bass_call` | strong | the bass viol states the call alone, recorders holding |
| `echo` | strong | a phrase's last two bars repeated at once by the alto recorder alone over the viol |
| `deceptive` | strong | a strain's close turns V-VI, and the cadence is made again |
| `pause` | strong | every part breaks off a crotchet before the next phrase |
| `key_shift` | subtle | one phrase in a related key |
| `syncopation` | subtle | the first beat of a close set off the beat: quaver, crotchet, quaver |
| `extension` | subtle | a three-bar reply where the sources' phrases are two and four bars |

The trace prints an `L2x departure` line for each: its name, strength, what it did and its bars. The phrase it
marked carries `<- name` on its `L2x` phrase line.

## S6 Plan, check, execute

The Form follows the operator's ruling of 2026-10-10 (`plan_execute.md`):

1. **Plan** (`phrase_exchange_plan`, `_draw`, `_departures`): one seeded draw gives the strain plan, the call and
   every phrase's key, progression and cells, then the departures.
2. **Plausibility check:** every tie holds a tone both chords share and continues one carrier; the piece ends
   holding the home tonic; the body lies inside the Form's range.
3. **Execute:** `phrase_exchange_spans` writes the windows left to right, without backtracking.

**S6.1 The score.** `phrase_exchange_score` holds the running notes. A part ties its last note on only within a
phrase, since a phrase is a span (R016). The foundation writes in the lower two thirds of its compass.

**S6.2 One window.** The viol's chord bass comes first: the root, or the third of a diminished triad. Then the
carrier's cell (`phrase_exchange_carrier`). Each note takes the step its cell names. A note on the window line is a
chord tone. An off-line note may pass through scale tones to a chord tone of the window or of the next window's
chord. A run that meets its part's band turns, and stays turned. A clausula fixes the last note's degree. A part
doubling the carrier takes the third below.

**S6.3 The others.** At each attack the row's mode gives them, the other recorders take chord tones chosen jointly
against what already sounds (`phrase_exchange_voicing`). Each checker warning is a price, never a veto: order,
spacing, doubled leading tone, a missing third, parallels, the size of the move and the pull to the part's home
register.

**S6.4 Emission.** Each phrase becomes a `FigurationSpec` carrying a `ChordalPlan`, emitted by the sectional Form's
`realize_chordal`. The grid is the windows' own, one slot per half bar. The Form appends no close: its last strain
is the final.

## S7 Verification and the audition

Composed through `tools/compose.py`. F 1000, G 1001, D minor 1000 and A minor 1002 on `recorders_viol` each give
0 errors (8-14 warnings: beat octaves, part fusion where parts move in thirds or block chords, exposed seconds over
sustains). F 1000 also composes error-clean on `recorder_quartet`, `harpsichord` and `organ`, the other consorts
Composer offers a four-part genre. The audition is F 1000, delivered to `d:\downloads\serenda\intrada_F_1000\`.
