## 2026-09-29 (09:18) — N-voice parts core K8: the S2 removal commit

Stage K8 of the parts-based N-voice core (docs/Tier3_Design/nvoice_parts.md S9.1 S43, S44, S46, S47, A22; S10.6 items 77-83; nvoice_parts_build.md K8 and S5's S2.2 fate), built under the operator's /goal delegation of 2026-09-28. The S2 removal commit, as ruled 2026-09-28 (item 8). No note moves.

Built (by an agent to my spec, reviewed by me):
- The engine drops the S2.2 rank machinery (item 77):
  - `planner/register_rows_inner.py` is deleted, with every 3-row inner field: each movement's metre, runner-state bars and homes and phi; each row's bar-median home and reach.
  - Also gone: the `outer` gap, the reserved state names (none/multi/outer), and the rank floors (`RankFloors`, `FLOOR_BAR_SETS`).
  - `RegisterFrame.inner`, `InnerRank` and the outer-pair guard (A22) are removed.
  - Kept:
    - the row schema, `apex_row` and the per-row seam bounds (KB3 reads them);
    - the slice check, the imputed flag, gather, corpus and population;
    - the draw's 3-row refusal, reworded, as KB3's guard (item 81).
- The 3-row artefact was SPLIT mechanically, values unchanged (item 78). It was not re-mined, because a re-run changes values (#0484).
  - The production `preludes_3v/register_frame.yaml` keeps the row schema.
  - The removed fields live in the staged `data/mined/nvoice/frame_ranks_3v/register_frame_ranks.yaml` (`schema: frame_ranks`), read by the new tools-side `tools/register_frame_ranks_load.py`. That reader has exact keys, the reserved-name gate, and a corpus-stamp and triple join to the production file, with its test.
  - The miner writes both files.
- The kept census tools read the rank fields through the staged reader and the rest through production. Their output keys and words are unchanged; their provenance strings now name the live function (item 79). Their committed outputs stay as records.
- `playability_inner_seat.py` is deleted. Its reach machinery is `playability_body_reach.body_reach(*, instrument, hand_span)`, whose callers pass `R8_HAND_SPAN`; that stays in `constants_texture` until KB3 (item 80).
  - `tests/playability_inner_seat_test.py` became `playability_body_reach_test.py`, with a new must-reject: a hand span that is not a positive int.
- Docs:
  - design items 77-83 and the row notes;
  - `prelude_voices.md` S9 item 8 marked EXECUTED;
  - the S0.1 "R8 moves at K8" error corrected to KB3 (item 82);
  - an agent's sweep of the specs, readmes and data comments.

Witness (transient, E008; nothing committed):
- The value-equality check passed: all 907 fields of the old 3-row file equal the union of the two new files. Each non-join field sits in exactly one file with the same type and value.
- The re-pointed writer, fed the old values, reproduces the staged file byte for byte and the production file line for line. Only the slope and dispersion values are excluded, because the writer recomputes them from rounded inputs.
- HEAD against the new tree was identical on:
  - 6000 frame draws with every loaded 2-row value;
  - the seat census's 3,112,832 outcomes;
  - the finals census's hold models and target sets.

Gate: 580 targeted tests pass (every changed test and tool test file, the staged reader's must-rejects, the body_reach test, the register frame and ledger tests, the five periodic machinery tests, the chromatic tests); lawcheck clean on every edited file; M008 within the caps (register_frame_draw 76, register_frame_ranks_load 75); validate OK. Q1: every set plus SD, performed pass, against q1/k7_after (compose tree = master a0e963839): 1464 files identical, exit codes and file counts identical, no file only on one side. The plan mirror: identical. Chromatic probe: 32 of 32 identical. The prediction (identical) held.
