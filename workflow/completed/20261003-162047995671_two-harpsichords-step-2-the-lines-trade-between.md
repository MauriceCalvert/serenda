## 2026-10-03 (16:20) — two harpsichords step 2: the lines trade between the players at entries (lands on the measurement; Bob 0/3 on fugue4's inherited faults, no v2 delivered)

Two harpsichords, step 2 (his ear on step 1: "they should both have normal tessitura and swap between instruments and
hands"): the lines now MOVE between the players. Session nvoice-remaining (one sequential session over
D:\Downloads\nvoice_remaining.md), design + record output\two_harpsichords\design_trading.md in that worktree.

Corpus: BWV 1061 (canonical.db, four harpsichord actuators): every player high and low (RH medians 69-72, LH 50-57);
the Fuga's top line changes instrument every ~5.6 bars (median run 4, exposition on I alone), because the other
player's voice crosses above at an entry. Bach's hands move more than an octave between consecutive notes under 1%.

Built: `Formation.trades` (keyboard_duo_4: [[soprano, alto], [tenor, bass]], refused unless two different two-part
bodies at the same hand position); `mix.duo_trades_plan`: the exposition keeps its seating; each development
statement/inversion whose lead sits on the same instrument as the previous entry's lead makes its pair exchange at a
bar line between the two entries -- clean (no note across it, no statement or stretto window spanning it), spaced (>= 4
bars since the pair's last exchange, Bach's median run), playable (each hand moves 1..12 semitones) -- the least move,
latest on a tie; `mix.duo_trades` routes each line's notes by NOTE ORDER onto the (player, hand) seats (so the
humanised .human.mid routes exactly as the score) and gives each seat its carried line's CC7 ride; applied in the MIDI
build after the per-line phrasing (`exordium.exordium_seats`), the one-key rule re-asserted per seat. The .note and
engraving stay per line. One critique round (no FATAL, six majors folded: stretto data, bar-line exchanges, note-order
routing, exposition kept, the span bound, Bob reads notes only).

Measured on 6 seeds (C 1-3, Dm 3, Dm 5, G 1; 0 errors each): 2-5 exchanges per piece; every .note byte-identical to
the untraded compose; the woven fugue4 C 1 (.note/.mid/.human.mid) byte-identical; no onset unholdable that the static
seating could hold (inherited 0-3); no hand holds two notes; seat rides = carried lines' rides (0 mismatches). Prediction
MISSED on crossed hands: 22-94 onsets (5-22%) where a player's right-hand line sounds under its left, all where alto
and tenor share a player and cross in the composition -- all holdable (the player takes the upper line with the
upper hand). Render C 1 (Werckmeister III / 415): mix + seats 1-3 IN TEMPERAMENT, seat 4 UNDECIDED (few pitch classes).

Bob (blind, the compositions): Dm 3 and C 2 NOT FIT on fugue4's inherited faults (stuck middle, stop-dead interior
cadences, close mud and collisions, leaps, tangled inner parts); C 1 NOT FIT (the bar-30 stretto: the bass strikes
E3 under the alto's held E3 on one harpsichord; a crossing at bar 9; wrong bass at 21; the far-point E entries thrice).
One key struck twice by one player: routed 19 vs static 22 over the six seeds (not worse; the composition's, plan
step 7). Nothing delivered under v2 until a piece
passes; the trading lands on the measurement (Bob cannot hear which harpsichord plays a note). Re-delivery waits for
steps 2-6 (plan step 10).
