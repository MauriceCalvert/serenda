===== verdicts
[
 {
  "claim": "Gates in scarlatti.db are notated lengths, so lockstep can be judged at 0-tick tolerance",
  "reproduced": true,
  "own_value": "63,950/63,979 = 99.95% on the 1/48- or 1/64-quarter grid; 24 notes in the 85-95%-of-IOI band; ppq 1440 in all 69 files; A counts and R-levels identical at 0 and 90 ticks; 215 zero-gate notes = 215 same-staff same-onset same-pitch groups. Next-onset test: 57,523 end exactly at the next same-staff onset, 3,613 overhang it, 2,654 leave gaps that are whole rests (720/1440/360 ticks), not a 90% gate. But 213 notes (167 upper, 46 lower) that are NOT flagged in tNoteReleaseDoubt hold the SHORTER of two coinciding written lengths",
  "note": "The lockstep conclusion holds. Re-pairing the source MIDI as physical keys (each key held while any written note on it sounds, cut at a re-strike) moves A by 1 event in 8,821. The headline 'gates are notated lengths' is not exact, though. The loader (note_pairing.py) closes a re-onset key at the FIRST note-off, so the surviving note of a unison doubling or re-strike keeps the shorter written length, short by 1/4 to 3 quarters. Example: K2 lower staff, tick 72000, pitch 45, note-offs at 72360 and 73440; the DB stores a 16th. The grid and 85-95% tests cannot detect this. It does not affect lockstep, but it hides held notes (see claims 3/5/7). Checked: no grace notes (dcml_note_read drops them), ties merged per staff/voice/pitch (633 notes cross a barline), no repeat unfolding, tNote.beat matches the per-segment tick arithmetic for all 63,979 notes."
 },
 {
  "claim": "Lockstep (all notes struck and released together) is the majority of upper-staff simultaneities and the large majority of lower-staff simultaneities",
  "reproduced": true,
  "own_value": "Upper 3514/5536 = 63.5% (sonata median 70.7%, IQR 51.3-85.6%, n=59), lower 2932/3285 = 89.3% (median 91.2%). 3/8: 65.3% / 92.7%; 3/4: 64.1% / 80.0%. Physical releases: upper 3514, lower 2933",
  "note": "Exact. The sonata medians use an unstated filter of at least 5 simultaneities per sonata; without it the upper median is 72.2% (IQR 56.9-86.5%) and the lower 91.7%. These are per staff, not per hand: 45.8% of upper simultaneities have the lower staff silent, and there A is only 46.1%, against 78.1% when the lower staff sounds. So the right hand's lockstep share is probably above 63.5%."
 },
 {
  "claim": "A lockstep chord on a line note captures a minority of the upper staff's within-staff polyphony but most of the lower staff's",
  "reproduced": true,
  "own_value": "R1/polyphonic onsets: 3/8 upper 1175/2932 = 40.1%, lower 1163/1438 = 80.9%; 3/4 upper 234/1196 = 19.6%, lower 428/837 = 51.1%; pooled 35.4% / 72.6%. Physical releases: pooled 34.1% / 71.3%, 3/8 upper 39.9%",
  "note": "Exact. The weighting is per attack: 41.4% of the upper staff's polyphonic onsets (3909/9445) are single-note attacks over a held note. A held gesture is counted once per moving note while a lockstep dyad counts once. That is why the share is 35% here against 63.5% per simultaneity in claim 2. Whether this is a 'minority' depends on that weighting."
 },
 {
  "claim": "By bars, lockstep-only covers about half the upper staff's polyphonic bars in 3/8 and most of the lower staff's",
  "reproduced": true,
  "own_value": "3/8 upper 455/859 = 53.0% (median 51.9% with at least 5 polyphonic bars per sonata; 55.2% without the filter), lower 530/645 = 82.2% (median 83.3%); 3/4 upper 43/267 = 16.1%, lower 168/314 = 53.5%; pooled 41.9% / 75.8%",
  "note": "Exact, once the unstated filter of at least 5 bars per sonata is applied. No bar spans two metres. The metre-change movements K31, K33 and K51 are split by segment correctly."
 },
 {
  "claim": "Letting each chord tone carry its own release (same onset, may sound past its line note) covers nearly all the rest",
  "reproduced": true,
  "own_value": "R1+R2/polyphonic: 3/8 upper 93.0%, lower 96.6%; pooled 86.1% / 93.5%; 3/4 upper 54.0%. R3 = 204/11785 = 1.7% of ALL 3/8 upper onsets and 550/3310 = 16.6% of ALL 3/4 upper onsets; top 3 (K69, K8, K92) = 76.2%. As a share of POLYPHONIC onsets, R3 = 7.0% (3/8 upper), 46.0% (3/4 upper), 13.9% (pooled upper). Physical releases: pooled upper R1+R2 82.9%, 3/4 upper 50.3%, 3/8 upper 92.6%; upper R3 1314 -> 1679 (+28%)",
  "note": "The values match, but the presentation is misleading. R3 is quoted per ALL onsets while R1+R2 is per polyphonic onsets, which makes the independent-layer remainder look 4x smaller than 100 - (R1+R2). R2 also assumes the line can be the lower voice: in 47.5% of the upper staff's R2 held-over attacks (1326/2790; 58% in 3/8) the held note lies ABOVE the new attack. That fits a model where chord tones may sit above the line, not one where the line is the top voice. With the loader's shortened releases corrected, 'nearly all' becomes 83% pooled for the upper staff."
 },
 {
  "claim": "The upper staff's non-lockstep polyphony is largely a lower-staff-silent texture, where staff and hand may differ",
  "reproduced": true,
  "own_value": "45.8% (2535/5536) of upper simultaneities have the lower staff silent (3/8 45.6%, 2/4 78.0%); A 46.1% silent vs 78.1% sounding; span > octave 21.7% silent vs 1.1% sounding; R1 coverage of 3/8 upper where the lower staff sounds 863/1314 = 65.7%",
  "note": "Exact. 'Largely' holds for non-A simultaneities: 1366/2022 = 67.6% are lower-silent. It is weaker for non-R1 polyphonic onsets, at 3373/6104 = 55.3%."
 },
 {
  "claim": "Attacks over a still-sounding note of the same staff are common on the upper staff and rare on the lower",
  "reproduced": true,
  "own_value": "Upper 4104/34097 = 12.0% of onsets, 1221/5522 = 22.1% of bars (3/8 9.6% / 14.4%; 3/4 24.9% / 45.8%); lower 750/19349 = 3.9%, 352/4962 = 7.1% of bars; over a struck-alone note 1237/4104 = 30.1%. Physical releases: upper 4468 (13.1%), lower 824",
  "note": "Exact on the DB. The shortened unison and re-strike survivors hide 364 upper (+8.9%) and 74 lower held-over attacks. The direction of the claim is unchanged."
 },
 {
  "claim": "In B/C gestures the held upper-staff tone is a harmony chord tone, about one 8th long, and continues as a slower stepwise or re-struck line",
  "reproduced": true,
  "own_value": "Chord tone at onset: B 1180/1232 = 95.8%, C 849/962 = 88.3%, base 75.7%. Ends at a same-staff attack 99.2% / 99.7%. Nearest-pitch continuation: step 46.8% / 59.7%, re-struck 22.0% / 9.8%. Crosses a barline 1.5% / 7.3%. Held note one 8th long: 3/8 72.5% / 79.0% (pooled 61.9% / 61.0%; in 3/4 mostly a quarter)",
  "note": "Exact, with the analyst's definitions (B = top notes release first, C = bottom notes release first). The 75.7% baseline includes 16th passing notes. Matched upper notes (on an 8th, at least an 8th long) are chord tones 83.1% of the time (86.2% in 3/8), so C stands only about 5 points above them. The chord-tone test ignores DCML changes: 1661/12283 labels, e.g. V(64). Following the same-rank voice instead of the nearest pitch moves B to step 43.4% and leap 23.7%, which is not material."
 },
 {
  "claim": "In two-rhythm gestures the long note lasts a small integer multiple of the short one",
  "reproduced": true,
  "own_value": "Upper pooled: B 2:1 71%, 3:1 14%, 4:1 9%; C 2:1 57%, 3:1 23%. 3/8 upper: B 2:1 66%, 3:1 30%; C 3:1 47%, 2:1 44%",
  "note": "Exact. Non-integer ratios (3/2, 4/3, 7/3) are about 2-6% of upper events and reach 23-35% in 3/4 upper C (7/3 23%, 4/3 10%)."
 },
 {
  "claim": "Lockstep chords are mostly thirds and sixths in the right hand, and thirds, octaves and triads in the left",
  "reproduced": true,
  "own_value": "3/8 upper A n=1189: 93.9% dyads, thirds 53.4% (55.6% with tenths), sixths 24.7%, octaves 11.7%, other 8ths 62.5%. 3/8 lower A n=1167: 74.4% dyads (thirds 42.2%, octaves 37.1%), three-note 23.1%, complete triads among 3+ chords 169/299 = 56.5%, downbeat 43.1%. Non-A 3/8 upper simultaneities off the 8th: 1/633",
  "note": "Exact. 'Thirds' means simple thirds only; compound thirds are counted separately. tNote.beat is in denominator units and matches the tick arithmetic, so the metric positions are sound."
 }
]

