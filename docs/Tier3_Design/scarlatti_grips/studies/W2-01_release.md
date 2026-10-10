===== report
VERDICT: a lockstep chord on a line note (same onset AND duration) captures most of the LOWER staff's within-staff polyphony but well under half of the UPPER staff's. If a chord tone may also carry its OWN release (same onset, and allowed to keep sounding past its line note), coverage rises to 86-97% everywhere except 3/4 upper, where 4 contrapuntal sonatas need an independent second voice.

DATA AND GATE CHECK (scarlatti.db, read-only, 69 sonatas, ppq 1440 throughout)
- 63,979 notes. tNoteJunk is empty.
- Gates are the notated lengths. 99.95% of gates fall on the 1/48- or 1/64-quarter grid (16th 38.8%, 8th 36.2%, quarter 11.4%). Of notes followed by another onset on the same staff, 57,523 end exactly at that onset, 2,630 end earlier (notated rests) and only 24 fall in the 85-95% band, so there is no systematic shortening.
- Lockstep tolerance is therefore 0 ticks. Re-running with a 64th-note tolerance gives identical A counts in every metre.
- 215 zero-gate notes are exactly the 215 cases where two notes of the same pitch share an onset on one staff (a unison shared by two notated voices). They were dropped: 164 upper, 51 lower.
- Repeats are not unfolded: bar numbers rise with onset in all 69 sonatas.
- 3 movements with metre changes were split at their tMovementMetre ticks.
- Sonatas per metre: 3/8 = 23, 4/4 = 18, 2/4 = 11, 3/4 = 10, 12/8 = 5, 2/2 = 4, 6/8 = 1. "Pooled" includes all of them.
- Upper staff = the actuator with the higher mean pitch.

CHECK AGAINST THE PEER'S READ OF K 5 bars 31-48 (the classifier matches it)
- b31-33: B pairs (top 16th, lower 8th), with C6 attacked over the held lower 8th; the lower staff is silent.
- b33 beats 2-2.5: lockstep pairs.
- b35-36 and b48: 3-note B (a melody over a held 2-note chord).
- b39-43, lower staff: lockstep octave pedal F3/F2.
- b47: needs a second voice (R3) — A5 held for the whole bar with F4 attacked under it on beat 2.

DEFINITIONS
- Event: the notes of one staff attacked at one tick.
- A (lockstep): every note releases at the same tick.
- B (top moves on): the top note (or a contiguous top block) releases first.
- C (bottom moves on): the bottom note (or block) releases first.
- D: any other order.
- Held-over attack: an attack while a note of the same staff, struck earlier, is still sounding.
- What each onset needs, from least to most:
  - R0: a single note with nothing held.
  - R1: lockstep and nothing held — this is the proposed representation.
  - R2: a chord tone with its own duration. This covers a non-lockstep event, or an attack over a held note that was struck together with a note that has already released (that released note is the line note).
  - R3: an independent layer. This is an attack over a note that was struck alone, or over a struck-together event none of whose notes has yet released.

1. CLASSIFYING SIMULTANEITIES
| Metre / staff | Share of onsets | A | B | C | D | Per-sonata A share |
|---|---|---|---|---|---|---|
| 3/8 upper | 1822/11785 = 15.5% | 65.3% | 15.4% | 19.3% | 0 | median 73.7%, IQR 58.9-86.6%, n=19 |
| 3/8 lower | 1259/7015 = 17.9% | 92.7% | 3.0% | 4.3% | 0 | median 95.8%, IQR 87.5-99.1% |
| 3/4 upper | 387/3310 = 11.7% | 64.1% | 13.7% | 22.2% | 0 | median 62.5%, n=7 |
| 3/4 lower | 551/1552 = 35.5% | 80.0% | 11.8% | 8.0% | 0.2% | median 80.4% |
| 2/4 upper | 1162/5418 | 52.2% | 28.8% | 18.8% | — | — |
| 2/4 lower | 456/2305 | 87.7% | — | — | — | — |
| 4/4 upper | 1349/8305 | 63.5% | 19.9% | 16.2% | 0.4% | — |
| 4/4 lower | 475/5620 | 84.8% | — | — | — | — |
| Pooled upper | 5536/34097 = 16.2% | 63.5% | 19.3% | 17.1% | 0.2% | median 70.7%, IQR 51.3-85.6% |
| Pooled lower | 3285/19349 = 17.0% | 89.3% | 5.6% | 5.1% | 0.0% | median 91.2%, IQR 83.5-98.8% |

