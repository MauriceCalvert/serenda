## 2026-10-07 (15:28) — Episode rut item 3: same-body crossing is one cost

Episode renderers, item 3 of the 2026-10-07 rulings: same-body crossing is ONE cost (L004 as amended, keyboards only).

- The pair DP prices a crossed or unison vertical between one player's hands (`shared_crossing_cost`) instead of
  pruning it, orients every vertical by its own pitches, and prices a crossed SEED on every path (`_crossed_seed_death`
  deleted; a seed unison stays unpriced, as it was admitted).
- `clears_crossing` is `crossing_faults`, a rank cost; the emit crossing assert is part of the cascade's report; the
  dominant-pedal rep's crossing prices the pedal win (the joint solve first, the pedal only where it finds nothing).
- Docstrings and specs updated (episode _readme, piece_checker.md, episode_renderer_v2.md, register_authority.md).

Prediction 0 notes moved, compose time unchanged; measured: the 13 pieces byte-identical, trio_continuo/1000 25 s on
HEAD and branch. Refusal sweep (duetto, invention, trio_continuo 1000-1015, HEAD vs items 1-3): the one HEAD refusal
(trio_continuo C/1007, part-fault emit gate) composes with its collision priced, and shows 2 range errors the refusal
hid; the other 47 byte-identical. No live-genre note moved: nothing new for Bob.
