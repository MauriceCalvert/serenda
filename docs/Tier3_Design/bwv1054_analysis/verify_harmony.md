# Adversarial verification — lens_harmony.md (BWV 1054/i)

Verifier method: independent full-file digest of
`D:\projects\Barok\barok\source\serenda\samples_full\bach\1256_Keyboard_Concerto_in_D_BWV1054_based_on_Vln_Concerto_BWV1042.note`
(all 8393 rows parsed; bar = floor(offset)+1, beat = 4·frac+1; per-track bar/beat columns ignored).
Coverage: bars 1–123 digested bar-by-bar (bass events per track, half-bar pitch-class sets, per-track
note counts); bars 124–174 verified row-by-row against bars 1–52 (offset shift 122, tolerance 1/32);
raw note rows pulled at every disputed juncture; two refutations re-checked against the literal file
text (grep on offsets), independent of my parser.

Track-role sanity: my recomputed stats match the report's table exactly — 4597 G3–B5 n=1267;
4598 G3–F♯5 n=931; 4599 D3–B4 n=968; 4600 C1–D3 n=962; 4601 E3–D6 n=2713; 4602 C2–G4 n=1552.
No systematic bar shift anywhere: the piece starts on a downbeat at offset 0 and every checked
juncture (b11, b34, b52, b70, b105, b116, b122, b123) lands on the claimed bar.

## Verdict table

