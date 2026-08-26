## 2026-08-26 (18:48) — prelude: #0333 Part 2 -- peer leads its close into the planned swap entry

#0333 marching-at-swap, Part 2 (realize side), ear-approved. Finding CLOSED (both parts landed).

On a HAND-OVER bar (its adjacent successor spun span rides the figure in the OTHER voice --
span_frame.handover_bars, stamped onto PeerBarGrammar.handover_bars), the peer's FINAL onset
gains a ranking term toward the next bar's planned figure entry (register_targets, read
plan->realize -- L025 legal, a PLANNED value never a rendered pitch). The peer becomes that
figure next bar, so it leads its close INTO its own entry (Bach's prelude seam-rise). The term
ranks UNDER the safety+obligation keys and OVER the melodic line: it chooses which SAFE octave to
approach by, never a clash/collision/swallowed quality tone.

Carrier: PeerBarGrammar.handover_bars (Fable's Option C) -- no FigurationSpec field (no M008 hit),
no SecondVoiceRequest threading. Five dialogue-local touch points (handover_bars helper; model
stamp -> stamp_peer_grammar; spun_dialogue._make_moving_peer closure; approach_midi through
spin_bar_peer -> _ranked_peer_positions). spun_peer lands at exactly 80 SLOC.

Result: population swap-seam vs the peer's close |median| 7 (baseline) -> 6 (Part 1) -> 3 (Part 2),
the corpus figure; tails -13/+12 -> -8/+8; tears (|d|>12) 16 -> 6. Error/warn table byte-identical
across Bb 1-24; bass means ~ Part 1's (already approved). Honest limit: a strong-beat final onset
with one consonant option (seed 15 b9) does not move -- the term is correctly unbuyable vs safety.

Tests: spun_peer_test.py::check_approach_leans_the_close_toward_the_planned_entry and
::check_approach_never_beats_the_safety_keys (reject fixture). Operator auditioned to .mid and
accepted (seed 15 + 20, Part 1 vs Part 2).
