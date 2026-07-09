# Adversarial verification of `lens_reduction.md` (BWV 1054/i)

**Method.** Independent full parse of all 8393 rows of
`samples_full/bach/1256_Keyboard_Concerto_in_D_BWV1054_based_on_Vln_Concerto_BWV1042.note`
(scripts `verify1054.py`/`b`/`c`/`d`/`e`/`f`, outputs alongside). Coverage = whole movement:
per-track stats, per-hand simultaneity census, per-bar presence map for all 174 bars,
grid-rounded da-capo diff, plus raw-note dumps at every claimed offset. Bar = floor(offset)+1.
One data gotcha found: offsets ≥ 100 are printed at 6 significant digits (122.9375 → 122.938),
so equality tests need 1/64-grid rounding; naive comparison produces ~2200 spurious mismatches.

**Bar arithmetic:** no systematic shift. Every offset the report quotes (34.625, 35.25, 16.5,
92–92.2, 105b3=104.5, 120b3=119.5, 122b3=121.5 …) lands exactly where claimed. Only isolated
off-by-one slips in §1's rest-bar parentheticals (see R1).

## Verdict table

| # | Claim (report §) | Verdict | Evidence / correction |
|---|---|---|---|
| R1 | §1 track-role table: ids, counts, ranges; RH never rests a full bar; LH never rests | **CONFIRMED** | n = 1267/931/968/962/2713/1552 exact; ranges exact (V1 G3–B5, CB C1–D3, RH E3–D6, LH C2–G4); RH has zero silent bars in 174; LH covers every bar. Minor slips: V1 median computes C5 not B4; V1's no-onset bars are **40** and **96**, not "41" and "98" (V1 first onset 40.625, 96.875); CB's piano-rest bars are **36–37** and **83, 87** — CB *plays* in 38 and in 84–86, so "(36–38, 84–86)" is wrong at the edges. |
| R2 | §2 boundaries: A 1–52, B 53–122, A′ 123–174; 174 bars; final D at 174b3 | **CONFIRMED** | maxbar = 174; bar 53 (off 52.0) = B1 bass + B-minor cell with A♯ (Bm entry); bar 123 (off 122.0) = D-major hammer re-entry directly after the F♯m quarter-chord at 121.5; final chord D5/A4/F♯4/D1/D2 at 173.484–173.5 = bar 174 beat ~3. |
| R3 | §2 "A′ = literal repeat … replay note-for-note" | **IMPRECISE** | Structurally a true da capo (2669 vs 2663 events; ≈96% identical on onset+pitch+track after grid rounding) but **not note-for-note**: 55+49 events differ — V1 ornament-timing reflows (bars 9/131, 15/137, 18/140, 29/151, 36/158, 38/160), two real pitch changes (bar 21 V2 A4 → bar 143 C♯5; bar 28 V1 B4 → bar 150 C♯5), extra CB passing tones (bars 151, 169), and **bar 174 ≠ bar 52**: A′ ends with a cadential trill (C♯5–D5 …) + held final D chord where bar 52 flows on into the B section. Also 340 matched events change duration (bar-1 hammer chords are 0.125, bar-123 copies 0.25 — articulation only). |
| R4 | §3 table: RH 2570 onsets = 2447 single (95.2%) + 103 dyads + 20 triples; LH 1552 = 100% single | **CONFIRMED** | Independent census reproduces every number exactly. |
| R5 | §3 "chords cluster **only** at (1–2, 15–16, 20–21, 35, 38, 70, + copies 123–124, 137–138, 142–143, 157, 160, + 122b3)" | **IMPRECISE** | Actual chord bars also include **39, 71, 73, 74, 76, 77** and **161** (da-capo copy of 39). All are tutti hammer/turn bars, so the *qualitative* point (chords ⇔ tutti texture) survives, but the enumeration is incomplete — notably the whole travelling-hammer block 73–77 is missing. |
| R6 | §4 P1 bars 1–3 (hammer stack, RH 3-note grabs, LH D3–D2–D3, pickup, turn bar, ascent bar) | **CONFIRMED** | Beat-by-beat exact: V1 D4→F♯4→A4; RH stacks D4+A3+F♯3 / F♯4+D4+A3 / A4+F♯4+D4; LH D3–D2–D3; CB D2/D1 alternating; pickup F♯4–G4 at beats 4.5/4.75 (V2 doubles a 3rd below, unmentioned); bar 2 A-axis turn (A–F♯–G–A … D5) over even-8th walk D–E–F♯–E (LH+CB in octaves); bar 3 G–A–B figure then scale E4→G5, bass B1–C♯2–D2–D1–A1. Only "five-octave stack" overstates: span is D1–A4 (~3.5 octaves). |
| R7 | §4 P2 bar 4 (+ class-mates 79–80) | **CONFIRMED** | Exact: V1 hammers A5 ×9; CB F♯1–G1–A1–B1–C♯2–D2–E2–F♯2; RH A5–A4 octave alternation; LH doubles CB one octave up; beat-3 snap to B (Va D♯4) with RH A5–F♯5–D♯5–B4 down / LH B2–D♯3–F♯3–B3 up, then mirrored. Bars 79–80 verified as the same class: RH D5–D4 (then C5–C4) reciting over rising bass B2→B3 / A2→A3, with F♮+G♯ (E7♭9) at 78.56–78.94. |
| R8 | §4 P3 bars 13–14 solo + bar-12 echo | **CONFIRMED** | Bars 13–14 contain only tracks 4601/4602; RH B4–C♯5–D5–B4–A4(–B4–A4) exact; falling-3rds spin G5–F♯5–E5–G5–F♯5–E5–D5–F♯5–E5 exact; LH G3 … F♯3–E3–D3 / E3–C♯3–D3–D2–A2 exact. Bar 12 = V1+V2+RH+LH only (no Va, no CB) exact. |
| R9 | §4 P5 bars 53–55 | **CONFIRMED** | CB one attack per bar B1, A1, G1, F♯1 (bars 53–56) — lament step exact; Va recites B3×8, A3×8, G3×8 in even 8ths exact; V1/V2 rising long-note triads (B3–D4–F♯4 …) exact; RH turn cell F♯5–B4–A♯4–B4–F♯4 with the A♯ bite exact; LH B2–D3–F♯3–E3–D3–C♯3 broken chord (rhythm is mixed 16th/8th, not pure 8ths — trivial). |
| R10 | §4 P6 bars 70–73 travelling hammer | **CONFIRMED** | Bar 70: Bm quarter-chords, RH grabs B4+F♯4+D4 etc. (tops ascend B4→D5→F♯5), LH B3–B2–B3, CB B2/B1, pickup D5–E5; bar 71: F♯5-axis turn D5–E5–F♯5 leap to B5 over LH B3–C♯4–D4–C♯4; bar 73: hammer on A (V1 A4/V2 E4/Va C♯4 over A2, A1), LH A3–A2–A3. Minor: in bar 73 the RH *arpeggiates* A5–E5–C♯5–A5 down in 16ths instead of grabbing chords (its two dyads sit on the bar-73 pickup). |
| R11 | §4 P7 bars 110–114 pedal bariolage | **CONFIRMED** | Exact throughout: Va C♯4 every 8th ×4 bars; CB and LH identical an octave apart (C♯–E♯–G♯ etc., E♯ as F); V2 one held note per bar (G♯4→B4, then A4, E♯4, F♯4); V1 silent 111–113 after a single whole-bar C♯5 in 110; RH two-stream E♯5/G♯5 against fixed B4 (bar 110), climbing per bar; bar 114 = whole-bar arrival, V1 D5 / V2 G♯4 / Va B3 / CB F1 all dur 1.0, RH dim7 cascade (D5–C♯5–D5–B5 · B5–A5–B5–G♯5 · G♯5–F♯5–G♯5–E♯5 …); bar 115 continues the written-out descent; bar 116 CB F♯ (F♯m). |
| R12 | §4 P8 bars 48b3–52 cadence drive (and §8 Test 2 "RH rests", "while CB does the same") | **IMPRECISE** | Pitch strings exact: rocket D5–F♯5–G5–A5–D5–B5–D5–C♯6–D5–D6 (D6 on bar-49 downbeat), LH D3–F♯3–G3–A3–B3; paired-16th ascent A4A4–B4B4–C♯5C♯5–D5; LH octave leaps F♯2–F♯3–G2–G3–A2–A3–B2–B3; 32nd rocket E4→D5; close G5–F♯5–E5–D5 · F♯5–E5–D5–C♯5 · D5 over (D)–B–G–A–D. **Two structural corrections:** (1) the ascent is stated **twice** — first at 50b3.5 by V1+V2+Va with **no bass at all** (CB rests the whole of bar 50), then repeated in bar 51 where CB answers with F♯1F♯1–G1G1–A1A1–B1 under it; the parallel-10th frame belongs to the *restatement*, not to a single simultaneous event ("while CB does the same" is wrong; the true grammar is bassless statement → answered restatement — bar 49 has a third instance under the RH descent). (2) "RH rests through the first ascent" is false: RH **holds D4 for a full bar** (dur 1.0 from 49.5), a sustained anchor, not silence — weakening mined rule (v) as stated. |
| R13 | §2 "Link, 105b3–109: harpsichord alone" | **REFUTED** | The 105b3 arrival itself is exact (C♯5/A4/E4/A2 all dur 1.0 at 104.5). But the harpsichord is *never* alone in 106–109: the strings' whole-bar chord sounds until 105.5 (bar 106 b3), CB re-enters at 105.625–105.94 with A1–G♯1–F♯1, and V1/V2/Va punch chords through bars 107–109 (V1 G♯4 dur 0.5 at 106.0; V2 G♯4, Va G♯4 at 106.25–106.5, etc.). Harmony content (bass F1/F2 = E♯ under G♯/B/D at bar 107 → F♯m bar 108) is right; the texture label is wrong — this is solo-with-punctuation, the same state as S2, not the P3 "alone" state. Matters because §7/§9 use it as a solo-verb block. |
| R14 | §2 retransition 117–122 | **IMPRECISE** | Confirmed exactly: chromatic paired ascent F♯1F♯1–G♯1G♯1–A♯1A♯1 at 116.625–116.94; half-close on C♯ major at 120b3 (V1 E♯5(F5), V2 G♯4, Va C♯4, CB C♯1, dur 0.5); cadenza bars 121–122 harpsichord alone; RH chromatic descent C♯6→F♯4; quarter-note F♯m triad at 122b3 (RH F♯4+C♯4+A3 over LH F♯2). Corrections: (1) the B1 pedal spans **bars 118–119 only** (117.0–118.44); from 118.5 the bass *descends the dominant arpeggio* G♯1 (119b3) → E♯1/F1 (120b1) → C♯1 (120b3) — "pedal B1 bars 118–120" absorbs a functional bass walk into the pedal; (2) the "LH chromatic ascent C♯3→B3" is real (C♯3–D♯3–F3–F♯3–G♯3–A3–B3) but sits in the **last beat of bar 120** (119.81–120.0), before the cadenza proper; within 121–122 the LH overall descends to F♯2. |
| R15 | Spot-offset claims: C♮ tilt bars 35–37 (C4@34.625, C5@35.25); no C♮ in S3 31–34; A chord + run at 34b3; string pad D4/A3/F♯3 dur 1.0 at 39b3; G7 F♮s bars 84–86; chromatic bass G1→G♯1 @92–92.2; E2 cantus F♯5–G♯5–F♯5–E5; E3 F♯ pedal bars 68–69; R→S half-bar chord A @16.5; P4 bars 18–19 (RH quote, LH A3–A2 pedal, staggered string punches, CB tacet) | **CONFIRMED** | Every one checks out at the quoted offset, most to the exact pitch string: e.g. RH bar 18 = G4–A4–C♯5–E5–G5–F♯5–E5–D5 · C♯5–D5–E5–C♯5 · A4–C♯5–B4–A4 verbatim; LH A3@17.0, A2@17.125 … octave-rocking pedal verbatim; V2/V1 quarter-note staggered arpeggio punches A3–C♯4–E4 / C♯4–E4–A4 verbatim; CB tacet 16.5→19.375. |

## Tally

- **CONFIRMED: 10** (R1, R2, R4, R6, R7, R8, R9, R10, R11, R15)
- **IMPRECISE: 4** (R3 da-capo "note-for-note", R5 chord-bar enumeration, R12 P8 cadence build, R14 retransition)
- **REFUTED: 1** (R13 "harpsichord alone" 105b3–109)

## Assessment

The report's pitch-level quotations are remarkably reliable — nearly every quoted cell,
offset and register is verbatim in the file, and the two load-bearing quantitative pillars
(§3 simultaneity census; the form boundaries) reproduce exactly. The errors are all at the
*texture/label* level: one solo/tutti state mislabelled (R13), a cadence-build recipe that
merges a statement-answer pair into one simultaneous event and mistakes a held RH pedal
tone for a rest (R12) — this directly weakens mined rules (iv)/(v) and the §5 recipe
derived from them — an over-long pedal (R14), and a "literal" da capo that in fact varies
ornament timing, two pitches, articulation, and its final bar (R3). For the generative
grammar: add a **statement (bassless) → answer (bass in 10ths)** device to the cadence-build
class, treat the pre-da-capo link as solo-with-punctuation, and allow A′ to vary ornament
timing/articulation and to recompose its final bar into a closing cadence.
