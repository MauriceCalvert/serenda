## 2026-10-03 (12:14) — Soprano recorder -6 dB and duller; the four-voice fugues C_1/C_1b for two harpsichords

Two operator rulings of 2026-10-03, relayed by the summary session, done:
1. The soprano recorder "-6 dB AND DULLER": level_db -6.0 on recorder_quartet and quadro, and the tone shelf --
   an instrument mix's high_shelf, rendered by the committed tone_shelf.jsfx after the sampler (ebc612567); the
   soprano states -4 dB above 3 kHz (its VCSL patch has one velocity layer, so softer would only be quieter).
   Measured duller by 3.6 dB above 4 kHz on a soprano-only render. FOUR_fugue4_C_6_recorder_quartet and
   FOUR_fugue4_Dm_3_quadro re-rendered from their own human.mid (notes unchanged), no .rpp.
2. FOUR_fugue4_C_1b (and C_1) unplayable by one player (playability.body_can_hold, span 12: 34 and 32 onsets
   beyond two hands) -> TWO HARPSICHORDS: keyboard_duo_4 + harpsichord_duo_4, certified; the balance rule now
   lets a keyboards-only consort keep every keyboard's own mix (5008324b0). Rendered from deterministic
   humanisations of the source .mid (pitches verified identical) into FOUR_fugue4_C_1b_two_harpsichords and
   FOUR_fugue4_C_1_two_harpsichords; mixes in temperament. The one-harpsichord folders moved to
   D:\q1\duo\superseded; FOUR_README.txt updated. Another session's WIP_FOUR_fugue4_C_1_one_harpsichord left alone.
