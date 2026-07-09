# Grammar profile — BWV 971/i (Italian Concerto in F, first movement)

Witness for: projecting tutti/solo onto ONE keyboard. Source:
`D:\projects\Barok\barok\source\serenda\samples_full\bach\1241_Italian_Concerto_BWV971.note`
(6356 notes, all three movements in one file, single MIDI track, header meter missing).

## 0. Data caveats and how bars were computed (method, verifiable)

- **Single track** (id 4519) — voice separation is lost; voices below are reconstructed
  from register, onset simultaneity and figuration continuity.
- **Time base is stretched**: successive notated eighth notes are 0.171875 (=11/64)
  file units apart, i.e. the extractor's assumed tempo differs from the source's by a
  factor of exactly 11/8 = 1.375. One notated 2/4 bar = 4 eighths = **0.6875 file
  units**, plus slow performance rubato (~2–4% drift). Sixteenths alternate
  0.09375/0.078125 (tick rounding); 32nds ≈ 0.031–0.047 (trills).
- **Movement boundary (observation)**: the two largest inter-onset gaps are
  135.203→139.688 and 242.578→247.031. Movement 1 = offsets 0–135.203 (final chord
  {F2,F3,F4,A4,C5,F5} held 1.0 units); movement 2 (sparse, D minor, slow — first
  events F4+D4 long notes over D3) starts at 139.688; movement 3 (fast 16ths, F) at
  247.031. **Everything below concerns movement 1 only.**
- **Bar map**: bar = 1 + offset/0.70621, anchored on two exact events: the opening
  chord {F2,A2,C3,F3} at offset 0 (bar 1) and its verbatim recurrence at offset
  114.406 (bar 163, start of the literal 30-bar reprise). Cross-checks: the bar-5
  C-major chord {C3,E3,G3,C4} maps to 4.96; its reprise analog (117.234) maps to
  166.99; the final chord (135.203) maps to 192.4 = bar 192 downbeat under the final
  ritardando. Accuracy: exact at bars 1, 30, 90, 103, 163, 192 (verified downbeat
  events); **±1 bar elsewhere** (rubato).

## 1. Track-role table, key, meter, size

| track | role (reconstructed) | evidence |
|---|---|---|
| 4519 (only) | whole harpsichord, both hands | header `tracks 1` |
| — upper voice(s) | melody / figuration, mostly C4–C6 | continuous 16th/8th lines, trills |
| — middle voice(s) | repeated-chord accompaniment F4–D5 in episodes; parallel-third doublings in tuttis | e.g. repeated {F4,B♭4,D5} bars 30–33 |
| — bass | walking eighths F2–C4 in tuttis; silent or lifted above C4 in solo spans | e.g. bars 35–40 and 146–151 have **no note below C4** |

- **Key: F major** (observation: opening and closing sonorities are F–A–C with F2
  floor; header `inferpitch F` agrees).
- **Meter: 2/4** (observation: downbeat chords recur every 4 eighths = 0.6875 units;
  all verified structural arrivals land on that grid; header meter is missing).
- **Total: 192 bars.** Bars 163–192 are a byte-level repeat of bars 1–30 (same pitch
  content and internal gaps at matching offsets — checked at 163/165/167/171/192).

## 2. Ritornello map (movement 1, complete)

R = tutti-texture statement, E = solo-texture episode. Labels are interpretation;
bars/keys/cadences are computed from the data.

| seg | bars | keys | seam cadence (observation) |
|---|---|---|---|
| R1 | 1–30 | F | PAC F bar 30: {F5,C5,A4,F4} over F2 (offset 20.08) |
| E1 | 30–52 | F → C | PAC C ~bar 52: top C5–F5–E5–D5–C5 over rising bass E2–F2–G2–C3 (35.2–35.8) |
| R2 (partial) | 52–58 | C, then restated on F | none — dissolves (elides into E2) |
| E2 | 58–90 | F → B♭ → D minor; half-cadence on A ~bar 74; A pedal 74–87; evaded cadence to B♭ ~87 | PAC Dm bar 90: {D5,A4,F4,D4} over **D2** (62.53) |
| R3 (partial) | 90–103 | Dm head; spin veers G minor/B♭ from ~96 | PAC B♭ bar 103: B♭5 over **B♭1** (71.92) |
| R4 (head only) | 103–110 | B♭, swerve to E♭, suspension-chain dissolve | arrival Gm ~bar 110 (B♭5 over G3, 77.05) |
| E3 | 110–146 | Gm → long trills → C dominant wound up → **evaded to Dm bar 129** → C | deceptive: C-dominant flourish resolves to {D5,A4,F4} (90.4); true arrival C ~146 ({E5,C5} over C3, 102.33) |
| E4 (= E1 material on C) | 146–163 | C-as-dominant → F | PAC F bar 163 (114.406) |
| R5 = R1 verbatim | 163–192 | F | final PAC bar 192, chord held (135.203) |