- D is negligible: 10 events.
- B is nearly always the top note alone moving on (1019/1066 upper). C is nearly always the bottom note alone (899/947).
- Long:short duration ratios:
  - 3/8 upper: B 2:1 66%, 3:1 30%. C 3:1 47%, 2:1 44%, 3:2 6%.
  - 3/4 upper: B 2:1 42%, 4:1 17%, the rest dotted ratios (7:3, 4:3). C 4:1 35%, 2:1 15%.
  - Pooled upper: B 2:1 71%, 3:1 14%, 4:1 9%. C 2:1 57%, 3:1 23%.
  - Pooled lower: B 2:1 51%. C 2:1 63%.

2. HELD-OVER ATTACKS (overlap within a staff without a common onset)
| Metre / staff | Share of onsets | Share of bars with at least one | Held note struck alone (R3) |
|---|---|---|---|
| 3/8 upper | 1126 = 9.6% (sonata median 4.6%, IQR 0.3-11.7%) | 14.4% | 17.1% |
| 3/8 lower | 183 = 2.6% | 4.2% | 26.2% |
| 3/4 upper | 823 = 24.9% | 45.8% | 64.8% |
| 3/4 lower | 301 = 19.4% | 28.0% | 38.9% |
| 2/4 upper | 14.0% | — | — |
| 4/4 upper | 11.5% | — | — |
| Pooled upper | 4104 = 12.0% (sonata median 7.7%, IQR 0.8-17.0%) | 22.1% | 30.1% |
| Pooled lower | 750 = 3.9% | 7.1% | 33.3% |

- The rest of these attacks fall over the tail of a struck-together event, which R2 covers.
- The held note sits above the new attack about as often as below it.

3. SHARE OF ALL ONSETS
| Metre / staff | Single, nothing held | Single over held | Lockstep, clean | Lockstep over held | Non-lockstep, clean | Non-lockstep over held |
|---|---|---|---|---|---|---|
| 3/8 upper | 75.1% | 9.4% | 10.0% | 0.1% | 5.4% | 0.0% |
| 3/8 lower | 79.5% | 2.6% | 16.6% | 0.1% | 1.3% | 0 |
| 3/4 upper | 63.9% | 24.4% | 7.1% | 0.4% | 4.2% | 0 |
| 3/4 lower | 46.1% | 18.4% | 27.6% | 0.8% | 7.0% | 0.1% |
| Pooled upper | 72.3% | 11.5% | 9.8% | 0.5% | 5.9% | 0.1% |
| Pooled lower | 79.2% | 3.8% | 15.1% | 0.1% | 1.8% | 0.0% |

Bars that have attacks on the staff:
| Metre / staff | Pure single line | Lockstep chords only | Any non-lockstep layering (bars needing R3) |
|---|---|---|---|
| 3/8 upper | 67.8% | 17.1% | 15.2% (73 bars) |
| 3/8 lower | 72.8% | 22.4% | 4.9% (25) |
| 3/4 upper | 45.4% | 8.8% | 45.8% (163) |
| 3/4 lower | 35.0% | 34.8% | 30.2% (69) |
| Pooled upper | 60.9% | 16.4% | 22.7% (435) |
| Pooled lower | 67.9% | 24.3% | 7.8% (128) |

4. WHEN THE OTHER STAFF IS SILENT (no note sounding at the attack)
| Metre / staff | Simultaneities with other staff silent | A when silent | A when sounding |
|---|---|---|---|
| 3/8 upper | 830/1822 = 45.6% | 39.3% | 87.0% |
| 3/4 upper | 25.3% | 38.8% | 72.7% |
| 2/4 upper | 78.0% | 45.3% | 77.0% |
| 4/4 upper | 29.4% | 51.1% | 68.6% |
| Pooled upper | 2535/5536 = 45.8% | 46.1% | 78.1% |
| Pooled lower | 137/3285 = 4.2% | 65.7% | 90.3% |