===== method_flaws
I re-measured every claim with my own scripts before reading the analyst's (C:\Users\Momo\AppData\Local\Temp\claude\D--projects-serenda-wt-serenda-vigilant-fermat-f35fa9\f8a10977-010e-4be9-a5bd-b9e7e24c0934\scratchpad\release\verify\: vload.py, vev.py, v_gates.py, v_main.py, v_phys.py, v_bc.py, v_bars.py, v_base.py). All ten value sets match exactly. The flaws are in method and framing.

(1) Release pairing loses held notes. The canonical loader (src/corpus/tools/canonical/midi_load/note_pairing.py) closes a re-struck key at the FIRST note-off. When two voices on one staff double a pitch, or one voice re-strikes a pitch another voice holds, the surviving note keeps the SHORTER written length. That affects 213 notes (167 upper, 46 lower), short by 1/4 to 3 quarters. They are NOT in tNoteReleaseDoubt: only the truncated or zero-gate partners are flagged. Example: K2 lower staff, tick 72000, pitch 45; the MIDI has note-offs at 72360 and 73440, and the DB stores a 16th. The grid and 85-95% gate tests cannot see this. Lockstep (claim 2) changes by only 1 event. The held-note measures change:
- upper held-over attacks: 4104 -> 4468 (+8.9%)
- upper R3: 1314 -> 1679 (+28%)
- pooled upper R1+R2: 86.1% -> 82.9%
- 3/4 upper R1+R2: 54.0% -> 50.3%