Grammar reading (interpretation): only the outer ritornelli are complete and closed
in the tonic. Interior tutti statements are **partial** (head only), enter in the
key just cadenced, and dissolve into sequence instead of closing. The whole second
half (90–163) is a chain of avoided homecomings: Dm (90), B♭ (103), Gm (110), the
home dominant assembled twice (bars ~116–118 and ~124–128) with the first resolution
evaded deceptively (bar 129) — the tonic returns only at 163.

## 3. Opening-ritornello anatomy (bars 1–30)

Limbs (bar spans data-verified; names interpretive):

**Limb A — head, tonic statement (1–4).**
- Cell class 1: *repeated-note crown + parallel rising thirds*: a full chord strikes
  the downbeat; the top voice holds the tonic while inner dyads climb degrees 3–4–5
  in parallel thirds, even eighths. Evidence (bars 1–2): chord {F2,A2,C3,F3}, then
  F5 | (A4+F4) (B♭4+G4) (C5+A4) | (D5+B♭4)...
- Cell class 2: *flat-7 subdominant swerve inside the head*: the tonic takes a
  minor 7th and leans on the subdominant before the cadence. Evidence (bar 3):
  F5/F3 → B♭4/D3 → E♭5–D5 turn over B♭2 — F7 → B♭, resolved back to F/A → C → F in
  bar 4. This swerve is the movement's fingerprint (see §6).
- Harmonic skeleton: F | B♭-leaning neighbours | F7→B♭ | F — tonic prolongation
  with one subdominant dip, half-close into the answer.

**Limb A′ — dominant answer (5–8).** Same limb transposed to C: chord {C3,E3,G3,C4},
crown C6, dyads (E5+C5)(F5+D5)(G5+E5) rising (offsets 2.80–3.5). Ends back on F
(bar 8–9: {F5,C5,A4} over F3→C3). Statement–answer pairing *inside* the ritornello.

**Limb B — Fortspinnung 1, chromatic wedge (9–14).**
- Cell class 3: *diminished-seventh turn chain*: 16th figuration rises to a
  diminished-seventh colour tone and unwinds by step; units sequence downward.
  Evidence (bars 12–14): G♯5 over {B4,F4,D4} (a diminished seventh tonicising the
  mediant A minor) → G5... F5–E5–F5 over {D4,B3,G3} → E5–D5–E5 over {C4,G3,C3}.
- Function: colour excursion (mediant tension) resolved to a half-close on C.

**Limb C — Fortspinnung 2, dominant-area spin (15–25).**
- Cell class 4: *two-voice 16th broken-chord spin over pedal returns*: continuous
  16ths (8 per bar, observed n=8 in every bar 15–25), the LH touching C3 at nearly
  every downbeat (C3 recurs bars 15,17,19,21–25) — a dominant/tonic pedal axis;
  tops climb to B5/C6 (G-dominant colour, bars 20–21) then descend.

**Limb D — Epilog / cadential drive (26–30).**
- Cell class 5: *cadential trill formula*: written 32nd alternation on the upper
  neighbour of the dominant's third at the cadence. Evidence (bar ~27): F5–E5–F5–E5
  32nds over {C5,G4,C3} (offset 18.34–18.55).
- Cell class 6: *turn-descent into the close*: D5–C5–B♭4–A4 with a C5 turn over a
  bass walking E3–F3–A2–B♭2–C3, then PAC: {F5,C5,A4,F4}/F2 at bar 30 (20.08).
- Big-bar shape: F/A → B♭ → C(trill) → interrupted gesture → re-drive → PAC.

**What the outer two voices preserve (chordal spans):** everything structural. In
the head, top line (crown + descent) plus downbeat bass roots (F2 | B♭/D | C | F)
carry the full function; the inner rising thirds are doubling colour. In the
cascade texture (§4, R2) outer voices form the contrary-motion wedge itself. In the
suspension chains the outer voices are parallel tenths with 7–6 delay — intact
without inner voices.

## 4. Episode grammar

**Launch devices (observed at E1 30, E2 58, E3 110):**
1. *Elision*: episode texture enters on the same beat the tutti PAC lands (bar 30:
   repeated {F4,A4}→{F4,B♭4,D5} chords begin immediately after the downbeat chord).
2. *Register lift*: the bass floor jumps from F2 to F3-or-nothing within one bar.
3. *Flat-7 tilt*: the just-won tonic immediately takes its minor seventh and moves
   subdominant-ward (E2 launch, ~bar 58: E♭5 over C3–F pedal tones = F7 → B♭ dyads).

