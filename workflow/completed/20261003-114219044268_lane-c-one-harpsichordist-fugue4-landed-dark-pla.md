## 2026-10-03 (11:42) — lane C -- one-harpsichordist fugue4 landed dark (playable; Bob 0/3, no FOUR_)

feat(fugue4): ONE harpsichordist -- keyboard_4_hands / harpsichord4_hands, hand reach plan-hard (DARK: no genre binds it)

Operator ruling 2026-10-03 (via the summary session): fugue4 on keyboard_4_woven (each line its own player) writes
what one harpsichordist cannot play -- measured on master's C 1: 9% of moments need more than an octave in a hand, up
to 19 semitones. He wants ALSO a fugue4 for a single player, as Bach's WTC four-voice fugues are.

Bach's hands (the 19 WTC fugues on four actuators, canonical.db): the larger hand needs p50 5 / p90 9 / p99 12 / max 17
semitones; four-note moments split 2+2 69%, 3+1 20%, 1+3 11%. keyboard_4_hands: keyboard_4_woven's parts and Bach
homes on ONE keyboard body, hand_span 12; harpsichord4_hands binds soprano right, alto and tenor EITHER hand, bass left.
playability_hand_reach.reach_faults reads every onset of the body: body_can_hold at span 12 over every assignment of
notes to hands, each hand given the instrument's whole compass (on one player's body a hand's range is a planning split
-- with it the predicate refuses Bach in 18 of 19). Three readers: the woven veto refuses any block it faults
(plan-hard in the search; byte-identical without a hand-spanned body); the retrieved final's seat ranks its octaves by
it first (cadence.final_seat.seats_in_order, unheld) -- the closes were the only stretches left; the checker files
`hand_reach` as a WARNING (Bach exceeds the span in 12 of 19 fugues), adding a key struck for two parts (as a hard veto
that left no minor fugue4 composable: one attempt, recorded). The entry planner's S10/S11 skips same-body pairs whose
parts both declare apex_above (the woven Form seats them at their homes; only keyboard_4_hands has such a pair).

Compose with `--genre fugue4 --consort harpsichord4_hands`: C 1, 2, 3 and Dm 4, 5 compose 0 errors, every moment within
an octave per hand (p50 6-7, max 12); Dm 3 refuses at engraving (three voices native to the lower staff -- R18's
staff_of is KB4's). Trio, organ trio, sinfonia and the woven fugue4 C 1 byte-identical. Playability read (a
harpsichordist reading the notes): all three PLAYABLE, two with awkward spots. Bob blind C 1, C 2, Dm 5: NOT FIT --
fugue4's known weave/material faults (S x CS seconds, stuck middles, repeats), the right-hand/left-hand labels (fixed:
the inner parts now read "either hand"), struck unisons, inner parts swapping order -- so no FOUR_ delivered; lands dark.
Also: the formation tables (imitative_parts, formation_principal) gain the four-voice formations incl. keyboard_duo_4,
and final_seat_test passes the drawn homes fugue4's close requires (three tests red on master).

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
