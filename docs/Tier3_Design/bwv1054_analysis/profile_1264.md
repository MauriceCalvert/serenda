# Grammar profile — BWV 1058/i (Harpsichord Concerto in G minor, from BWV 1041), sample 1264

Witness for the BWV 1054/i study. Source: `samples_full/bach/1264_Keyboard_Concerto_in_G_BWV1058_based_on_Violin_Concerto_BWV1.note` (3934 rows, whole movement read).

**Data notes (OBSERVATION).** (a) The file contains 164 artifact rows: exact +1.0-whole-note duplicates of real notes whose `bar` column disagrees with `floor(offset)+1` by ≥2 (e.g. a G4 at offset 172.016 labelled bar 689, past the end of the piece); these were excluded. (b) Downbeats sit at integer offsets with ±1/64 humanisation jitter (first downbeat chord at offset 0.984≈1.0). Bar convention used throughout: **score bar N = floor(offset + 1/64)**; the movement then spans bars 1–171, matching the 171 bars of the published score, so all bar numbers below are real score bars. (c) An eighth-note tutti upbeat chord (D5/B♭4/G4 at offset ≈0.75) precedes bar 1.

## 1. Track roles, key, meter, size

| track | role | evidence |
|---|---|---|
| 4632 | Violin 1 | top string line, leads every tutti; range G3–D6 |
| 4633 | Violin 2 | parallel rhythm a 3rd–6th below V1; range G3–A5 |
| 4634 | Viola | **fragmentary: 39 notes total, bars 1–12 only** — this MIDI simply lacks the viola part thereafter (source limitation, not Bach) |
| 4635 | Continuo (cello/violone) | bass register C2–D4, walking quarters; silent in pure-solo bars |
| 4630 | Harpsichord right hand (solo) | doubles V1 note-for-note in tuttis (~1/64 lag); carries all episode figuration; F♯3–D6 |
| 4631 | Harpsichord left hand | doubles continuo in tuttis; sole bass / obbligato inner voice in solo panels; C2–D5 |

- **Key: G minor** (header `inferpitch E minor` is wrong). Verified: opening sonority G2/G3+G4+B♭4+D5 (offsets 0.73–1.0); two-flat collection with F♯ as leading tone throughout; final chord G2+B♭3+D4+G4 held a whole bar (offset 171.0) — **minor ending, no Picardy third**.
- **Meter:** file is 4/4 at 190 bpm; the source concerto is in 2/4 — the MIDI doubles note values (original 16th = file 8th), one file bar = one score bar.
- **Total: 171 bars.** Polyphony 6.

## 2. Ritornello map

Bars from offsets; R = tutti (V1/V2 + continuo active), E = solo (harpsichord dominant, strings tacet or interjecting). Seams are heavily elided — the solo re-enters in the cadence bar itself.

