## 2026-09-29 (11:01) — N-voice parts core K9a: names, order and engraving by part

Stage K9a of the parts-based N-voice core (docs/Tier3_Design/nvoice_parts.md S8.2, S9.1 S58/A35, S82-S86, S89, S90, A27, A28, S9.3/S9.5; S10.6 items 84-96; nvoice_parts_build.md K9), built under the operator's /goal delegation of 2026-09-28. Names, order and engraving by part. No byte moves.

K9 is cut in three (item 84). K9a (this) and K9b (performance) move no byte; K9c (the four S5.4 checker kinds, the `.formation` sidecar, `bob_sheet`) adds declared bytes.

Built (by an agent to my spec, reviewed by me):
- `check_piece` takes a REQUIRED pair input (`checker/pair_scope.PairScope`, items 85, 93).
  - The final gate passes the formation's scope: every same-body pair oriented by `BodySpec.order`, not `order_pairs()` (item 86), with names from the parts' labels.
  - Every scoring-free caller passes `PAIR_DEFAULT`: one body, every pair, index orientation, today's rank naming, (29, 89) for an uncovered voice. The callers are:
    - certify, certify_slice, episode_exchange, the entry planner (whose baseline key is unchanged), weave_gate, the statement gate and corpus_check;
    - the tools check_piece_cli, bach_finals_gates, nvoice_checker_calibration and weave_demo.
  - `PIECE_DEFAULT_RANGE` and `_shared_body_pair_selector` are gone. The episode gates pass `bodies_scope` until K10.
- The trace legend is generated from the labels and the part count, with the same bytes at every two-part formation (items 87, 94). The tracer port is `trace_tree(root, legend)`.
- The annotation's thematic lead is the first span's `lead_part` (item 88). The builders take the formation. The inner-fill rule is kept and named for what it is (item 89).
- Staff homes follow a tie rule (the new `output/part_staff.py`): a body's first part goes to staff 1 and the rest to staff 2 while `staff_of` is empty. `staves` stays unread (item 90).
- A27 is deleted. A28 is closed as not a rank read (item 91).
- S86's false relation keeps index order on the scoring-free path (item 95). `Scoring.preferences` now has no production reader (item 96, deleted at K12).
- Docs: design items 84-96 and the row notes; an agent's sweep of the specs (piece_checker, notation_output, device_schedule_executor, playability), the readmes and the guide.
- Tests: new pair_scope and part_staff tests; the thematic-lead and legend tests; 41 tests re-pointed.

Witness (transient, removed before this commit): the formation-path names, the crossing pair set, the legend text, the tacet words, the thematic lead and the tie staff each ran beside the old value. Coverage: a smoke over N2, CS and X, the full Q1 compose, the plan mirror and the chromatic probe. It fired 0 times.

Gate: 1529 targeted tests pass, 16 skipped (every changed test and tool test file, the piece_checker / counterpoint / notation / staff / annotation / trace / weave / entry / certify tests, the five periodic machinery tests, the chromatic tests); lawcheck clean on every edited file; M008 within the caps; validate OK. Q1: every set plus SD, performed pass, against q1/k8_after (compose tree = master 12be99e65): 1464 files identical, exit codes and file counts identical. The plan mirror: identical. Chromatic probe: 32 of 32 identical. The prediction (identical) held.