- Upper-staff held-over attacks with the lower staff silent: 71.4% in 3/8, 49.2% pooled.
- So in 3/8, 80% of the upper staff's non-lockstep simultaneities (504/633) happen while the left-hand staff rests.
- Span of the sounding notes on the upper staff at a polyphonic attack:
  - lower staff sounding: within an octave 98.9%;
  - lower staff silent: more than an octave 21.7%, more than a tenth 8.9%.
  - Example: K 21 bars 99-118 has a held 8th melody over triplet arpeggios reaching A3, all on the upper staff — two hands on one staff.
- Restricted to attacks where the other staff sounds (staff plausibly = hand):
  - 3/8 upper: R1 65.7%, R1+R2 88.1%, R3 11.9%; lockstep-only polyphonic bars 69.6%.
  - 3/8 lower: R1 84.7%, R1+R2 97.7%.
  - 3/4 upper: R1 21.2%, R1+R2 44.1%, R3 55.9%.
  - Pooled upper: R1 45.5%, R1+R2 77.6%, R3 22.4%.
  - Pooled lower: R1 75.3%, R1+R2 93.8%.
- The lower staff's other-silent cases are rare (4.2% of its simultaneities).

5. WHAT THE LOCKSTEP (A) CHORDS ARE
| Metre / staff | n | Size | Content | Metric position (all onsets in brackets) | Gate |
|---|---|---|---|---|---|
| 3/8 upper | 1189 | 93.9% dyads | thirds 53.4%, sixths 24.7%, octaves 11.7%, fifths 3.2% | downbeat 26.2% (20.1%), other 8th 62.5% (39.5%), off-8th 11.4% (40.4%) | 8th 71%, 16th 17% |
| 3/8 lower | 1167 | 74.4% dyads, 23.1% three notes | dyads: thirds 42.2%, octaves 37.1%, fifths 8.1%, sixths 6.6%; complete triads 56.5% of 3+ | downbeat 43.1%, other 8th 52.4%, off-8th 4.5% | 8th 73% |
| 3/4 upper | 248 | mostly dyads | thirds 55.6%, sixths 34.9% | downbeat 19.8%, quarter beat 33.5%, off-quarter 8th 31.0%, off-8th 15.7% | — |
| 3/4 lower | 441 | 72% dyads | thirds 50.5%, octaves 31.9%, fifths 9.1% | downbeat 37.4%, quarter beat 56.0% | quarter 81% |

- Non-lockstep simultaneities fall almost only on 8ths: 1/633 is off the 8th in 3/8 upper.

6. WHAT THE HELD NOTE DOES IN B AND C (upper staff)
| Metre / class | n held notes | Step | Pedal re-struck | Third | Leap | Chord tone at onset | Harmony changes under the hold | Crosses barline | Duration |
|---|---|---|---|---|---|---|---|---|---|
| 3/8 B | 357 | 44.8% | 21.6% | 12.0% | 21.6% | 95.2% | 5.0% | 2.0% | one 8th 73% |
| 3/8 C | 353 | 56.4% | 17.0% | 9.9% | 16.7% | 89.2% | 9.9% | 5.9% | one 8th 79% |
| 3/4 B | 57 | 49.1% | 10.5% | — | 29.8% | 96.5% | 29.8% | — | — |
| 3/4 C | 86 | 38.4% | 4.7% | 30.2% | 26.7% | 100% | 44.2% | 23.3% | — |
| Pooled B | 1232 | 46.8% | 22.0% | 10.2% | 20.2% | 95.8% | 13.9% | 1.5% | — |
| Pooled C | 962 | 59.7% | 9.8% | 12.2% | 18.1% | 88.3% | 20.1% | 7.3% | — |