| Seg | Bars | Key path | Content | Seam cadence (OBSERVATION) |
|---|---|---|---|---|
| R1 | 1–24 | Gm → Dm | full ritornello, limbs A–F (§3) | PAC **into D minor** b.24 (C♯→D, bare D arrival over D2); rest of b.24 walks bass D–C–B♭–A–G back to tonic |
| E1 | 25–41 | Gm, dips to F/E♭, back | axis-return figure, scale spins; evaded tonic return b.33 (D major b.32 → Gm b.33, texture runs on) | dominant pedal G→D7 b.41 |
| R2 | 42–43 | Gm | 1-bar pillar: **bar 3 verbatim at pitch** (V1 C5-B♭4-D5-C5-B♭4-A4 over G2-D3-D2-G2) + pivot bar | elided |
| E2 | 44–53 | →Dm→Cm→B♭ | arpeggio legs vs chromatic violin descent; B♭-arpeggio launch b.52–53 | PAC **into B♭ major** (relative) b.54 |
| R3 | 54–59 | B♭ | limbs B+C+E-run transposed; limb A omitted | dovetails into… |
| E3 | 60–68 | Gm→C→F→Dm approach | **limb D restated verbatim at pitch as tutti pillars** (b.60 = b.9 exactly; b.64 = b.11) alternating with 2-bar solo echoes in the same keys (C major b.61–62, Dm b.65–66) | — |
| R4 | 69–84 | Dm | **R1 b.14–24 verbatim at pitch** (b.69 bass A2-B2-C♯3-D3-E3-F3 = b.14) with a 5-bar solo interpolation b.73–77 (dominant-of-D churn) | PAC **into D minor** b.84 (bass F2-G2-A2-D2), elided |
| E4 | 85–103 | Dm → circle D–G–C–F–(B♭m) → Cm | axis-return on A4 (= E1 opening transposed); 2-bar fifth-legs; flatward turn (A♭s) b.97–100 | drives to… |
| R5 | 104–105 | Cm | vestigial 2-bar cadential pillar (turn-figure colour) | PAC **into C minor** b.105 (bass C2) |
| E5 | 106–124 | Cm→Fm→E♭→Cm→D7→G | bariolage + scale-pairs, dominant chain with tutti-run dividers; retransition D7 (b.122, D2 pedal) → G with C-minor-over-G 6/4 colour b.124 | — |
| R6 | 125 | Gm | 1-bar pillar, bar 3 verbatim again | elided |
| E6 | 126–144 | Gm orbit, darkest panel | figure sunk to tenor register; B♭-pedal diminished-7th clouds (b.133–135); Fm/Cm shadows; arpeggio drive D→Gm→Cm b.142–144 | — |
| R7 | 145 | Gm | 1-bar pillar, bar 3 verbatim | elided |
| E7 | 146–158 | Gm with F-major/subdominant lighting | axis figures (F major b.148–149: E♮/A♮ over F pedal); rising bass runs to the dominant (b.156 D-E-F♯-G-A = b.14's run class at tonic pitch; again b.158) | — |
| R8 | 159–171 | Gm | final ritornello = R1's second half at tonic: limb-D-class sequence b.159–163, scale drive b.164–165, **deceptive resolution to E♭ b.166**, limb-F suspension chain b.167–169, dominant b.170 | final PAC in G minor b.170–171 |

INTERPRETATION: the key ladder of closed cadences is **i (frame) → v (24) → III (54) → v (84) → iv (105) → i (171)** — tonic, dominant minor, relative major, dominant minor again, subdominant minor, tonic.

## 3. Opening-ritornello anatomy (bars 1–24)

Six limbs; classic Vordersatz (A+B) / Fortspinnung (C+D) / Epilog (E+F), with the dialect twist that the Epilog modulates.

- **Limb A, b.1–3 — chordal hammer + run-off.** Cell class: block chord on the downbeat (half the bar), bass answer on the weak half, one-eighth upbeat chord into the next bar; melodically static (chord tops G5 → E♭5 → back). Harmony: Gm | Cm 6/4 **over held G bass** (plagal neighbour) | Gm with an internal G–D–D–G bass frame. Bar 3 converts to running eighths (C5-B♭4-D5-C5-B♭4-A4) — the "motion" bar that later serves as the tonic pillar. Evidence: b.1 chord G5/D5/B♭4 over G2–G3; b.2 E♭5/C5/C4 over G2–G3; b.3 V1 line as above.
- **Limb B, b.4–6 — turn-figure ratchet.** Cell class: 1-bar cell = lower-neighbour turn on degree 1 (G4-F♯4-G4) + leap to a chord-tone peak; the peak **ratchets up stepwise each bar** (A4 → B♭4 → C5 → D5) over an oscillating tonic–dominant bass (G3/D3 alternation). Evidence: b.4 V1 G4-G4-F♯4-G4-A4; b.6 G4-F♯4-G4-D5.
- **Limb C, b.7–8 — scalar descent to half-close.** Full-bar even-eighth descent F5→G4 over rising bass C–D–E♭–D (subdominant → dominant), closing on a D-major half-cadence with an octave-flourish leap to A5 (b.8, bass D2, F♯4 present).
- **Limb D, b.9–12 — circle-of-fifths sequence.** Cell class: neighbour-turn + upward leap to a peak (G5-F♯5-G5-B♭5), 1-bar legs descending the circle **Gm → C → F → B♭**, peaks falling stepwise (B♭5, then E5-G5, F5…A5, G5-F5-E5-D5), quasi-walking bass roots. Evidence: b.9 V1 G5-F♯5-G5-B♭5 over D4-B♭3-G3-C4; b.11 F5-E5-F5-A5 over C4-A3-F3-B♭3.
- **Limb E, b.13–19 — shift to the dominant minor.** Paired octave scale-runs in the bass (b.13 descending A3→C♯3; b.14 ascending A2-B2-C♯3-D3-E3-F3), then dominant-of-D churn with a **written-out trill figure** (even-eighth F5/E5 alternation, b.17–18) over an A pedal area, diminished-7th colour at b.19 (C♯–E–G–B♭ over E2/F2).
- **Limb F, b.20–24 — suspension-chain cadence.** Stepwise even-eighth descent chained bar to bar (D5-C5-B♭4-A4-G4 | A4-B♭4-A4-G4-F4-E4 | F4-G4-F4-E4-D4-C♯4) over a falling-thirds/cadential bass (C♯3, E3, G2–E2, D2–A2), PAC into D minor at b.24; the cadence bar itself carries the link (bass walks D–C–B♭–A–G) so the solo enters b.25 in the tonic with no gap.

## 4. Episode grammar

**Launch devices (classes).**
1. *Axis-return entry*: the solo opens by re-working limb B's turn figure — upper-neighbour turn on the local peak, drop to a reiterated axis tone (degree 5), over an i–V oscillating pedal bass; peaks ratchet up bar by bar. Evidence: E1 b.25–28 (G5-F♯5-G5 → D5-C5-D5 axis, peaks B♭5→C6, bass G3/D alternation, F♯2 at b.26); E4 b.85–87, same class on the A4 axis in D minor (peaks D5→F5→G5). INTERPRETATION: solo material is *derived* from ritornello cells, not new.
2. *Elided entry*: solo re-enters inside the cadence bar (b.24, b.84) or immediately after a 1-bar pillar (b.44, b.126, b.146).
3. *Dominant-figuration leg + tutti run divider* (E5): each sequence leg is 2 solo bars of dominant-7th figuration answered by 1 tutti bar of scalar bass run (b.106–108: C7 → Fm, divider run F3-G3-F3-E♭3-D3-C3-B♭2; b.109–111: B♭7 → E♭).

**Figuration classes (abstract; instances are evidence, not templates).**
- **F1 axis-return**: turn on peak + reiterated axis tone, 1 bar, climbing peaks. (b.25–28; b.85–87; b.88–90 chromatic variant with F♯5 against the D5 axis.)
- **F2 full-bar scale spin**: even-eighth descending bar-fills chained in falling sequence over walking-quarter bass; strings fully tacet. (b.29–31: B♭5-A5-G5-F5-E♭5-C5…; b.99–100 with A♭s.)
- **F3 arpeggio leg + chromatic hook**: triad arpeggiated down, leading tone hooked chromatically at the leg end to pivot a step down; against **sustained chromatic violin descent** B♭4–A4–A♭4–G4–F♯4–F4. (b.45 Dm arpeggio D5-A4-F4-D4 + C♯4; b.47 Cm arpeggio C5-G4-E♭4-C4 + B3; violins b.44–48.)
- **F4 bariolage / compound line**: wide leaps alternating a fixed tone with a moving line — high pedal C6 vs inner F4-G4-E5 (b.106–107); the same class sunk into the tenor register, G3-F♯3-G3 + rising fourth-leaps B♭3…E♭4 (b.126–128); LH imitates the RH turn figure (b.153).
- **F5 scale-pair with voice exchange**: one bar rising scale to the dominant's 7th, one bar falling while the LH bass **rises** through the same octave (b.112–113 on C: RH C5→C6 then B♭5→C5 over LH C4-D4-E4-F4-G4-A♭4-B♭4; b.115–116 on G7 with V1 hammering a repeated-eighth B4 pedal).
- **F6 suspension-chain cadence descent**: limb F's class, reused by the solo at every structural close (b.80–83 at Dm pitch; b.167–169 at tonic: D5-E♭5-D5-C5-B♭4-A4 | B♭4-C5-B♭4-A4-G4-F♯4).

**Sequence models (OBSERVATION of cell length / step / legs / bass).**
- S1: circle of fifths, 1-bar legs, limb-D cell; Gm→C→F→B♭ (b.9–12; verbatim again b.60–64 stretched by solo echoes).
- S2: descending step, 2-bar legs (arpeggio + chromatic climb), Dm→Cm→B♭/F, chromatic soprano counter-descent (b.44–49).
- S3: circle of fifths, 2-bar legs (statement over pedal-ish bass + cadence into next), D→G→C→F, then flatward bend through B♭-minor colour to Cm (b.90–98: axis legs on D5, G5, C5, F4/A4; leading tones F♯, B♮, E♮ mark each leg).
- S4: dominant chain with tutti-run dividers, 3-bar legs, C7→F | B♭7→E♭ | G7→C (b.106–117).
- S5: final drive, 1-bar legs descending by step over stepwise bass (b.160–163: bass D-C-B♭-A | B♭-A-G-F♯ | G-A-B♭-C | D-E♭…, F♯s = home dominant colour).

**Close formulas.** Flatward dip (A♭/subdominant-minor colour) → dominant pedal or 6/4 → PAC (E1, E4, E5). Rising scalar bass run of ~an octave into the dominant as cadential runway (b.14, b.156, b.158; descending version b.13, b.146). Deceptive resolution reserved for the very end: dominant scales b.164–165 (D5→D6 over bass E–D–C–B♭) resolve to **E♭ major at b.166** (bass E♭3–D3–E♭2 under G5-A5-F♯5-G5), then F♯-diminished-7th (F♯2 bass b.167–168) relaunches the true cadence.

## 5. Bass and harmonic rhythm

- **Baseline**: one harmony per bar; bass in walking quarters (file units). Two harmonies per bar at cadence approaches (e.g. b.83 F2-G2-A2-D2 = a full cadential bass in one bar).
- **Runs mark seams**: even-eighth octave scale runs in the bass are limb-E property and recur as episode dividers and cadential runways (b.13–14, 59, 69, 108, 111, 114, 146, 156, 158).
- **Pedals**: tonic-frame oscillating pedal under solo entries (G with D, b.25–28; D with A, b.85–90); reiterated B♭2 pedal ×4 per bar under diminished clouds (b.133–135); F pedal b.148; D2 dominant pedal at the retransition (b.122) and final cadence (b.170); repeated-eighth violin pedals C5/B4 as tutti glue (b.112–116).
- **Harmonic pace habit**: pace halves (pedal) at each panel start, doubles into cadences — the "breathe then drive" cycle repeats at every scale.
- **LH grammar**: doubles continuo at unison/octave in tuttis (~1/64 lag, a humanisation artifact); where strings are fully tacet the LH is the only bass and becomes obbligato — newly-composed running-eighth inner lines, not a continuo reduction (b.62: E4-D4-E4-C4-E4-G3-C4 mid-register figure; b.153: imitates the RH turn figure).

## 6. Keyboard-transcription findings (violin → harpsichord vocabulary)

OBSERVATION: (1) In tuttis the harpsichord adds nothing: RH = V1 verbatim, LH = continuo verbatim. (2) In episodes the RH keeps the violin solo line **at pitch**, including violinistic figuration: bariolage becomes wide two-register leaps (F4↔C6, b.106–107), string-crossing axis figures kept as-is (b.25–28), written-out trills kept (b.72 = b.17). (3) The added value is all in the LH: where the violin original had bare continuo, the transcription supplies obbligato inner voices, imitations (b.153), and climbing counter-scales (b.112–116 voice exchange). (4) The figure migrates registers freely — the solo turn figure appears in the tenor/bass octave (G3, b.126–128) with harmony stacked above, a purely keyboard-idiomatic redistribution. (5) Range exploited to the frame: C6/D6 peaks at climaxes (b.106–116, b.165), C2/D2 at cadences. INTERPRETATION for the engine: transcription = keep the solo line and its register plan intact; spend invention on the left hand's obbligato filling and on register migration of existing cells, not on new right-hand material.

## 7. VERDICT

**Shared Bach concerto-allegro grammar (candidate genre invariants):**
- Ritornello = separable limbs (head pillar / turn-ratchet / scalar half-close / fifths-sequence / dominant churn / suspension-chain cadence); interior tuttis recombine **subsets**, only the frame gets the full set.
- Closed-cadence key ladder in minor: tonic → dominant minor → relative major → dominant minor → subdominant minor → tonic; every station marked by a PAC at a tutti seam.
- One-bar verbatim tonic pillars re-anchor the home key mid-course without a full ritornello (b.42, 125, 145).
- Episodes are figuration classes chained by sequences: circle of fifths (1- or 2-bar legs) and descending-step models; legs carry one chord each over walking bass or pedal.
- Solo material derived from ritornello cells (turn figure → axis-return figure); no free-floating themes.
- Seam elision as default: the cadence bar simultaneously ends one segment and launches the next; the retransition link lives *inside* the cadence bar.
- Cadential runway = scalar octave bass run into the dominant; close = suspension-chain descent; the deceptive degree-6 feint is saved for the final cadence only.
- Peak ratcheting: repeated 1-bar cells with stepwise-climbing climax tones, in tutti and solo alike.
- Flatward far-point panel (subdominant-minor / A♭ colour) placed past the midpoint, before the home retransition.
- Harmonic-rhythm cycle: pedal at panel starts, 1 chord/bar baseline, 2 chords/bar into cadences.

**This piece's own dialect:**
- The opening ritornello itself modulates: R1 closes PAC in the dominant minor (b.24) — the tonic frame is restored by a one-bar bass walkdown, not by a tonic cadence.
- The recurring pillar is **bar 3** (the running-eighth bar), not the head chords: the movement re-anchors with motion, not with the hammer.
- Vordersatz is chordal, not melodic: hammer chords with a plagal neighbour (Cm 6/4 over a held G bass) — an unusually static head.
- Wholesale at-pitch recycling: R4 = R1 b.14–24 exactly; E3 = limb D exactly — possible only because R1 already modulated to v; transposition is replaced by *reuse plus interpolation* (5-bar solo insert b.73–77).
- Ritornello limbs used as episode furniture: limb-D bars as dialogue pillars inside E3; limb-E runs as sequence dividers inside E5.
- Chromatic sustained violin counter-descent (B♭→F) against solo arpeggio legs (b.44–48) — accompaniment carries the line while the solo figures.
- Diminished-seventh "cloud" panels over a reiterated pedal (B♭2 ×4/bar, b.133–135) as the darkest colour, uniquely keyboard-flavoured.
- Minor ending with no Picardy third (final chord G–B♭–D held a full bar).
- Solo-entry axis figure returns transposed at each station (G-axis b.25, A-axis b.85) — a movement-spanning "solo motto".
- Source caveat: the viola exists only in bars 1–12 of this MIDI; inner-string conclusions must lean on V2.