| # | Claim (report §, bar) | Verdict | Evidence from raw notes |
|---|---|---|---|
| 1 | Track-role table: RH doubles V1 in tuttis, LH+cb octave bass, cb silence = episode signal (b12–14, b53–56) | **CONFIRMED** | Ranges/counts match exactly (above). Bar 1 offset 0: 4601 plays D4+A3+F♯3 doubling the string chord, top = v1. b13–14: only tracks 4601/4602 sound (b12 still has v1/v2 — the report correctly said b13–14). b53–56 cb = exactly one quarter note per bar (B1, A1, G1, F♯1, dur 0.25). |
| 2 | Form map: A b1–52, B b53–122, A′ b123–174; D close b52 beat 3; F♯m close b122 beat 3; cold D re-entry b123 | **CONFIRMED** | b52 bass D@1 B@1.5 G@2 A@2.5 D@3 (LH+cb). b122: LH C3(=B♯)–D♯3–F♯3 run, C♯@2, C♯2@2.5, F♯2@3, pc {F♯,A,C♯}, strings silent. b123 = b1 exactly (D pedal head, full tutti). |
| 2b | "bars 123–174 = bars 1–52 **verbatim**" | **IMPRECISE** | 99%: row-level diff (tolerance 1/32) leaves 35+29 unmatched of ~2670 rows/side. Real variants: b9↔b131 v1 rhythm variant; b21 v2 A4@1.5 ↔ b143 C♯5 (pitch differs); b28 v1 B4@1.75 ↔ b150 C♯5; b29/35/38/47 bass/viola figures displaced ~half a beat vs b151/157/160/169; final bar (see 2c). Bar-for-bar the music is the same; "verbatim" overstates. |
| 2c | "written-out ritardando in the final bar — last cb notes at offsets x.4375/x.9375, i.e. dragged" | **REFUTED** | File text: `173.109,35,…,4600` B1; `173.234` G1; `173.359` A1; `173.484,26,0.25` D1. These are 1/64 whole-note **early** vs b52's grid (51.125/51.25/51.375/51.5) — anticipation, not a drag; viola shadows them. The quoted "x.4375/x.9375" are the file's per-track *beat*-column values (1.4375/1.9375/2.4375/2.9375), mislabeled as offsets — the very column the method section says was ignored. A written-out ritardando would place notes later; these are earlier. |
| 3 | b11 full close in D, bass D–B–G–A–D; elision: RH solo run starts at b11 beat 3; treble F♯5–G5–F♯5–E5…C♯5→D5 | **CONFIRMED** | LH/cb: D3@1 B2@1.5 G2@2 A2@2.5 D2@3. RH (4601): D5@3 C♯5@3.25 B4@3.375 A4@3.5 G4@3.625 F♯4@3.75 E4@3.875 D4@4 — descending run starting exactly on the resolution beat while v1 stops at D5@3. v1 line b11: F♯5 G5 F♯5 E5 D5 F♯5 E5 D5 C♯5 D5. |
| 4 | Dominant-plateau annexation: b17 half close (bass B–C♯–D–D–A); A pedal b18–21; "the solo introduces G♯ (b22)"; E7→A b23 beat 3; B7→E b24; closes b30 A–C♯–D–E–A, b31 F♯–C♯–D–E–A, b34 tutti A–F♯–D–E–A | **CONFIRMED** | b17 LH: B2@1 C♯3@1.5 D3@2 D2@2.5 A2@3. b18–19 LH all A (cb silent), b20–21 A motor (LH+cb; bass enters b20 at beat 2.5 — trivial caveat). **First G♯ of the whole movement = b22 beat 4, track 4602 (soloist's LH)** — scan of all G♯ rows confirms none earlier. b23: pc1 {B,D,E,F♯,G♯}=E7, bass A@3 (LH A3, cb A2). b24 bass F♯–B–E with D♯ present. b30/31/34 bass walks match note-for-note; b34 ends A1@3, full tutti. Also b25 sweep arrives F♯7 (A♯ present), b26 arrives E7 (G♯) — as claimed. |
| 5 | b35–37 tonic pedal carrying C♮ (D7 tilt) | **CONFIRMED** | LH/cb all D (b35 D3/D2/D1); C♮ in pc-sets of b35 (2nd half), b36, b37. cb drops out b36–37 (solo). |
| 6 | b53–56 lament bass B–A–G–F♯ one note/bar, harmonised Bm → F♯m/A → Em/G → F♯ major, A♯ figuration at b53; chromatic variant b57 B–A–G♯–F♯ | **CONFIRMED** | cb: B1/A1/G1/F♯1, one quarter each. b53 pc1 has A♯; b54 bass A with {F♯,A,C♯}+E♯/G♯ neighbours; b55 bass G with {E,G,B}+D♯/A♯ neighbours; b56 bass F♯ with A♯ (F♯ major). b57 cb: B2@1 A2@2 G♯2@3 F♯2@4. |
| 7 | dim7 pivot: "b59 beat 3: bass F♯2 with A4, C5, D♯5 = D♯dim7" → B7/D♯ → Em (b60 bass D♯–B–E) | **IMPRECISE** | At b59 beat 3 the sounding notes are F♯2/F♯3 + **C4 (viola)** + C5 (RH) + D♯5 (v1). **No A4 sounds at beat 3** (A4 arrives beat 4; B4 at 3.25/3.5) — so the literal vertical is an incomplete dim7 (F♯–C–D♯), reading as B7♭9 over F♯ once B4 enters at 3.5. The functional claim (dim7/B7♭9 pivot → Em) stands: b60 bass D♯2@1 B1@2 E2@3, pc1 {B,D♯,F♯,A}=B7, pc2 adds C,E (Em with C appoggiatura). Correction: quote C4/C5/D♯5, not A4. |
| 8 | Head-chain b68–77: F♯ pedal ×2 bars → Bm head on B pedal (70–71) → E7 (72, E pedal, G♯) → A (73–74) → D7 (75, C♮) → G (76–77) | **CONFIRMED** | b68–69: LH F♯3/F♯2 ×8 per bar, cb F♯2/F♯1, A♯ in pcs. b70/71 = b1/b2 pattern transposed to B (pc {B,D,F♯}); b72 all-E bass, pc {B,C♯,D,E,G♯}; b73/74 A head; b75 all-D bass with C♮; b76/77 G head (pc {G,B,D}). Exact. |
| 9 | Octave-sweep class: "one octave in **eight 8ths** filling the first half of a bar"; b4 F♯→F♯ arr. B7(D♯), b5 E→E arr. A7(G♮), b79 arr. E7 with F♮, b80 arr. D7 | **IMPRECISE** | All pitch content confirmed (b4 cb F♯1…F♯2 then B1@3, pc2 {B,D♯,F♯,A-}; b5 arr. A with {A,C♯,E,G}; b79 arr. E with F♮ in pc2; b80 arr. D). But the eight notes span beats 1–2.75 at 16th spacing (0.0625 whole notes): they are **eight 16ths**, not eight 8ths (eight 8ths would fill a whole 4/4 bar — the class statement is internally inconsistent). |
| 10 | Chromatic-lift loop b84–95: G7 (b84 beat 3–b86) bass walks D–C–B–A–G→**G♯**; E7/G♯→Am (b88 bass A→C); b89–90 E–D–C–B–A→**D♯**; B7 arps b91; Em b92; loop again b93 G→G♯, b94 B7 with C♮; Em confirmed b95 bass E–G–B quarters | **CONFIRMED** | b86 LH/cb: D–D–C–B–A–G–**G♯**@3, pc2 {B,D,E,G♯}=E7. b88: A1@3 C2@4 under Am pcs. b90: E–E–D–C–B–A–**D♯**@3. b91 LH B7 arpeggio, cb silent. b93 cb G1@1 **G♯1@1.5**. b94 pc {B,D♯,F♯,A}+C. b95: LH E2@1 G2@2 B2@3, cb E1/G1/B1. Exact throughout. |
| 11 | Diverted cadence: b105 bass D–F♯–B–G–A (1–3–6–4–5 in D); b106 cb A1–G♯1–F♯1; b107 E♯ (F1) = C♯7/E♯ | **CONFIRMED** | b105 cb: D2@1 F♯2@1.5 B2@2 G2@2.5 A2@3; A7 with G♮ in pc2 never resolves to D. b106 cb: A1@3.5 G♯1@4 F♯1@4.5 (LH doubles the chromatic slide). b107: cb F1@1, LH F2/F3 ostinato, pc1 {B,C,C♯,F,G♯} = C♯7/E♯ with B♯ neighbour. Exact. |
| 12 | F♯m region: b110–113 quarter arpeggios C♯–E♯–G♯ / C♯–F♯–A; b114–115 dim7 plateau, strings hold D5/G♯4/B3 a whole bar, sigh-pairs B5–A5–B5–G♯5; b116 cadence F♯–D–B–C♯–F♯ with 6-4 and E♯4 in v2 at beat 2.75, RH then holds F♯4 a whole note; b117 rise F♯–G♯–A♯; b118–120 staircase B1×12 8ths→G♯1→F1→C♯1, D6 peak b120 beat 4 | **CONFIRMED** | b110–113 LH/cb exactly as quoted. b114: v1 D5 dur 1.0, v2 G♯4 dur 1.0, va B3 dur 1.0, cb F1 dur 1.0; RH B5 B5 A5 B5 G♯5… sighs. (Minor: b115 strings+cb are silent until beat 4.5 — the plateau's 2nd bar is a keyboard-only echo an octave down, with A♯4 where b114 had A5; "strings hold for a whole bar" is true of b114 only, which is what the table says.) b116: bass F♯@1 D@1.5 B@2 C♯@2.5 F♯@3; **v2 F4 (=E♯4) at beat 2.752**; RH F♯4 dur 1.0 from beat 3. b117 cb F♯1 F♯1 G♯1 G♯1 A♯1 A♯1. b118–120 cb: B1×8 + B1×4, G♯1×4, F1×4, C♯1@3; RH D6 dur 0.25 at b120 beat 4 over the C♯ (♭9). |
| 13 | "A7 with its 7th in the bass (b101, bass G under A7 at beat 1, resolving down)" (§1 itinerary + §5 class 4 evidence) | **REFUTED** | File text at offset 100: `100,71,…,4601` B4, `100,67,…,4597` G4, `100,55,…,4602` G3, `100,43,…,4600` G2; then D5@1.25, G5+B4@1.5. The beat-1 vertical is a plain **G-major chord** (G2/G3 bass, G4/B4/D5/G5 above) — no A, no C♯, no E sounds over the G bass. It is the resolution of b100's D7 (C♮ in b100 pc2). A7 appears only at b101 beat 3, in first inversion (LH/cb C♯@3 with {A,C♯,E,G}), then A@4.5 → D at b102. §5 class 4's other two evidence items (F4 over G7 through b85–86; D5 over E7 b87) still hold, so the class survives; this instance must be struck. |

## Off-by-one / anacrusis check

None found. Offset 0 is a sounding downbeat (full D-major chord in all six tracks); every
structural claim I checked lands on the report's stated bar. The report's bar arithmetic is sound.

## Additional spot-checks (not in the table)

- b8 and b47: cb C♯2@1 **dur 0.5** (held half-bar) under A7 pcs — confirms the "mid-ritornello
  breath" pedal row. b29's G♯ analogue also present.
- b28 and b102 half-close descents D–C♯–B–A: both confirmed in LH+cb.
- b42 light close bass (D–C♯)–B–E–A: the D and C♯ fall in b41 beats 3–4; B–E–A in b42.
  Acceptable under the report's approach-notation, but the strings do not "drop out at the
  landing" — v1/v2/va each play 3 punctuation notes in b42. Cosmetic.
- b62–63–64 chain: bass C♯ (F♯7/C♯, A♯ present) → A♯1 (F♯7/A♯) → B walk B–C♯–D–E. Confirmed.
- b96–100 transit: E–A–D / A–D–G♯ quarter fifths; b98 E7/G♯→A@3, b99 D7/F♯→G@3, b100 A7/C♯→D@3.
  All confirmed.
- b43 = b4 note-for-note (LH identical), supporting "b43–52 = b4–11 material".

## Tally

- **CONFIRMED: 10** (claims 1, 2, 3, 4, 5, 6, 8, 10, 11, 12)
- **IMPRECISE: 3** (2b verbatim da capo; 7 dim7-pivot vertical; 9 "eight 8ths" → eight 16ths)
- **REFUTED: 2** (2c final-bar "written ritardando"; 13 b101 "A7 with 7th in the bass")

The report is substantially reliable — bass lines, cadence formulas, pedal spans, and the
modulation mechanisms check out note-for-note at every pillar. The two refuted items are local:
one false harmony reading (b101) that contaminates §5 dissonance-class 4's evidence list, and one
wrong performance-timing inference (b174) that appears to stem from reading the file's per-track
beat column despite the report's own method statement.
