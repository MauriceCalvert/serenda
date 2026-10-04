## 2026-10-04 (12:54) — nvoice-remaining step 7: one harpsichordist leftovers measured; weave overlap crash fixed, ON MASTER

Step 7 of nvoice_remaining, ON MASTER 100f41bfa. Record: output/one_hand/record_step7.md.
- Fixed: fugue4 Dm 5 one-hand crashed the weave search (a block running into a part the prefix still sounds hit surface_sorted's assertion); now refused as voice_overlap. All prior pieces byte-identical.
- Gone on today's master: C 1 one-hand hand_reach warnings; Dm 3 one-hand engraving refusal (it engraves).
- Measured vs Bach (19 WTC 4-voice fugues, per 100 notes: one-key median 1.53 max 3.3, in-hand crossing median 0.28 max 3.49): C 1-3 one-hand within; Dm 3 5.3/6.5, Dm 5 5.2/10.4 over -- the subject pedal figure against the held countersubject (lane C's pairing wall).
- One attempt, a seat price on in-hand swaps in the W-9 order: missed (Dm 5 10.4 -> 7.7, Dm 3 unchanged); reverted. Both kinds stay warnings.