(2) Claim 5 mixes denominators. R3 is quoted per ALL onsets (1.7% / 16.6%), while R1+R2 is quoted per polyphonic onsets. Per polyphonic onsets, R3 is 7.0% (3/8 upper), 46.0% (3/4 upper) and 13.9% (pooled upper).

(3) R2 counts a held note above the new attack as covered. That holds for 47.5% of upper R2 held-over attacks (58% in 3/8), so 'each chord tone carries its own release' covers them only if the line can be the lower moving voice with chord tones above it.

(4) Claim 3 weights per attack. 41% of upper polyphonic onsets are single-note attacks over a held note, so a held gesture counts once per moving note and a lockstep dyad once. That is why it reads 35% against 63.5% per simultaneity.

(5) Claim 8's baseline (75.7%) is all upper notes, 16ths included. A length- and position-matched baseline is 83.1% pooled (86.2% in 3/8), so C's 88.3% is barely above it. The chord-tone test also ignores DCML changes (13.5% of labels, e.g. V(64)).

(6) The sonata medians use an unstated filter of at least 5 per sonata. Without it: claim 2 upper median 72.2%, IQR 56.9-86.5%; claim 4 3/8 upper median 55.2%.

(7) Measured per staff, not per hand. 45.8% of upper simultaneities have the lower staff silent, and A there is 46.1% against 78.1%. The upper-staff figures therefore probably understate the right hand's lockstep share.

Ruled out: grace notes (dcml_note_read.py drops them), split ties (tie chains merged; 633 notes cross a barline), repeat double-counting (not unfolded; bars monotonic), metre changes (split per segment; no bar spans two metres; tNote.beat matches the per-segment tick arithmetic for all 63,979 notes), staff misidentification (the higher-mean-pitch actuator is ordinal 1 in all 69 movements), and tNoteJunk (empty).

The source MIDI under d:\downloads\serenda\sources\dcml\scarlatti\ was present for the physical-release run and then disappeared mid-session. I did not delete it; d:\downloads\serenda now holds only two capriccio folders. The physical-release figures above come from that one completed run and cannot be re-run until the MIDI is regenerated.