**Figuration classes (abstract; instances are evidence, not templates):**
- *Appoggiatura cantabile*: singing RH line of appoggiatura pairs falling by step,
  ornamented with short trills, over repeated-chord pulsation. Instance bars 30–33:
  D5 | F5, E♭5–D5, C5, E5–F5 | ... A4 over repeated {F4,B♭4,D5} (offsets 20.3–23.1).
- *Turn-figure loop*: 4-note turn (note, lower neighbour, return) looping on the
  beat over static chords, alternating dominant/tonic harmonies each half-bar.
  Instance bars ~146–148 (E1 material on C): D5–C5–B4–C5 over {C4}+{G4,E4} (103.0–103.6).
- *Written-out textural trill*: a 2-note 32nd trill sustained for 2–3 bars as the
  entire upper voice, over an eighth-note walking bass. Two instances: D5–E♭5 trill,
  bars ~112–114.5, bass D3–F♯3–G3–B♭3–D3–G3–A3–C4... (78.2–80.25, G-minor/D
  harmonies); C5–D5 trill, bars ~116–118, bass C4–B3–C4–C3–E3–D3–F3... (81.0–83.1,
  C-dominant harmonies). Interpretation: dominant prolongation industrialised — the
  cadential trill (cell class 5) blown up to section scale.
- *Carrier-axis figuration*: a repeated top note (axis) with turn figures below it,
  bass descending stepwise. Instance bars ~65–68: D5 axis, B♭4–G4–A4 turns, bass
  G3–F3–E3–D3 (44.97–46.3).
- *Dominant-pedal arpeggio field*: pedal struck about once per bar; above it
  arpeggios of the dominant alternating with diminished-seventh neighbours
  (♭6 upper neighbour prominent). Instance bars 74–87: A2 pedal, C♯–E–A arps with
  B♭ neighbours and G♯–B–D–F colour (51.6–60.0).
- *Evaded-cadence flourish*: single-line rising dominant-seventh arpeggio, cadenza-
  like, resolving deceptively to the submediant. Instance bar 128→129: E4–G4–B♭4–
  C5–E5–G5–A5 over the C2 pedal → {D5,A4,F4} (89.5–90.4).

**Sequence models (observed):**
| model | cell length | step | legs | bass |
|---|---|---|---|---|
| falling dyad/suspension chain | 1 bar (dyad struck 2–3×) | down a step | 4–5 | stepwise descent (tenths with 7–6 delay); instance bars ~106–110: (F5+D5)(E♭5+C5)(D5+B♭4)(C5+A4)(B♭4+G4) over D4→G2 |
| diminished-turn chain | 1 bar | down a step | 3–4 | chromatic (C♯, B, F♯ as needed); instance bars ~61–64 heading to Dm |
| rising 4-note climb | half-bar | up a step | 3–5 | rising with the top; instance bars ~92–93: B4–C♯5–D5–E5 over A3–B3–C♯4 |
| falling-fifths trill-figure chain | 1 bar | by fifth/step mix | 4–5 | roots; instance bars ~129–133: Dm → C → B♭ → F7/C → Gm |

**Close formulas:**
- *Ascending-bass PAC* (solo cadence): bass climbs degree 3–4–5–1 under a stepwise
  top descent to the tonic. Instance ~bar 51–52 in C: bass E2–F2–G2–C3, top
  C5–F5–E5–D5–C5 (35.2–35.8). Same class closes E4 into the reprise: bass
  C3–D3–E3–F3 then A2–B♭2–C3 under F5–G5–F5–E5–D5–C5–B♭4–A4 (113.1–114.4, bars 161–162).