- Base rate: 75.7% of all upper-staff notes are chord tones at their onset (3/8 75.4%). The moving notes in 3/8 B are chord tones 76.5% of the time.
- 3/4 C held notes stay chord tones through the whole hold only 75.6% of the time.
- Held notes almost always end exactly where the staff attacks again: "no attack at release" is 0.8% for B and 0.3% for C.
- So the held voice is a slower line at the 8th pulse: stepwise or re-struck, harmonically safe, local to the bar.

HOW MUCH THE LOCKSTEP CHORD-ON-A-LINE-NOTE REPRESENTATION (R1) CAPTURES
| Metre / staff | Polyphonic onsets captured (per-sonata median) | Polyphonic bars captured (per-sonata median) | With per-tone durations added (R1+R2): onsets / bars |
|---|---|---|---|
| 3/8 upper | 40.1% (median 44.4%) | 53.0% (median 51.9%) | 93.0% / 91.5% |
| 3/8 lower | 80.9% (median 84.5%) | 82.2% (median 83.3%) | 96.6% / 96.1% |
| 3/4 upper | 19.6% (median 20.8%) | 16.1% (median 8.5%) | 54.0% / 39.0% |
| 3/4 lower | 51.1% (median 46.6%) | 53.5% (median 38.4%) | 84.8% / 78.0% |
| Pooled upper | 35.4% | 41.9% | 86.1% / 79.9% |
| Pooled lower | 72.6% | 75.8% | 93.5% / 92.0% |

Counting monophonic onsets too, R0+R1 covers 85.1% of all 3/8 upper-staff onsets and 96.1% of 3/8 lower-staff onsets.

What the remainder needs:
- **R2, a chord tone with its own release:** its duration is a small integer multiple of the line note's, and it ends at the next struck event.
- **R3, an independent held layer:** a note struck alone with other notes attacked under or over it. It is 1.7% of 3/8 upper onsets but 16.6% of 3/4 upper onsets, and it is concentrated:
  - 3/4 upper: 76% comes from K 69, K 8 and K 92 (K 87 also has a lot);
  - 3/8 upper: 61% comes from K 57, K 65 and K 96;
  - 3/8 upper R2 is also concentrated: 59% comes from K 21, K 7 and K 6.

Nothing in the repo was edited. Scripts and output are under C:\Users\Momo\AppData\Local\Temp\claude\D--projects-serenda-wt-serenda-vigilant-fermat-f35fa9\f8a10977-010e-4be9-a5bd-b9e7e24c0934\scratchpad\release\:
- `gates.py` — the gate check;
- `probe.py` — duplicates, repeats, origins;
- `events.py` — the per-event records, written to `events.pkl`;
- `report.py` — tables 1-6, written to `report.txt`;
- `hands.py` — span and other-staff checks, written to `hands.txt`;
- `personata.py` — per-sonata tables;
- `k5.py` and `k5check.py` — the K 5 check.

