## 2026-10-07 (15:53) — spun-rut: KB3 leftovers -- register_frame_test retargeted, the register DP's joint-node residue deleted

Two leftovers of the KB3 deletion, found bringing s/spun-rut up to master (2026-10-07).

1. `tests/register_frame_test.py` (outside the 128-file gate list) failed three tests: they drew the kept 3-row frame
   (preludes_3v) on the deleted consort `harpsichord3_free`. Retargeted to `harpsichord3` (keyboard_3_rh, the canons'
   scoring), the live consort whose formation reads the same artefact rows; 127 pass.
2. KB3.8a.2/8b residue in the register DP, no producer left once `register_secondary_nodes` went: `DPSpan.chord_window`,
   `.secondaries`, `.edge_rows` and `edge_failures`; `assemble_script`'s later-window branch; the ladder's joint-chain
   refusal; the (bar, chord window) sort key (order-identical by bar); and comments in five modules plus three places
   in register_authority_specs.md stating the deleted nodes as live. KEPT: the S1.0 C11 hooks `edge_admissible` and
   `free_voices` (pre-KB3, own tests; KB3 was their only setter -- comment corrected).

The gate list is now built by reach (every test importing a changed or deleted module, naming a deleted data file, or
itself changed) unioned with the item lists: 142 files, 2,386 passed. lawcheck --new-only and pyflakes clean.
Measured: N2+DA+S composed on master `30a350e75` + the tree, 21 `.note` byte-identical to the pre-update tree.
