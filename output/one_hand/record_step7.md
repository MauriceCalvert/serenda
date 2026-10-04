# fugue4 on one harpsichordist: the leftovers (step 7 of nvoice_remaining) -- measured, one fix landed

Session nvoice-remaining, 2026-10-04. Master at start 1eb7406e7 (steps 5, 6 landed). Consort `harpsichord4_hands`.

## 1. What today's master does (survey `D:\q1\nvr\s7\a`, `b`, `eng_Dm3`)

| item (plan) | today |
|---|---|
| `hand_reach` at bars 12, 16 of the WIP C 1 | GONE: C 1 one-hand carries no `hand_reach` warning |
| Dm 3 refuses at engraving (three voices native to the lower staff) | GONE: Dm 3 one-hand engraves (`.pdf`, `.ly`, `.mxl` written); it draws another row since step 5 -- no staff assignment is built |
| one key struck for two parts | C 1-3 within Bach; Dm 3 / Dm 5 over his maximum (section 2) |
| inner parts swap order inside one hand | C 1-3 within Bach; Dm 3 / Dm 5 over his maximum (section 2) |
| (new) Dm 5 one-hand CRASHED in the weave search: "voice 0 overlap: e.b17/v0.n0 runs into e.b18/v0.n0" | FIXED (section 3) |

## 2. Measured against J. S. Bach (scratchpad `one_key.py`; per 100 notes)

Bach, 19 four-voice WTC fugues (canonical.db, parts ordered by mean register, hands S/A and T/B):
one-key attacks (a part striking a pitch another part sounds) median 1.53, max 3.3; in-hand crossings (S under A,
T under B) median 0.28, max 3.49.

| piece (one-hand) | one-key | in-hand crossing |
|---|---|---|
| C 1 | 0.00 | 0.00 |
| C 2 | 1.15 | 0.29 |
| C 3 | 0.90 | 0.72 |
| Dm 3 | 5.30 | 6.54 |
| Dm 5 | 5.21 | 10.42 |

Where the minor excess comes from (Dm 5 bars 6-7): the subject's pedal figure in the soprano (prize_Am_1392_263,
degrees 1 4 5 6 3 6 2 6 1 6 1) alternates with a pitch the alto's countersubject HOLDS -- the soprano re-strikes the
alto's key and dips under it every other 16th. That is the subject/countersubject pairing lane C walled (four routes
refused; the shadow price is the landed cure), not a seat choice.

**One attempt** at the plan's "seat rule": on a hand-spanned body the W-9 candidate order (`fewest_unisons_first`)
also priced the parts struck out of their order. Prediction: Dm 3 / Dm 5 crossings under Bach's max 3.49. Result
(`D:\q1\nvr\s7\c`): Dm 5 10.42 -> 7.66, Dm 3 6.54 -> 6.54, one-key unchanged, C 1-3 identical. MISSED -- reverted, not
landed. Both kinds stay WARNINGS (`hand_reach` with one_key, `voice_crossing`): a veto left no minor fugue4 composable
(lane C), and the excess is the pairing's.

## 3. Fixed: a block that runs into a part the prefix still sounds

The search gated every candidate block against a window of the prefix with `surface_sorted`, which ASSERTS a part is
monophonic -- so a candidate whose part entered while the prefix still sounded that part (Dm 5 one-hand: a stretto
follower entering on bar 17's last beat, the bar-18 entry in the same part) crashed the compose instead of being
refused. `weave_note.overlaps` now names such notes and `weaver_search._added_faults` refuses the block with them
(kind `voice_overlap`) before any gate reads it. Every piece that composed before is byte-identical (fugue4 C 1,
Dm 3 default; C 1 one-hand); Dm 5 one-hand composes (0 errors).