===== headline_claims
[
 {
  "claim": "Gates in scarlatti.db are notated lengths, so lockstep can be judged at 0-tick tolerance",
  "value": "99.95% of 63,979 gates lie on the 1/48- or 1/64-quarter grid; 24 notes fall in the 85-95% band; A counts are identical at 0 ticks and at a 64th-note (90-tick) tolerance in every metre; the 215 zero-gate notes are exactly the 215 same-pitch, same-onset duplicates on one staff",
  "how_measured": "(release_tick - onset_tick)/ppq per non-junk note (ppq 1440 in all 69 files); for every note followed by another onset in its actuator, its release compared with that next onset; classification re-run at both tolerances"
 },
 {
  "claim": "Lockstep (all notes struck and released together) is the majority of upper-staff simultaneities and the large majority of lower-staff simultaneities",
  "value": "Pooled: upper 3514/5536 = 63.5% (sonata median 70.7%, IQR 51.3-85.6%), lower 2932/3285 = 89.3% (median 91.2%). 3/8: upper 65.3%, lower 92.7%. 3/4: upper 64.1%, lower 80.0%",
  "how_measured": "Simultaneity = 2+ non-junk notes with gate > 0 on one actuator at the same onset_tick; A = max(release) - min(release) == 0; upper staff = actuator with the higher mean pitch"
 },
 {
  "claim": "A lockstep chord on a line note captures a minority of the upper staff's within-staff polyphony but most of the lower staff's",
  "value": "Share of polyphonic onsets covered by R1 (lockstep, nothing held over): 3/8 upper 1175/2932 = 40.1%, lower 1163/1438 = 80.9%; 3/4 upper 234/1196 = 19.6%, lower 428/837 = 51.1%; pooled 35.4% / 72.6%",
  "how_measured": "Polyphonic onset = an event of 2+ notes, or an attack while a same-staff note struck earlier still sounds (onset < t < release); R1 = lockstep event with no such held note"
 },
 {
  "claim": "By bars, lockstep-only covers about half the upper staff's polyphonic bars in 3/8 and most of the lower staff's",
  "value": "Polyphonic bars that are lockstep-only: 3/8 upper 455/859 = 53.0% (sonata median 51.9%), lower 530/645 = 82.2% (median 83.3%); 3/4 upper 43/267 = 16.1%, lower 168/314 = 53.5%; pooled 41.9% / 75.8%",
  "how_measured": "Each (sonata, staff, bar) takes the highest level of its attacks (R0 < R1 < R2 < R3); a bar is polyphonic if that level is above R0; lockstep-only = highest level R1"
 },
 {
  "claim": "Letting each chord tone carry its own release (same onset, may sound past its line note) covers nearly all the rest",
  "value": "R1+R2 share of polyphonic onsets: 3/8 upper 93.0%, lower 96.6%; pooled 86.1% / 93.5%; exception 3/4 upper 54.0%. Truly independent layers (R3): 1.7% of 3/8 upper onsets, 16.6% of 3/4 upper onsets (76% of those from K 69, K 8, K 92)",
  "how_measured": "R2 = a non-lockstep event, or an attack over held notes that were each struck together with a note already released by then; R3 = an attack over a note struck alone, or over a struck-together event none of whose notes has released"
 },
 {
  "claim": "The upper staff's non-lockstep polyphony is largely a lower-staff-silent texture, where staff and hand may differ",
  "value": "45.8% of upper-staff simultaneities have no lower-staff note sounding at the attack (3/8: 45.6%; 2/4: 78.0%); A is 46.1% when the lower staff is silent vs 78.1% when it sounds; span over an octave at polyphonic attacks is 21.7% when silent vs 1.1% when sounding; restricted to attacks where the lower staff sounds, R1 coverage of 3/8 upper rises to 65.7%",
  "how_measured": "Other-staff silent = no other-actuator note with onset <= t < release; span = highest minus lowest same-staff pitch sounding at the attack, held notes included"
 },
 {
  "claim": "Attacks over a still-sounding note of the same staff are common on the upper staff and rare on the lower",
  "value": "Pooled upper 4104/34097 = 12.0% of onsets and 22.1% of bars (3/8 9.6% / 14.4%; 3/4 24.9% / 45.8%); pooled lower 3.9% of onsets and 7.1% of bars; 30.1% of the upper staff's held-over attacks fall over a note struck alone",
  "how_measured": "For each event at tick t: does any same-staff note have onset < t < release? Bars = bars with at least one such attack, out of bars with any attack on that staff; struck-alone = the held note's own onset event has exactly one note"
 },
 {
  "claim": "In B/C gestures the held upper-staff tone is a harmony chord tone, about one 8th long, and continues as a slower stepwise or re-struck line",
  "value": "Chord tone at onset: B 95.8%, C 88.3% (vs 75.7% for all upper-staff notes); ends exactly at the next same-staff attack in 99%+ of cases; next note by step B 46.8% / C 59.7%, same pitch re-struck 22.0% / 9.8%; crosses a barline 1.5% / 7.3%; in 3/8, 73-79% of held notes last one 8th",
  "how_measured": "Held notes = notes of a B/C event that release after its earliest release; chord tones from tScoreChord (root_pc + chord_type, plus bass_pc for It) in force at the onset; continuation = the nearest-pitch note attacked on that staff at the held note's release tick"
 },
 {
  "claim": "In two-rhythm gestures the long note lasts a small integer multiple of the short one",
  "value": "Upper staff pooled: B 2:1 71%, 3:1 14%, 4:1 9%; C 2:1 57%, 3:1 23%. 3/8 upper: B 2:1 66%, 3:1 30%; C 3:1 47%, 2:1 44%",
  "how_measured": "max(gate)/min(gate) within each B and C event, as an exact Fraction"
 },
 {
  "claim": "Lockstep chords are mostly thirds and sixths in the right hand, and thirds, octaves and triads in the left",
  "value": "3/8 upper A (n=1189): 93.9% dyads, thirds 53.4%, sixths 24.7%, octaves 11.7%, 62.5% on non-downbeat 8ths. 3/8 lower A (n=1167): 74.4% dyads (thirds 42.2%, octaves 37.1%), 23.1% three-note, 56.5% of 3+ chords complete triads, downbeat 43.1%. Non-lockstep simultaneities fall almost only on 8ths (1/633 off the 8th, 3/8 upper)",
  "how_measured": "Top minus bottom semitones for A dyads, folded to interval class with compounds separated; pitch-class set test for 3+ chords; metric position from (beat - 1) in 8th units per tNote.beat"
 }
]