- *Register-frame PAC* (sectional): penultimate dominant, then a two-octave bass
  drop with the top answering high — instance bar 103: D5/B♭2 → B♭5/**B♭1** (71.7–71.9).
- *Deceptive evasion*: dominant seventh fully staged (pedal + flourish) resolving
  to the submediant, buying 30+ more bars (bars 128–129; also A-dominant → B♭ at ~87).

## 5. Bass and harmonic-rhythm habits; pedals

- **Baseline harmonic rhythm**: one function per bar in tutti heads; surface
  alternation each half-bar in episode plateaus while the *real* function (usually
  a dominant) holds for 4–13 bars; doubling to eighth-level bass motion through
  cadential drives (observation: eighth-note walking bass appears only inside
  drives and under the textural trills).
- **Cascading-scale tutti bass**: the mid-movement tutti re-entry states the head
  dyads over a one-to-two-octave descending scale in eighths. Instances: C4→C2
  descent under (C4+E4)(D4+F4)(E4+G4) rising, bars ~52–54 (35.9–37.1); the same on
  F, F3→F2, bars ~56–57 (39.3–39.9); on G (G3→G2) as retransition, bars ~144–145
  (101.0–101.7). Contrary-motion wedge = tutti signature.
- **Pedal points**: A2 (dominant of D minor), bars 74–87, struck ~once per bar —
  the longest station in the movement; C2 (home dominant), bars ~124–128, struck
  once per bar under 4–3/7–6 suspension chains (86.65–89.5); C3 axis returns
  throughout R1's spin (bars 15–25).
- **Register reserved for structure**: notes below E♭2 occur only at structural
  arrivals — F2 (bars 1, 30, 163, 192), D2 (bar 90), B♭1 (bar 103), C2 pedal
  (124–128), E2/D2/C2 in the R2 cascade. Episodes float on F3-or-higher, twice on
  nothing below C4 for 6+ bars (35–40, 146–151).
- **Chord-density profile**: 4–6-note simultaneities only at tutti downbeats and
  PACs (5 notes bar 1; 6 notes bar 192); episodes cap at 3, usually 2.

**Tutti/solo projection on one keyboard (the witness's core lesson):** tutti =
low floor (octave 1–2) + block chords + walking-eighth or cascading bass + rhythmic
unison at seams; solo = floor lifted an octave+, 2–3 voices, repeated middle-
register chords simulating the string ripieno, appoggiatura/trill melody. The
switch is instantaneous (within one eighth) and always coincides with a cadence or
an elision — texture change IS the form articulation, with zero timbral help.

## 6. Verdict

**Shared Bach concerto-allegro grammar (candidate genre invariants):**
1. Closed tripartite tonic ritornello (head / spin / epilog) opens the movement;
   the final statement restates it **verbatim** in the tonic (here literally
   bars 1–30 = 163–192).
2. Interior ritornello statements are partial and tonally mobile: they enter in
   the key just cadenced, state the head, and dissolve into sequence — they never
   close where they started.
3. Key tour by cadence stations: tonic → dominant → relative-minor region →
   subdominant-side keys (B♭, G minor) → home; every station gets a PAC marked by
   a register event (deepest bass of the neighbourhood).
4. Episodes launch by elision + register lift on the heels of a tutti PAC.
5. Long dominant pedals stage every structural return (13 bars on A before D minor;
   C pedal before the evaded home cadence).
6. The home dominant is wound up and **evaded at least once** (deceptive to the
   submediant) before the true reprise — the second half is a chain of refused
   homecomings.
7. Sequences: 1-bar cells, 3–5 legs, falling by step (suspension chains in outer-
   voice tenths) or by fifths, over stepwise or root-motion bass.
8. The cadential trill on the dominant as a formula; harmonic-rhythm gearing
   (slow plateaus, doubled drive); outer voices carry the whole structure.
9. Solo/tutti alternation projected purely by texture-state variables (floor
   register, simultaneity count, bass character, figuration class) — switchable
   per-eighth-note.
10. Deep bass (below E♭2) rationed to structural downbeats only.

**This piece's own dialect (do NOT generalise):**
1. The *flat-7 subdominant swerve* at every scale — inside the 4-bar head (F7→B♭,
   bar 3), at episode launches (bar 58), in R4 (B♭7→E♭, bars ~105–106), even in the
   E1 melody (E♭5, bar ~31). A fractal subdominant tilt as fingerprint.
2. Head = repeated-note crown over **parallel rising thirds**, homophonic — a
   chordal, orchestral head rather than an arpeggiated violinistic one.
3. "Head dyads over a cascading scale bass" as the specific mid-movement tutti
   re-entry shape (three instances).
4. The two multi-bar **written textural trills** over walking bass as entire
   episode sections (bars ~112–118).
5. Ripieno simulated by repeated middle-register 3-note chords under a cantabile —
   the signature one-instrument tutti/solo trick of this piece.
6. Statement–answer (tonic then dominant) pairing *inside* the ritornello head
   (bars 1–4 / 5–8).
7. Strict 2/4 with even-eighth tread (the "string orchestra" walk) — unusually
   small bar for a concerto allegro; harmonic rhythm quantised to it.
8. A 17-bar retransition built from the *first episode's* material restated on the
   home dominant (bars 146–162) — episode material, not ritornello material, brings
   the piece home.
9. Two-octave bass-drop frame at sectional PACs (B♭1 at bar 103, D2 at bar 90).
10. The verbatim 30-bar da-capo reprise with zero recomposition — the extreme end
    of invariant 1, not necessarily shared in degree.
