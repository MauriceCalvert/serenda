# Grammar Profile — BWV 1053/i (Harpsichord Concerto in E, 1st movement, "Allegro")

Witness file: `samples_full/bach/1257_Keyboard_Concerto_in_E_BWV1053_1_Allegro.note` (8955 notes, 5 tracks, whole movement).
Comparative context for the BWV 1054/i study. OBSERVATION = pitch/rhythm facts computed from offsets in the file; INTERPRETATION marked as such.

## 0. Reading conventions used here (verify anything against these)

- **Bar unit = 1.0 whole note**; bar N = file offsets [N−1, N), 1-based; beat = 4·frac(offset)+1. Total span = 175.0 whole notes → **175 bars**.
- **Grid displacement (observation).** The notated barline sits an 8th note *later* than the file grid: the movement opens with a 16th-note anacrusis (B4 at offset 0; the head's downbeat E5 at 0.125), the heavier bass attack (octave E2+E1, 8th) falls at X.125/X.625, and *every* cadential tonic lands at file X.625 (7.625, 22.625, 35.625, 46.625, 61.625, 75.625, 112.625, 174.625). So "beat 3.5" in this convention = a notated strong (half-bar) downbeat. INTERPRETATION: the piece is notated in duple time with the phrase period = 1.0 whole note; if the source score is in cut time the notated bar count is double mine (350); if common time, cadences land mid-bar. All structural claims below carry file offsets, which are exact.
- **Harpsichord track delay (observation).** Track 4607 is uniformly delayed by 0.125 (one 8th) in the MIDI: shifting it −0.125 makes it double violin 1 exactly (536 note-matches) and the continuo bass exactly (695) in the tuttis, vs 101/56 unshifted. All 4607 offsets in this report are already corrected by −0.125.

## 1. Track-role table; key, meter, size

| track | role | evidence |
|---|---|---|
| 4603 | **Violin 1** | 1524 notes, A3–C#6, mean ≈ E5; carries the head motif and top line throughout |
| 4604 | **Violin 2** | 845 notes, G#3–G#5; parallel 3rds/6ths below v1, inner cascades |
| 4605 | **Viola** | 787 notes, C#3–D#5; inner filler, third entry in the opening cascade |
| 4606 | **Cello/violone + continuo** | 1654 notes, C#1–E4; nearly every note octave-doubled (E2+E1 etc. → 16′ violone); TACET in solo episodes |
| 4607 | **Harpsichord (both hands in one track)** | 4145 notes, B1–C#6; in tuttis RH doubles v1, LH doubles bass (with an added 32nd mordent E–D#–E on LH downbeats, offsets 0.0–0.19); ~2815 notes (≈ 2/3) are independent obbligato material |

- **Key: E major**, verified: opening bars 1–2 = pure E–G#–B over an E1/E2/E3 pedal; section A closes on E (file 61.625); movement closes on E (174.625). Header `inferpitch E / major` is correct.
- **Meter: duple** (header `1/4` is an encoder artifact). Phrase/harmonic period = 1.0 whole note; cadences on the half-period (see §0).
- **Size: 175 bars** (1.0-whole-note units) ≈ 8 min at the header's 87 BPM. **Full da capo: bars 114–175 are a note-for-note repeat of bars 1–62** (verified across all five tracks by note-count map, violin-1 exact-match detector, and full chunk reading). Unique music = bars 1–113.

## 2. Ritornello map (whole movement)

R = tutti/ritornello material, E = episode (soloist leads). Cadence offsets are the bass arrival of the local tonic.

| seg | bars | key(s) | content / cadence at seam |
|---|---|---|---|
| **A** | **1–62** | E | closed tonic block |
| R1 | 1–8 | E | full ritornello (3 limbs, §3); PAC in E at 7.625, arrival elided |
| E1 | 9–13 | E→B | solo launch over R1's cadence; evaded E arrival 12.75 re-pivots (A♯) to B; solo trill-close into tutti |
| R2 | 14–23 | B→(C♯7!)→E | re-routed return: limb 2 in B (14–15); **brake on a held C♯7** (16, dominant of F♯m); deceptive slide F♯7/E→B/D♯ (17); B7→E retransition; head thin-scored (18–19 = bars 1–2, v1 + light bass only); limbs tutti (20–22 = 3–5); compressed PAC in E at 22.625 |
| E2 | 24–28 | E→B | accompanied solo; strings punctuate F♯7/E→B/D♯ pairs; rising chromatic LH A♯–B♯–C♯ under repeated RH E5; PAC in B at 26.125; then unaccompanied flight to C♯6 (movement peak), E♯ tonicizes F♯, trill, cadence elided into R3 |
| R3 | 29–36 | B | **exact −5-semitone transposition of R1 bars 1–8**; head (29–30) de-weighted: no continuo, LH gives first-inversion D♯, harpsichord figures freely above; full tutti from 31, cembalo back to ripieno doubling (bars 32–35 double exactly); PAC in B at 35.625 |
| E3 | 37–47 | C♯m→G♯m | hp pivot B→B7 (A♮); **tutti freezes a full bar on G♯7** (36.625–37.625) over running solo; C♯m zone; hp holds a written ♭6-over-dominant trill (A5/G♯5) >1 bar (39.6–41.1); **head in C♯ minor** (41–42, v1 tutti, B♯ turn) *under* the soloist's continuing descant trill; solo + walking cello; brake on D♯7 (43.5); G♯m drive, v1 to C♯6, trill B5/A♯5; **PAC in G♯ minor at 46.625** — tonal far-point |
| R4 | 48–62 | E (via A) | head re-enters at 47.0 (anacrusis) directly after the G♯m chord, thin-scored, hp free counter-line; limbs deflect through E7 (D♮) to **A (subdominant digression)** at 50.75; intensification ramp 51–55: 3 rising-tetrachord bass legs (F♯G♯A · F♯G♯AB · G♯ABC♯), top line peaks G♯5→A5→B5 (one quarter-trill per bar); full ritornello replay 56–62 (56=2, 57=3 … 61=7); close A→B(trill on 3̂)→**E at 61.625** |
| **B** | **63–113** | C♯m axis | minor-mode fantasia on ritornello members |
| E4 | 63–68 | C♯m→F♯m | hp seizes the cadence instant (rising 16th link from 61.625); turn-chains over LH half-note + walking bass; **string motto: bare octave drop C♯5→C♯4, once per bar** (63–66); E♯ appears → F♯m; suspension chain E5–D5–C♯5–B4–A4–G♯4 over lament bass |
| R5 | 69–76 | F♯m | **head in F♯ minor** (69 = C♯m-head +5 st), cello returns 70; recomposed limb 2 with full lament descent F♯–E–D–C♯–B–A–E♯–F♯ in 8ths under v1/v2 suspensions to C♯6; evaded arrival 72.75; close iiø7→C♯7 (♭6 trill A5/G♯5)→**F♯m at 75.625** |
| E5 | 77–87 | F♯m→A | chromatic descent cells (E–D♯–C♯–B♯), G♯m colours (F𝄪), then E7 (D♮) → **head in A major** (81–82 = bars 1–2 −7 st, hp descant above); limb-3 walking bass in A (E1–A1–C♯2–F♯2 = bar 6's pitches); D-major inflection (84); veers back via C♯7/E♯ |
| R6/E6 | 88–102 | C♯m | **C♯m arrival 87.0**, tutti freezes on G♯7 with v1 holding G♯5 a full bar (87.125 and again 95.125); dim7 swirls (B♯–D♯–F♯–A); **head in C♯ minor** (93 = bar 41 exactly) with hp descant trill; Neapolitan colour (D major over/before G♯7, 93.0–94); dominant pedal waves: G♯ pedal 96–97; dim7 chain E♯º7→F♯m, B♯º7→C♯m (98–100); G♯ pedal again 100–102 with a ~2-bar leading-tone trill G♯4/F𝄪4 |
| close | 103–113 | C♯m | sixth-chord/dim7 chains; ascending bass ramp D♯–E–F♯–G♯ (106–108); **final G♯ pedal** 109–112 (LH half-note G♯2 ×3) under paired-8th string thirds rising E5/C♯5→A5/F♯5 then falling G♯5–F♯5–E5–D♯5; hp link-run up from A♯2; trill F♯5/E5; **tutti PAC in C♯ minor at 112.625** (quarter-note chord) |
| **A′** | **114–175** | E | **literal da capo of bars 1–62** (verified); final E chord at 174.625, quarter-note (fermata truncated by MIDI) |

## 3. Opening-ritornello anatomy (bars 1–8)

**Limb 1 — Vordersatz (bars 1–2, file 0–2.125).** Tonic pedal.
- *Head cell class H1 (cantabile head):* 16th anacrusis leaping up a 4th (5̂→1̂), lower-neighbour turn 1̂–7̂–1̂, rise to 3̂, then one full bar of continuous 16ths as a **hammered pedal-descent**: upper pedal on 5̂ alternating with chord tones stepping down registers (3̂,1̂ of each octave). Evidence: v1 `B4 | E5 D♯5 E5 G♯5 | E5 B4 G♯4 B4 | E4 B4 G♯4 B4 | E4 B4 G♯4 B4` (offsets 0–1.0625). Stated twice; second statement's last beat is recomposed to climb by step 1̂–2̂–3̂ (`E5 F♯5 G♯5`, 1.875–2.125). INTERPRETATION: cantabile face and motoric face are the *same* bar — the turn is the face, the pedal-hammer is the motor.
- *Accompaniment classes:* staggered cascade — v2 enters at +0.25, viola at +0.5, each with the bare 8th-note descent `B–G♯–E` (the head's skeleton); bass = **tonic hammer**: 16th pickup octave (E3+E2) then downbeat octave (E2+E1, 8th) every half bar; cembalo doubles v1/bass, LH adds a 32nd mordent `E–D♯–E` on its downbeats.

**Limb 2 — Fortspinnung (bars 3–4, file 2.125–4.125).** Harmonic skeleton: descending first-inversion chain.
- *Cell class T1 (appoggiatura–trill chain):* one cell per half bar: appoggiatura on the beat, 32nd trill, step resolution; the chain rises then falls by step; punctuated by an octave leap to a held quarter (v1 `G♯5, F♯–G♯ trill, A5 | G♯5, G♯–F♯–G♯–F♯, E5 | B5 (quarter)` at 2.125–3.125, then descending trills to B4 with an A5 re-leap, 3.25–4.125).
- *Bass class D1 (scalar descent):* stepwise 8ths, octave-doubled: `E–D♯–C♯–B–A–G♯` then `C♯–B–A–G♯–F♯–E–D♯` (2.125–4.125). Harmonic rhythm = one chord per 8th (sixth chords).

**Limb 3 — Epilog/cadence (bars 5–8, file 4.125–7.625).**
- Harmonic program: tonic → **V7/IV (D♮ appears, v1 D5 at 4.9375) → A (subdominant) → rising walking bass through B → dominant prolongation → PAC**. Bass: `B1–E2–D♯2–C♯2–G♯1 | E1–A1–C♯2–F♯2 | A2–B1–D♯2–G♯2 | B2–C♯2–E2–A2 | C♯3–D♯2–F♯2–B2 | B1–C♯2–A1–B1 | B1→E1` (walking 8ths in rising fourths/steps).
- *Melodic classes:* compound-line descents alternating a pedal tone with a falling scale (`C♯5–B4–C♯5–B4–A4–G♯4–F♯4`, 5.0–5.4); register-alternating scale runs; **cadence formula C1**: 32nd trill on 3̂ over the dominant (`G♯4/F♯4` at 7.375–7.5) resolving to 1̂; tonic arrives at 7.625 on the half-bar, held only an 8th, elided by the next texture.

## 4. Episode grammar

**Launch devices (all elide the preceding tutti cadence):**
1. *Scale link-run*: 16th run filling the half bar after the arrival, from 5̂ up an octave-plus (E1: `B4–C♯5–D♯5–E5…F♯–G♯` at 8.5–8.94; B-section launch: `E4–D♯4–E4–F♯4` at 61.625 — the very instant of the tonic chord).
2. *Brake chord*: the tutti freezes on a **dominant 7th held a full bar** while the soloist's 16ths keep running beneath (G♯7 at 36.625→C♯m episode; D♯7 at 42.625→G♯m; C♯7 at bar 16 mid-tutti; G♯7 at 87.125 and 95.125). A theatrical seam: harmonic suspense + unbroken motor.

**Figuration classes (abstract; 1–2 evidence quotes each):**
- *F1 leading-tone oscillation:* on-beat lower-neighbour repetition `X–♯7/X–X` in 16ths, tonicizing the local key; low register, alternating with F2. Evidence: `B4–A♯4–B4` chains, 9.5–10.9.
- *F2 high interjection/drop:* 3-note falling arpeggio from 5̂/6̂ above, interleaved with F1 in a two-register compound line. Evidence: `F♯5–G♯5–E5` drops over the B4–A♯4 oscillation, 9.8–10.0.
- *F3 turn-chain:* 4-note 32nd turns (upper neighbour) rotating on one degree, then the whole cell sequenced by step; B-section staple. Evidence: `F♯5–G♯5–A5–G♯5…` cells over LH C♯4 half note, 62.0–62.75.
- *F4 written long trill (inverted pedal):* ♭6/5 alternation over a dominant, sustained ≥1 bar while the LH walks — a dissonant "held scream" above the band. Evidence: A5/G♯5 over G♯-bass descent, 39.6–41.1 (continues *over* the tutti's C♯m head quote); G♯4/F𝄪4 for ~2 bars over the hammered G♯ pedal, 99.75–100.9.
- *F5 chromatic screw:* LH rising chromatic line under an RH repeated note. Evidence: LH `A♯3–B♯3–C♯4` under repeated E5, 25.25–25.44.
- *F6 suspension chain:* quarter-level 7–6/4–3 descents shared between v1 held notes and hp figuration over a lament bass (minor-mode zones). Evidence: v1 `E5–D5–C♯5–B4–A4–G♯4` over bass `D–C♯–B–A–G♯–E♯–F♯`, 66.25–67.25.
- *Peak rhetoric:* register ceiling C♯6 reserved for cadential climaxes (27.25 solo peak; 46.3 G♯m drive; 55.19; 70.875).

**Sequence models:** cell length = half bar or 1 bar; transposition **by step** (down: T1 trill chains, F3 turn-chains; up: intensification ramps), 2–4 legs; bass moves stepwise in 8ths under (descending sixth-chains or ascending 5–6 tetrachords with octave drops: `F♯–G♯–A ↓ F♯–G♯–A–B ↓ G♯–A–B–C♯`, 51.9–53.4). One falling-fifths dim7 chain: E♯º7→F♯m, B♯º7→C♯m (97.1–99.1).

**Close formulas:** solo cadences use the same C1 trill formula as the tutti (trill on 2̂ or 3̂ over V, 32nds), often preceded by the ♭6-trill (F4) over V or iiø7→V(♭9) in minor (iiø7 G♯–B–D–F♯ → C♯7 with A5/G♯5 trill → F♯m, 75.25–75.625); arrival always at the half-bar, always elided. Evaded arrivals (12.75 E with instant A♯ re-pivot; 72.75 F♯m with bass walking on) stretch episodes by one more cycle.

**Tutti/solo sharing of material:** (a) in tuttis the cembalo is pure ripieno (RH=v1, LH=bass; bars 32–35 double *exactly*); (b) at head returns in the episodes' keys the cembalo does NOT double — it rides **above** the quoted head with descant trills/figures (41, 48, 82, 93); (c) strings accompany solos either with short punctuating chord pairs (F♯7/E→B/D♯, 23.75–24.25), a sustained pad (92.125), or the **bare octave-drop motto** `C♯5→C♯4` once per bar (62.75–66) — the strings reduced to a single hammered pitch class.

## 5. Bass & harmonic-rhythm habits; pedals

- Default harmonic rhythm = **half-bar** (2 chords per 1.0 unit); accelerates to per-8th (walking/scalar bass) in Fortspinnung and cadence drives; decelerates to ≥1 bar at pedals and brake chords. The gearbox correlates exactly with texture (tutti spin = fast bass; solo = LH quarter/half pedals + walking 8ths).
- Continuo line is octave-doubled almost throughout (16′+8′); drops out entirely for solo spans (bars 10–13, 28–30, 37–40, 63–68 partial…), where the harpsichord LH *is* the bass.
- **Tonic hammer** figure under the head: 16th-pickup octave + downbeat 8th octave per half bar.
- **Lament descents** own the minor zones: F♯–E–D–C♯–B–A–E♯–F♯ (70–72); descending C♯m forms with B♯/D dim7 colour (88–91). Neapolitan D-major inflections inside C♯m (93.0–94, 75.125).
- **Pedal points:** dominant pedals gate every large arrival — B section runs three G♯-pedal waves (96–97; 100–102 hammered 8ths under the F𝄪 trill; 109–112 half-note pedal under rising parallel-third strings). Episode-internal quarter-note pedals (B3 at 9.5/10.0). Tonic pedal only under the head (bars 1–2 and transpositions).
- Final close of each pillar: subdominant touch (A1/A2) → dominant with C1 trill → tonic at the half-bar, arrival chord short (8th–quarter) and immediately overrun — the movement contains **no full stop until the last chord**, and even that is written short (0.25 at 174.625).

## 6. VERDICT

**Shared Bach concerto-allegro GRAMMAR (candidate genre invariants):**
1. Ritornello of three differentiated limbs: pedal-grounded head (stated 2×, 2nd varied upward), step-sequence Fortspinnung over a scalar 8th bass, cadential Epilog with walking bass, pre-dominant expansion (V7/IV→IV) and a trill formula on 2̂/3̂ over V.
2. Economy of returns: the *complete* ritornello appears only at the tonal pillars (tonic ends, one dominant-key statement); interior returns are partial — head-only as a signal, or limbs-only — and are entered thin (few voices) before the full band piles in.
3. Episodes launch by elision: a scale link-run seizes the tutti's cadence instant; the motor of 16ths never breaks across any seam; all arrivals fall on strong beats and are instantly overrun.
4. The obbligato keyboard has three modes with hard boundaries: ripieno (exact doubling in tuttis), solo (own bass in LH when the continuo rests), and descant (free figuration *above* a quoted tutti head).
5. Sequence discipline: cell = half-bar/1 bar, stepwise transposition, 2–4 legs, bass stepwise in 8ths beneath; occasional falling-fifths/dim7 chain in minor.
6. Tonal itinerary: I …(feint)… V, then a minor tour (vi as pole, with ii, iii, IV visited via head quotes), dominant-pedal retransitions, tonic frame; the far-point key (here iii = G♯m) is cadenced once and immediately answered by the tonic head.
7. Final tutti rhetoric: subdominant digression + rising intensification ramp (sequence legs climbing by step, top line peaking one degree per bar) before the last full ritornello pass.
8. Harmonic-rhythm gearbox bound to texture (half-bar default, per-8th in drives, whole-bar+ at pedals/brakes), with dominant pedals gating every major arrival.
9. Figuration built from neutral, key-portable cells (neighbour oscillation, turn, arpeggio drop, scale run, written trill) rather than from the head — the head stays a *marker*, figuration is the *filler*.
10. Cadential trills written out in 32nds; register ceiling reserved for cadential peaks.

**This piece's own DIALECT:**
1. **Full da capo form** (A 62 bars, B 51, A literal) — the "recapitulation" is a verbatim repeat, not a recomposed return (inherited from the movement's cantata-sinfonia origin, BWV 169/1).
2. The phrase grid rides a **half-bar off the notated barline**: every cadence, including the final chord, lands mid-bar (notated half-bar downbeat) and the piece opens on a 16th anacrusis in *all* voices, bass included.
3. The **brake chord**: tutti frozen on a dominant 7th for a full bar over the soloist's running 16ths — used at least five times as the standard modulation hinge.
4. Soloist **descant trills over the ritornello head** at returns (the keyboard neither doubles nor rests: it decorates from above) — the signature tutti/solo blend here.
5. **Bare octave-drop string motto** (C♯5→C♯4 unison, once per bar) as episode accompaniment — the tutti reduced to a single repeated punctuation pitch.
6. The head is quoted in **five keys** (E, B, C♯m, F♯m, A) with a proper minor form (♯7 turn); returns are keyed by the head far more often than by the full ritornello.
7. The B section is a chromatically saturated minor fantasia: lament tetrachord basses, Neapolitan D-major colour inside C♯ minor, dim7 chains, ♭6-over-dominant "scream" trills, and three successive dominant-pedal waves — a density of pathos absent from section A.
8. R2 is a harmonic feint: it *starts* in the dominant but is braked (C♯7) and deceptively bent back to E, so the first third of the movement never leaves the tonic's gravity.
9. Head-form: cantabile turn + hammered pedal-arpeggio fused in one bar — the "singing" and "motoric" faces are a single cell, not successive ideas.
10. Extremely long written trills (up to two bars) as structural dominant markers, not ornaments.