===== design_implications
1. Keep the lockstep chord on a line note as the DEFAULT, but not as the only kind of within-staff polyphony. It fits the left hand (73-81% of its polyphonic onsets and 76-82% of its polyphonic bars, in 3/8 and pooled) and the right hand while the left hand is playing (66% in 3/8). For the right-hand staff overall it captures only 35-40% of onsets (20% in 3/4).

2. Add ONE extension, a per-chord-tone release. The chord tone shares the line note's onset, may outlast it, and sounds under or over the following line notes until the next struck gesture. This covers 93% of 3/8 right-hand and 97% of left-hand polyphonic onsets (86% / 94% pooled), including the peer's (i) and (iv) kinds. The corpus fixes its shape:
   - it lasts 2x the line note (71% of B) or 3x (14-30%), almost always exactly one 8th in 3/8;
   - it ends exactly at the next struck gesture (99%+);
   - it is a chord tone of the harmony (96% for B against a 76% base), and the harmony changes under it only 5-10% of the time in 3/8;
   - it rarely crosses a barline (2-6%);
   - its next note is a step (45-60%) or the same pitch re-struck (17-22%).
   So the release can be stated as "until the next gesture", or as N line notes, and checked as a chord tone. It does not need a free duration.

3. The line must be able to be the LOWER voice as well as the top. C gestures (the bottom moves on while a held top sounds) are as common as B on the right-hand staff (17.1% vs 19.3% of simultaneities). Alternatively, the held tone may sit above the line.

4. Treat passages where the left-hand staff is silent as their own texture, not as ordinary right-hand writing:
   - 46% of the right-hand staff's simultaneities fall there, and so do 80% of its non-lockstep ones in 3/8;
   - there the staff's span exceeds an octave 22% of the time (as against 1% when the left hand sounds), so the "staff" is often two hands, e.g. K 21 bars 99-118.
   If the generator assigns hands, it should not learn right-hand chord-tone rates from these passages. Mining per staff without this split overstates how much the right hand holds a second rhythm.

5. Do not build an independent held second voice for the 3/8 texture: it is 1.7% of right-hand onsets, 61% of it in three sonatas. 3/4 is a different population: 4 contrapuntal sonatas (K 8, K 69, K 87, K 92) put 16.6% of right-hand onsets over notes struck alone. That is two-voice keyboard counterpoint, and should be a separate texture or voice model if 3/4 is wanted, not a stretch of the chord-tone feature.

6. Lockstep content to generate: right hand = thirds (53%) and sixths (25%), octaves 12%, almost all dyads, on 8ths, mostly non-downbeat in 3/8. Left hand = thirds (42%), octaves (37%) and complete triads (57% of its 3+ chords), heavier on the downbeat (43%). Non-lockstep gestures strike only on 8th positions in 3/8.

7. Before the new Note shape is final, measure the corpus as R0-R3 levels, not per class. A chord-tone-with-release must be scored by the attacks it makes possible over its held tail (about 1.5 per B/C gesture in 3/8 upper), not only by the gesture itself.
